# Funded account on trend days only — 2026-11-04

Founder: "if we have a funded account, only trade it on days where we are trending, and trade it with strategies that would generate us
the most." Pre-registered in `research/preregistered/2026-11-04_funded_trend_days.md` (before any result). Programs:
`research/programs/funded_trend_days.cpp` (day state, walk-forward trend-day model, trend-day entries → `out/ftd/`) and
`research/programs/funded_trend_days.py` → `research/programs/out/funded_trend_days.txt` (12 s). Read-only; nothing live, no config.

## TL;DR
- **Pre-registered verdict: FAIL** (rule 2: the walk-forward track blows up more accounts than the current funded leg, 42 % vs 34 %
  before a first payout). Keep the current funded leg (gap retest 0.75R, 2 MNQ, no filter).
- **"Trend days only" does not add money to any strategy we run.** On the gap retest, the cascade, the 10:00 pair, the weak-day long
  and book M, the best trend filter earns no more than a RANDOM filter that skips the same share of days — it only trades less. Trading
  less does lower the blow-up rate (gap retest at 3 MNQ: blown 44 % → 15 % with the at-entry trend rule), but the payouts fall with it.
- The trend filter adds money only to entries that ARE "go with the morning move" (10:30 / 13:00 / 10:00 entries, flags) — there the
  filter is the strategy. None of them out-earns the flag.
- **What the walk-forward picked was the flag-mid bull flag, 3 MNQ** (from 2018 on), not a trend filter: the at-entry trend rule keeps
  88 % of flag trades. It pays more ($1,098 vs $482 a year, choice window, half edge) but blows up more (44 vs 31 %), its rule was
  designed on the full history (no walk-forward trade file), it is a limit entry, and its recent years are weak (2022 +1.1, 2024 +1.0,
  2025 +6.6 pts per MNQ per trade). Candidate for the readiness pipeline, not for an account.

## Setup (as pre-registered)
Filters known at the trade's decision time: `E_mod` = path since 09:30 ≥ 0.55 and moved ≥ 0.25 ATR at the bar before entry (`_al` = trade
with the move), `E_str` = 0.70 / 0.5 ATR, `G1030` = the founder's 10:30 rule (entries ≥ 10:30 only), `M` = walk-forward logistic
trend-day model (vol_trend_model M2 ported: AUC 0.670 at 10:30 — matches the ledger — and 0.527 on 09:30 inputs, i.e. no forecast
pre-open), RANDOM = same pass rate, 30 draws. Strategies: gap retest 0.75R (incumbent), cascade, 10:00 pair 1R, weak-day long (intraday),
T1 10:30 / T5 10:30-extreme breakout / T6 13:00 / T7 10:00 trend entries (trend_day_strats.cpp, generated every day), first flag-mid flag
of the day, book M (gap retest + cascade + pair) and a book of all; 1-3 MNQ. Fresh Lucid Flex 50K FUNDED account (funded_payout_legs
model, DLL flatten fixed), 12-month horizon, start every 5th session; edge kept 50 % chooses, 100 % / 0 % reported; quarter-block 90 % CIs.
Choice 2014-03 → 2024-12 (gap retest file starts 2014-02), walk-forward test years 2017-24, holdout starts 2025-01 → 2025-09 to 2026-03-05.

## Strategy × filter × size (choice window 2014-03 → 2024-12, edge 50 %; $ paid to the trader per funded account-year | blown before a first payout)
| strategy | none 1 / 2 / 3 MNQ | best trend filter (size) | random filter, same rate (mean / 90th pct) | trend filter… |
|---|---|---|---|---|
| gap retest 0.75R (incumbent) | $425 6 % · **$482 31 %** · $640 44 % | E_mod $541 15 % (3) | $469 / $674 | only trades less |
| cascade | $638 18 % · $681 35 % · $655 53 % | E_mod $771 49 % (3) | $715 / $849 | only trades less |
| 10:00 pair 1R | $6 0 % · $563 16 % · $546 32 % | E_mod $569 25 % (3) | $570 / $642 | only trades less |
| weak-day long (intraday) | $802 41 % · $684 70 % · $579 77 % | M $564 71 % (3) | $433 / $627 | only trades less (at-entry rules can never pass a 09:30 entry) |
| T1 10:30 with the move | $597 · $649 · $722 62 % | M $864 52 % (3) | $592 / $700 | adds |
| T5 10:30-extreme breakout | $603 · $752 · $841 56 % | M $793 51 % (3) | $612 / $775 | loses to none |
| T6 13:00 with the move | $399 · $492 · $567 52 % | E_mod $804 41 % (3) | $534 / $656 | adds |
| T7 10:00 with the move | $554 · $531 · $588 63 % | E_mod $915 60 % (3) | $583 / $794 | adds |
| flag-mid (first of day) | $600 0 % · $883 29 % · $978 44 % | E_mod $1,098 44 % (3) | $935 / $1,012 | adds (keeps 88 % of trades) |
| book M | $599 30 % · $635 42 % · $645 56 % | E_mod $778 53 % (3) | $709 / $822 | only trades less |
| book of all | $565 41 % · $685 55 % · $758 66 % | G1030_al $883 52 % (3) | $667 / $835 | adds (narrowly) |

