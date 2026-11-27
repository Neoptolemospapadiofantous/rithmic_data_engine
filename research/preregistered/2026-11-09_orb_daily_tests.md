# 2026-11-09 — Three tests before the ORB-15 leg is built (written before the run)

Founder: "we can't stay weeks with no trade, a day or 2 max", "orb we try daily", then "yes sure" to the three tests + the build.
Data and trades exactly as research/programs/orb_new.py (NQ 1m 2010-07 → 2026-11, 15-min range, entry 1 tick past the range on the first
break until 11:30, stop range midpoint, hold 15:55, mega-cap earnings mornings skipped, 0.25 pt cost) and the arm F flags of
orb_then_flags.py (scratch mg/R2_base_reenter_upto2.csv, ≤ 2 a day, exits rebuilt from the 1m cache). Gap = 09:30 open − prior 16:00 close;
ATR = edge_lab 14-session ATR (globex_mr.atr_series). 1 NQ = $20/pt. Periods 2010-19 / 2020-26. Program research/programs/orb_daily_tests.py.
Books combine the legs with the plan's rule "the first trade owns the day" (a later trade is skipped while an earlier one is open).

## T1 — ORB on every break, the against-gap break at a smaller size
Any first break; gap-side break 1 unit, against-gap break w units, w ∈ {0 (= today's gap-side-only rule), 0.1, 0.2, 0.3, 0.5, 1}.
Reported per w, ORB alone and ORB + flags: $/yr, max drawdown, losing months, share of days traded, longest run of sessions with no trade,
share of no-trade runs ≥ 3 sessions.
ADOPT the largest w with, ORB alone, $/yr ≥ the w = 0 book in BOTH periods and max drawdown ≤ 1.15 × the w = 0 book in BOTH periods.
None → the leg stays gap-side only.

## T2 — Skip near-zero gaps
Trades on days with |gap| < 0.05 ATR (primary; 0.10 ATR shown, not judged), for the ORB gap-side leg and the flags separately.
ADOPT the skip for a leg if those trades' mean R ≤ 0 in BOTH periods (≥ 30 trades each) and the leg's max drawdown without them is not higher.

## T3 — Third leg for the quiet days (descriptive, no bar)
flags + ORB vs + weak_day_long, + so_cascade, + both (readiness walk-forward trades, data/readiness/reports/*__full.wf_trades.csv,
gross_pts − 0.25, from 2011-07), on 1 NQ, daily P&L summed (the third legs run alongside, not under the first-trade rule — different
instruments size is a later decision): days traded, longest no-trade run, runs ≥ 3, losing months, max drawdown, $/yr, 2011-07 → 2026-11.

## Results
(appended after the run)

### Run 2026-11-09 (programs/orb_daily_tests.py → out/orb_daily_tests.txt; gap-side trade count matches orb_new.py, 1,694)
**T1 FAIL → the ORB stays gap side only.** Every break with the against-gap break at w units trades 89-90 % of sessions (longest wait 4,
runs ≥ 3 1 %) but costs money in 2010-19: $/yr ORB alone w 0 / 0.1 / 0.2 / 0.3 / 0.5 / 1 = +4,877 / +4,463 / +4,049 / +3,635 / +2,808 / +738
(2020-26 +19.9k → +20.1k … +22.0k). Against-gap breaks alone R −0.150 (2010-19), +0.073 (2020-26), +0.113 (2025-26). w 0.1 (1 MNQ against
the gap per 1 NQ with it) is the cheapest way to trade ~9 days in 10: −$414/yr 2010-19, +$208/yr 2020-26, drawdown about the same.
**T2 keep the trades (no skip).** |gap| < 0.05 ATR: ORB R +0.187 / −0.050, flags +0.147 / +0.241 — not ≤ 0 in both periods.
(Info 0.10 ATR, ORB: R +0.102 / −0.116, 2020-26 drawdown 21.6k → 13.6k — not pre-registered as the bar; a candidate for a later test.)
**T3 (descriptive).** flags + ORB 2011-26: 61 % of days, longest wait 8, runs ≥ 3 6 %, $14.1k/yr, DD $19.7k, losing months 39 %.
+ so_cascade: 89 % of days, longest wait 6 (3 since 2020), runs ≥ 3 0 %, $31.5k/yr, DD $26.5k, 37 %. + weak_day_long: 70 %, $29.7k/yr,
DD $35.4k, 35 %. + both: 91 %, $47.1k/yr, DD $46.1k, 36 % (28 % since 2020). Third legs summed, not under the first-trade rule (they can
overlap the flags/ORB on the same account — sizing/instrument decision open).
