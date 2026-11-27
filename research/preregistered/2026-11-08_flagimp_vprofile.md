# 2026-11-08 — Volume profile as a filter / target on the 1m gap-side wick flag (arm D, 1m chart) (written before the run)

Founder: "what can we do to improve the flag on the tick or 1m. try volume profile". Base = arm D on the 1-minute chart only:
config/lucid50flex_flags_gap_config.json with wf_tfs "1" (09:45-11:00 registrations), replayed by data/flags_forward/wick_flag_replay with
FEAT=1 over the edge_lab NQ cache 2010-07 → 2026-11-07. Nothing in today's profile files (cammy_vp, pd_poc, pd_va_failed_auction,
level_to_level) touches the flag: they were standalone level trades. Already dead and NOT re-run: prior-day / overnight level break as a
flag confluence (2026-11-04 / 11-05), session highs/lows as the flag target (flag_level_target), flag low in yesterday's value area on
all flags (flag_all_kpi). NEW here: value-area ACCEPTANCE of the breakout, POC obstacles in the target path, breakaway from the developing
POC, and profile nodes (POC / VA edges / low-volume nodes) as the target on THIS rule.
Program research/programs/flagimp_vprofile.py, read-only, output research/programs/out/flagimp_vprofile/.

## Profiles (1m volume spread evenly over each bar's 0.25-pt ticks, as vp_behaviour_scan.py; value area 70 %, single-tick expansion
from the POC, larger neighbour first)
- PD: the prior RTH session 09:30-15:59 (≥ 350 bars). POC, VAL, VAH.
- ON: the trade day's overnight 18:00 (prior evening) → 09:29. POC, VAL, VAH.
- DEV: the developing trade-day profile from 18:00 through the 1m bar BEFORE the pole's first bar (overnight + RTH so far; known at entry).
- LVN (PD only): tick volumes smoothed with a centred moving average of k = max(4, round(0.03 ATR / 0.25)) ticks; an LVN is a run of ticks
  strictly inside the PD range (not touching its high or low) whose smoothed volume is < 25 % of the smoothed maximum. Edges = run ends.
- Naked POC: a PD-type POC of any of the previous 20 RTH sessions that no 1m bar has traded through between its session's end and the
  minute before the flag's entry.
ATR = research/programs/inputs_20261106/nq_atr_edge_lab.csv (prior 14 full RTH ranges; last value carried forward if a day is missing).
Pole start = the low (bull) / high (bear) of the pole's first 1m bar = pole top − D × pole; pole top = high/low of the 1m bar at
registration minute − flag_bars; pole = |target − entry| (wf_tgt_k 1).

## Variants (6, fixed now)
V1 ACCEPTED OUTSIDE PRIOR VALUE (filter): keep a long only when entry > PD VAH, a short only when entry < PD VAL.
V2 POC IN THE WAY (filter): skip if the PD POC or the ON POC lies strictly between entry + 1 tick and target − 1 tick.
V3 BREAKAWAY FROM DEVELOPING POC (filter): keep only flags whose pole start is within 0.15 ATR of the DEV POC.
V4 PROFILE TARGET (exit): target = the nearest of {PD POC/VAH/VAL, ON POC/VAH/VAL, PD LVN edges} beyond the entry at ≥ 1 R; none → the pole.
V5 LVN EXTENSION (exit): if the pole target lies inside a PD LVN run (inclusive), the target moves to the run's far edge; else the pole.
V6 NAKED POC IN THE WAY (filter): skip if any naked POC lies strictly between entry + 1 tick and target − 1 tick.

## Method
Filters: applied to the baseline trade list (a skipped flag does not free the position for another flag — the replay cannot be told to
veto; stated as a limitation). Exits: each baseline trade re-simulated on 1m bars with the replay's own path (open, low/high, high/low,
close; stop before target on every print; entry on the first print at/through the trigger, only the stop checked on that print; flat at the
15:54 bar close), and the day re-sequenced: a trade is dropped if the day was already green (stop once green) or if the previous re-simulated
trade was still open at its entry. Validation first: the re-simulation with the pole target must reproduce the replay's exit on ≥ 98 % of
trades, or the exit variants are not judged.
Money: 1 NQ, pts × $20, cost 0.25 pts a trade ($5). R = (pts − 0.25) ÷ |entry − stop|.
Periods: DISCOVERY 2010-07 → 2019-12, CONFIRMATION 2020-01 → 2026-11, definitions frozen.
Per period: trades, win %, $, $/year, R/trade, and DIFF = variant $ − baseline $ per session on the sessions with a baseline trade (paired).

## Control (does the level matter, or is it picking trend days?)
The same variant with FAKE levels: every PD / ON / naked level and LVN shifted by +0.5 and −0.5 × the PD value-area width (V3: the DEV POC
by ± 0.5 × the DEV value-area width); fake DIFF = mean of the two shifts. Reported per period: real DIFF − fake DIFF per session.

## Pass rule (fixed now)
A variant PASSES only if (1) DIFF > 0 in discovery AND confirmation; (2) confirmation paired t ≥ 2 OR Holm-adjusted one-sided p < 0.05
across the 6 variants; (3) confirmation $/year not below the baseline's (⇔ DIFF > 0); (4) real DIFF − fake DIFF > 0 in BOTH periods.
A pass = a candidate for a paper variant (an engine-side filter would need its own replay); nothing changes in any book or config.

## Results
(appended after the run)

### Run 2026-11-08 (research/programs/flagimp_vprofile.py → out/flagimp_vprofile/{report.txt,summary.json,trades.csv,base.csv}). **All 6 FAIL.**
Baseline (1 NQ, $5/trade): discovery 571 trades, win 17.2 %, +$8,285 (+$872/yr), +0.155 R; confirmation 418, 17.2 %, +$49,265
(+$7,192/yr), +0.440 R. Exit re-simulation reproduced the replay on 989/989 trades (valid).
DIFF vs base (discovery / confirmation, $ total; confirmation t):
- V1 accepted outside prior value: +$190 / −$6,315 (t −1.00). 89 % of gap-side 1m entries are ALREADY outside prior value; the 46 inside-
  value flags dropped in 2020-26 made +$6,315. Real = fake levels (real − fake ≈ $0/session).
- V2 PD/ON POC in the way: −$925 / −$2,260 (t −0.54); only 22 / 16 flags have a POC in the path, and they were winners.
- V3 pole start near DEV POC: +$60 / −$25,150 (t −1.65); keeps 404 / 261 — the flags NOT breaking away from the POC made +$25k recently.
- V4 nearest profile level ≥ 1R as target: −$120 / −$7,060 (t −1.61); changes only 20 / 21 targets (levels beyond the entry are rare),
  and cutting the measured move loses, as every earlier shorter-target test.
- V5 LVN extension: +$340 / +$20 (t +1.00, Holm 0.95); changes 2 / 1 trades — pole targets almost never sit inside a prior-day LVN.
- V6 naked POC in the way: −$570 / −$5,330 (t −0.85).
Why the family is empty: the gap-side morning flag trades away from yesterday's and the overnight profile by construction, so prior
profile levels are seldom between entry and target and cannot sort the trades. Not adopted; arm D unchanged.
