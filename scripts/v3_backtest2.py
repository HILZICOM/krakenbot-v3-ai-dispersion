#!/usr/bin/env python3
# V3 Backtest v2 - KORREKTE Fee-Buchung. Periodisches Rebalancing (alle `hold` Tage),
# voll synchronisiert (alle Positionen rein/raus am selben Tag). Echter Fee-Drag.
import json, os, statistics, math
BOT=os.path.expanduser("~/krakenbot")
panel=json.load(open(os.path.join(BOT,"v3_panel.json")))["series"]
panel={k:{int(t):c for t,c in v.items()} for k,v in panel.items()}
names0=sorted(panel.keys())
dc={}
for m in panel.values():
    for t in m: dc[t]=dc.get(t,0)+1
need=int(0.9*len(names0)); days=sorted([t for t,c in dc.items() if c>=need])
P={}
for n in names0:
    have=sum(1 for d in days if d in panel[n])
    if have>=0.95*len(days): P[n]=[panel[n].get(days[i],panel[n].get(days[max(0,i-1)])) for i in range(len(days))]
for n in P:
    for i in range(1,len(P[n])):
        if P[n][i] is None: P[n][i]=P[n][i-1]
    j=0
    while j<len(P[n]) and P[n][j] is None: j+=1
    for k in range(j): P[n][k]=P[n][j] if j<len(P[n]) else 1.0
names=sorted(P.keys()); N=len(days)

def sim(lb,hold,frac,sign,FEE,LEV,rng=None):
    s,e=rng if rng else (lb+1,N); k=max(1,int(len(names)*frac))
    eq=1.0; pers=[]; curve=[1.0]
    t=s
    while t+hold < e:
        rets=sorted([(n,P[n][t]/P[n][t-lb]-1) for n in names], key=lambda x:x[1])
        losers=[n for n,_ in rets[:k]]; winners=[n for n,_ in rets[-k:]]
        longs=winners if sign>0 else losers; shorts=losers if sign>0 else winners
        legs=[]
        for n in longs:  legs.append(P[n][t+hold]/P[n][t]-1)
        for n in shorts: legs.append(-(P[n][t+hold]/P[n][t]-1))
        port=LEV*(sum(legs)/len(legs))          # gleichgewichtet, mean ueber 2k Beine
        fee=2*LEV*FEE                            # gross LEV rein + raus = 2*LEV gehandelt
        r=port-fee
        eq*=(1+r); pers.append(r); curve.append(eq)
        t+=hold
    ret=(eq-1)*100
    sh=(statistics.mean(pers)/(statistics.pstdev(pers) or 1e-9))*math.sqrt(365/hold) if len(pers)>1 else 0
    mdd=0; pk=curve[0]
    for x in curve: pk=max(pk,x); mdd=min(mdd,x/pk-1)
    return ret,sh,len(pers)*2*k,mdd*100

print(f"Panel {len(names)} Assets x {N} Tage. KORREKTE Fees. Realistische Fee=0.26%/Bein.\n")
print("%-22s %-22s %-16s %-16s"%("Variante","Voll Ret/Sh/Tr/MDD","1.Haelfte","2.Haelfte"))
best=[]
for sign,lbl in [(-1,"REVERS"),(1,"MOMENT")]:
    for lb in [3,5,10,20]:
        for hold in [3,5,10,20]:
            for frac in [0.2,0.3]:
                f=sim(lb,hold,frac,sign,0.0026,1.0)
                a=sim(lb,hold,frac,sign,0.0026,1.0,(lb+1,N//2))
                b=sim(lb,hold,frac,sign,0.0026,1.0,(N//2,N))
                # Robust = beide Haelften positiv
                robust = a[0]>0 and b[0]>0
                tag=" <-- robust" if robust and f[1]>1.0 else ""
                if abs(f[0])>3:
                    print("%-6s lb%-2d h%-2d f%.1f %+7.1f%% %4.2f %4d %5.0f%% | %+6.1f%% %4.2f | %+6.1f%% %4.2f%s"%(
                        lbl,lb,hold,frac,f[0],f[1],f[2],f[3],a[0],a[1],b[0],b[1],tag))
                if robust: best.append((f[1],lbl,lb,hold,frac,f))
print("\n=== ROBUSTESTE (beide Haelften positiv), nach Sharpe ===")
for sh,lbl,lb,hold,frac,f in sorted(best,reverse=True)[:6]:
    print("  %-6s lb%-2d h%-2d f%.1f -> %+.1f%% Sharpe %.2f MDD %.0f%% (%d Trades)"%(lbl,lb,hold,frac,f[0],f[1],f[3],f[2]))
