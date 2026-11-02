# 2026-11-02 — Test A: trend-day / range-day SWITCH at 09:45, and a SECOND EVAL ACCOUNT on a different setup

Written before any classifier was fitted or any policy was run (the only number seen beforehand is the plan reference below,
reproduced with passers.py). NQ only. Scratch: testA3/ in the session scratchpad.

Plan of record (reference): eval = engine trades (e2e_eval.csv) path_dir 4 / opening_drive 4 / hold 4 MNQ; funded = gap retest
0.75R (gor075_s35) 2 MNQ. passers.py method, 2020-26 starts, 252 sessions: blow-up 61 %, paid ≤ 2 mo 63 %, ≤ 3 mo 83 %,
median first payout 1.6 mo, net $2,655/yr (today-ATR scaled).

## Part A — the switch

### Features (all known at 09:45 ET; ATR = mean of the prior 14 RTH ranges)
r15 = 09:30-09:44 range / ATR · e15 = |close 09:44 − open 09:30| / that range · onr = overnight (18:00-09:29) range / ATR ·
gap = |open − prior RTH close| / ATR · prng = prior RTH range / ATR · vix = log prior VIX close · dvix = prior-day VIX log change.
Source: data/edge_lab/cache NQ 1m (RTH bars), data/regime/VIX_History.csv. Days with < 380 RTH bars dropped.

### Labels (rest of the day, 09:45 → 16:00)
- K1 TREND: |close − open(09:45)| / (high − low after 09:45) ≥ 0.5  (directional rest-of-day).
- K2 LOUD: rest-of-day range / ATR ≥ its 2011-2019 median.

### Classifiers — fit on 2011-2019 ONLY, frozen, judged 2020-01 → 2026-10
K1 = L2-logistic (λ = 1, standardised features) for TREND; K2 = ridge (λ = 1) on log(rest range / ATR).
Each score is cut at ITS 2011-2019 terciles → classes RANGE (bottom third) / MID / TREND (top third).
Reported 2020-26: AUC (K1), correlation and R² (K2), and per class: trend-label rate and realised rest range / ATR.
Classifier "works" if AUC ≥ 0.55 (K1) / R² ≥ 0.05 (K2) out of sample.

### Legs (research walk-forward trades, today-ATR scaled, passers.py load_wf cost model, one position at a time)
P = 10:00 pair 1R (pdm_mom_hw ∪ pdm_gap_hw, gap side wins) · C = so_cascade · R3 = cascade 3R (soc_r3) ·
W = weak-day long (wdl_fixed) · G = gap retest 0.75R (gor075_s35). Research REPLICA of the plan eval = C 4 + P 4 + W 4,
funded G 2. Policies are compared with the replica (same cost model) and with the engine plan.

### Policies (9 shapes × {K1, K2} = 18). W 4 stays on every eval day in every policy. Funded = G 2 unless stated.
- E1 TREND: R3 4 + P 4 · MID: C 4 + P 4 · RANGE: P 4 only
- E2 TREND: R3 4 + P 4 · MID: C 4 + P 4 · RANGE: G 4 only
- E3 TREND: R3 4 + P 4 · MID: C 4 + P 4 · RANGE: stand aside
- E4 size switch: TREND C 6 + P 6 · MID C 4 + P 4 · RANGE C 2 + P 2
- E5 TREND / MID: C 4 + P 4 · RANGE: P 4 + G 4 (cascade dropped on range days)
- F1 eval = replica; funded TREND: R3 2 instead of G · MID / RANGE: G 2
- F2 eval = replica; funded G 2 every day + R3 2 on TREND days when G does not trade
- F3 = E1 eval + F1 funded
- F4 eval = replica; funded G sized 1 TREND / 2 MID / 3 RANGE
Controls (not policies): E1 and F4 with the K2 classes shuffled across days (same class shares), mean of 50 seeds.

### Pass bar
A policy BEATS the plan only if, on 2020-26 starts, its median first payout is below the replica's AND its ≤ 3-month paid share
is above the replica's AND blow-up per evaluation is not more than 3 points higher AND it beats its shuffled-class control on
the median (E/F shapes without a control are reported with that caveat). Any pass is a paper candidate, not a result.

## Part B — two or three accounts bought the same day, different leg mixes

Joint day-by-day simulation of k account slots (each = eval → funded → re-buy on failure, the passers.py chain1 rules, $60/eval).
Tradeify rule enforced: a trade is SKIPPED if it would be opposite to a position open at that moment in another slot of the
portfolio (same direction allowed). Measured per 2020-26 start: first payout from ANY slot (median, P ≤ 2 mo, P ≤ 3 mo),
evaluations bought/yr ($ fees), total net/yr (payouts − fees), blow-up per evaluation.

Portfolios (eval sizes 4 MNQ per leg, funded G 2 in every slot):
- M0 one account, plan replica · M1 two identical plan accounts · M7 three identical
- M2 plan + cascade-only (C 4) · M3 plan + gap-retest-only (G 4) · M4 plan + pair-only (P 4) · M5 plan + weak-day-only (W 4)
- M6 plan + cascade-only + gap-retest-only (three accounts)
- M8 (information only) plan + plan bought 10 sessions later.
Pass bar: a different-setup portfolio is worth it only if it beats M1 (two identical) on P(paid ≤ 2 mo) AND on net/yr.

## Results (2026-11-02; scratch testA3/: feat.py classes.csv, sim.py joint simulator, partA.out, partB.out)

