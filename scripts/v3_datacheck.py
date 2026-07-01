#!/usr/bin/env python3
# V3 Daten-Check: Welche Tokenized-AI-Aktien gibt es auf Kraken + wie lang ist die OHLC-Historie?
import subprocess, json, os
BOT=os.path.expanduser("~/krakenbot")

def krun(args):
    try:
        out=subprocess.run(["kraken"]+args,capture_output=True,text=True,timeout=60).stdout
        return json.loads(out)
    except Exception as e:
        return None

# 1) Kandidaten-Ticker direkt testen (Ticker + OHLC-Laenge)
tickers=["NVDAx","TSLAx","AMDx","METAx","GOOGLx","MSFTx","AMZNx","PLTRx","AVGOx",
         "MUx","AAPLx","COINx","MSTRx","CRWDx","AMZN","ORCLx","NFLXx"]
print("=== TOKENIZED AKTIEN: Ticker + OHLC-Historie (1440) ===")
ok_stocks=[]
for t in tickers:
    pair=t+"USD"
    tk=krun(["ticker",pair,"--asset-class","tokenized_asset","-o","json"])
    price=None
    if isinstance(tk,dict) and tk:
        try:
            k=list(tk.keys())[0]; price=float(tk[k]["c"][0])
        except Exception: price=None
    # OHLC-Laenge
    n=0
    oh=krun(["ohlc",pair,"--interval","1440","--asset-class","tokenized_asset","-o","json"])
    if isinstance(oh,dict):
        for k,v in oh.items():
            if isinstance(v,list) and v and isinstance(v[0],list):
                n=len(v); break
    flag = "OK" if (price and n>=40) else ("kurz" if n>0 else "FEHLT")
    print(f"  {pair:12s} price={str(price):10s} bars={n:4d}  [{flag}]")
    if price and n>=40: ok_stocks.append((pair,n))

print(f"\nBrauchbare Aktien (>=40 bars): {len(ok_stocks)}")

# 2) AI-Krypto via Spot OHLC
print("\n=== AI-KRYPTO: Spot-OHLC-Historie ===")
cryptos=["RENDERUSD","FETUSD","TAOUSD","NEARUSD","GRTUSD","AKTUSD","ICPUSD","INJUSD"]
for c in cryptos:
    oh=krun(["ohlc",c,"--interval","1440","-o","json"])
    n=0
    if isinstance(oh,dict):
        for k,v in oh.items():
            if isinstance(v,list) and v and isinstance(v[0],list):
                n=len(v); break
    print(f"  {c:12s} bars={n:4d}")
