# Macro plan for the NY session — 2026-11-18

What the day type and the macro picture tell us about NQ's New York session, how to use it, and how each
number was checked. Built from the affiliate-engine session at the founder's request; everything here is
read-only research on this repo's own data. Working notes, programs and outputs:
`research/gap_by_first_hour_2026-11-18.md`, `research/programs/{gap_by_first_hour,gap_fade_early_move,direction_by_time,
macro_regime_table,regime_checks,fleet_by_daytype,macro_plan_validate,forward_trade_tags}.py`, `research/programs/out/`.
Row in research/README.md: "MACRO PLAN FOR THE NY SESSION". Nothing in src/, config/, scripts/ or any unit was changed.

## 1. The plan in one paragraph
Macro sets the SIZE of the day, not its side. Direction is not knowable before the open; it shows in the first
20-30 minutes, and by the time it is certain there is nothing left to earn. So: before the open read four dials
(size, fear, calendar, gap) to set risk and expectations; at 09:50-10:00 take the side of a STRAIGHT early move or
do nothing; treat two regimes as watch labels. Day type tilts every strategy a little; it does not pick winners
among strategies.

## 2. Before the open — four dials (all from prior closes)
| dial | read | what it changes | evidence |
|---|---|---|---|
| Size | prior VIX close, price vs the 200-day average | expected RTH range: VIX < 15 ≈ 0.9 % · 15-20 ≈ 1.3 % · 20-30 ≈ 2.0 % · ≥ 30 ≈ 3.0 %; below the 200-day ≈ 2.3 % vs 1.2 % | 3,665 sessions 2011-26 |
| → action | fixed DOLLAR risk per trade; the stop distance sets the contracts | nothing else: net R per trade does not vary with VIX (flags +0.04 R, p 0.81; 10:00 proxy −0.02 R, p 0.80) | regime_checks T1; three earlier sizing rows in the ledger |
| Fear | weak prior close + VIX ≥ 20 (softer: VIX ≥ 30, VIX +3 in a day, −3 % in 5 sessions) | the only pre-open LEAN, long only: those days average +0.16 … +0.35 % open→close | the book's weak-day long (ledger); macro table |
| Calendar | CPI, mega-cap earnings mornings, FOMC | stand aside for flags | ledger (flags lose on FOMC / CPI days); skip files in config/skip_days |
| Gap | size and side at 09:30 | fill odds by the close: small (< 0.15 ATR) ≈ 90 % · medium ≈ 60-65 % · large (> 0.5) ≈ 30 %; straight first hours 33 / 36 / 43 % | 3,740 sessions 2010-26; agrees with out/behavior3.txt |
| | | NOT direction: the first hour goes with the gap 43-54 % in every size × side cell | same |

