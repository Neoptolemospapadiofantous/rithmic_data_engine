# Value migration as a pre-open bias, and "calm then volatile" as a reason to cut risk (pre-registered 2026-12-14, before any run)

Founder 2026-12-14: three Instagram reels ("read this" → "re evaluate" → "and re test"). Only the captions could be read.
- flashdashtrades: set the NQ bias BEFORE the open from direction (today's volume-profile value against yesterday's) and location
  (value-area highs / lows, gamma strikes).
- iamskewed: volatility clusters; long calm periods make traders add leverage; cut risk when volatility starts clustering.
- kornfinancial: "orderflow and options flow is simple" — no rule in the caption, nothing to test.

## Already on record (not re-run here)
Value area as a TRIGGER (2026-11-01): break of VAH / VAL −2.59 pts a trade, the 80 % rule +0.65, both FAIL. Flags on levels incl. value
areas (2026-11-25): 0 of 55. Thin / double profiles (2026-11-24): 0 of 16. Dealer gamma from quarterly NQ options (2026-11-28): 0 of 12;
weekly-options gamma has only a forward record from 2026-11 (data/regime_forward). Flags after a LOW-volatility day earn less a trade
(2026-11-11), inverse-volatility sizing fails, vol-managed sizing of book C a small pass (2026-11-12).
NOT on record: the value MIGRATION read (where the overnight session built value against yesterday's value) as a direction for the day
or for the flags; a "calm, then volatility returns" state on the flags.

## Data
`edge_lab_live/cache/NQ.csv` (1-minute, ET wall-clock epochs, volume), sessions and ATR14 as in `2026-12-10_flag_day_leads`.
Volume profile: each bar's volume spread evenly over its low-to-high range in bins of max(0.25, 0.00005 × price); POC = the busiest bin;
value area = bins added from the POC toward the larger neighbour until 70 % of the volume. Yesterday = the prior session 09:30–15:59.
Overnight = 18:00 of the evening before → 09:29.
Flags: `edge_lab_live/flags_abkcfg_trades.csv`, entry before 11:00, stop ≤ 40 pts, from 2011-07; R = (gross − 0.25) / stop distance.
Periods: index reads P1 2010-07 → 2018, P2 2019 → 2024, P3 2025 → 2026. Flag reads P1 → 2019, P2 2020 → 2026, L2 2024-11-06 →.

## Reads
Index, direction D known at 09:30, trade = 09:30 open → exit, net of 0.25 pt:
- B1 strict: overnight POC above yesterday's value-area high → long, below the low → short, inside → no trade. Exits 11:00 and 16:00.
- B2 loose: overnight value-area midpoint above / below yesterday's → long / short. Exits 11:00 and 16:00.
Flags, kept vs rest:
- F1 the flag's side = B1 (only days B1 has a side). F2 the flag's side = B2.
- V1 yesterday's realised volatility (root of summed squared 1-minute log returns 09:30–15:59) in the top third of the prior 250 sessions.
- V2 calm then volatile: the median of the prior 20 sessions' volatility is in the bottom third of the prior 250 sessions' values AND
  yesterday's volatility ≥ 1.5 × that median.

## Verdict (8 judged cells; Bonferroni × 8 on the first-period p)
Index cell PASS: mean net > 0 in P1, P2 and P3; random-direction p (20,000 sign draws, seed 20261214) × 8 ≤ 0.05 in P1 and ≤ 0.10 in P2;
AND on the same days it earns more than the opening-gap side (pooled P1 + P2), else it is the known gap effect.
Flag cell F1 / F2 PASS (the bias helps): ≥ 30 kept and rest in P1 and P2, kept > rest in P1, P2 and L2, random-drop p × 8 ≤ 0.05 in P1,
≤ 0.10 in P2. V1 the same with "kept > rest" (replication of 2026-11-11). V2 PASS (the reel's claim): kept < rest in P1, P2 and L2 with
the same p rules.
Program verdict: PASS when at least one cell passes. A pass is a candidate for a forward record and an account-level test; no rule changes.

Program research/programs/value_bias_calm_vol.py → out/value_bias_calm_vol.txt. One run.
