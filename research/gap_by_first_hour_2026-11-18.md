# Gap × first-hour category, and tagging the forward trades by it — 2026-11-18

Written from the affiliate-engine session at the founder's request ("what does the gap tell us with each
category" → "how can we create a plan around this and is there anything like this we can test" → "go for it").
Read-only on Postgres. Nothing in src/, config/, scripts/ or any unit was touched. **research/README.md has no
row for this yet** (it carried another session's uncommitted edits) — add one when convenient.

Files (all new):
- `research/programs/gap_by_first_hour.py` → `out/gap_by_first_hour.txt` (descriptive)
- `research/programs/gap_fade_early_move.py` → `out/gap_fade_early_move.txt` (a quick screen, NOT pre-registered)
- `research/programs/forward_trade_tags.py` → `out/forward_trade_tags.txt` (labels the dry-book trades; reads Postgres itself)

The first two read a CSV of NQ RTH 1m bars: `date, minute-of-day ET, open, high, low, close` from `bars_1m`
(symbol NQ, 09:30-15:59 ET, Mon-Fri, ordered) — `python3 <program> <csv>`.

## 1. What the gap tells us (NQ RTH, 3,740 sessions 2010-07 → 2026-11)
Definitions are behavior_sessions.cpp's (ATR = mean range of the previous 14 sessions; straight = first-hour
|move|/range ≥ 0.55 and ≥ 0.25 ATR; choppy < 0.30). The totals reproduce that study (straight 37.2 %, trend 60.9 %,
closes on the first hour's side 83.9 %).

- **Bigger gap → more straight first hours**: small (< 0.15 ATR) 33 % · medium 36 % · large (> 0.5) 43 %.
- **The gap does not give the first hour's direction**: with the gap 43-54 % in every size × side cell.
- **Gap fill is a function of size**: by the close small 90-92 % · medium 60-66 % · large 28-31 % (in the first hour 83-86 / 42-45 / ~9 %).
- **A straight first hour wins whatever the gap does**: closes on its side 84 % with the gap, 84 % against it, 84 % with no gap
  (all three eras 76-90 %). Against the gap, the day closes on the GAP's side only 16 %.
- Best cell: gap up + straight up — trend day 70 %, closes up 86 %, gap filled 11 %.
- With the gap adds ~6 points of trend days on straight / middle mornings, nothing on choppy ones.
- CAUTION (see docs/macro_plan_2026-11-18.md, "Correction"): "closes on the first hour's side" contains the first hour's own move and is ~all mechanical. After 10:30 the rest of the day adds
  only ≈ +0.03 ATR in that direction — the reason the tested trades enter at 09:50-10:00.
- Not removed: contract-roll days (~4 a year). No costs, no controls: a description.

## 2. Screened and dropped: fade the gap once the early move is against it
Idea from the table (straight first hour against the gap → gap filled 83-86 %). Rule: at 09:45 / 10:00 / 10:30, price
moving against the gap, gap still open → enter toward the prior close, target = prior close, stop = the period's
extreme, 1.5-pt cost. 9 versions (any / straight path × moved ≥ 0.10 / 0.25 ATR).
**Nothing**: best t +1.26, most ≈ 0; every version negative in 2010-18 and positive after. Most of those fills happen
BEFORE the decision; of gaps still open then 55-69 % fill later with target ≈ stop distance. Agrees with `gap_fade_m2`
failing its holdout. Do not re-open without a new reason.

## 3. The proposal: tag the forward trades (no new backtest)
With ~1,000 ideas tried on this history, another search adds false positives, not evidence. The forward record is
the only new data, so read it by category:

    python3 research/programs/forward_trade_tags.py            # one account's three legs (lucidflex_abk)
    python3 research/programs/forward_trade_tags.py --books leg_   # the single-leg books

It labels each session (gap size + side, first-hour path, first hour with / against the gap) and each RTH dry trade
(with / against the first hour), and prints trades / net $ / winners per label. What the history predicts, to check
once there are ~100 trades in a row: trades on STRAIGHT mornings on the first hour's side carry the result; CHOPPY
mornings are noise; "against the gap" is no worse than "with" once the path is straight.
First run (2026-11-10 → 11-18, 10 trades on 6 sessions) is in out/forward_trade_tags.txt — far too few to read.
Suggested: run it from abk_forward_report.sh (or its timer) so the table grows with the record.

## 4. Found while doing this (not fixed — the owning session's call)
1. **`bars_1m` has NO NQ RTH bars for 2026-11-12** (11-10, 11-11, 11-13, 11-16, 11-17 have 390 each). Any forward
   report that counts "sessions with bars" skips that day; check the collector log and whether ticks exist to rebuild it.
2. **`abk-forward-report.timer` is not installed** (unit files only in deploy/): data/abk_forward/report.md is from
   2026-11-10 and says 0 trades, while the abk books have traded since.
3. **flags_daily.sh still tracks `lucid50flex_flags*`** ("not running — skipped"); the running flag books are `*_abk_flags`.
4. **No log of the order-book reading at each flag break** (the "judge after ~100 flags" item). book_1m is current, so it
   can be joined to flag entries after the fact, but nothing counts toward 100 today.
5. `sig_flag_3m*` paper books: 4-5 trades each since 2026-10-23, none since 11-10 — not checked whether that is normal.
6. `abk` / `lucidflex_abk` / `etfeod_abk` take the same trades at different sizes: any count across all three triples them.
7. Failing units seen the same day: local-backup (rsync of raw `mbo`: "could not make way for new symlink"),
   mm-live-report (ssh to 13.231.28.5 times out), execution-watch / pre-rth-check (the live `tradeify` unit is not running).

## 5. Added later the same day: when the direction is readable, and the macro (pre-open) regime table
Programs (same CSV input): `programs/direction_by_time.py` → `out/direction_by_time.txt`;
`programs/macro_regime_table.py <csv> data/regime/VIX_History.csv` → `out/macro_regime_table.txt`. Descriptive, no costs, no controls.

- **Direction by clock**: on straight paths the open-side call is right 66 % at 09:35, 74 % at 09:50, 78 % at 10:00, 84 % at 10:30,
  92 % at 12:00 — while the move left to the close falls from ≈ 0.045 ATR (09:50-10:00) to ≈ 0 by 11:00. 09:50-10:00 is the trade-off.
- **Macro regime (prior closes only; 3,665 sessions 2011-04 → 2026-11)**: it sets the SIZE of the day, not the side.
  RTH range: VIX < 15 0.94 % · 15-20 1.33 % · 20-30 1.96 % · ≥ 30 2.96 %; above the 200-day 1.24 % vs below 2.30 %.
  Up-day share stays 53-60 % in every cell (all days 54.3 %). A straight first hour holds 76-92 % in every regime
  (weakest: above the 200-day with VIX ≥ 20, 76 %). After a 5-session rise > 3 % straight mornings are rarer (25 % vs 37 %).
  Leans, all small and all "long": VIX ≥ 30 / VIX rose > 3 / down > 3 % in 5 sessions → open-to-close +0.16 … +0.35 %
  (the known buy-fear family); below the 200-day with VIX < 20 (148 days) up 60 %.
- "Skip non-straight mornings" was not run as a new test: the cascade (move ≥ 0.25 ATR at 09:50) and the 10:00 path trade
  already require it, and the flag grid of 2026-11-08 ran straightness on and off (README row "THE WIDE 1m RULE = ARM F").

## 6. Three regime checks on the book — hypotheses written BEFORE the run (2026-11-18, founder: "test 1 by 1 and validate")
Program `programs/regime_checks.py` → `out/regime_checks.txt`. Regime labels from prior closes only (as in macro_regime_table.py).
Two samples: (A) the engine's own arm-F flag list `out/flags_abkcfg_trades.csv` (3,068 trades; R = pnl_usd ÷ (|entry − stop| × qty × $2),
i.e. net of the list's own costs); (B) a PROXY for the opening-direction trades, built here and not the engine's cascade: at the 10:00
close, straight path (|move|/range ≥ 0.55 and ≥ 0.18 ATR) → enter with it, stop 0.35 ATR, exit 15:59, cost 1.5 pts, R = net pts ÷ stop.
Periods 2010-19 and 2020-26. One cut per test, no search. A rule is adopted only if the difference has the SAME SIGN in both periods on
both samples AND the permutation p (10,000 shuffles of the day labels, two-sided, whole sample) is < 0.017 (three tests) on at least one.
- **T1 size by regime**: H = net R per trade does NOT differ across prior-VIX buckets (< 15 / 15-20 / 20-30 / ≥ 30). If so, risking a
  fixed dollar amount per trade already is "sizing by expected range" and nothing more is needed. Reported, not pass/fail.
- **T2 after a strong week**: H = on days after a 5-session rise > 3 % the trades earn LESS R than on other days.
- **T3 the weak cell**: H = on days above the 200-day average with prior VIX ≥ 20 the trades earn LESS R than on other days.

### Results (out/regime_checks.txt)
Baselines: flags +0.262 R net (2010-19 +0.144, 2020-26 +0.412; 2,816 trades with a regime label); 10:00 proxy +0.072 R (+0.007 / +0.163; 1,411).
- **T1**: R per trade does not depend on prior VIX — VIX ≥ 20 minus < 20: flags +0.041 R (p 0.81), proxy −0.022 R (p 0.80). Per bucket the
  flags read +0.12 / +0.40 / +0.31 / +0.25 R, with the period signs flipping inside buckets (VIX ≥ 30: −0.76 then +0.86). A fixed dollar
  risk per trade already scales the position to the day's size; nothing to add. Agrees with the three earlier sizing rows.
- **T2 after a 5-session rise > 3 %: FAIL (no rule).** Lower in both periods on both samples (flags −0.004 vs +0.304 R; differences
  −0.24 / −0.46; proxy −0.10 / −0.08) but permutation p 0.17 and 0.65.
- **T3 above the 200-day with VIX ≥ 20: FAIL (no rule).** Lower in both periods on both samples (flags +0.094 vs +0.292 R; −0.07 / −0.43;
  proxy −0.12 / −0.11), p 0.36 and 0.59.
- **Validation of the test itself** (planted effects on a random 14 % of days in the flag list, 60 trials each, p < 0.017): no effect →
  flagged 3 % (as it should); −0.3 R → 23 %; −0.5 R → 43 %; −0.8 R → 92 %. The flag list's R has sd 4.0 and its top 5 % of trades carry
  3.4× the total, so a regime difference of the size seen in T2 / T3 (−0.2 to −0.3 R) cannot be told from luck on 16 years.
  → Not adopted, and not disproved. Both cells are now labels to watch in the forward tags (they are prior-close facts, cheap to add
  to forward_trade_tags.py), not filters. Do not re-cut these two on the same history.

## 7. Any strategy, chosen by day type? The whole fleet, 2021-23 → 2024-26 (founder: "doesn't have to be flags, could be any strategy after we know what type of day it is")
`programs/fleet_by_daytype.sql` (read-only; day labels inlined as VALUES; ~12 min) → rows per strategy × period × day type;
`programs/fleet_by_daytype.py <rows> <out>` → `out/fleet_by_daytype.txt`. hist_trades, NQ RTH entries, net $ per MNQ per trade
(pnl_usd ÷ qty). Period 1 = `nq_bars` 2021-01 → 2023-02, period 2 = `nq_hist` 2024-03 → 2026-10; strategies with ≥ 40 trades in the
cell in both (3,400-5,300 per cell). Path cells use entries from 10:00 only (the path is known then). The two labels have different
fill models, so compare ranks and within-period differences, not levels across periods.
- **No day type makes the fleet profitable.** Average strategy −$1.7 (P1) / −$5.0 (P2) a trade on all days; every cell negative in both
  periods; share of strategies > 0 in P2 is 1-4 % in every cell.
- **Picking the best strategies per day type does not carry over.** The top tenth by period-1 result inside a cell earns −$3.6 … −$6.6 a
  trade in period 2 in every cell (best: VIX ≥ 20, 10 % still positive; trade with the gap, 12 %). Rank correlation P1→P2 +0.34 on all days,
  LOWER inside every cell (−0.11 … +0.30): conditioning on the day type adds noise, not skill.
- **A strategy's own day-type "lift" does not repeat** (its cell result minus its all-days result): rank correlation −0.15 … +0.03 in 12 of
  14 cells. Exceptions: trade WITH the gap +0.26 and against the gap +0.15 — the gap side again.
- **Fleet-wide tilts that hold in both periods** (average lift, $ per MNQ per trade): with the gap +0.66 / +0.48 · against the gap
  −0.61 / −0.41 · VIX ≥ 20 +0.56 / +0.38 · below the 200-day +0.67 / +0.84 · after a week up > 3 % −0.36 / −0.69 · large gap −0.38 / −0.32.
  Real and consistent, but each is under a dollar against an average loss of several dollars a trade.
→ Day type is a TILT on everything (gap side, fear, not after a hot week), not a way to choose among strategies. The week-up-3 % sign
  agrees with T2 above on an independent sample (fleet, not flags).
