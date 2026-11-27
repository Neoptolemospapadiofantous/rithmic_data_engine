# Pre-registration — premium / discount on SESSION ranges (written 2026-11-05, BEFORE any run)

Founder: "is there a way to find premium zones on the session?" → "test all". The 2026-10-18 test (luxalgo_smc, test c)
used only the last 5-minute swing range and adopted nothing. This tests the SESSION ranges that were never tried.
All on 1-minute bars, ET, NQ 2010-07 → 2024-12 (`"to": "2024-12-31"`, holdout 2025+ judged once for any PASS), ES as
confirm market, real cost (1.0 pt NQ / 0.35 ES), one trade a day, flat 15:55. 30 `run` ideas → family-wise
`control_pct` = 1 − 0.05 / 30 = 0.9983, `control_seeds` 1000.

## Ranges (H / L, equilibrium M = (H + L) / 2; all known before the decision bar, no look-ahead)
| key | range | DSL |
|---|---|---|
| pd | prior RTH day high / low | `ph`, `pl` |
| on | overnight 18:00–09:29 | `onh`, `onl` |
| asia | 18:00–02:00 | `whi(18,0,2,0)`, `wlo(18,0,2,0)` |
| ldn | 02:00–08:00 | `whi(2,0,8,0)`, `wlo(2,0,8,0)` |
| or | RTH opening range 09:30–09:44 | `rhi(15)`, `rlo(15)` |
| ses | RTH high / low so far | `hod`, `lod` |

DISCOUNT = below M, PREMIUM = above M (no requirement to be inside the range — same as the 10-18 test).

## Test A — gate on the two passing entries (24 ideas)
For each range: `cascade_pz_<r>` = `so_cascade` (same grid / checks) only when a long is in discount / a short in premium,
`sign(px − open) · (px − M) < 0`; `cascade_pz_<r>_compl` = the exact negation (same base). Same for `gap_or_retest`
(`gor_pz_<r>`, `gor_pz_<r>_compl`, gate `sign(gap) · (px − M) < 0`). Adopted only if the gated idea passes every gate AND
beats its complement per trade AND beats the ungated base per trade (2010–24 reference: so_cascade +4.27 on 2,113,
gap_or_retest +9.03 on 1,220).

## Test B — standalone "buy discount in the day's direction" entry (6 ideas, `pzentry_<r>`)
Scan 5-minute bars 09:45–14:00, `!rollwin`, |gap| ≥ 0.1 ATR, range width H − L ≥ 0.2 ATR. Direction = the gap side.
Enter (next bar's open) when the last completed 5-minute close is inside the range on the cheap side of M for that
direction: L < cl < M for longs, M < cl < H for shorts. Stop stopk × ATR, stopk ∈ {0.25, 0.35}, target 2R, max 1 trade.
`why`: with the day's repositioning flow known (the gap side), the pullback into the cheap half of a range the market
already accepted is where late sellers / early profit-takers are filled; the random-time control says whether the zone
adds anything beyond the direction (the 10-18 finding: "the direction is the edge, levels add no timing").

## Results
(appended after the runs; rules above unchanged)

Run 2026-11-05 (build-exp/edge_lab, 1000 seeds, family bar 99.83 %). Reports: data/edge_lab/reports/<id>.md.
Reference 2010–24: so_cascade +4.27 / 2,113 trades, gap_or_retest +9.03 / 1,220.

| range | cascade gated (net/trade, trades, verdict) | cascade complement | gap retest gated | gap retest complement | pzentry (standalone) |
|---|---|---|---|---|---|
| pd | −1.25, 557, FAIL walk-forward | +4.43, 1,826, FAIL controls | +7.99, 87, FAIL controls (2023–26 −9.50) | +7.75, 1,171, FAIL controls | +3.78, 512, FAIL controls (random day 0.5 %, 2010–18 −5.21) |
| on | +5.89, 137, FAIL controls (time 69 %) | +4.02, 2,158, PASS | +18.93, 5, FAIL screen | +8.54, 1,230, PASS | −3.84, 576, FAIL screen |
| asia | **+10.10, 330, FAIL controls (dir 99.6 / time 99.6 / day 98.9 % vs 99.83)** | +3.54, 2,016, FAIL controls | +41.90, 15, FAIL screen | +8.32, 1,193, PASS | −4.15, 462, FAIL screen |
| ldn | +3.34, 163, FAIL controls | +3.57, 2,126, PASS | −7.28, 34, FAIL screen | +8.89, 1,184, PASS | −2.53, 605, FAIL screen |
| or | 0 trades (structural) | +4.25, 2,129, PASS (= base) | 0 trades (a retest long closes above the OR high — always premium) | +9.03, 1,220, PASS (= base) | −3.87, 417, FAIL screen |
| ses | −1.89, 57, FAIL screen | +4.40, 2,122, FAIL controls | +3.29, 42, FAIL controls | +9.03, 1,220, PASS (= base) | −5.47, 524, FAIL screen |

**Verdict: nothing adopted.** Every PASS is a complement, i.e. the base edge minus a few trades. Test B (buy the cheap half
of a range in the gap direction) loses in 5 of 6 ranges at real cost and fails random-time controls — the zone is not an entry.
On the gap retest the gate either keeps almost nothing (5–42 trades / 14 yr) or is negative in the latest era.
**One near miss, not a pass:** `cascade_pz_asia` — the cascade only when a long is BELOW the Asia (18:00–02:00) midpoint /
a short above it: +10.10 pts/trade on 330 OOS trades vs the base +4.27, beats its complement (+3.54), robustness 7/7 incl.
ES, prop break-even fee $2,507; controls 99.6 % vs the 99.83 % family bar. Caveats: t 2.47 walk-forward / 2.73 screen vs
3.31 needed for 54 variants; 2010–18 only +0.52/trade (n 157) — the result is carried by 2019–26 (+9.43, +29.68).
The 2025+ holdout is UNTOUCHED (not a pass, so not opened). The only honest next step is a NEW single-idea pre-registration
(the best variant frozen, no grid) judged once on 2025-01 → today at the single-test bar.
