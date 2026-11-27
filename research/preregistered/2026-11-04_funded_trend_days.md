# 2026-11-04 — Funded account: trade only on trend days, with the strategies that pay the most
Founder (2026-11-04): "if we have a funded account, only trade it on days where we are trending, and trade it with strategies that would
generate us the most." Written BEFORE any result. Read-only: walk-forward trade files, the edge_lab NQ 1-minute cache, nothing live, no
config change, no Postgres. Programs: `research/programs/funded_trend_days.cpp` (day state, trend-day model, trend-day trades →
CSV) + `research/programs/funded_trend_days.py` (filters, funded account, choice, controls) → `research/programs/out/funded_trend_days*.txt`.

## Builds on (not redone)
Trend vs chop from the morning state (row 256: not forecastable pre-open; at 10:30 straight + moved ≥ 0.25 ATR → trend day 57-58 % vs
44-47 %), FLAGS ON STRONG DAYS / trend_day_strats.cpp (strong days lift per-trade results), SIZE MODELS / vol_trend_model.cpp (10:30
logistic trend-day model, AUC 0.67), regime_optimize FAIL (only "trending by 10:30 in the gap direction" = the cascade carries),
funded_payout_legs.py (the funded account model and the incumbent), audit "account objective searched directly".

## Trend-day filters (known at the trade's decision time only)
"Path" at a bar = |close − 09:30 open| / (high − low since 09:30); "move" = close − 09:30 open (signed), both from completed 1-minute bars
BEFORE the trade's entry minute. Thresholds fixed now: MODERATE = path ≥ 0.55 and |move| ≥ 0.25 ATR (the ledger's "straight + moved ≥
0.25 ATR"), STRONG = path ≥ 0.70 and |move| ≥ 0.50 ATR (trend_day_strats' strong).
- `none` — control, every trade.
- `E_mod`, `E_str` — the rule measured at the entry bar (fewer than 5 completed bars since 09:30 = not a trend day → no trade; so the
  09:30 weak-day long can never pass these).
- `E_mod_al`, `E_str_al` — the same and the trade's direction = the sign of the move.
- `G1030`, `G1030_al` — the founder's literal rule: trade only if the entry is at or after 10:30 AND the day was MODERATE at 10:30
  (bars 09:30-10:29); `_al` = trade direction = the 10:30 move. Trades entering before 10:30 are dropped.
- `M`, `M_al` — the walk-forward logistic trend-day model (vol_trend_model.cpp's M2, ported unchanged: label = closes in the first
  hour's direction with |close − open| ≥ 50 % of the day's range; refit each calendar year on all earlier years, test 2012+; day is a
  trend day when its prediction ≥ the earlier years' top-third cut). Trades entering ≥ 10:30 use the 10:30 model (09:30 inputs + first
  hour); trades entering before 10:30 use the same model fitted on the 09:30 inputs only (no first hour). `M_al` adds: trade direction =
  the sign of the move at the entry bar (no completed bar → no trade).
- RANDOM control for every filter × strategy: keep each trade with probability = that filter's pass rate on that strategy's trades in
  the choice window, 30 draws, same size.

## Candidate funded strategies (trades fixed now)
1. `gor075` — incumbent gap retest 0.75R (`hw_gap_or_retest_rr075_s1__full.wf_trades.csv`).
2. `cascade` — `so_cascade__full.wf_trades.csv`.
3. `pair` — the 10:00 pair 1R (`pdm_mom` + `pdm_gap` full wf_trades, earliest of the day, 1R target as prop_book_common).
4. `weak` — weak-day long, intraday only (`weak_day_long__full.wf_trades.csv`, 09:30 → 15:55).
5. Trend-day entries from trend_day_strats.cpp, ported unchanged, generated on EVERY day (the filter supplies the "strong" condition):
   `T1` enter at 10:30 with the move since 09:30, stop 0.15 ATR, hold to 15:55; `T5` stop order 0.25 pt beyond the 10:30 extreme on the
   move side, first fill 10:31-11:59, stop 0.15 ATR, hold to 15:55; `T6` the same as T1 at 13:00; `T7` the same as T1 at 10:00.
6. `flag` — the first flag-mid flag of the day (inputs_20261021/flagmid_trades.csv, bull flags; entry minute 09:30 + k).
7. Books (first signal of the day, earliest entry wins): `bookM` = gor075 + cascade + pair; `bookAll` = all 9 above.
Each × every filter × 1 / 2 / 3 MNQ.

