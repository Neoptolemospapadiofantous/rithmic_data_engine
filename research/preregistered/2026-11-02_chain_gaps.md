# 2026-11-02 — "Test all" on the chain gaps (founder), written before the runs

A. **Regime pause (equity-curve gate).** The book made ≈ $750/yr in 2011-18 and ≈ $10k/yr since. Rule: trade the one-position-a-day book
   only while its own rolling result over the last N sessions (N ∈ {40, 60, 120}) is > 0 (the gate reads yesterday's closed result, no
   look-ahead); otherwise stand aside and keep updating the curve. Judged on the Lucid Flex 50K sim (eval 4/leg top3, funded 1/leg, 5
   attempts, 63 sessions) and on the raw book's $/session and max drawdown by era. PASS = lower "budget gone" with ≤ 3-mo odds within 3
   points, on 2019-24 AND 2025-26 (the gate's whole purpose is the dead years, so 2011-18 ruin is reported too).
B. **Rebalancing front-run with a FREE bond proxy** (Harvey-Mazzoleni-Melone 2025 needs ZN futures; proxy = −7 × daily change of the
   10-year yield from FRED `macro.csv`, ES daily close from the cache). Signal = 60/40 equity weight − 60 % for (i) a calendar
   portfolio rebalanced on the last business day, read in the last 5 sessions of the month, flipped on the first session; (ii) a
   threshold portfolio rebalanced when |deviation| > 1 %. Trade NQ 09:30 → 15:55 opposite the sign of the deviation (stocks overweight →
   short). PASS = mean pts/day > 0 with t ≥ 2 over 2011-24, positive 2025-26, beats the unconditional day. A proxy test: a PASS earns a
   ZN data purchase, not a trade.
C. **Leg precedence.** One position a day, but which leg goes first on days several qualify: weak day → gap retest → pair → eu → flag
   (current), vs gap retest (with model) first, vs pair first, vs "highest expected R first". Same Flex sim; report odds and ruin.
D. **Measured cost model from the order book** (`book_1m` spread per minute, GLBX NQ 2023-03 → 2026-03): the half-spread at each leg's
   entry minute + $1.82 round-trip commission → cost per leg in points, vs the 1.0 pt research assumption and the 3.5 pt figure used in
   the other terminal. Descriptive; feeds the sims.
E. Live-model feature parity and the DP re-solve on engine sequences are deferred: replays are not run inside 09:25-16:05 ET.

## Results (out/regime_gate_precedence.txt, out/rebalance_proxy.txt, out/cost_model_book.txt)
A. **Regime gate N = 60 PASSES the rule, marginally**: Flex sim ≤ 3 mo 31 → 28 % (2019-24) and 40 → 38 % (2025-26) — within 3 points —
   with "budget gone" 28 → 27 % and **42 → 18 %**. Raw book 2025-26: $48 → $40/session, max drawdown $4,007 → $3,049, trading 72 % of
   sessions; 2011-18 unchanged (nothing passes there anyway); N = 40 / 120 do less. A cheap ruin guard that costs ~17 % of the
   points — worth having as an optional switch, not a default for the evaluation (speed matters more there).
B. **Rebalancing front-run with the FREE bond proxy: suggestive, NOT a pass.** Calendar signal (short/long NQ opposite the 60/40
   overweight in the last 5 sessions of the month): +4.4 / +6.5 / **+32.4** pts/day (2011-18 / 2019-24 / 2025-26, n 380 / 288 / 68) vs
   the unconditional day −0.1 / +1.3 / +0.4; threshold version +0.8 / +5.7 / +29.3; both t ≈ 1.1-1.3 over 2011-24 (rule needs 2.0).
   Positive in every era and consistent with the paper's mechanism, but the proxy (−7 × Δ10y yield for the bond leg) is crude and the
   recent strength rests on 68 days. Verdict: the ZN data purchase is justified as a TEST (the paper's own signal, t ≈ 4), not a trade.
C. **Leg precedence**: the current order (weak day → gap retest → pair → eu → flag) is best or tied; "gap retest first" trades ~5
   points of odds for ~5 points less ruin; "pair first" is worse. Keep the current order.
D. **Measured market-order cost from the order book (2023-03 → 2026-11, 86-535 trades per leg)**: half-spread on entry + exit ≈ 0.45-0.60
   pts + $1.82 commission (0.91 pt) = **1.35-1.50 pts round trip per MNQ** for every leg (spread 0.55 at 09:30, 0.44 after 11:00).
   The research's 1.0 is ~0.4 pt optimistic; the other terminal's 3.5 is ~2 pts pessimistic — unless the October live slippage
   (4.6-5.7 ticks per entry ≈ +1.2-1.4 pts/side beyond the spread) is structural, in which case ~2.6-2.9 is right. The spread part is
   small; the latency part is the execution work (pre-armed orders, tick feed). ADOPT 1.5 pts as the book-only cost in both pipelines
   and treat the latency slippage as the engineering target.
E. Deferred to after 16:05 ET: live-model feature parity, DP re-solve on the engine's replayed sequences.

## F. "Test all", round 2 (2026-11-02, written before the run) — on the DP-sized Lucid Flex plan, actual day sequences, 4 attempts, 63 sessions
F1 cost sensitivity: every trade re-costed at 1.0 (research), 1.5 (measured book cost) and 2.7 pts (book + October's latency slippage).
F2 DP sizing + the N = 60 regime gate together (gate applied in the funded phase only, in both phases).
F3 the rebalancing-proxy signal added as a leg (calendar window, NQ 09:30 → 15:55 opposite the overweight), in the funded phase only and
   in both phases, at the DP size — does a second independent leg move the odds even with the crude proxy?
F4 execution gain: the other terminal's pre-armed 10:00 entry (+5.9 pts per pair signal) applied to the pair's trades, and a
   conservative +3 pts, to size what the execution work is worth in payout odds.
Read on 2025-26 (unseen by the DP); 2019-24 shown as the fit period.
**F results (out/chain_gaps_round2.txt), DP-sized plan, unseen 2025-26 (fit 2019-24 in brackets):** baseline ≤ 3 mo 52 % (46), all gone
18 % (21). F1 cost 1.5: 54 % (43), 18 %; cost 2.7: 58 % (40), 14 % — the cost moves the fit period 3-6 points and the unseen period
inside noise (sequence effects dominate at this sample size: 63 starts). F2 gate in the funded phase only: 50 % (44), 18 % — no gain
on top of the DP (the DP already sizes down into losses); gate in both phases: 32 % (40), 24 % — HURTS (never gate the evaluation).
F3 rebalancing-proxy leg: 48 % / 42 % (46 / 44) — nothing, slightly worse in both phases. F4 pre-armed entry +5.9 on the pair: 50 %
(45) — nothing at the account level (the pair rarely holds the day's single slot once the weak day and gap retest go first); +3:
52 % (43). Realistic combination (cost 1.5, pair +3): 58 % (44), 16 %. Verdict: on this plan every remaining lever is inside the
noise of 63 unseen starts; the ceiling (~45-55 % recent, ~45 % fit) and the ruin (~15-20 %) are set. Deferred E1/E2 after the close.
**B, second pass with a REAL bond series (IEF daily total return from the other session's download; out/rebalance_ief.txt):** the bond
leg matters — 60/40 threshold signal (|deviation| > 0.5 %, short NQ when stocks are overweight, 09:30 → 15:55): −0.5 / **+11.8 /
+17.0** pts/day by era (n 980 / 744 / 138), t 2.07 over 2011-24, beats random sign 99 %; the stock-only drift gives +4.5 / +2.3, t 0.7.
BUT by year: 2020 +19.8, 2022 +54.8, 2026 +43.3 and eleven of sixteen years within ±4 — it is 87 % short and pays in bear /
volatile years; 2011-18 ≈ 0. Mechanism confirmed (the bond leg is what carries it), steadiness NOT: a bear-year hedge, not a daily
leg. Worst intraday dip averages 55 pts (10th percentile 151) — prop-survivable at 1 MNQ. Decision: no data purchase needed —
the free IEF series already answers the question; ZN would only refine a signal that is regime-bound. Candidate for a PAPER twin
driven by the free daily IEF close (observe, don't trade).

### E2 result (2026-11-02 15:50 ET; `research/programs/dp_engine_check.py` → `out/dp_engine_check.txt`)
The other session's engine replays are readable (`e2e_gor.csv` gap retest 2011-26, `e2e_eval.csv` / `e2e_funded.csv` hold + path_dir +
opening_drive 2020-26, TrendStrategy driven bar by bar over the edge_lab cache with `config/prop25k_multi_config.json`). Three-leg book
(weak → gap retest → pair) on both sources, era-actual points, cost 1 pt, DP re-solved on each book's own 2019-24 bins:

| book | mean day 2019-24 / 2025-26 | DP ≤ 3 mo fit / holdout | stake gone |
|---|---|---|---|
| research 3-leg (weak, gap retest + model, pair 1R) | $+21 / $+48 | 39 % / 58 % | 20 % / 22 % |
| engine 3-leg (hold, gap retest NO model 0.25-ATR stop, path_dir) | $+9 / $+37 | 20 % / 32 % | 25 % / 30 % |
| research DP run on the engine sequences (transfer) | — | 19 % / 22 % | 16 % / 24 % |

**The DP does not transfer, and the reason is the book, not the fills.** On the 614 shared gap-retest days (2020-26) the engine and the
research take the SAME direction on every day, but the engine earns +5.9 pts/trade (61 % win) against the research's +15.2 (49 %):
`prop25k_multi_config.json` runs the gap retest with a 0.25-ATR stop and 2R (half the research's 0.35-ATR / 2R distance) and WITHOUT the
take/skip model (`trend_strategy.hpp`: "multi: gap_or_retest runs as researched — no conv_size / ts_model inside multi"). The pair and the
weak-day legs differ in their own ways (engine path_dir +14.9 on 53/yr at 2R vs the research 1R pair +5.8; engine hold 36/yr +40.7 vs
weak_day_long 62/yr +24.4). So: (a) the plan's 56-60 % assumes the legs AS RESEARCHED (model + 11:30 cut + 0.35 stop); (b) the multi
executor as built cannot carry the model → either `multi` gains `ts_model` for its gap_or_retest leg and the research stops, or the DP
table is re-solved on the multi book's own replay (20-32 %, i.e. the plan's odds roughly halve). This is now the first item under
"build". Bar-by-bar fill parity itself is not the issue: same days, same direction, differences explained by the parameters.

### E1 result (2026-11-02 16:10 ET; `build-exp/paper_engine` rebuilt with a one-line feature log in `take_skip_ok`, replay of the
`gap_or_retest__ts` twin alone over the Databento MBO files 2026-01-02 → 03-06 under label `e1parity`; features from `edge_lab meta --page`
on the full-history gap retest; comparison `research/programs/ts_feature_parity.py` → `out/ts_feature_parity.txt`)
- Days: engine 17 signals, edge_lab 20 trades; the 3 edge_lab-only days are the replay's first day (no prior session yet) and 03-04/05
  (past the partial MBO file). On the 17 common days the DIRECTION agrees 17/17.
- Exact to 4 decimals: `on_pos`, `vix`, `vixc1`, `vixpct`, `flow`, `dow`. Within 0.06 ATR: `move`, `on_rng`, `on_break`, `vwap`,
  `pullback`, `rng_sofar` (tick-built vs 1m-bar values at the signal bar — expected).
- **DEFECT FOUND — prior-day features after a holiday.** `gap`, `room_pd`, `pret`, `pibs`, `prng` differ by up to 1.0-1.3 ATR on
  2026-01-20 (after MLK), 01-21 (`pret` reaches back two days) and 02-17 (after Presidents' Day): the engine takes the HOLIDAY'S
  early-close session (210 RTH bars, close 13:00 ET) as "yesterday", edge_lab's day table skips it (< 350 bars) and uses the last full
  session. The model was trained on edge_lab's definition, so on those days the live prediction is computed from the wrong "yesterday":
  01-20 engine +0.259 R → take vs research −0.024 → skip; 02-17 +0.196 vs −0.020. Decision agreement 13/17 overall; the other two
  disagreements are the replay's missing `pret` on day 2 (warm-start, not live) and 01-30, where every feature matches within 0.09 and
  the trees flip near a threshold (+0.189 vs −0.016) — inherent model sensitivity, not a bug.
- Consequence: ~9 post-holiday sessions a year (plus the day after each, via `pret`) run the model on different inputs than it was fitted
  on. Fix = the engine's prior-day stats must skip early-close sessions (or take the last session with a full RTH), exactly as edge_lab
  does — in `trend_strategy.hpp`'s prev-day bookkeeping, not in the strategy logic. Listed under "build"; until then the take/skip twin
  and the dry configs carry this on post-holiday days.
- The feature log line stays in `trend_strategy.hpp` (one LOG per model evaluation; `test_trend_strategy` ALL PASSED in build-exp).
  Replay rows live under paper label `e1parity` (not deleted — founder rule).
