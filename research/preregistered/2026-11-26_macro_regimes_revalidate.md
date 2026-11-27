# Daily macro regimes on the current trades — re-validation + the three untested series (pre-registered 2026-11-26, before any run)

Founder, after the macro status table: "revalidate and try to fill the test gap".

Two things in one run, on the hole-filled data and today's trade lists:
- RE-VALIDATE the daily macro regimes the ledger closed earlier on older lists / the cache with the 2026 hole (VIX level and change,
  10-year yield, curve, dollar, VVIX, SKEW).
- FILL THE GAP: 10-year real yield, net liquidity, credit spread — never tested here.
Expected result from the ledger: FAIL everywhere except VIX ≥ 20 on the weak-day long (already part of that rule's story).

## Data
Downloaded 2026-11-26 from FRED (public CSV, data/regime/fred_20261126/): DFII10 (10-year TIPS yield), WALCL (Fed balance sheet,
weekly Wed), WTREGEN (Treasury general account, weekly), RRPONTSYD (overnight reverse repo), BAA10Y (Moody's Baa − 10-year, daily),
DGS10, DGS2, DTWEXBGS. Cboe VIX; VVIX / SKEW from the hole-filled cache's macro.csv.
Credit: FRED now carries only 3 years of the ICE high-yield spread (BAMLH0A0HYM2, from 2023-11), so the test uses BAA10Y; over
those 3 years its 5-day change correlates +0.70 with the high-yield spread's (levels only +0.40 → no level read). A proxy, stated as such.
Trade lists, results unchanged: HOLD (10:00 momentum hold), CASC (so_cascade), FLAGS (deployed arm F), WEAK (weak_day_long walk-forward).
R = (gross points − 0.25) / stop distance. Periods P1 2010-19, P2 2020-26, L2 2024-11-06 →.

## Timing (no look-ahead)
Every regime uses observations dated BEFORE the trading day. Weekly Fed series are usable from 2 calendar days after their
Wednesday date (H.4.1 comes out Thursday afternoon). Changes are over the series' own observations.

## Regimes (kept = the regime is on, vs the rest of the list)
Re-validation: R1 VIX ≥ 20 · R2 VIX rose on the day before · R3 10-year yield up over 20 sessions · R4 curve steeper over 20
sessions (10y − 2y) · R5 dollar up over 20 sessions · R6 VVIX above its 1-year median · R7 SKEW above its 1-year median.
New: N1 real yield up over 20 sessions · N2 real yield up on the day before · N3 net liquidity (WALCL − WTREGEN − reverse repo)
up over 4 weeks · N4 credit spread wider over 5 sessions.
Signed (HOLD, CASC, FLAGS; kept = the trade's side agrees with the macro bias, long when …): S3 10-year yield falling · S5 dollar
falling · SN1 real yield falling · SN3 liquidity rising · SN4 credit tightening.
59 reads: 11 × 4 lists + 5 × 3 lists.

## Verdict per read — candidate needs all, else FAIL (same rules as 2026-11-26_cloud_plan_new_parts)
1. ≥ 30 kept and ≥ 30 rest trades in P1 and in P2.
2. kept − rest has the same sign in P1, P2 and L2.
3. P1 two-sided random-drop p (3,000 draws, seed 20261126) ≤ 0.05 after Holm over the list's reads.
4. P2 same test, p ≤ 0.10.
Forward only; no rule change from this run.

## Printed without a verdict
NQ's own day by regime (the "daily bias" form): RTH 09:30 → 15:55 and prior 15:55 → 15:55 returns in ATR, mean and t, P1 / P2, for
the four new regimes and R3 / R5.

Program research/programs/macro_regimes_revalidate.py → out/macro_regimes_revalidate.txt. One run (SMOKE=1: counts only). No rule changes after.

## Amendment 1 (2026-11-26, after the SMOKE counts, before any result)
The weak-day long list has no stop (stop_pts = 0), so the R formula dropped every trade. For that list the result is
(gross points − 0.25) / ATR14 of the day, as the list records it. Nothing else changed; no result had been printed.
