# Survivor + one new filter — five combinations (pre-registered 2026-11-12, before any run)

Founder 2026-11-12: "there has to be a combination of things that have some sort of edge" → "write them up and run them".
Each combination = one surviving edge (false-discovery audit 2026-11-12: KEEP) + ONE filter not yet tested on that edge
(checked against research/ideas/ and the 2026-11-12 hold_gates / hold_meta runs). Spec files `research/ideas/vc_*.json`.

| id | base | filter (all known at the decision bar) | why |
|---|---|---|---|
| vc_gor_rvol | gap_or_retest | rvol ≥ 1.2 at the retest bar | heavy participation = the overnight repositioning is still being done |
| vc_gor_uv20 | gap_or_retest | gap side agrees with the 20-session up-volume share (long uv20 ≥ 0.55, short ≤ 0.45) | gap in the direction of multi-week accumulation / distribution |
| vc_cascade_noon_mtd | cascade_noon | trade side agrees with the month-to-date return (sign(dir) × mtd > 0) | month-long allocation flow continues into the session |
| vc_hold_e20 | hold_m1_1000 (HOLD) | e20 ≥ 0.30 (efficiency of the last 20 RTH closes: a trending market) | momentum held to the close should pay more when the market has been trending |
| vc_gor_fear | gap_or_retest | LONG only, and only when the weakness regime is on (vix ≥ 20 and pibs ≤ 0.3) | two independent survivors agreeing: buy fear + gap-up retest (min_trades 40) |

Bases are re-run on the same dates as `vc_base_gor`, `vc_base_cascade_noon`, `vc_base_hold` (identical to the originals, `to` 2024-12-31).

## Pass rule (fixed now)
Step 1, in-sample 2010-07 → 2024-12-31, edge_lab walk-forward trades: the combination's net pts/trade is ABOVE its base's in each
era 2010-18 / 2019-22 / 2023-26 (eras as reported by edge_lab), AND the combination beats random direction in ≥ 95 % of seeds.
Step 2, only for a Step-1 pass, ONE look at the sealed holdout 2025-01-01 → today (same spec with `from` 2025-01-01, no `to`,
`--quick`): combination net > 0 AND net pts/trade above its base's on the same holdout. Both steps = PASS → paper candidate.
Five tries: a single pass is reported with that count (by chance one of five clears a 3-era bar sometimes); nothing goes live from this.

## Result 2026-11-12 (after the run; rules unchanged) — data/edge_lab/reports/vc_*.md
Net pts/trade per era (walk-forward, 2010-18 / 2019-22 / 2023-26), base in brackets. Step 1 needs ALL three above the base.

| id | eras | random-direction control | Step 1 |
|---|---|---|---|
| vc_gor_rvol | +0.66 / −5.63 / +34.94 (n 38) [+0.42 / +16.11 / +16.89] | 46 % | FAIL |
| vc_gor_uv20 | +0.68 / +10.31 / +15.73 [same base] | 98 % (edge_lab PASS — a subset of the base, not better) | FAIL |
| vc_gor_fear | −0.20 (n 11) / +40.66 (n 50) / −39.04 (n 5) [same base] | 95 % | FAIL — one era, 66 trades |
| vc_cascade_noon_mtd | −0.40 / +10.34 / +6.17 [−0.01 / +7.22 / +5.95] | 100 %, time 93 %, day 68 % | FAIL (2010-18 below; controls) |
| vc_hold_e20 | −0.55 / +17.54 / −11.88 [+1.83 / +25.11 / +30.95] | 90 % | FAIL |

0 of 5 pass Step 1, so the holdout stays sealed. Each filter either cuts the base's trades without raising the per-trade net in every
era, or helps one era only (2019-22 for fear and month-to-date). Same lesson as the 36-feature HOLD meta model the same day: the
surviving edges are already as good as the information we hold can make them.

## Re-run 2026-11-12 evening (after the close, build-exp/edge_lab, same specs)
All 10 specs (5 combinations, 3 bases, 2 video IVB) plus the 9 KEEP/WATCH edges were run again. Every per-era net and trade count
matches the table above to the cent, so the result is reproducible: still 0 of 5, and the holdout stays sealed. The quarter-end
study (ES) and the m10_daily_target E10 grid also reproduced unchanged.
