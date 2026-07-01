#!/usr/bin/env python3
# V3 Backtest: AI-Dispersion Long/Short (cross-sectional residual reversion vs momentum).
# Holt Panel einmal, cached nach v3_panel.json. Testet beide Vorzeichen + OOS-Robustheit.
import subprocess, json, os, statistics, sys
BOT=os.path.expanduser("~/krakenbot")
PANEL=os.path.join(BOT,"v3_panel.json")
FEE=0.0015  # ~0.15% pro Bein (Tokenized/Perp gemischt, konservativ)

STOCKS=["NVDAx","TSLAx","AMDx","METAx","GOOGLx","MSFTx","AMZNx","PLTRx","AVGOx",
        "AAPLx","COINx","MSTRx","CRWDx","ORCLx","NFLXx"]
CRYPTO=["RENDERUSD","FETUSD","TAOUSD","NEARUSD","GRTUSD","AKTUSD","ICPUSD","INJUSD"]

def krun(args):
    try:
        out=subprocess.run(["kraken"]+args,capture_output=True,text=True,timeout=60).stdout
        return json.loads(out)
    except Exception: return None

def ohlc_map(pair, tokenized):
    args=["ohlc",pair,"--interval","1440","-o","json"]
    if tokenized: args+=["--asset-class","tokenized_asset"]
    d=krun(args)
    if not isinstance(d,dict): return None
    for k,v in d.items():
        if isinstance(v,list) and v and isinstance(v[0],list):
            try: return {int(r[0]):float(r[4]) for r in v}  # time->close
            except Exception: return None
    return None

def build_panel():
    series={}
    for t in STOCKS:
        m=ohlc_map(t+"USD",True)
        if m: series[t]=m
    for c in CRYPTO:
        m=ohlc_map(c,False)
        if m: series[c]=m
    # gemeinsame Zeitachse: Schnittmenge der Tage, an denen >=80% der Aktien existieren
    allt=sorted(set().union(*[set(m.keys()) for m in series.values()]))
    panel={}
    for name,m in series.items():
        panel[name]=m
    json.dump({"series":panel},open(PANEL,"w"))
    return panel

if os.path.exists(PANEL) and "--refresh" not in sys.argv:
    panel=json.load(open(PANEL))["series"]
    panel={k:{int(t):c for t,c in v.items()} for k,v in panel.items()}
else:
    print("Hole Panel von Kraken..."); panel=build_panel()

# Auf gemeinsame Tage ausrichten: nimm Tage, an denen >=90% der Assets Daten haben
names=sorted(panel.keys())
daycount={}
for m in panel.values():
    for t in m: daycount[t]=daycount.get(t,0)+1
need=int(0.9*len(names))
days=sorted([t for t,c in daycount.items() if c>=need])
# nur Assets behalten, die an >=95% dieser Tage existieren
P={}
for n in names:
    have=sum(1 for d in days if d in panel[n])
    if have>=0.95*len(days): P[n]=[panel[n].get(days[i], panel[n].get(days[max(0,i-1)])) for i in range(len(days))]
# Luecken fuellen (forward) – grob
for n in P:
    for i in range(1,len(P[n])):
        if P[n][i] is None: P[n][i]=P[n][i-1]
    # fuehrende None
    j=0
    while j<len(P[n]) and P[n][j] is None: j+=1
    for k in range(j): P[n][k]=P[n][j] if j<len(P[n]) else 1.0

names=sorted(P.keys()); N=len(days)
print(f"Panel: {len(names)} Assets, {N} Tage. Assets: {names}\n")

def sim(lb, hold, frac, sign, rng=None):
    # sign=+1: Momentum (long Gewinner/short Verlierer); sign=-1: Reversion (long Verlierer/short Gewinner)
    s,e = rng if rng else (lb+1, N)
    k=max(1,int(len(names)*frac))
    cash=1.0; curve=[1.0]; ntr=0
    held={}  # name-> (entry_price, side, days_left)
    per=1.0/(2*k)  # gleichgewichtet ueber long+short Beine
    for t in range(s,e):
        # mark-to-market
        eq=cash
        for n,(ep,side,dl) in held.items():
            c=P[n][t]; eq+= per*((c/ep) if side==1 else (ep/c))
        # Exits (hold abgelaufen)
        for n in list(held):
            ep,side,dl=held[n]; dl-=1
            if dl<=0:
                c=P[n][t]; cash+=per*((c/ep) if side==1 else (ep/c))-per*FEE; del held[n]
            else: held[n]=(ep,side,dl)
        # Entries nur wenn flach
        if not held:
            rets=[]
            for n in names:
                if P[n][t-lb]>0: rets.append((n,P[n][t]/P[n][t-lb]-1))
            rets.sort(key=lambda x:x[1])
            losers=[n for n,_ in rets[:k]]; winners=[n for n,_ in rets[-k:]]
            longs = winners if sign>0 else losers
            shorts= losers  if sign>0 else winners
            for n in longs: held[n]=(P[n][t],1,hold); cash-=per+per*FEE; ntr+=1
            for n in shorts:held[n]=(P[n][t],-1,hold);cash-=per+per*FEE; ntr+=1
            # cash ist jetzt ~ -1 (voll investiert long+short, gross=2x); normalisieren ueber eq-Tracking
            cash=eq-2*k*per  # eq abzgl. eingesetztem Kapital
        curve.append(eq)
    r=[curve[i]/curve[i-1]-1 for i in range(1,len(curve)) if curve[i-1]>0]
    ret=(curve[-1]/curve[0]-1)*100
    sh=(statistics.mean(r)/(statistics.pstdev(r) or 1e-9))*(365**0.5) if r else 0
    mdd=0; pk=curve[0]
    for x in curve:
        pk=max(pk,x); mdd=min(mdd,x/pk-1)
    return ret,sh,ntr,mdd*100

H1=(0,N//2); H2=(N//2,N)
print("%-22s %-22s %-18s %-18s"%("Variante","Voll (Ret/Sh/Tr/MDD)","1.Haelfte(Ret/Sh)","2.Haelfte(Ret/Sh)"))
for sign,lbl in [(-1,"REVERSION"),(1,"MOMENTUM")]:
    for lb in [3,5,10,20]:
        for hold in [3,5,10]:
            for frac in [0.2,0.3]:
                f=sim(lb,hold,frac,sign)
                a=sim(lb,hold,frac,sign,(lb+1,N//2)); b=sim(lb,hold,frac,sign,(N//2,N))
                if abs(f[0])>1 or f[1]!=0:
                    print("%-9s lb%-2d h%-2d f%.1f %+7.1f%% %4.2f %4d %5.0f%% | %+6.1f%% %4.2f | %+6.1f%% %4.2f"%(
                        lbl,lb,hold,frac,f[0],f[1],f[2],f[3],a[0],a[1],b[0],b[1]))
