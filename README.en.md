# KrakenBot V3 — AI-Dispersion Long/Short (Quant Research)

> 🌐 **Language:** English · [Deutsch](README.md)

**Status:** research completed, **never deployed live** (project ended beforehand) · **Mode:** backtest / paper (planned)

![Approach](https://img.shields.io/badge/Approach-Statistical_Arbitrage-blue) ![Niche](https://img.shields.io/badge/Niche-AI--Bubble-purple) ![Backtest](https://img.shields.io/badge/Backtest-%2B94.6%25-green) ![Deployment](https://img.shields.io/badge/Deployment-never-lightgrey)

---

## 1. Objective

V3 was meant to be a real **redesign**: a **niche** (AI bubble), **complex quant mechanics** instead of simple indicators, a **focus on stocks** (plus crypto), leveraged. The core was chosen as **AI-Dispersion Long/Short** — a statistical-arbitrage approach betting on the *diverging* valuations within the AI sector.

The project was **deliberately ended** after the research phase, before V3 went live. This batch documents the research — including a backtest bug that nearly led to a wrong decision.

---

## 2. Web research: state of the art 2026

**Statistical arbitrage / pairs trading** is the most mature "complex quant" niche. Modern stack:
- **Cointegration** (Engle-Granger) instead of mere correlation — a genuine long-run equilibrium relationship.
- **Ornstein-Uhlenbeck spread model** — the spread as a mean-reverting process with an explicit reversion speed → optimal entry/exit thresholds.
- **Kalman filter** for a *dynamic* hedge ratio.
- **Hurst exponent** (<0.5 = anti-persistent) to pre-select mean-reverting candidates.

**AI-bubble niche:** Goldman reports that *correlation* among AI hyperscalers has fallen sharply while **dispersion is rising** — ideal fuel for relative value (long laggards / short leaders within the same basket).

**Honest warning from the literature:** stat-arb edges are *small*, decay as they become known, and a backtest Sharpe > 3 is almost always look-ahead bias.

<details>
<summary>Sources</summary>

- Quantt — Statistical Arbitrage Strategies 2026: https://www.quantt.co.uk/resources/statistical-arbitrage-strategies
- LLMQuant — What the Ornstein-Uhlenbeck Model Really Adds to Pairs Trading: https://llmquant.substack.com/p/what-the-ornstein-uhlenbeck-model
- Fortune — The AI trade is over / opportunity just starting: https://fortune.com/2026/04/07/the-ai-trade-is-over-top-wall-street-analysts-say-the-ai-opportunity-might-be-just-starting/
- iTiger — The AI Power Trade Is Getting Tricky (2026): https://www.itiger.com/news/2592917834
- arXiv — Hybrid AI-Driven Trading (sentiment + regime): https://arxiv.org/html/2601.19504v1
</details>

---

## 3. Data verification (the critical gate)

Before any modeling: **is there usable data?** Result positive:
- **16 tokenized AI/tech stocks** on Kraken (xStocks) with ~280–309 daily bars: NVDA, TSLA, AMD, META, GOOGL, MSFT, AMZN, PLTR, AVGO, AAPL, COIN, MSTR, CRWD, ORCL, NFLX, MU.
- **8 AI-crypto** with 680–721 bars: RENDER, FET, TAO, NEAR, GRT, AKT, ICP, INJ.

**Leverage + shorting on stocks** is impossible via Kraken's tokenized stocks (spot, long-only) → the plan was a **custom simulated long/short book at real tokenized prices** (as already tested on the IPO desk).

---

## 4. The backtest — including the bug

Tested: cross-sectional **dispersion** on a 22-asset panel × 286 days, in *both* signs (reversion vs momentum), out-of-sample across two time halves.

### ⚠️ The fee bug (honestly documented)
A first run showed an apparent winner: **reversion lb3/hold3, +64 %, Sharpe 2.43.** When adding a fee sensitivity it stood out: the results did not change at *any* fee level — an **accounting bug** was overwriting the fee deduction. After the fix the "+64 % winner" collapsed to **−17 %** (the high turnover ate the edge). **A high-frequency phantom winner, exposed by a sensitivity check.**

### The robust result (after the fee fix, 0.26 %/leg)

| Variant | Total | Sharpe | Max DD | 1st half | 2nd half |
|---|---|---|---|---|---|
| **Reversion lb3 / hold20** | **+94.6 %** | **2.87** | **−7 %** | +77.2 % | +16.6 % |
| Reversion lb5 / hold20 | +37.1 % | 1.47 | −11 % | +46.3 % | +12.2 % |

**Findings:**
- **Reversion wins, momentum loses throughout** → AI names converge back to the basket; they do not trend relative to one another. Confirms the dispersion thesis.
- **Short signal (3-day move), long holding period (~20 days).** Fast trading only pays fees.
- Both time halves positive (robust), but the **edge decays** (77 % → 17 %) — it was the AI rally of 2025/26, *one* regime.
- Leverage scales linearly: 2× → ~+190 % (DD ~−15 %), 3× → ~+285 % (DD ~−22 %).

---

## 5. Chosen direction (decided before the stop)

| Decision | Choice |
|---|---|
| Core engine | AI-dispersion long/short basket |
| Stock access | Simulated leveraged/short book at real tokenized prices |
| Niche scope | Broad AI ecosystem (chips · power · hyperscalers · AI-crypto) |
| Leverage | 3× (maximally aggressive) |
| Holding period | ~10 days (compromise for more round-trips in a 1-week test) |
| News overlay | yes, discretionary signal to phone (separate from the core) |

**Open honest points that remained before deployment:** the most robust edge needs a ~20-day holding period (barely measurable in a 1-week test); the chosen 10-day compromise was *not* robust in the raw test and was to be stabilized via a Hurst filter + dispersion gate.

---

## 6. Why never live?

The overall project was **deliberately and cleanly ended** after the V3 research (all bots stopped, positions closed, autostart disabled). V3 thus remained a fully worked-out, backtest-validated **concept** — the most honest endpoint: an edge on paper whose live performance remains open.

---

## 7. Artifacts (scripts)

| File | Purpose |
|---|---|
| `v3_datacheck.py` | Availability + history length of the tokenized AI stocks |
| `v3_backtest.py` | First dispersion backtest (with the later-fixed fee bug) |
| `v3_backtest2.py` | Corrected backtest (real fees, OOS robustness) |
| `v3_sens.py` | Fee & leverage sensitivity |
| `v3_h10.py` | Attempt to make the 10-day hold robust via Hurst filter + dispersion gate |

---

*Pure research artifact. No live operation, no real money. Backtest numbers from a 286-day panel of Kraken tokenized assets + AI-crypto.*
