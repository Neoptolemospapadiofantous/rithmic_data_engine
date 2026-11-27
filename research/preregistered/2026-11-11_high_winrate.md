# High win rate: small target, wide stop — flag breaks on ticks + the passing setups (pre-registered 2026-11-11, before any run)

Founder: "how can we get more than 80% WR or more" → "yes run it. But I want to get something out of these flag breaks
because for sure those breaks get 5 points if we get no slippage."

Known before this run: at a coin-flip entry the win rate is ≈ stop / (stop + target); 80 % needs stop ≈ 4 × target. Earlier
high-WR versions failed (2026-10-12 D1 85-92 % WR ≤ 0/day; 2026-10-19 3R stop / 1R target on flags 75 % WR −0.12 R; 2026-11-01
prior-day 73-75 % WR PF 1.06). The 10:00 momentum scalp passed at 77 % WR (19/yr). 2026-11-11 scalp test: flag breaks reach
+5 before −5 only ≈ 50 % even at ideal fills; 75-87 % of NY flag entries reach +5 at SOME point (2026-10-19).

## Part A — flag breaks, target +5 points, wide stops (NQ ticks)
Same entries, engine, fills and scoring as 2026-11-11_flag_scalp_tiny_1to1.md (all 1m flags NY / ASIA / LONDON, MBO
2023-03 → 2026-03, buy/sell stop at the trigger, real fills, $5 = 0.25 pt, one-at-a-time proxy 5 min). Target FIXED +5 pts
(through-print), stop S = 5, 10, 15, 20, 30, 40 pts. Reported per session × S: win %, IDEAL net (exact prices = "no
slippage"), REAL net, t, halves, $/yr at 1 / 4 NQ and 10 / 40 MNQ. Verdict per cell: PASS = real net > 0, t ≥ 2, both halves
> 0 (18 cells → a lone pass at t < 3 is a candidate only). The "no slippage" ideal is shown so the founder's claim is tested
directly, but it does not decide: stop-order entries into a breakout always slip.

## Part B — passing setups with the reward fixed and the stop widened (edge_lab, NQ 2010-07 → 2024-12, holdout untouched)
Setups: gap_or_retest, so_cascade, strong_open, scalp_m1_1000 (10:00 momentum), weak_day_long (base stop 0.5 ATR = its R).
Entry rules and entry-parameter grids unchanged. Base stop distance D = the spec's own stop (weak_day_long: 0.5 × atr).
Cell M ∈ {1, 2, 3, 4}: stop = M × D, target = D (target R = 1/M) → coin-flip WR 50 / 67 / 75 / 80 %. edge_lab walk-forward,
$5/contract (1.0 NQ pt default cost as in every edge_lab run), controls, prop gate (select_daily_50k at MNQ).
Verdict per setup: the HIGH-WR form PASSES if M = 4 (or M = 3 with WR ≥ 80 %) has walk-forward WR ≥ 80 %, net > 0 with t ≥ 2,
both 2011-18 and 2019-24 > 0, AND its prop result is no worse than the setup's original target (scorecard). 5 setups ×
4 cells → a lone pass at t < 2.9 is a candidate only. t > 10 means a bug.

## Result Part B 2026-11-11 (after the run; rules unchanged)
Output research/programs/out/high_winrate_B.txt. Walk-forward win % / net pts / t / eras 2010-18, 2019-22, 2023-26 / prop
break-even fee:
- gap_or_retest M1-4: 56 / 63 / 64 / 65 % · t 2.90 / 0.71 / 0.49 / 1.33 · M2-M4 negative 2019-22 · fees $2002 / 172 / 283 / 347
- so_cascade M1-4: 54-64 % · t 1.11 → −0.71 · M3-M4 negative 2019-26
- strong_open M1-4: 55-68 % · t 0.25 → −1.08
- weak_day_long M1-4: 50-62 % · t −0.07 → 0.98 · 2010-18 negative
- **scalp_m1_1000 (10:00 momentum)** M1-4: 65 / 77 / **83** / 84 % · net +5.93 / 4.54 / **3.94** / 2.42 · t 4.02 / 2.70 / **2.16** / 1.19 ·
  all eras positive · fees $8124 / 5939 / **1790** / 83 (original spec: 77 %, t 2.59, $690).
Win rates stay 62-68 % at M = 4 because the target is the setup's own stop distance (75-100 pts): many trades end at 15:55 with
neither touched. **Verdict: one CANDIDATE — scalp_m1_1000 at M = 3 (83 % WR, t 2.16 < 2.9 → candidate only, prop beats the
original).** Not pre-registered, noted only: the same 10:00 entries at a 1:1 target (M1) are the strongest form (t 4.0, fee $8,124).
Holdout 2025-26 untouched; nothing promoted.

## Result Part A 2026-11-11 (after the run; rules unchanged) — 0 of 18 cells pass
Output research/programs/out/high_winrate_A.txt. Win % follows the coin-flip geometry stop / (stop + 5) almost exactly:
NY 49.5 / 66.7 / 75.0 / 80.1 / 85.4 / 88.4 % for stops 5 / 10 / 15 / 20 / 30 / 40 (coin 50 / 66.7 / 75 / 80 / 85.7 / 88.9).
IDEAL ("no slippage") net is negative in every cell (NY −0.22 to −0.48 pts after $5; ASIA −0.16 to −0.26; LONDON −0.31 to −0.44);
REAL net NY −0.25 to −0.51, ASIA −0.23 to −0.36, LONDON −0.39 to −0.52; both halves negative everywhere. The founder's
premise is right (88 % of NY breaks reach +5 before −40) and still loses: the 12 % that reach −40 cost more than the 88 % earn.
96 overnight rows had no price at the flat and were dropped.

## Holdout look 2026-11-11 (founder asked for every 2025-26 trade — the sealed holdout of scalp_m1_1000 is now SEEN)
Full history on the hole-filled cache, $5 = 0.25 pt, walk-forward: 2025 strong for all three forms (orig +9.8, 1:1 +20.8, 3× +38.9 pts/
trade, 37 trades); 2026 weak (orig −15.0 t −2.3, 1:1 −6.5, 3× +0.5, 27-37 trades; Mar-Jul 2026 a losing run in all forms). 2025-26:
orig −0.66 (fails), 1:1 +8.6 t 1.4, 3× +19.7 t 2.5. The candidate does not graduate on the holdout (2026 ≈ 0). docs/m10_scalp_2025_26.md.
