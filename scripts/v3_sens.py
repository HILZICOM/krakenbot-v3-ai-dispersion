import json,os,statistics
BOT=os.path.expanduser("~/krakenbot")
panel=json.load(open(os.path.join(BOT,"v3_panel.json")))["series"]
panel={k:{int(t):c for t,c in v.items()} for k,v in panel.items()}
names=sorted(panel.keys())
daycount={}
for m in panel.values():
    for t in m: daycount[t]=daycount.get(t,0)+1
need=int(0.9*len(names)); days=sorted([t for t,c in daycount.items() if c>=need])
P={}
for n in names:
    have=sum(1 for d in days if d in panel[n])
    if have>=0.95*len(days): P[n]=[panel[n].get(days[i],panel[n].get(days[max(0,i-1)])) for i in range(len(days))]
for n in P:
    for i in range(1,len(P[n])):
        if P[n][i] is None: P[n][i]=P[n][i-1]
    j=0
    while j<len(P[n]) and P[n][j] is None: j+=1
    for kk in range(j): P[n][kk]=P[n][j] if j<len(P[n]) else 1.0
names=sorted(P.keys()); N=len(days)
def sim(lb,hold,frac,sign,FEE,LEV,rng=None):
    s,e=rng if rng else (lb+1,N); k=max(1,int(len(names)*frac))
    cash=1.0;curve=[1.0];ntr=0;held={};per=LEV/(2*k)
    for t in range(s,e):
        eq=cash
        for n,(ep,sd,dl) in held.items():
            c=P[n][t];eq+=per*((c/ep) if sd==1 else (ep/c))
        for n in list(held):
            ep,sd,dl=held[n];dl-=1
            if dl<=0:
                c=P[n][t];cash+=per*((c/ep) if sd==1 else (ep/c))-per*FEE;del held[n]
            else: held[n]=(ep,sd,dl)
        if not held:
            rets=[(n,P[n][t]/P[n][t-lb]-1) for n in names if P[n][t-lb]>0]
            rets.sort(key=lambda x:x[1])
            losers=[n for n,_ in rets[:k]];winners=[n for n,_ in rets[-k:]]
            longs=winners if sign>0 else losers; shorts=losers if sign>0 else winners
            for n in longs: held[n]=(P[n][t],1,hold);cash-=per+per*FEE;ntr+=1
            for n in shorts:held[n]=(P[n][t],-1,hold);cash-=per+per*FEE;ntr+=1
            cash=eq-2*k*per
        curve.append(eq)
    r=[curve[i]/curve[i-1]-1 for i in range(1,len(curve)) if curve[i-1]>0]
    ret=(curve[-1]/curve[0]-1)*100
    sh=(statistics.mean(r)/(statistics.pstdev(r) or 1e-9))*(365**0.5) if r else 0
    mdd=0;pk=curve[0]
    for x in curve: pk=max(pk,x);mdd=min(mdd,x/pk-1)
    return ret,sh,mdd*100
print("Beste Variante REVERSION lb3/h3/f0.3 — Fee- & Hebel-Sensitivitaet:")
print("%-26s %12s %12s %12s"%("Szenario","Voll Ret/Sh","1.H Ret/Sh","2.H Ret/Sh"))
for FEE in [0.0010,0.0015,0.0026,0.0040]:
    f=sim(3,3,0.3,-1,FEE,1.0); a=sim(3,3,0.3,-1,FEE,1.0,(4,N//2)); b=sim(3,3,0.3,-1,FEE,1.0,(N//2,N))
    print("Fee %.2f%% Hebel1x      %+7.1f%% %4.2f %+7.1f%% %4.2f %+7.1f%% %4.2f"%(FEE*100,f[0],f[1],a[0],a[1],b[0],b[1]))
print()
for LEV in [1.0,2.0,3.0]:
    f=sim(3,3,0.3,-1,0.0026,LEV)
    print("Fee 0.26%% Hebel%.0fx     %+7.1f%% Sh %4.2f  MDD %5.0f%%"%(LEV,f[0],f[1],f[2]))