## Account detail (choice window, edge 50 %; 90 % quarter-block CI)
| spec | $/yr [CI] | paid at all | paid ≤ 3 mo | median weeks to 1st payout | blown before 1st | P(day ≥ $150) | trades/yr | worst day (DLL −$1,200) |
|---|---|---|---|---|---|---|---|---|
| **incumbent gap retest, none, 2 MNQ** | **$482 [364, 615]** | 52 % | 39 % | 6.2 | 31 % | 59 % | 78 | −$488 |
| flag-mid, E_mod, 3 MNQ (final spec) | $1,098 [838, 1,376] | 54 % | 35 % | 10.2 | 44 % | 32 % | 60 | −$994 |
| flag-mid, E_mod, 2 MNQ (context) | $945 | | | | 25 % | | | |
| gap retest, E_mod, 3 MNQ | $541 [441, 648] | 68 % | 32 % | 13.2 | 15 % | 63 % | 27 | −$744 |
| gap retest, E_mod_al, 2 MNQ | $434 [346, 526] | 62 % | 19 % | 18.8 | 6 % | 63 % | 27 | −$496 |
| gap retest, M, 2 MNQ | $394 [315, 474] | 62 % | 17 % | 20.2 | 10 % | 62 % | 27 | −$494 |
| book M, none, 2 MNQ | $635 [495, 798] | 58 % | 56 % | 3.0 | 42 % | 43 % | 186 | −$492 |
| T1, G1030_al, 2 MNQ (founder's literal rule) | $721 [559, 902] | 59 % | 41 % | 10.2 | 38 % | 27 % | 76 | −$256 |
No funded spec hit the −$1,200 DLL except the weak-day long (94 days); Lucid Flex funded has no consistency rule (best day ≤ 19 % of
profit for every spec except weak, 26 %).

## Walk-forward and holdout
Chosen each year (edge 50 %): 2017 gap retest 3 MNQ, 2018-24 flag-mid 3 MNQ (E_mod in 5 of 7 years, none in 2).
| edge | track $/yr, blown | incumbent $/yr, blown | track − incumbent [90 % CI] |
|---|---|---|---|
| 100 % | $1,716, 28 % | $527, 23 % | +$1,189 [+603, +1,821] |
| 50 % | $724, 42 % | $342, 34 % | +$382 [+140, +635] |
| 0 % (lottery shape) | $475, 51 % | $217, 45 % | +$258 [+88, +431] |
Track ≥ incumbent in 7 of 8 years (2018: incumbent $0 — its walk-forward file has no 2018 trades; 2024 track $71 vs $489).
Most of the half-edge lead (+$258 of +$382) is still there at ZERO edge: it is the flag's payout shape and the third contract, not edge.
Sealed holdout (36 starts 2025-01 → 2025-09, paths to 2026-03-05, once): final $1,280 vs incumbent $1,050 at half edge, +$230 [−300,
+705], both blown 11 %; at full edge +$629 [+154, +1,053] with blow-ups 11 vs 0 %.

Pre-registered rules: 1 track CI > 0 ✓ · 2 blow-up not higher ✗ (42 vs 34 %) · 3 beats its random filter ✓ ($1,098 > $1,012) ·
4 ≥ 5 of 8 years ✓ (7) · 5 holdout ✓ → **FAIL**.

## Caveats
- The flag-mid trades come from `inputs_20261021/flagmid_trades.csv` (a fixed rule found on the full 2010-26 history, limit fill at the
  flag middle), not from a readiness walk-forward file like the other candidates; the walk-forward chooser here cannot remove that
  design bias. Limit fills are optimistic (the plan lists limit entries as ruled out for our setups).
- The incumbent's walk-forward file has 11 trades in 2017 and none in 2018 (its variant chooser stood aside), which helps the track in
  those years; without 2017-18 the track still leads in 5 of 6 years.
- Pair results use prop_book_common's 1R convention (target counted when MFE ≥ 1R, order ignored) — slightly optimistic, as before.
- 12-month horizon, fresh funded account, no evaluation phase; the 2025 holdout paths are ≤ 14 months and miss 2026-03-20 … 09-18.

## Answer to the founder
Trading the funded account only on trend days makes it trade less, not earn more: for every strategy in the current book the trend
filter does no better than skipping the same number of days at random. It does cut the chance of losing the account (fewer trades,
fewer chances), which a smaller size does just as well (gap retest at 1 MNQ: $425 a year, blown 6 %). The strategy that would "generate
the most" on a funded account in these tests is the flag-mid bull flag at 2-3 MNQ — and it earns that on almost every day, trending or
not. It is not ready: it needs a walk-forward trade file through the readiness standard and forward paper trades first.
