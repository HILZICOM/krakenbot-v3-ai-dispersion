# KrakenBot V3 — AI-Dispersion Long/Short (Quant-Research)

> 🌐 **Sprache:** Deutsch · [English](README.en.md)

**Status:** Research abgeschlossen, **nie live deployt** (Projekt davor beendet) · **Modus:** Backtest / Paper geplant

![Ansatz](https://img.shields.io/badge/Ansatz-Statistical_Arbitrage-blue) ![Nische](https://img.shields.io/badge/Nische-AI--Bubble-purple) ![Backtest](https://img.shields.io/badge/Backtest-%2B94.6%25-green) ![Deployment](https://img.shields.io/badge/Deployment-nie-lightgrey)

---

## 1. Zielsetzung

V3 sollte ein echtes **Redesign** werden: eine **Nische** (AI-Bubble), **komplexe Quant-Mechanik** statt simpler Indikatoren, **Fokus auf Aktien** (plus Krypto), gehebelt. Der Kern wurde als **AI-Dispersion Long/Short** gewählt — ein Statistical-Arbitrage-Ansatz, der auf die *auseinanderlaufende* Bewertung innerhalb des AI-Sektors setzt.

Das Projekt wurde nach abgeschlossener Research-Phase **bewusst beendet**, bevor V3 live ging. Dieser Batch dokumentiert die Forschung — inklusive eines Backtest-Fehlers, der beinahe zu einer Fehlentscheidung geführt hätte.

---

## 2. Web-Research: State of the Art 2026

**Statistical Arbitrage / Pairs Trading** ist die reifste „komplexe Quant"-Nische. Moderner Stack:
- **Kointegration** (Engle-Granger) statt bloßer Korrelation — echte langfristige Gleichgewichtsbeziehung.
- **Ornstein-Uhlenbeck-Spread-Modell** — Spread als Mean-Reverting-Prozess mit expliziter Reversionsgeschwindigkeit → optimale Entry/Exit-Schwellen.
- **Kalman-Filter** für ein *dynamisches* Hedge-Ratio.
- **Hurst-Exponent** (<0,5 = anti-persistent) zur Vorauswahl mean-revertierender Kandidaten.

**AI-Bubble-Nische:** Goldman meldet, die *Korrelation* zwischen AI-Hyperscalern ist stark gefallen, die **Dispersion steigt** — ideale Nahrung für Relative-Value (Long Nachzügler / Short Anführer im selben Korb).

**Ehrliche Warnung aus der Literatur:** Stat-Arb-Edges sind *klein*, dekayen mit Bekanntheit, und ein Backtest-Sharpe > 3 ist fast immer Look-ahead-Bias.

<details>
<summary>Quellen</summary>

- Quantt — Statistical Arbitrage Strategies 2026: https://www.quantt.co.uk/resources/statistical-arbitrage-strategies
- LLMQuant — What the Ornstein-Uhlenbeck Model Really Adds to Pairs Trading: https://llmquant.substack.com/p/what-the-ornstein-uhlenbeck-model
- Fortune — The AI trade is over / opportunity just starting: https://fortune.com/2026/04/07/the-ai-trade-is-over-top-wall-street-analysts-say-the-ai-opportunity-might-be-just-starting/
- iTiger — The AI Power Trade Is Getting Tricky (2026): https://www.itiger.com/news/2592917834
- arXiv — Hybrid AI-Driven Trading (Sentiment + Regime): https://arxiv.org/html/2601.19504v1
</details>

---

## 3. Daten-Verifikation (der kritische Gate)

Vor jeder Modellierung: **Gibt es brauchbare Daten?** Ergebnis positiv:
- **16 Tokenized-AI/Tech-Aktien** auf Kraken (xStocks) mit ~280–309 Tagesbars: NVDA, TSLA, AMD, META, GOOGL, MSFT, AMZN, PLTR, AVGO, AAPL, COIN, MSTR, CRWD, ORCL, NFLX, MU.
- **8 AI-Krypto** mit 680–721 Bars: RENDER, FET, TAO, NEAR, GRT, AKT, ICP, INJ.

**Hebel + Short auf Aktien** ist über Krakens Tokenized-Stocks (Spot, long-only) nicht möglich → geplant war ein **eigenes simuliertes Long/Short-Buch zu echten Tokenized-Preisen** (wie schon beim IPO-Desk erprobt).

---

## 4. Der Backtest — inklusive Fehler

Getestet wurde cross-sektionale **Dispersion** auf einem 22-Asset-Panel × 286 Tagen, in *beiden* Vorzeichen (Reversion vs. Momentum), Out-of-Sample über zwei Zeithälften.

### ⚠️ Der Fee-Bug (ehrlich dokumentiert)
Ein erster Lauf zeigte einen scheinbaren Gewinner: **Reversion lb3/hold3, +64 %, Sharpe 2,43.** Beim Hinzufügen einer Gebühren-Sensitivität fiel auf: die Ergebnisse änderten sich bei *keiner* Fee-Stufe — ein **Buchungsfehler** überschrieb den Gebühren-Abzug. Nach dem Fix kollabierte der „+64 %-Gewinner" auf **−17 %** (die hohe Umschlagshäufigkeit fraß den Edge). **Ein hochfrequenter Scheinsieger, entlarvt durch eine Sensitivitätsprüfung.**

### Das robuste Ergebnis (nach Fee-Fix, 0,26 %/Bein)

| Variante | Voll | Sharpe | MaxDD | 1. Hälfte | 2. Hälfte |
|---|---|---|---|---|---|
| **Reversion lb3 / hold20** | **+94,6 %** | **2,87** | **−7 %** | +77,2 % | +16,6 % |
| Reversion lb5 / hold20 | +37,1 % | 1,47 | −11 % | +46,3 % | +12,2 % |

**Befunde:**
- **Reversion gewinnt, Momentum verliert durchweg** → AI-Namen konvergieren zum Korb zurück, sie trenden relativ zueinander nicht. Bestätigt die Dispersions-These.
- **Signal kurz (3-Tage-Move), Haltedauer lang (~20 Tage).** Schneller Handel zahlt nur Gebühren.
- Beide Zeithälften positiv (robust), aber **Edge nimmt ab** (77 % → 17 %) — es war die AI-Hausse 2025/26, *ein* Regime.
- Hebel skaliert linear: 2× → ~+190 % (MDD ~−15 %), 3× → ~+285 % (MDD ~−22 %).

---

## 5. Gewählte Ausrichtung (vor dem Stopp festgelegt)

| Entscheidung | Wahl |
|---|---|
| Kern-Engine | AI-Dispersion Long/Short Basket |
| Aktien-Zugang | Simuliertes Hebel-/Short-Buch zu echten Tokenized-Preisen |
| Nischen-Umfang | Breites AI-Ökosystem (Chips · Power · Hyperscaler · AI-Krypto) |
| Hebel | 3× (maximal aggressiv) |
| Haltedauer | ~10 Tage (Kompromiss für mehr Round-Trips im 1-Wochen-Test) |
| News-Overlay | ja, diskretionäres Signal aufs Handy (separat vom Kern) |

**Offene ehrliche Punkte, die vor Deployment zu klären waren:** Der robusteste Edge braucht ~20 Tage Haltedauer (im 1-Wochen-Test kaum messbar); der gewählte 10-Tage-Kompromiss war im Rohtest *nicht* robust und sollte via Hurst-Filter + Dispersions-Gate stabilisiert werden.

---

## 6. Warum nie live?

Das Gesamtprojekt wurde nach der V3-Research **bewusst und sauber beendet** (alle Bots gestoppt, Positionen geschlossen, Autostart deaktiviert). V3 blieb damit ein vollständig ausgearbeitetes, backtest-validiertes **Konzept** — der ehrlichste Endpunkt: ein Edge auf dem Papier, dessen Live-Bewährung offen bleibt.

---

## 7. Artefakte (Skripte)

| Datei | Zweck |
|---|---|
| `v3_datacheck.py` | Verfügbarkeit + Historienlänge der Tokenized-AI-Aktien |
| `v3_backtest.py` | Erster Dispersions-Backtest (mit dem später gefixten Fee-Bug) |
| `v3_backtest2.py` | Korrigierter Backtest (echte Gebühren, OOS-Robustheit) |
| `v3_sens.py` | Fee- & Hebel-Sensitivität |
| `v3_h10.py` | Versuch, den 10-Tage-Hold via Hurst-Filter + Dispersions-Gate robust zu machen |

---

*Reines Research-Artefakt. Kein Live-Betrieb, kein echtes Geld. Backtest-Zahlen aus einem 286-Tage-Panel Kraken-Tokenized-Assets + AI-Krypto.*
