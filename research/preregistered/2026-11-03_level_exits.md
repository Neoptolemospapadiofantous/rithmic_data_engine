# 2026-11-03 — VWAP / volume-profile LEVELS as stops and targets on the opening trades that already work

Written BEFORE the run. Founder: "test all". Levels failed as SIGNALS in every framing today (level_probability_map, htf_level_bounce,
vwap_sd_vp, auction_theory); this tests them only as EXIT places on trades that already have an entry edge. Keep each entry, change only
the exit. Program `research/programs/level_exits.py`, output `research/programs/out/level_exits.txt`.

## Trades (walk-forward files, one trade a day each — one position at a time already holds)
pdm_mom, pdm_gap, gap_or_retest, hw_gap_or_retest_rr075_s1 (`data/readiness/all/reports/*__full.wf_trades.csv`) and so_cascade
(`data/readiness/reports/so_cascade__full.wf_trades.csv`). Entry = open of the entry_epoch 1m bar (edge_lab convention), stop = stop_pts,
original target = the trade's R multiple (2; 0.75 for rr075; 2 or 3 for so_cascade, inferred per trade as the one that reproduces the
file's exit), flat at the 15:55 bar's open. Path rules = edge_lab `simulate`: stop before target inside a bar, a bar opening through a
level fills at its open. Bars: `data/edge_lab/cache/NQ.csv` 1m, ET wall clock as stored. The ORIGINAL exit is re-simulated with the same code
(match rate vs the file printed) and is the baseline.

## Levels (all known at the time they are used)
Session VWAP and VWAP ± 1 / ± 2 SD from 09:30 (value of the bar BEFORE the one being traded); prior RTH day POC / VAH / VAL / high / low;
overnight (previous calendar day 18:00 → 09:29) POC / VAH / VAL / high / low. Profiles exactly as level_probability_map.py (1m closes ×
volume, bins 0.05 % of price, value area 70 % grown from the POC).

## Exit variants (6, fixed now). R = the trade's original stop distance.
- **T  level target**: target = 1 tick (0.25) before the nearest level in the trade's direction at ≥ 0.5 R from entry (levels at entry),
  else the original target. Stop unchanged.
- **Tc level target, capped**: as T but only if that level is nearer than the original target, else the original target.
- **S  level stop**: stop = 2 ticks (0.5) beyond the nearest level BEHIND the entry at 0.15–0.5 ATR from it, else the original stop.
  Target stays the original target in points.
- **TR trail to levels**: original stop and target; after each 1m close beyond a level that is itself beyond the entry in the trade's
  direction, the stop moves to 2 ticks behind that level from the next bar (only tightens).
- **ST** = S + T.  **STR** = S + T + TR.

## Measures
Per leg and variant on the same trades vs the original exit: mean net in R and in today-size points at REAL cost (1.36 pts per MNQ round
trip at the day's price + 0.5 on stop exits incl. trailed stops, × 307 / ATR), win rate, PF, max drawdown at 1 MNQ ($2/pt, today size),
by 2011-18 / 2019-24 / 2025-26.
**Random-level control**: the same variant with every level shifted by a random ± U(0.1, 0.3) ATR (sign random, per level per trade),
100 draws; % of draws whose mean net (today size, real cost) the real-level version beats.

## Bar (fixed now)
A variant PASSES on a leg if, vs the original exit on the same trades: mean net (today size, real cost) higher with paired t ≥ 2 over all
years, the difference positive in each of 2011-18, 2019-24 and 2025-26, AND it beats the random-level version in ≥ 95 % of draws.
If one variant passes on ≥ 2 legs: run book M (payout_levers_flex.py account(), Lucid Flex 50K, DLL fix) with those legs' exits replaced,
edge kept 100 % / 50 %, vs book M as is. Otherwise the account step is skipped.

## Results (appended after the run)
Run 2026-11-03 as written, 100 random-level draws. Output `research/programs/out/level_exits.txt`. 5,536 trades; the original exit is
reproduced within 1 tick on 100 % of trades on every leg.

**FAIL — 0 of 30 leg × variant cells pass; account step skipped (pre-registered).** Mean net per trade, today size, real cost
(original → best level variant): pdm_mom +15.2 → S +14.7 (−0.5, t −0.2); pdm_gap +13.0 → S +12.6 (−0.4); gap_or_retest +10.9 → T +7.4
(−3.5, t −2.8); gor_rr075 +5.6 → T +5.9 (+0.3, t +0.3, beats random 79 %); so_cascade +5.1 → S +6.1 (+1.0, t +0.9, positive in all three
periods but beats random only 72 % — a wider stop helps about as much at a random place).
- Level TARGETS (T / Tc) raise the win rate (+4 to +12 points) and on the cascade cut 1-MNQ max drawdown $14.9k → $8.7k, but cost 2.8-8
  pts a trade on every leg except rr075 (≈ 0): they cut the winners that pay for the losers. Real levels do beat randomly shifted ones as
  targets on the cascade / gap retest (96-99 %) — the levels are real places — but the original R target beats both.
- Level STOP (S): ≈ 0 on the pair, worse on the gap retest legs (−3.5 to −4.4), +1.0 (n.s.) on the cascade, at random-level level.
- TRAIL to levels (TR / STR) is the worst on every leg (−6.7 to −15.7 pts, t −3 to −5; PF 0.7-1.0): it stops trades out on noise.
- PF / drawdown: no variant raises PF and lowers drawdown on a leg without lowering net, except so_cascade S (PF 1.10 → 1.14, DD $14.9k →
  $13.8k, +1.0 pt) which fails the random control and t.
Conclusion: VWAP / profile levels do not improve the exits of the opening trades; keep the R-multiple exits.
