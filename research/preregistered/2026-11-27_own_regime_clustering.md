# Is there a regime at all? The trades' own clustering, and two slow market states (pre-registered 2026-11-27, before any run)

Founder 2026-11-27: "we want regime filters" · "we want to find 'that' edge" — after ~180 daily regime reads failed today.
Different question from all of them: instead of guessing which outside variable marks a regime, ask whether the trades' OWN results come in
runs. If they do, a regime exists and the trade's recent record is its simplest filter; if they do not, no regime filter can exist at
this horizon. Plus two SLOW market states (20-session averages — every regime tested so far was a one-day reading).
Nothing here has been computed before this file.

## Lists
FLAGS, HOLD, CASC, GAPR (R = (gross − 0.25) / stop) and WEAK (ATR units), as in today's other files.

## Reads (kept vs rest; everything known before the trade)
- **O20 / O50** — own record: kept = the mean R of the list's previous 20 / 50 trades (completed on earlier days) is above zero.
- **E20** — trending market: the 20-session mean of NQ's |close − open| ÷ (high − low) for 09:30-16:00, ending the prior session, is above its
  252-session median.
- **X20** — expanding volatility: the 20-session mean true range ending the prior session is above the 60-session mean.
4 reads × 5 lists = 20.

## Verdict per read — candidate needs all, else FAIL (rules of 2026-11-26_cloud_plan_new_parts)
1. ≥ 30 kept and ≥ 30 rest trades in P1 (→ 2019) and P2 (2020 →). 2. kept − rest has the same sign in P1, P2 and L2 (2024-11-06 →).
3. P1 two-sided random-drop p (3,000 draws, seed 20261127) ≤ 0.05 after Holm over the list's 4 reads. 4. P2 p ≤ 0.10.

## Printed without a verdict — "is there any clustering"
Per list: lag-1 autocorrelation of MONTHLY summed R with a shuffle p (5,000 shuffles of the months), and the same for the four-leg book's
monthly dollars at 1 micro a leg; the share of the book's 2020-26 profit made in its best 6 months.

Program research/programs/own_regime_clustering.py → out/own_regime_clustering.txt. One run.
