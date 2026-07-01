#!/usr/bin/env python3
# V3: h10 robust machen via (a) Dispersions-Gate (nur extreme Abweichler), (b) Hurst-Filter.
import json, os, statistics, math
BOT=os.path.expanduser("~/krakenbot")
panel=json.load(open(os.path.join(BOT,"v3_panel.json")))["series"]
panel={k:{int(t):c for t,c in v.items()} for k,v in panel.items()}
names0=sorted(panel.keys()); dc={}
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

def hurst(series):
    # vereinfachter Hurst via R/S auf log-returns; <0.5 = mean-reverting
    x=[math.log(series[i]/series[i-1]) for i in range(1,len(series)) if series[i-1]>0 and series[i]>0]
    if len(x)<20: return 0.5
    n=len(x); mean=sum(x)/n; dev=[]; s=0
    for v in x: s+=v-mean; dev.append(s)
    R=max(dev)-min(dev); S=statistics.pstdev(x) or 1e-9
    return math.log(R/S+1e-9)/math.log(n) if R>0 else 0.5

def sim(lb,hold,frac,FEE,LEV,gate=0.0,use_hurst=False,hwin=60,rng=None):
    s,e=rng if rng else (max(lb,hwin)+1,N); k=max(1,int(len(names)*frac))
    eq=1.0; pers=[]; curve=[1.0]; t=s
    while t+hold<e:
        pool=names
        if use_hurst:
            pool=[n for n in names if hurst(P[n][t-hwin:t])<0.5]
            if len(pool)<2*k: pool=names
        moves=[(n,P[n][t]/P[n][t-lb]-1) for n in pool]
        mu=statistics.mean([m for _,m in moves]); sd=statistics.pstdev([m for _,m in moves]) or 1e-9
        moves.sort(key=lambda x:x[1])
        losers=[(n,m) for n,m in moves[:k] if (mu-m)/sd>=gate]
        winners=[(n,m) for n,m in moves[-k:] if (m-mu)/sd>=gate]
        legs=[]
        for n,_ in losers:  legs.append(P[n][t+hold]/P[n][t]-1)   # long Verlierer
        for n,_ in winners: legs.append(-(P[n][t+hold]/P[n][t]-1)) # short Gewinner
        if legs:
            port=LEV*(sum(legs)/len(legs)); fee=2*LEV*FEE*(len(legs)/(2*k))
            r=port-fee; eq*=(1+r); pers.append(r)
        curve.append(eq); t+=hold
    ret=(eq-1)*100
    sh=(statistics.mean(pers)/(statistics.pstdev(pers) or 1e-9))*math.sqrt(365/hold) if len(pers)>1 else 0
    mdd=0;pk=curve[0]
    for x in curve: pk=max(pk,x);mdd=min(mdd,x/pk-1)
    return ret,sh,mdd*100

print("h10-Optimierung (Fee 0.26%, Hebel 1x fuer Vergleich). Beide Haelften muessen positiv sein.\n")
print("%-40s %14s %12s %12s"%("Config","Voll Ret/Sh/MDD","1.Haelfte","2.Haelfte"))
configs=[
 ("lb3 h10 f0.2 roh",dict(lb=3,hold=10,frac=0.2)),
 ("lb3 h10 f0.2 gate0.5",dict(lb=3,hold=10,frac=0.2,gate=0.5)),
 ("lb3 h10 f0.2 gate1.0",dict(lb=3,hold=10,frac=0.2,gate=1.0)),
 ("lb3 h10 f0.3 gate0.5",dict(lb=3,hold=10,frac=0.3,gate=0.5)),
 ("lb3 h10 f0.2 hurst",dict(lb=3,hold=10,frac=0.2,use_hurst=True)),
 ("lb3 h10 f0.2 hurst+gate0.5",dict(lb=3,hold=10,frac=0.2,gate=0.5,use_hurst=True)),
 ("lb5 h10 f0.2 gate0.5",dict(lb=5,hold=10,frac=0.2,gate=0.5)),
 ("lb5 h10 f0.3 gate0.5",dict(lb=5,hold=10,frac=0.3,gate=0.5)),
 ("lb5 h10 f0.2 hurst+gate0.5",dict(lb=5,hold=10,frac=0.2,gate=0.5,use_hurst=True)),
]
for lbl,kw in configs:
    f=sim(FEE=0.0026,LEV=1.0,**kw)
    a=sim(FEE=0.0026,LEV=1.0,rng=(max(kw['lb'],60)+1,N//2),**kw)
    b=sim(FEE=0.0026,LEV=1.0,rng=(N//2,N),**kw)
    rob="  <-- ROBUST" if a[0]>0 and b[0]>0 else ""
    print("%-40s %+6.1f%% %4.2f %4.0f%% %+6.1f%% %4.2f %+6.1f%% %4.2f%s"%(
        lbl,f[0],f[1],f[2],a[0],a[1],b[0],b[1],rob))
