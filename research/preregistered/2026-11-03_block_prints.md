# 2026-11-03 — large aggressive orders ("block prints") in the first half hour as an NQ direction signal (queue item 14)
Written BEFORE the run. Data: Databento GLBX NQ.c.0 MBO 2023-03 → 2026-03 (bot/data/raw/mbo, read-only), trades from build/dbn_tool ticks.
An aggressive ORDER = consecutive fills on the same side within 2 µs. Per minute 09:30-09:59 ET: buy/sell volume of all orders, of orders
≥ 20 contracts and of orders ≥ 50 contracts. Signal at 10:00: B = sign(block buy − block sell) for ≥ 20 and ≥ 50, with |net| ≥ 25 % of
block volume; control signal D = sign of the all-order delta (ordinary order flow, already known to be empty, flow sweep 2026-10-24).
Trades: 10:00 → 15:55 in B's direction (cost 1.5 pts at that day's price, pts at today's ATR shown too), and B as a confirm on the 10:00
pair (pdm_mom / pdm_gap wf trades): agree vs disagree. Bar: B beats D by ≥ +5 pts/trade with t ≥ 2 on its own trades, or a pair
agree − disagree ≥ +0.15 R with t ≥ 2. Only ~3 years (~750 sessions) and no holdout beyond 2026-03: a pass is a paper candidate only.

## Results (appended) — out/block_prints.txt (732 sessions 2023-03 → 2026-02)
**FAIL.** Blocks are 6.8 % (≥ 20) / 2.7 % (≥ 50) of first-half-hour volume. 10:00 → 15:55 with the ≥ 20 imbalance: +19 pts on 163 days, t 1.67
(bar t 2). With the ≥ 50 imbalance: +4.6 pts on 409 days, t 0.6 — LARGER blocks are weaker, which points to noise. Plain all-order delta:
+8.5 pts, t 1.3. As a pair confirm, blocks almost always agree with the pair already (disagree n 3-12), so there is nothing to filter. Closed.
