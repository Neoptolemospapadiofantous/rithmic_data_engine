# 2026-11-09 — gap-side flags, first hour, all charts, ≤ 2 a day (written before the run)

Founder: "if we take the first 1h with all trades and take 1-2 winning trades" → "1-2 trades first H and we should stop for next day" →
"all flags" → "so gap side" → "do 1".

## Where the idea came from (already seen — NOT evidence)
Exploratory replays the same afternoon (scratch ob_calc.py; NQ 2010-07 → 2026-11-06, all 1-5m flags registered 09:30-10:30, held to
2 × pole / 15:55, ≤ 2 a day, $5 a trade): gap side +0.94 pts/trade (2010-19, t 2.6) and +7.21 (2020-26, t 3.8, 7/7 years); the ORB-15
break direction ≈ a random side; fixed 10 / 15 / 20 pt targets ≤ 0 in 2020-26. The 10:30 cutoff and the all-charts choice were picked
after seeing NQ, and every NQ year including 2025-26 was seen, so NQ cannot confirm itself. **The only untouched test is ES.**

## Frozen rule (variant V)
Arm F's config (`config/lucid50flex_flags_wide_config.json`) with exactly two changes: `wf_tfs "1,2,3,4,5"` (was "1") and `wf_to 60`
(flags registered 09:30-10:30; was 120). Everything else as arm F: wide shape, `wf_gap true`, target `wf_tgt_k 2.0`, earnings + CPI
skip, `max_daily_trades 2`, no green stop. Research sizing: qty 1, `wf_risk_usd 0`. Replayed by research/programs/wick_flag_replay.cpp
(built from the current tree), one position at a time, tick path, flat 15:55.
Baseline B = arm F unchanged (same sizing). Control C = V with the side flipped (flags AGAINST the gap, from the per-side replays).

## Tests
T1 ES CONFIRMATION (decides): V on the edge_lab ES cache 2010-07 → 2026-11, cost 0.10 pt a trade ($5 on ES).
   PASS = mean net R/trade > 0 in BOTH 2010-19 and 2020-26, pooled t ≥ 2.0, and the against-gap control C's pooled mean R below V's.
T2 NQ vs ARM F (informs the swap, cannot pass on its own — NQ is seen): V vs B, net $/day on 1 NQ, 2010-19 / 2020-26 / 2025-26.
T3 ES vs ARM F: same as T2 on ES.

## Decision
Swap the dry arm F config to V ONLY if T1 passes AND V ≥ B in $/day on ES in both eras (T3). Otherwise arm F stays as is, and V is
only a reading on the /flags page. Live stays the founder's call; the forward record of whichever arm runs is the real test.

## Results
### Run 2026-11-09 (programs/gap_flags_first_hour.py → out/gap_flags_first_hour.txt; replays built from the current tree)
| set | ES 2010-19 | ES 2020-26 | ES pooled | NQ 2010-19 | NQ 2020-26 | NQ 2025-26 |
|---|---|---|---|---|---|---|
| V first hour, 1-5m, gap side | −0.087 R, −$2.90/day | +0.157 R, +$20.3 | +0.017 R, t 0.3 | +0.189 R, +$10.8/day | +0.434 R, +$98.7 | +0.550 R, +$181 |
| B arm F (1m, to 11:30) | −0.039 R, −$1.21 | +0.067 R, +$9.0 | +0.012 R, t 0.2 | +0.372 R, +$20.0 | +0.431 R, +$104.6 | +0.416 R, +$164 |
| C V against the gap | −0.380 R | −0.011 R | −0.220 R, t −4.0 | −0.153 R | −0.129 R | +0.059 R |

**T1 FAIL** — ES 2010-19 negative and pooled t 0.3 (needs > 0 in both eras and t ≥ 2). The control is below V (gap side ≫ against
the gap on ES too: +0.02 vs −0.22 R, so the DIRECTION carries to ES; the flag edge on top of it does not). **T2**: arm F ≥ V on NQ in
2010-19 and 2020-26 $/day, V ahead only in 2025-26. **T3**: V < B on ES 2010-19. **Decision: arm F stays as configured; V is not
adopted.** Note: arm F itself does not confirm on ES either (pooled +0.012 R, t 0.2) — the flag rule is an NQ result.
