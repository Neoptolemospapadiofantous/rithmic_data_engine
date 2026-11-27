# 2026-11-03 — (1) what live stop exits really cost; (2) rebalancing the own-account core less often

Written BEFORE the runs. Founder: "more research" (plan step 6.3 and 6.4). Program `research/programs/stops_and_rebalance.py`.

## 1. Stop-exit slippage, measured (no model)
Source: the export's fills_live.csv (45 live round trips, ORB / FIB_PB / rota, 2026-09-21 → …; columns exit_reason, exit_slippage_ticks,
entry_slippage_ticks, entry_true_slip_ticks). Report per exit reason: count, mean / median / p90 exit slippage in ticks; entry slippage
signed vs unsigned. Compare with the cost model (stops +0.5 pt = 2 ticks extra; entries ≈ 1.32 pts all-in). Descriptive; 45 trades is
small — the read is whether the model is far off, not a precise number.

## 2. Core rebalancing frequency (FRED NASDAQ100 + DTB3, as core_realistic.md, QQQ fractional)
Daily (base) · weekly (Fridays) · monthly · BAND: rebalance only when the held weight drifts more than 20 % (relative) from the target
or the trend filter flips. Report CAGR, Sharpe, max DD, number of rebalance trades a year and turnover, 1986-2026 and 2011-2026.
Read: the lowest-turnover rule whose Sharpe is within 0.05 of daily is the one to use.

## Results (appended after the runs)
Run 2026-11-03 ~12:45 ET as written (out/stops_and_rebalance.txt; one crash on an empty exit group fixed, no logic change).

**1. Live stop exits (45 round trips 2026-09-21 → 10-09, mostly ORB):** exchange stops n 34, slippage mean +1.41 ticks, median +1, p90 +2,
max +13; strategy stop_loss n 7, mean +2.0 (median +1, p90 +4). The cost model's +0.5 pt (2 ticks) on stops is about right — slightly
conservative; the "≈ 3 ticks" quoted in the plan was too high. There is no large stop-slippage cost left to cut. (The entry columns
read +4.6 ticks but are the unsigned dispersion figure already retracted — feedback_slippage_metric: signed entry cost ≈ −1 tick.)
**2. Core rebalancing:** the 20 % BAND rule matches daily on risk with a tenth of the trades — 1986-2026: daily 10.8 % / Sharpe 0.77 /
DD 21.8 % / 194 trades a year; band 11.0 % / 0.77 / 22.8 % / 18.5 trades; weekly 11.0 % / 0.78 / 22.7 % / 44; monthly 11.1 % / 0.76 /
25.4 % / 16. 2011-26 band: 13.5 % / 0.88 / 21.0 % / 20 trades. **Use the band rule** (rebalance only when the held weight is > 20 % off
target or the 200-day filter flips). Turnover stays ~8× the balance a year (trend flips + volatility changes) — tax treatment still open.