## Trade + account model (= funded_payout_legs.py, fixed)
Points × 307 / the trade's ATR, cost 1.36 pt per MNQ round trip + 0.5 pt on a stopped trade (gross ≤ −stop), dip = MAE × 307/ATR − 1.36,
$2/pt/MNQ, one trade a day (earliest entry). Edge kept 50 % (choice), 100 % and 0 % (zero-edge lottery control) reported; the per-year
centring uses the FILTERED trade list's own calendar-year mean. Fresh Lucid Flex 50K FUNDED account (src/paper/payout_sim.hpp
lucid_flex_50k + the DLL fix): $2,000 EOD trail tested on the intraday dip, floor locks at start + $100 once > start + $2,100 or after the
first payout, our −$1,200 DLL flattens the day (never a recovery), payout when ≥ 5 days ≥ $150 since the last payout and the cycle is
positive: 50 % of profit, cap $2,000, minimum $500, 90 % to the trader; Lucid Flex funded has no consistency rule (best day / total
reported only). A breach ends the account. Horizon 252 sessions, a start every 5th session.

## Reported per spec
Payouts $/yr to the trader per funded account (mean), median weeks to the first payout (paid starts), P(first payout ≤ 3 months),
P(blown before a first payout) = "blow-up %", P(day ≥ $150 | traded day), trades/yr, worst day $ vs the −$1,200 DLL, best day / total
profit. 90 % quarter-block bootstrap intervals (2,000 resamples over calendar quarters of the start date — overlapping windows, audit B7).

## Windows
Common coverage of all trade files starts 2014-03 (gap retest wf file starts 2014-02). Choice starts 2014-03-01 → 2024-12-31, every path
capped at 2024-12-31. Walk-forward selection: for each test year 2017 … 2024, the spec with the highest mean payouts/yr (edge 50 %) on
starts from 2014-03-01 to the end of the year before (paths capped there) is traded on that year's starts; ties within $25 → lower
blow-up %. The walk-forward track is the concatenation. The FINAL spec = the choice over all choice starts. Sealed holdout: starts
2025-01-02 → 2025-09-30, paths through 2026-03-05 (the trade files' common end; the cache has no NQ 2026-03-20 … 09-18), looked at once
for the final spec and the incumbent only.

## Pass (all must hold)
1. The walk-forward track beats the incumbent (`gor075`, `none`, 2 MNQ) on payouts/yr on the same test starts: paired difference 90 %
   interval > 0 at edge 50 %.
2. Blow-up % (before a first payout) of the track not higher than the incumbent's (point estimate).
3. The final spec beats its own RANDOM filter control: its choice-window payouts/yr above the 90th percentile of the 30 random draws
   (only applies if the final spec has a filter; if it is `none`, the answer to "trend days only" is no).
4. Track − incumbent ≥ 0 in at least 5 of the 8 test years.
5. Holdout: final spec payouts/yr ≥ the incumbent's and blow-up % not more than 10 points higher.
Also answered regardless: for each strategy, does its best trend filter beat both `none` and its random control (does "trend days only"
add money, or only trade less)?

## Results (2026-11-04; programs/funded_trend_days.{cpp,py} → out/funded_trend_days.txt; report research/funded_trend_days_2026-11-04.md)
- Trend-day model reproduced: AUC 0.670 at 10:30 (ledger 0.67), 0.527 on 09:30 inputs.
- Walk-forward picked gap retest 3 MNQ (2017) then flag-mid 3 MNQ (2018-24, E_mod in 5 years). Half edge: track $724/yr vs incumbent
  $342, +$382 [+140, +635]; blown before a first payout 42 vs 34 %; 7 of 8 years ≥ incumbent; zero-edge control still +$258 [+88, +431].
- Final spec flag-mid / E_mod / 3 MNQ: $1,098/yr (random filter at the same rate $935 mean, $1,012 90th pct); E_mod keeps 88 % of flags.
- Holdout (once): +$230 [−300, +705] at half edge, blown 11 vs 11 %.
- **Verdict: FAIL** (rule 2, blow-up 42 vs 34 %). For the gap retest, cascade, pair, weak-day long and book M every trend filter is at or
  below its random-filter control: "trend days only" trades less, it does not earn more.
