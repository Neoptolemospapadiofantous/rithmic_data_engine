# 2026-11-09 — Flags outside NY 09:30-11:30 with quick exits (written before the run)

Founder: "what about only going full R on new york and everywhere else we go 0.5 R or trail".
NY 09:30-11:30 gap side keeps arm F's exit (measured move) — unchanged. Every other window of 2026-11-09_flag_sessions.md (Asia open
18:00, China/HK 21:30, London 03:00-04:00, London 03:00-05:00, NY pre-market 07:00, NY 08:30, NY midday 11:30-15:00, NY last hour
15:00-15:50), gap side and both sides, same replay set-up, with 5 exits instead of the measured move:
  target 0.5 R · target 0.75 R · target 1 R (wick stop, EXIT_TGT=rk) · trail 0.5 R from the entry, no target · trail 1 R from the entry,
  no target (TRAIL_R, 2026-11-09_flag_volume_rtrail.md).
R = (pts − cost) ÷ risk at 0.25 pt; stress 1.0 pt (overnight fills are worse than RTH; at a 0.5 R target the cost is a large share).
PASS for a window × side × exit (all): R/flag > 0 in 2010-19 and 2020-26; 2020-26 t ≥ 3.0 (80 looks); 2020-26 > 0 at 1.0 pt; ES R/flag
> 0 in both periods. A passing cell would then be tested as an ADD to arm F (combined daily P&L, drawdown) — not before.
Prior: close targets on NY flags were ≤ 0 (2026-11-08 win-rate grid) and every R trail lost to the measured move (this morning).

## Result (2026-11-09, programs/flag_sessions_quick_exit.py → out/flag_sessions_quick_exit.txt) — FAIL, 0 of 80 cells
Close targets lose in every window, both periods, both markets: 0.5 R wins 58-65 % but nets −0.10…−0.31 R (at 62 % wins a 0.5 R target is
0.62 × 0.5 − 0.38 × 1 = −0.07 R before cost); 0.75 R and 1 R are less negative, never positive.
The 0.5 R trail is the only exit positive in 2020-26 almost everywhere (+0.07…+0.16 R overnight, +0.11 pre-market, +0.30…+0.38 at
08:30) but negative in 2010-19 outside 08:30, and negative at 1.0 pt and on ES in every overnight window — a ~0.1 R gross edge that the
real overnight cost removes. NY 08:30-09:25: trail 0.5 / 1 R +0.08…+0.16 R 2010-19 (t ≤ 1.5) and +0.30…+0.38 R 2020-26, ES ≈ 0 — the
same lead as the measured move there, not better; it fails the 2010-19 and ES bars.
Reading: outside NY 09:30-11:30 there is no exit that turns these flags into an edge; "full R in NY, small R elsewhere" adds losing
trades. The book stays arm F only (NY 09:30-11:30 gap side, measured move). NY 08:30 stays a forward-only lead.

## Correction (2026-11-09, founder: "cost is 5 usd per contract")
The pass bars above wrongly used a 1.0-pt NQ stress and charged ES 0.25 pt. At the real cost ($5 = NQ 0.25 pt, ES 0.10 pt):
0.5 R trail, both sides, NQ 2020-26 is positive in EVERY window and every year 2020-26 in Asia open / China-HK / London open /
pre-market / 08:30 (1 NQ $/trade +9…+46, +$2.9k…+$13.9k/yr; still positive with 1 tick slippage on every stop exit). 2010-19 is ≤ 0
except Asia open (+0.04 R) and 08:30 (+0.08 R) — stops were 1-1.5 pts then, so $5 was 17-25 % of the risk. ES at 0.10 pt: 08:30 positive
2020-26, every other window ≈ 0 to negative. Status: candidate for a forward paper test, not a pass of the both-periods bar.
