# Short-term bias + target system (2026-11-09)

Founder: "follow price instead of a flag strategy … create a system to identify short term bias and target".
Program: `research/programs/bias_target.py` (read-only). Written BEFORE any result.

## Question
At fixed moments of the NY session, can a model fed only what is known at that moment give
(a) a calibrated probability that NQ is higher H minutes later (the BIAS), and
(b) a price the move in that direction reaches with a stated probability (the TARGET),
well enough to trade?

## Data
NQ 1-minute bars (edge_lab cache, ET wall clock) 2010-07 → 2026-11, ES the same for one feature. Days with < 300 RTH bars skipped
(quarterly-expiry gap in NQ.c.0). Decision points every 15 min, 09:45 → 15:00 ET (22 a day). Price P = close of the last closed bar.
Horizons H: 30 min, 60 min, to the close (15:55).

## Features (all known at the decision minute; points ÷ prior-session ATR14 of RTH true range)
move since 09:30 open, move last 15 / 60 min, distance to RTH VWAP, VWAP slope (30 min), gap (open − prior close), path efficiency
since the open, position in the day's range so far, distance to prior-day high / low, to overnight high / low, minute of day,
cumulative volume vs the same minute's 20-day average, ES move since open minus NQ move since open (both ÷ own ATR).

## Models (settings fixed here, no tuning)
- Bias: HistGradientBoostingClassifier (200 iters, lr 0.05, 15 leaves, min 200 per leaf, l2 1.0) and a standardized logistic
  regression. Label = sign of the H-minute move.
- Target: HistGradientBoostingRegressor, quantile loss q = 0.5, on the favourable excursion (max high − P for up, P − min low for
  down) within H, in ATR. Target for a long bias = P + predicted up-excursion; short = P − predicted down-excursion.
- Walk-forward: train on every year before Y, test Y, Y = 2015 … 2026. Reported in two periods: 2015-19 and 2020-26.
- Baselines: momentum since open (sign), VWAP side (sign), time-of-day median excursion (naive target).
- Leakage check: the same classifier trained on day-shuffled labels must score AUC ≈ 0.50.

## Trading check (the bottom line)
A signal = the test-year probability beyond the training fit's 90th percentile of |p − 0.5| (threshold from training predictions).
Enter at P in the bias direction, target = model target, stop at the same distance (1:1), exit at H if neither (same bar both
touched → stop). One position at a time. Cost 1.0 pt a round trip (also shown at 0.25). R = (pts − cost) / stop distance.
Control: the same entries, target and stop with a random direction.

## PASS (per horizon; all four needed)
- B1 out-of-sample AUC ≥ 0.53 in both periods AND ≥ 0.01 above the momentum-since-open baseline in both.
- B2 top confidence decile: realised up-rate within 3 pp of the mean predicted probability, both periods.
- B3 target: realised hit rate of the q50 target within 45–55 % in both periods, pinball loss ≤ the naive time-of-day target in both.
- B4 trading check ≥ +0.10 R at 1.0 pt cost in both periods, t ≥ 2 in 2020-26, above the random-direction control in both.

Prior (from earlier work): direction beyond momentum-since-open / gap side has been unpredictable (flag accuracy model AUC 0.45-0.53,
5/10-min ROC nothing). Expect B1 to be the hard gate. A FAIL still leaves the target half (B3) usable as a calibrated "how far" read.

## Result (2026-11-09) — FAIL on all three horizons
First run had a look-ahead bug (09:45 "15-min move" read `c[:, -1]` = that day's 15:59 close → fake +0.5 R, t 25-31 to-close).
Fixed (`mv15` falls back to the 09:30 open at k = 15) and re-run; numbers below are the fixed run (out/bias_target.txt).

| H | period | AUC model | AUC momentum-since-open | top decile pred → real | target hit (q50) | trading R @1pt | random |
|---|---|---|---|---|---|---|---|
| 30m | 2015-19 | 0.512 | 0.500 | 0.58 → 0.53 | 48 % | −0.12 | −0.15 |
| 30m | 2020-26 | 0.514 | 0.523 | 0.57 → 0.54 | 48 % | −0.01 | −0.06 |
| 60m | 2015-19 | 0.515 | 0.505 | 0.63 → 0.55 | 47 % | −0.07 | −0.12 |
| 60m | 2020-26 | 0.514 | 0.533 | 0.61 → 0.56 | 48 % | +0.04 (t 1.6) | −0.01 |
| close | 2015-19 | 0.496 | 0.510 | 0.72 → 0.55 | 44 % | −0.01 | −0.06 |
| close | 2020-26 | 0.506 | 0.551 | 0.68 → 0.60 | 46 % | +0.06 (t 1.7) | −0.02 |

- B1: the 15-feature model never beats plain "move since the 09:30 open"; in 2020-26 it is WORSE than it. B2: overconfident.
- B3 (target) passes at 30/60 min: the q50 excursion is reached 47-48 % of the time and beats the time-of-day median — a usable
  calibrated "how far" read, not a direction. To-close targets fail (44-46 %).
- Only directional information found: move since the open (2020-26 only, AUC 0.52-0.55; ≈ 0.50 in 2015-19) and gap side.
Conclusion: no learnable short-term bias beyond momentum since open + gap side; do not build a bias model live.
