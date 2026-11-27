# NQ options open interest: walls, dealer gamma, positioning (pre-registered 2026-11-10)

Founder: "test all". Program: research/programs/nq_options_oi.py (+ a one-pass extract nq_options_extract.py) → out/nq_options_oi.txt.
Written BEFORE the option statistics file existed on disk (the batch job was still processing at Databento). Seen so far: the option
DEFINITION files' header and two rows. Never edited after; dated addenda only. Allowed before the run: headers, first rows, row counts,
and the coverage table of step 0.

## Data
Databento GLBX.MDP3, parent NQ.OPT, 2010-06 → 2026-11: `statistics` (stat_type 9 = open interest in `quantity`, stat_type 3 = settlement
price) and `definition` (instrument_class C / P, strike_price, expiration, underlying), in
/media/theone/381C48C51C48803C/databento_20261110/{nq_opt_stats,nq_opt_defs}/. Futures settlement: nq_fut_stats (stat_type 3); where it is
missing, the front-month cache's 15:59 close. Prices: cache_filled/NQ.csv (calendar-roll front month). Cost $5 per NQ contract = 0.25 pt.

## What is known at 09:00 ET of session D (nothing later is used)
Per option: its latest open-interest record and latest settlement record received before 09:00 ET of D (older than 5 calendar days = dropped).
Option set of D: options whose underlying future is the calendar front month of D (nearest quarterly third Friday ≥ D) and whose
expiration is after 09:30 of D and within 35 calendar days. F = the settlement of that future from the same publication (fallback: prior
session's 15:59 close). ATR = mean RTH high − low of the prior 14 sessions. Sessions with < 350 RTH bars dropped; sessions where the
option set has < 20 contracts with open interest > 0 are "no data" and dropped everywhere.
Implied volatility: Black-76, rate 0, from the settlement price, time = calendar days to expiration / 365; options with settlement below
intrinsic + 0.25, or no solution in [1 %, 300 %], take the same expiry's nearest valid strike's volatility. Gamma from the same model.

## Step 0 (description)
Per year: sessions with data, median number of contracts with open interest in the set, median total open interest, share of sessions
where the open-interest records are fresh (received in the 24 h before 09:00).

## Periods
FIT = first year whose sessions-with-data share ≥ 80 % → 2018-12-31; JUDGE = 2019-01-01 → 2026-11; 2025-26 shown separately.

## Part W — walls as levels
Call wall K_c = the strike with the largest call open interest among strikes in (F, F + 1.5 ATR]; put wall K_p = the largest put open
interest among strikes in [F − 1.5 ATR, F). (Ties → nearest to F.)
Event: the first RTH minute (09:30-15:30) whose high ≥ K_c, on days with the 09:30 open < K_c − 0.05 ATR → SHORT at K_c; mirrored for the
put wall (low ≤ K_p, open > K_p + 0.05 ATR → LONG at K_p). Exit at the 15:55 close; no stop; at most one event per wall per day.
Hypothesis: the wall holds → the fade is positive.
Control: the same rule on a random OTHER listed strike of the same side and range that is not among that side's three largest open
interests, 500 runs (keeps the day, the side, the round-number nature of strikes).
PASS: pooled net bp per trade > 0 in FIT, JUDGE and 2025-26; t ≥ 3 in FIT; above the control's 95th percentile in FIT and above its median
in JUDGE. Also reported (no PASS): each side alone; touch rate of walls vs control strikes; the same with a 0.5 ATR stop.

## Part G — dealer-gamma sign
NET = (Σ call gamma × OI − Σ put gamma × OI) / (Σ call gamma × OI + Σ put gamma × OI) over the option set, in [−1, 1]
(the usual assumption: dealers are long calls and short puts; + = dealers long gamma).
- G1 volatility: y = log realised volatility of D (1-minute log returns 09:30 → 15:59). Baseline HAR (y of D−1, mean of D−5…D−1, of
  D−22…D−1). Add NET. Hypothesis: coefficient < 0. Fit on FIT, frozen, judged on JUDGE.
  PASS: out-of-sample R² gain ≥ 0.01, squared-error difference t ≥ 2.5 (Newey-West 5 lags), coefficient < 0 in FIT and in a JUDGE refit.
- G2 intraday character: M = sign(09:30 open → 10:30 close) × return (10:30 close → 15:55 close), bp. Terciles of NET cut on FIT.
  Hypothesis: M is higher in the bottom tercile (dealers short gamma → momentum) than in the top tercile (→ reversal).
  PASS: bottom − top > 0 in FIT and JUDGE with t ≥ 2.5 in JUDGE (Welch), AND the trade "follow the first hour on bottom-tercile days"
  is net > 0 after cost in FIT, JUDGE and 2025-26.

## Part P — positioning
PUTSH = put open interest / (put + call open interest) over ALL listed NQ options of the front future (no 35-day limit).
dP = PUTSH_D − PUTSH_{D−1}; z = dP / root-mean-square of dP over the prior 60 sessions. Sessions within 5 sessions after any monthly
third Friday are dropped (expiry removes open interest; that is not positioning).
- P1 (contrarian, the usual sentiment claim): z ≥ +1 (puts were added) → LONG the 09:30 open → 15:55 close; z ≤ −1 → SHORT.
  PASS: net bp per trade > 0 in FIT, JUDGE and 2025-26; t ≥ 3 in FIT; above the 95th percentile of a control with z shuffled inside each
  calendar year (1,000 runs) in FIT and above its median in JUDGE.
- P2 (description, no PASS): SKEW = implied volatility of the put nearest −0.25 delta − the call nearest +0.25 delta, for the expiry
  nearest 30 days; correlation of SKEW's level and 1-day change with D's open → close return and with D's realised volatility.

## Controls against look-ahead
Everything on the right-hand side is received before 09:00 ET of D; every outcome starts at 09:30 of D or later. Wall strikes are fixed
before the open. Tercile cuts and regressions are fixed on FIT. A result with t > 10 means a bug. Total cells with a PASS line: W, G1, G2,
P1 = 4; a lone pass at t < 3.5 is "candidate, needs forward data".

## Addendum 2026-11-11 (before the option statistics file exists on disk; nothing computed)
G3 — the published form of the gamma effect (Baltussen, Da, Lammers, Martens: negative dealer gamma → the last half hour continues the
day): M3 = sign(09:30 open → 15:30 close) × return (15:30 close → 15:55 close), bp. Same NET terciles as G2 (cut on FIT).
PASS: bottom − top > 0 in FIT and JUDGE with Welch t ≥ 2.5 in JUDGE, AND "follow the day at 15:30 on bottom-tercile days" net > 0 after
$5 in FIT, JUDGE and 2025-26. Total cells with a PASS line becomes 5.

## Result 2026-11-11 (after the run; rules unchanged)
0/5 PASS (W, G1, G2, G3, P1 all FAIL) — research/README.md row "NQ OPTIONS OPEN INTEREST". Step 0 shows sessions-with-data 37 % from
2017: the NQ.OPT parent holds only quarterly expiries after 2016, so the 35-day set exists only before quarterly expiry. A rerun with the
serial/weekly option parents would be a new download and a new pre-registration.
