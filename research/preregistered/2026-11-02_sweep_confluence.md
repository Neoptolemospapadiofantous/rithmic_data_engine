# Pre-registration — liquidity sweep WITH confluence, NQ (written 2026-11-02, BEFORE any run)

Founder: "test liquidity sweep confluence" (NQ only).

Earlier plain sweeps failed (2026-10-16_liquidity_boxes, _liquidity_boxes_all, reversal plan R2/R3: NQ sweep-and-reclaim
−0.05 R, PF 0.90). The question here is narrower: is there a subset of sweeps — picked by confluence known at the
reclaim — where the fade works?

## Hypothesis
Stops cluster just beyond levels everyone can see. A 5-minute bar that trades through such a level and closes back inside
traps the breakout aggressors; their exits push price back. The fade should work when something else is on its side:
the gap direction, VWAP, a calming VIX, a fresh (first) run of the level, a decisive sweep, a quiet day, or aggressors
leaning against the sweep.

## Trigger (all variants)
- Levels: yesterday's RTH high / low (`ph`/`pl`, not in the roll window), overnight high / low (`onh`/`onl`, 18:00–09:29),
  Asia high / low (20:00–03:00), London high / low (03:00–08:30), the 09:30–09:35 range.
- A completed 5-minute bar trades below a low level and closes back above it → LONG at the next bar's open (mirror: above
  a high level, close back below → SHORT). If a bar qualifies both ways there is no trade.
- Decisions 09:35–12:00 ET, one trade a day (the first qualifying sweep), flat 15:55.
- Stop: beyond the sweep bar's extreme + 0.02 ATR (at least 0.05 ATR). Base only also: 0.2 × ATR.
- Target: 1R, 2R, or VWAP (at least 1R). Walk-forward picks among them per month (train 12 months).

## Confluences (each alone, and as votes)
1. `gap` — sweep against the gap side, i.e. the trade is with the gap (gap ≥ +0.1 ATR → longs only; ≤ −0.1 → shorts).
2. `vws` — the reclaim bar closes on the trade's side of VWAP.
3. `slope` — VWAP 30-minute slope with the trade (before 10:05, VWAP vs the 09:30 open).
4. `vix` — prior close VIX fell ≥ 3 % (`vixc1 ≤ −0.03`).
5. `fresh` — first sweep of that level today: RTH had not traded through it before the sweep bar. (With one trade a day,
   the base already is "the first qualifying sweep of the day".)
6. `size` — sweep depth ≥ 0.05 ATR beyond the level.
7. `quiet` — the 09:30 range forecast says quiet: overnight range < 0.55 ATR (≈ the lowest third of days; cut chosen
   from the distribution, research/programs/out/volsize.txt, not from outcomes).
8. `flow` — the sweep bar's aggressor delta against the sweep (≥ 5 % of its volume; long after a low sweep needs net
   buying). Order flow exists 2023-03 → 2026-03 only: own date range, 6-month training, min 60 trades. Not in the votes.
- `v2` / `v3` — at least 2 / 3 of confluences 1–7.

## Grid (counted before the run)
| id | variants |
|---|---|
| sw_conf_base | 6 (stop {extreme, 0.2 ATR} × target {1R, 2R, VWAP}) |
| sw_conf_gap, _vws, _slope, _vix, _fresh, _size, _quiet, _flow | 8 × 3 (target) = 24 |
| sw_conf_v2, sw_conf_v3 | 2 × 3 = 6 |
| **total** | **36 variants, 11 ids** |

Specs: research/ideas/sw_conf_*.json (cut at 2024-12-31 → the 2025-01 → 2026-10 holdout is *sealed*), controls 400 seeds
at 99 %, confirm market ES.

## Pass bar
docs/readiness_standard.md **v2**, gates R1–R9 (no FAIL = RESEARCH-READY). The holdout is read only through R8. A
research-ready result is then run through the 25K account test (eval 4 MNQ / funded 2, alone and added to the current
plan) — information, not a gate. Nothing is traded from this file; a pass is a paper candidate.

## Results (appended after the runs — tests unchanged)
Run 2026-11-02, `build-exp/edge_lab run … --trades` on the full history, scored with research/programs/readiness.cpp
(standard v2). Walk-forward trades 2011-07 → 2024-12, net per trade in points at today's NQ ATR (307) and today's cost.

| id | trades/yr | win | net pts | PF (ATR) | t | yrs + | holdout R8 | level | failing gates |
|---|---|---|---|---|---|---|---|---|---|
| base | 74 | 33 % | −7.4 | 0.87 | −2.1 | 2 | PASS (291, +0.09 R) | NOT READY | R2 R3 R4 R5 R6 R7 R9 |
| gap | 36 | 36 % | −5.0 | 0.91 | −0.8 | 2 | PASS | NOT READY | R1–R7, R9 |
| vws | 67 | 44 % | −2.8 | 0.97 | −0.3 | 4 | PASS | NOT READY | R1–R5, R7, R9 |
| slope | 58 | 39 % | −3.3 | 0.97 | −0.4 | 4 | PASS | NOT READY | R2–R7, R9 |
| vix | 24 | 37 % | −2.4 | 0.97 | −0.2 | 3 | WARN | NOT READY | R1–R5, R7, R9 |
| fresh | 39 | 36 % | −4.0 | 0.92 | −0.8 | 3 | PASS | NOT READY | R1–R7, R9 |
| size | 84 | 40 % | −1.2 | 1.02 | +0.2 | 3 | PASS | NOT READY | R2–R5, R7, R9 |
| quiet | 23 | 38 % | −2.0 | 1.00 | 0.0 | 4 | PASS | NOT READY | R1–R5, R7, R9 |
| flow (2023-03+) | ~150 | 41 % | +1.8 | 1.08 | +0.5 | — | WARN | NOT READY | R2–R6, R9 |
| v2 | 55 | 39 % | −4.1 | 0.92 | −0.9 | 2 | PASS | NOT READY | R1–R5, R7, R9 |
| v3 | 46 | 42 % | −0.3 | 1.07 | +0.8 | 5 | PASS | NOT READY | R1–R7, R9 |

Verdict: no confluence — alone or voted — makes the sweep fade an edge. Every id fails R2 (walk-forward), R3 (controls),
R4 (stability), R5 (cost stress) and R9 (strength, best t +0.8). Trades/yr are low because the walk-forward stands aside
in months whose trailing 12 months were negative. The holdout passing R8 under v2 means only "no evidence of a loss".
Nothing goes to paper. Scratch: /tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/sweepconf/
