# Seven day and entry reads on the live 1-minute flag rule (pre-registered 2026-12-10, before any run of the program)

Founder 2026-12-10: "test combinations of gaps and other macro filters", "but momentum day", "what about increasing rates",
"I want to utilize these if they give us an edge".

## Known before the run — this is NOT unseen data
On 2026-12-10, in the session, about 60 kept-vs-rest reads were looked at on the stored flag list by hand (28 single day filters, 378
pairs of them, 10 momentum reads, 20 rate / credit / dollar reads), without a registered bar, on the splits 2011-18 / 2019-24 / 2025-26.
The seven reads below were picked from those because they looked steady. So every period here has been seen; a pass is a CANDIDATE for a
forward record and an account-level test, never a finding.

Registered record on the same question: 2026-11-26 macro regimes on FLAGS — 10-year yield, curve, dollar, real yield, net liquidity,
VIX: FAIL; credit spread wider over 5 sessions: P1 +0.684 vs +0.137 R (p 0.004, Holm 0.06), P2 +0.478 vs +0.482 — FAIL. 2026-12-08 calm +
EMA: straight 30-minute path pooled +0.43 R (p 0.013), fails Holm. 2026-11-10 skip filter (gap size, prior VIX, 1st vs 2nd flag …): FAIL
0 of 10. 2026-11-27: seven at-entry straightness measures FAIL 0 of 14. 2026-12-06: small gap AND not expiry week PASSED at the account
level and is live. Expected from that record: FAIL for most reads.

## Data
Flags: `edge_lab_live/flags_abkcfg_trades.csv` (the deployed rule's list, refreshed nightly), restricted to what the live rule can take:
entry minute before 11:00 ET, stop distance ≤ 40 points, date ≥ 2011-07-01. R = (gross points − 0.25) / stop distance.
Prices: `edge_lab_live/cache/NQ.csv` (ET wall-clock epochs). A session = a day with ≥ 350 one-minute bars 09:30–15:59 starting at 09:30.
ATR14 = mean 09:30–16:00 range of the prior 14 sessions (the edge_lab definition; reset after a hole > 7 days).
Macro: `data/regime/fred_20261126/` (BAA10Y, DGS2), last observation dated BEFORE the session. 10:00 signal:
`edge_lab_live/reports/hold_m1_1000.wf_trades.csv` (date, dir).
Periods: P1 2011-07 → 2019, P2 2020 → 2026, L2 2024-11-06 →.

## Reads (kept = the condition holds, vs the rest)
- G1 the opening gap has the direction of yesterday's 16:00-to-16:00 change.
- G2 the opening gap is 0.15 to 0.40 ATR14.
- G3 the Baa − 10-year spread is wider than 20 observations before (neighbour of the failed 5-session read).
- G4 the 2-year yield is lower than 20 observations before.
- G5 at the entry: the one-minute closes of the 30 minutes before the entry minute (from 09:30 at the earliest, at least 10 closes) have
  net ÷ path ≥ 0.30 in the flag's direction (neighbour of the 2026-12-08 read).
- G6 the 10:00 momentum signal fired that day on the flag's side. Only flags entered from 10:00; the rest = flags from 10:00 on the
  other days (a class known at 10:00 is compared only with entries after 10:00).
- G7 yesterday's close is below the mean of the prior 50 session closes.
Hypothesis for each: kept earns MORE R per flag than the rest.

## Verdict per read — CANDIDATE needs all four, else FAIL
1. ≥ 30 kept and ≥ 30 rest flags in P1 and in P2.
2. kept − rest > 0 in P1, in P2 and in L2.
3. P1 two-sided random-drop p (20,000 draws, seed 20261210) × 60 ≤ 0.05 — Bonferroni over the about 60 reads of the day, because these
   seven were chosen from them.
4. P2 the same test, p ≤ 0.10.
Program verdict: PASS when at least one read is a candidate, else FAIL.

## What a candidate earns
A dry arm next to the live rule and the account-level test of 2026-12-06 (evaluation pass rate against the live rule; skipping the rest
AND double size on kept days, because on this account more flags have beaten better flags). No change to the live rule from this run.

## Printed without a verdict
Each read's kept share of flags; the same reads on the flags the live day filter keeps (small gap, no Fed day, no expiry week).

Program research/programs/flag_day_leads.py → out/flag_day_leads.txt. One run.