Joint simulator checked against passers.py: engine plan 1.6 mo / 83 % / 61 % / $2,651 (passers $2,655).

### A — classifiers, 2020-26 out of sample (fit 2011-19)
- K1 TREND (logit): AUC 0.517 (fit 0.566) — FAILS the 0.55 bar. Trend-day rate by class RANGE/MID/TREND 45.6 / 48.9 / 51.8 %
  (base 50.4 %). Frozen cuts put 62 % of 2020-26 days in TREND (VIX carries the largest weight and VIX ran higher after 2019).
- K2 LOUD (ridge): R² 0.204, AUC(loud) 0.704 — works for RANGE SIZE: rest-of-day range 0.76 / 0.93 / 1.13 ATR — but trend-day
  rate 50.9 / 50.2 / 50.3 %: a loud forecast is not a trend forecast. Direction-ness after 09:45 is not forecastable from these.

### A — policies (2020-26 starts; blow-up = eval fails / (fails + passes))
| policy | median | ≤2 mo | ≤3 mo | blow-up | net/yr |
|---|---|---|---|---|---|
| PLAN (engine) | 1.6 | 63 % | 83 % | 61 % | $2,651 |
| REPLICA (C4 P4 W4, G2) | 1.8 | 58 % | 80 % | 65 % | $2,269 |
| E1 K1 / K2 | 2.0 / 1.8 | 51 / 56 % | 72 / 76 % | 62 / 66 % | $1,949 / $2,099 |
| E2 K1 / K2 | 2.0 / 1.8 | 51 / 56 % | 72 / 77 % | 64 / 67 % | $1,901 / $2,158 |
| E3 K1 / K2 | 2.0 / 1.9 | 51 / 55 % | 73 / 74 % | 64 / 67 % | $1,951 / $2,002 |
| E4 K1 / K2 | 1.8 / 2.0 | 57 / 52 % | 80 / 73 % | 68 / 71 % | $1,919 / $2,163 |
| E5 K1 / K2 | 1.9 / 1.9 | 54 / 56 % | 75 / 79 % | 65 / 65 % | $2,396 / $2,422 |
| F1 K1 / K2 | 4.0 / 3.3 | 22 / 25 % | 38 / 44 % | 63 / 61 % | $2,099 / $1,908 |
| F2 K1 / K2 | 2.6 / 2.8 | 36 / 34 % | 58 / 55 % | 66 / 63 % | $2,355 / $1,824 |
| F3 K1 / K2 | 4.0 / 3.5 | 20 / 25 % | 36 / 43 % | 57 / 65 % | $1,916 / $1,957 |
| F4 K1 / K2 | 2.7 / 2.7 | 38 / 32 % | 56 / 57 % | 68 / 61 % | $1,295 / $1,595 |
| control E1 K2 shuffled (50) | 1.96 ± 0.12 | 52 % | 73 % | 65 % | $2,050 |
| control F4 K2 shuffled (50) | 2.94 ± 0.29 | 31 % | 52 % | 65 % | $1,789 |

NO policy passes: none beats the replica on median AND ≤ 3-month share. E1 K2 beats its shuffled control (1.8 vs 1.96 mo) but
only reaches the replica. Funded-side switches (F1-F4) are all clearly slower — the 3R cascade and gap-retest resizing break
the funded payout cycle. The switch is a NO.

### B — accounts bought the same day (research replica as account A, Tradeify opposite-position rule enforced)
| portfolio | median | ≤2 mo | ≤3 mo | blow-up | fees/yr | net/yr |
|---|---|---|---|---|---|---|
| M0 one account | 1.8 | 58 % | 80 % | 65 % | $1,195 | $2,269 |
| M1 two identical | 1.8 | 58 % | 80 % | 65 % | $2,390 | $4,538 |
| M7 three identical | 1.8 | 58 % | 80 % | 65 % | $3,585 | $6,807 |
| M2 + cascade-only | 1.7 | 61 % | 84 % | 64 % | $2,308 | $4,475 |
| M3 + gap-retest-only | 1.7 | 60 % | 82 % | 66 % | $2,093 | $3,067 |
| M4 + pair-only | 1.7 | 60 % | 82 % | 63 % | $1,715 | $3,309 |
| M5 + weak-day-only | 1.8 | 57 % | 81 % | 63 % | $1,646 | $2,163 |
| M6 + cascade-only + gap-retest-only | 1.6 | 62 % | 85 % | 65 % | $3,206 | $5,274 |
| M8 plan + plan 10 sessions later | 1.7 | 60 % | 82 % | 65 % | $2,339 | $4,379 |
Engine plan as A (no conflict check, engine exit times unknown): ×1 1.6 / 63 % / 83 % / $2,651; ×2 identical 1.6 / 63 % / 83 % /
$5,302; + cascade-only 1.5 / 67 % / 88 % / $4,931; + cascade-only + gap-retest-only 1.4 / 69 % / 89 % / $5,719.
The opposite-position rule binds rarely (weak-day long vs a gap-retest short: 41 days in 2020-26) and costs 0-3 points.

Identical accounts give identical outcomes (no gain in time to first payout, net and fees scale). A different-setup second
account lifts P(paid ≤ 2 mo) by 2-4 points and cuts the median ~0.1 mo, but earns LESS per year than a second identical account
($4,475 vs $4,538; engine $4,931 vs $5,302). Pass bar (beat M1 on ≤ 2 mo AND net/yr): NOT met — NO.
