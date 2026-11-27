# 2026-11-06 — Treat shorts differently: smaller size on shorts (written before the run)

Founder: "so short opportunities should be handled accordingly" (after: index drift is up; buying dips relies on it). Shorts are weaker
but positive in every era (2026-11-06_flag_battery7.md V1: flags LONG +0.29 / +0.52 / +0.43 R, SHORT +0.21 / +0.30 / +0.24), so dropping
them already failed. Tested here: SIZE. Read-only; research/programs/short_handling.py.
Flags (arm D, out/flag_battery2/base_feat.csv, $ at today's ATR, risk-sized): S0 long $130 / short $130 (now) · S1 short $65 · S2 short
$0 (longs only, for reference) · S3 long $195 / short $65 (same average risk, tilted).
Cascade (so_cascade__full, 1 MNQ funded model): C0 both 1 MNQ (now) · C1 shorts skipped (cascade cannot trade ½ MNQ).
Descriptive first: R / $ per trade by side and era for both strategies.
Accounts: flags in the Lucid Flex lineup (M · M · C · F) and the cascade on the Lucid Pro funded past-buffer model
(funded_after_buffer.py rules). Adopted as a paper candidate only if, at 50 % edge, P(never paid) (lineup) / P(blown) (funded) is
≥ 3 points lower than now in BOTH 2019-24 and 2025-26, payouts not lower, and the zero-edge rows do not show the same gain.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/short_handling.py → out/short_handling.txt). **FAIL — leave shorts as they are.**
Descriptive, $ per trade at today's ATR, long / short: flags +34 / +25 (2010-18), +61 / +30 (2019-22), +54 / +22 (2023-26); cascade
1 MNQ −1 / −6, +35 / +13, −1 / +42 — in 2023-26 the cascade's SHORTS carried it, its longs were flat.
Flags in M · M · C · F, 50 % edge, never paid 2019-24 / 2025-26: now 6 / 27 %, short $65 8 / 27, longs only 9 / 27, long $195 / short $65
7 / 27 — none lower.
Cascade funded (Lucid Pro past buffer), 50 % edge, longs only vs now: blown 5 vs 14 % (2019-24), 2 vs 16 % (2025-26), but ≥ 1 payout
49 vs 59 %, 33 vs 64 %, median cash $0 vs $887 / $1,049 — and at ZERO edge longs-only also cuts blow-outs (32 → 11 %, 34 → 0 %): fewer
trades, not a better side.
