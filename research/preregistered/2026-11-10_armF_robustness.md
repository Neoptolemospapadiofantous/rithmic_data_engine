# Arm F robustness battery — try to BREAK the flag edge (pre-registered 2026-11-10)

Founder: "try to do as many tests as possible and validate to be 100% sure we are correct on the findings".
Program: research/programs/armF_robustness.py → out/armF_robustness.txt. Written BEFORE any check is run; never edited after
(dated addenda only). Every check has its fail line fixed here.

## Subject
Arm F = config/abk_flags_config.json replayed by data/flags_forward/wick_flag_replay (1m wick flags, gap side, 09:30-11:30 ET,
pole ≥ 3× bar, wick ≥ 30 %, pullback 5-70 %, flag range 1×, target 2× pole, stop 1 tick past the wick, skip CPI / mega-cap earnings,
flat 15:55). Trade list research/programs/out/flags_abkcfg_trades.csv (3,068 NQ trades; ES list flags_abkcfg_trades_ES.csv).
Per trade: pts (per 1 contract), net = pts − cost ($5/contract: NQ 0.25 pt, ES 0.10 pt, RTY 0.10 pt), R = net ÷ |entry − stop|,
$ per 1 NQ = net × 20. Periods: 2010-19 (2010-07 →), 2020-26, 2025-26 (subset of 2020-26). Known limit: the NQ cache has no bars
2026-03-20 → 2026-09-18 (a separate re-check fills it).

## Checks and fail lines
**C1 Random-entry control.** Same days as the real flags, same side, same number of entries that day; entry = the OPEN of a random
1-minute bar 09:37-11:30 ET; each random entry is paired with one of that day's real flags and takes its stop DISTANCE and target
DISTANCE (points); stop first then target on the bar path open → low/high → high/low → close (up bar: low first), flat at the 15:54
bar close; one position at a time (a second entry only after the first has closed; none if no time is left). 500 runs, seed fixed.
Variant C1b "wick-style stop": stop = 1 tick past the previous 1-minute bar's low (long) / high (short), target distance from the
paired flag. Before the control is read, the Python exit walk is validated on the real trades (exit reason match ≥ 98 %).
FAIL: arm F's $/trade is not above the 95th percentile of the 500 runs in ANY of 2010-19, 2020-26, 2025-26 (C1; C1b reported).

**C2 Winner concentration.** R/trade and $/yr with the top 1 %, 2 %, 5 % of trades by $ removed, per period; share of the period's
net $ from its top 10 trades. FAIL: 2020-26 net ≤ 0 with the top 2 % removed.

**C3 Year table + bootstrap.** R/trade and $ per calendar year; day-block bootstrap (5,000 resamples of trading days with trades)
95 % CI of R/trade per period. FAIL: the 2020-26 CI includes 0, or more than 6 of the calendar years 2011-2026 lose ($ < 0)
(2010 is a half year, reported, not counted).

**C4 Multiple-testing haircut.** Arm F is one cell of the 48-cell loosening grid of 2026-11-08 (straightness {0.55, 0} × pole
{4, 3, 2.5, 2} × wick {0.5, 0.3, 0} × pullback {15-50 % with flag range 0.5, 5-70 % with flag range 1.0}); all 48 are replayed with
arm F's other settings (gap side, news skip, 2× pole, 1m, 09:30-11:30). White reality check on daily R sums 2010-26: each cell's
daily series is centred, days are block-bootstrapped (5,000), the distribution of the MAX t over the 48 cells gives the adjusted
p of arm F's own t. Also Bonferroni (× 48) on arm F's 2010-26 t. FAIL: reality-check p > 0.05.

**C5 Parameter plateau.** One knob at a time, one step each way: pole 2.5 / 3.5; wick 0.25 / 0.35; pullback 5-60 % / 10-70 %;
target 1.75× / 2.25×; window end 11:00 / 12:00 (wf_to 90 / 150). FAIL: any neighbour has net R/trade ≤ 0 in 2010-19 or 2020-26
(2025-26 reported; a single small-sample 2025-26 negative is flagged, not a fail on its own).

**C6 Other markets (report only).** ES (existing list) and RTY (Databento RTY.c.0 1m 2017-07 → 2026-11, converted to the cache
convention in scratch on the second drive) through the same binary and config. Assumptions: the binary's tick is 0.25 for every
market (ES tick 0.25 exact; RTY's real tick is 0.10, so "1 tick past" = 2.5 RTY ticks); $ per point ES 50, RTY 50; cost 0.10 pt.
The edge has been NQ-specific so far; no pass/fail.

**C7 Cost + fill stress.** Extra slippage of 1 / 2 / 4 ticks (0.25 pt each) on every entry and on every stop exit (target and
15:55 exits unchanged). Separate row: "through fill" — a trade counts only if the entry minute's bar traded ≥ 1 tick THROUGH the
trigger (bar high ≥ entry + 0.25 for longs); trades that only touched are dropped (P&L 0; the freed slot is not re-used — stated
approximation). FAIL: 2020-26 net R/trade ≤ 0 at +2 ticks.

**C8 Time stability.** Each period split into its first and second half by date; morning-gap-size terciles (|09:30 open − prior
15:59 close| ÷ ATR14 of prior RTH ranges, cut on 2010-19). FAIL: net R/trade ≤ 0 in a half of 2010-19 or 2020-26, or in a gap
tercile in BOTH 2010-19 and 2020-26.

## Reading the result
Each check is PASS / FAIL as written. The battery cannot make the edge "100 % sure" — it can only fail to break it; the summary says
which attacks it survived and which it did not.

## Addendum 2026-11-10 (before any run) — C1 wording
"FAIL: … not above the 95th percentile … in ANY of 2010-19, 2020-26, 2025-26" means: arm F must be above the 95th percentile in ALL
three periods; missing it in any one period is a FAIL (the founder's brief: "must beat ≥ 95 % of runs in 2010-19, 2020-26 and 2025-26").