## 3. 09:50-10:00 — the read
- **Straight early move (≈ 40 % of days): take its side.** At 10:00 the move continues by +0.048 ATR on average to the close
  (t 3.0, n 1,480; +0.038 / +0.051 / +0.066 in 2010-18 / 2019-22 / 2023-26; longs +0.058, shorts +0.036; ≈ +22 points at
  today's range, before the ≈ 1.5-point cost). On non-straight days the same hold is +0.007 ATR (t 0.6): no edge.
- **Against the gap is fine.** A straight first hour that goes against the gap holds as often as one with it.
- **Gap up + straight up** is the best cell (trend day 70 % of the time): keep the runner (the ledger's exit tests say hold, not trail).
- **Not straight: no directional trade.**
- **Do not wait for certainty.** Move left to the close in the early direction: ≈ 21 pts at 09:50, 22 at 10:00, 13 at 10:15,
  8 at 10:30, 0 at 11:00.

## 4. Watch labels (not rules)
| label | what was seen | why it is not a rule |
|---|---|---|
| After a 5-session rise > 3 % | straight mornings 25 % vs 37 %; flags −0.00 vs +0.30 R (both periods lower); fleet lift −0.36 / −0.69 $ per MNQ per trade | flags p 0.17; the test detects a −0.3 R effect only 23 % of the time |
| Above the 200-day with VIX ≥ 20 | flags +0.09 vs +0.29 R (both periods lower) | p 0.36 |
Two independent samples agree on the first one (flags and the fleet). Add both labels to `forward_trade_tags.py` and read them
again once the forward record has ~100 trades per label. Do not re-cut them on the same history.

## 5. What day type does NOT do — the fleet check
16 M fleet trades, 3,400-5,300 strategies per day type, picked on 2021-23, read on 2024-26 (`out/fleet_by_daytype.txt`).
- No day type makes the average strategy profitable (−$1.7 / −$5.0 per MNQ per trade; every cell negative in both periods).
- The best tenth per day type in 2021-23 loses −$3.6 … −$6.6 a trade in 2024-26, in every cell.
- A strategy's own day-type advantage does not repeat (rank correlation ≈ 0 in 12 of 14 cells).
- Fleet-wide TILTS that hold in both periods ($ per MNQ per trade): with the gap +0.66 / +0.48 · against −0.61 / −0.41 ·
  VIX ≥ 20 +0.56 / +0.38 · below the 200-day +0.67 / +0.84 · after a week up > 3 % −0.36 / −0.69 · large gap −0.38 / −0.32.

## 6. Tested and dropped today
- Fade the gap once the early move is against it (9 versions; best t 1.3; negative 2010-18).
- Size by VIX regime beyond fixed dollar risk (T1).
- Choosing a strategy by day type (section 5).
Already closed in the ledger before today: pre-open direction from prior sessions / levels / patterns / calendar / ES /
models; turn of the month, VIX term structure, yields, the dollar, positioning and sentiment, month-end, auctions,
buybacks, expiry, CPI follow-through. Untested for lack of data: option open interest by strike; breadth / sectors.

## 7. Validation — the data
| check | result |
|---|---|
| Source | `bars_1m`, NQ, 09:30-15:59 ET, Mon-Fri, read-only export: 1,533,382 bars, 3,996 sessions 2010-07-01 → 2026-11-18 |
| Duplicates / broken bars (high < low, open or close outside the range) | 0 / 0 |
| Full sessions (≥ 330 bars) | 3,865 (3,783 with exactly 390); 131 short sessions = half days, dropped, and the day after is not given a gap |
| Per year | 239-247 full sessions every year 2011-25 except **2015: 226**; 2026: 92 |
| Holes | **2015-09** (whole month, 22 weekdays), **2026-03-19 → 09-21** (188 days), **2026-09-18**, **2026-11-12** (no bars at all); 2026-10-28 has 329 bars (dropped by one bar) |
| VIX | data/regime/VIX_History.csv, 9,318 rows 1990 → 2026-11-17; every full NQ session since 2011 has the prior VIX close |
| Units | fleet $ = pnl_usd ÷ qty; checked on orb_5* rows: avg pnl_pts 1.199 × $2 − $1.82 commission = $0.58 = the query's average |
| Fleet coverage | 6.26 M (2021-23) + 6.59 M (2024-26) RTH trades labelled, 5,504 / 6,484 strategies |
| Not adjusted | the series is the unadjusted front contract: roll weeks carry a roll gap (handled by the sensitivity run below) |

## 8. Validation — each step
| step | how it was checked | result |
|---|---|---|
| First-hour categories | recomputed with behavior_sessions.cpp's definitions and compared with that study | straight 37.2 % / trend 60.9 % / holds 83.9 % vs the study's 37 / 60 / 84 % |
| Gap fill by size | compared with out/behavior3.txt (different buckets, same data) | consistent: 74-86 % small, 54-62 % mid, 31-39 % and 12-24 % large |
| Roll weeks and the data holes | every headline number re-run without the 11 days around each quarterly expiry, without the 200 sessions after a hole, and without both (`out/macro_plan_validate.txt`) | no number moves by more than 2 points (3,561 → 3,019 sessions); points left at 10:00 24 → 28 |
| Look-ahead | (a) every label uses bars strictly before its decision time and closes strictly before the day; (b) labelling a day with TOMORROW's first hour | (b) 50.6 % — a label that cannot know today is a coin flip, as it must be |
| Drift | random side instead of the first hour's on the same days; always-long | 49.9 % (max of 200 draws 54.0 %); always-up 53.0 % |
| **"Holds 84 %"** | replaced the rest of the day with an unrelated day's move with a random sign | **83.7 % at 10:30, 76.2 % at 10:00 (real 83.6 % / 78.5 %)** — see the correction below |
| Continuation at 10:00 | t-test by period and by side; same hold on non-straight days | t 3.0 overall, positive in all three periods and on both sides; non-straight days +0.007 ATR |
| Stability | "straight first hour holds" per year | 72 % (2015) … 91 % (2025), 16 of 16 years ≥ 72 % |
| Regime checks T1-T3 | hypotheses and pass rule written before the run; permutation over DAY labels; planted effects | nothing planted → flagged 3 %; −0.3 R → 23 %; −0.5 R → 43 %; −0.8 R → 92 % |
| Fleet check | pick on one period, read on the other; totals and units reconciled (section 7) | as in section 5 |

### Correction to how the first-hour number should be read
"A straight first hour closes on its side 84 % of the time" is true but almost entirely MECHANICAL: the day already has a
head start equal to the first hour's move, and an unrelated rest-of-day would leave it on that side 83.7 % of the time.
The usable information is the small continuation after the read (+0.048 ATR at 10:00, t 3.0; +0.017 ATR at 10:30), not the
84 %. The "with / against the gap both hold 84 %" comparison is still valid as a comparison (same head start on both sides).
The earlier tables in research/gap_by_first_hour_2026-11-18.md quote the 84 % with a caution; read them with this paragraph.

## 9. Limits
- Descriptive tables carry no costs and no stops; only the 10:00 proxy, the flag list and the fleet are net of costs.
- The 10:00 proxy is this note's own construction, not the engine's cascade; +0.07 R net overall and +0.007 R in 2010-19.
- The fleet's two periods use different fill models (`nq_bars` from 1m bars, `nq_hist` from ticks): compare ranks and
  within-period differences, not levels.
- ~1,000 ideas have been tried on this history; nothing here was added to the book. The plan organises what already
  passed and names what to watch forward.

## 10. Open items — status after the follow-up in the rithmic session (2026-11-18 evening)
1. `bars_1m` holes — **explained, not fillable from our own data.** 2026-11-12: the box was off from 13:59 to 23:20 Cyprus (no
   shutdown in the journal: power loss or hard stop), so there are no ticks 07:00-16:20 ET and the dry books did not run either.
   2026-10-28: the collector wrote no ticks 14:44-15:44 ET (61 minutes missing, no reboot). 2026-09-18: collection started that
   night. 2015-09: known. Only a Databento purchase fills these (founder's call).
2. `abk-forward-report.timer` — **installed** (weekdays 16:35 ET) and run. Result at first: **both launch accounts RED** (now AMBER — a blow-up no longer pages, see research/programs/out/lock_then_blown.txt) — each would have
   been blown once on closed P&L (see data/abk_forward/report.md): the 11-11 and 11-13 gains locked the floor at start + 100,
   then three losing days (11-16 … 11-18, −$3.9k Lucid / −$2.9k ETF) went through it.
3. `flags_daily.sh` — **fixed**: follows `abk_flags`, `lucidflex_abk_flags`, `etfeod_abk_flags` (same flags at 10 / 3 / 2 MNQ; the
   old band is not applied to them). Parity re-run for every session since 2026-11-10: identical entries on all three.
   Found on the way: the 1 NQ plan had recorded 0 trades every day since the old arms stopped (its replay start date was only
   set inside the arm loop). Fixed and the days 11-06 … 11-18 re-run: 4 measured-move trades since the start, not 1.
4. Order-book reading at each flag break — **logging since 2026-11-18** (`research/programs/flag_book_log.py`, nightly from
   flags_daily.sh; 4 of 100 flags; judged once at 100, research/preregistered/2026-11-18_flag_book_forward.md).
5. Watch labels — **done**: `forward_trade_tags.py` prints "hot week" and "above the 200-session average + VIX ≥ 20" per day and
   per trade, and `abk_forward_report.sh` runs it every evening. The 200 closes span the 2026 data hole until ~mid-2027.
6. Failing units (local-backup raw `mbo` rsync, mm-live-report Tokyo host) — **still open**.
