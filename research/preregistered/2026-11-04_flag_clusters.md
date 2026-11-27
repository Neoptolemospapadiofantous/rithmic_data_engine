# 2026-11-04 — Where is the best cluster of wick flags? (written before the run)

Founder: "I wanna see the full matrix of how the flag is being generated" → "to see where is the best cluster" (the flags). Read-only.
Trades: the bot as configured (arm A rules; research/programs/wick_flag_replay.cpp, FEAT=1) over the NQ cache 2010-26, each with the
measurements of its flag at entry (TrendStrategy::wf_last_feat): chart tf, session minute, pole bars, flag bars, pole ÷ average bar,
pullback ÷ pole, flag range ÷ pole, wick ÷ wick-candle range, close position, share of pole bars with the move, straightness, distance
from VWAP and risk (wick-candle range) in average bars. Outcome: net R per trade at TODAY's cost (gross R − (1.36 + 0.5 on stops) ÷
20.8 pts, the 2025-26 median stop) — the cost question is settled elsewhere; this asks WHICH flags carry the edge.

## Method (no peeking)
- DISCOVERY 2010-01 → 2022-12, CONFIRMATION 2023-01 → 2026 (≈ 25 % of trades). The confirmation set is only read at the end.
- Single features: terciles cut on discovery; chart tf as its own 5 cells. Pairs: every pair of the 13 features, 3 × 3 cells → 78
  pairs × 9 = 702 cells + 13 × 3 + 5 single cells ≈ 746 looks. Cells with < 60 discovery trades are dropped.
- The CANDIDATE clusters = the top 5 discovery cells by t of net R (not by mean). Then, and only then, read them on confirmation.

## Decision
A cluster is real only if on CONFIRMATION it has ≥ 40 trades, net R > 0 with t ≥ 2, and beats the rest of the flags (outside the
cluster, same years) by ≥ 0.1 R. With ~746 looks, expect several discovery cells at t ≈ 3-4 by chance — discovery t alone means
nothing. A cluster that passes becomes a paper variant (forward), never a direct change to the dry arms.

## Results
(appended after the run)
Run 2026-11-04 ~17:20 ET as written (out/flag_clusters.txt; discovery 2,342 trades +0.142 R, confirmation 647 trades +0.040 R).
815 cells looked at (741 with ≥ 60 trades): 68 reach t ≥ 2 and 2 reach t ≥ 3 on discovery — about what chance gives for ~740 looks.
Candidates on CONFIRMATION 2023-26: (1) entry close to VWAP (< 1.33 average bars) +0.202 R n 216 t 1.0 vs rest −0.042 R; (2) close
position 0.67-0.86 & near VWAP +0.125 n 85 t 0.4; (3) 67-75 % of pole bars with the move +0.097 n 226 t 0.5; (4) near VWAP & wide wick
candle (≥ 0.86 bars) +0.468 n 54 t 1.3; (5) 3-5 flag bars & very straight day −0.372 n 71 t −1.4 (flipped).
**Verdict: FAIL — no cluster passes** (none reaches t ≥ 2 on 2023-26). Leads, not findings: "near VWAP" kept its sign and beat the rest
by 0.24 R (the best lead, and it matches the 2026-11-01 flag/VWAP finding); 4 of the 5 WORST discovery cells stayed bad (weak poles —
under 67 % of pole bars with the move — lose in both periods). Either would have to be tested FORWARD as a paper variant.

## Amendment 2 (before its run) — "test more combinations"
Founder: "test more combinations". Same trades and outcome. Three searches + one chance check, program flag_clusters2.py:
- C1 TRIPLES: every 3 of the 13 features, terciles (286 × 27 cells), ≥ 40 discovery trades; top 10 by discovery t read once on
  2023-26. Pass = the same bar as above (≥ 40 confirmation trades, net > 0 at t ≥ 2, ≥ 0.1 R over the rest).
- C2 QUINTILES: single features and pairs at quintiles (cut on discovery), ≥ 40 trades; top 10 → 2023-26, same bar.
- C3 WALK-FORWARD (the honest test of "combinations"): for each year 2016 … 2026, using ONLY earlier years — (a) the best pair cell by
  t (≥ 60 trades), (b) a ridge regression of net R on the 13 features (standardised, λ = 10 × n) — take that year's flags the rule
  selects (b: predicted > 0). Report out-of-sample net R of taken vs all flags per year and pooled.
- CHANCE: the whole C1 search and C3(b) re-run on outcomes shuffled within each year (20 shuffles): how good the best discovery
  triple looks and how much "taken − all" C3(b) shows when nothing is real.
Decision: a combination method counts only if C3 pooled out-of-sample taken − all ≥ +0.1 R with t ≥ 2 AND 2023-26 taken − all > 0
AND it beats ≥ 19 of the 20 shuffles. C1/C2 cells pass only by the confirmation bar; with ~8,000 looks any discovery t is noise.
Amendment 2 run 2026-11-04 ~17:35 ET (out/flag_clusters2.txt). C1 triples: 6,821 cells, best discovery t +3.2 — EXACTLY the median best
of 20 shuffled-outcome searches (+3.2, max +3.7): the best triple is what pure chance produces. Top 10 on 2023-26: 0 pass; 12-33
trades each, 4 of 10 flip negative (one −0.94 R). C2 quintiles: 1,771 cells, none t ≥ 3 on discovery; top 10 → 0 pass (best "very
straight day" q5 +0.22 R n 156 t 0.9 vs rest −0.02). C3 walk-forward 2016-26: the best-pair rule chosen each year on earlier years
LOSES out of sample (−0.12 R vs all flags; beats 9 of 20 shuffles); the ridge model learns nothing (takes 1,972 of 1,979 flags,
taken − all −0.001 R; beats 9 of 20 shuffles).
**Verdict: FAIL — no combination of the 13 flag measurements predicts which flags pay.** The flag's shape, once it passes the rule,
carries no further information about its outcome; any "best cluster" is chance. Do not filter the flags by cluster.
