# Higher-timeframe bias confirmation on the current trades (pre-registered 2026-11-27, before any run)

Founder 2026-11-27, after the final plan: "can we test with higher timeframe bias confirmation as well?"
Expected from the ledger: FAIL — daily-trend filters, the 200-day read and "flags with the trend" were closed before on older lists.
This run repeats the idea on today's lists with six fixed biases, including the two intraday-higher timeframes (60-minute, 4-hour) not tried.

## Biases (each is +1 up / −1 down; all known at or before 09:30 ET of the trade's day — every trade enters at 09:30 or later)
From NQ 1-minute bars (hole-filled cache, ET clock, all hours):
- **D20 / D50 / D200** — the prior session's 16:00 close above / below the average of the last 20 / 50 / 200 session closes (that close included).
- **W5** — the prior close above / below the close five sessions earlier.
- **H1** — the 09:30 open above / below the 20-bar EMA of 60-minute closes, using only 60-minute bars completed before 09:30.
- **H4** — the same with 240-minute bars (20-bar EMA, bars completed before 09:30).
- **STACK** — D50, H4 and H1 all point the same way (days when they do not are "rest" for longs and shorts alike).

## Lists and reads
HOLD (hold_m1_1000), CASC (so_cascade__full), FLAGS (deployed arm F), GAPR (gap_or_retest__full): kept = the trade's side agrees with the bias.
WEAK (weak_day_long__full, long only, result in ATR): kept = the bias is up. 7 biases × 5 lists = 35 reads.
R = (gross points − 0.25) / stop distance. Periods P1 → 2019-12-31, P2 2020-01-01 →, L2 2024-11-06 →.

## Verdict per read — candidate needs all, else FAIL (the rules of 2026-11-26_cloud_plan_new_parts)
1. ≥ 30 kept and ≥ 30 rest trades in P1 and in P2.
2. kept − rest has the same sign in P1, P2 and L2.
3. P1 two-sided random-drop p (3,000 draws, seed 20261127) ≤ 0.05 after Holm over the list's 7 reads.
4. P2 same test, p ≤ 0.10.
A candidate against the bias (kept − rest negative everywhere) is reported as such. Forward only; no rule change from this run.

Program research/programs/htf_bias_confirmation.py → out/htf_bias_confirmation.txt. One run (SMOKE=1: counts only).
