# 2026-11-02 — Practitioner round (founder: "Check online for more ideas"; sweep of Quantpedia, QuantifiedStrategies, Concretum, Unger, Edgeful, CXO, QuantRocket and similar)

Written BEFORE the run. The sweep found six codeable rules not on the exclusion list; four are testable on owned data today (the
breadth rule needs constituent data we do not have; the 6×ATR expansion rule has no stated ATR period and no numbers — skipped).
Script `research/programs/practitioner_round.py` → `out/practitioner_round.txt`. NQ 1m cache; aggressor volume from the 1m book
cache (2023-03 →). Cost 1 pt. Fit 2010-24 / holdout 2025-26 where the data allow; the order-flow rule can only be read 2023-24 vs
2025-26 (stated as such — it cannot meet the readiness era gates by construction).

| id | source | rule | reads |
|---|---|---|---|
| P1 morning order-flow decline | Quantpedia 2026-09 "Can weakening morning order flow predict SPY reversals?" (SPY 2021-26, 1-min TAQ; qualitative stats) | morning OFI = Σ(ask-hit − bid-hit volume) 09:30-09:59; after k = 1 / 2 / 3 consecutive DECLINING days → long the NEXT session 09:30 → 15:55 (day-session leg only; the article's overnight leg is prop-illegal) | 3 (k) × raw / normalised = 6 |
| P2 14:00 continuation | Chan, Algorithmic Trading ch. 7 via QuantRocket (leveraged ETFs 2008-16, Sharpe 1.95 at a 6 % 3× threshold ≈ 2 % on NQ; flattening from 2017) | at the 14:00 close, \|prior close → 14:00 return\| ≥ 1 / 1.5 / 2 % → continue to 15:55 (mechanism: daily-leveraged-fund rebalancing flow) | 3 |
| P3 midnight-open retrace | Edgeful 2025 (NQ 6 months: opens above the 00:00 ET price retrace to it 74 %, below 62 %; no P&L) | (a) hit rate: does the session touch the 00:00 ET open price; (b) trade: at the 09:35 close, if open − midnight ≥ 0.2 ATR → short, target the midnight open, stop 1:1, flat 15:55 (mirror) | 2 |
| P4 engulfing candle | Edgeful "engulfing 2TP algo" (NQ 2025-06 → 2026-06 optimised: 1,005 trades, 65 % WR, PF 1.60) | 5m bullish engulfing (prior bar red, this bar opens ≤ prior close, closes ≥ prior open, green) at the close → long, stop = bar low (floor 0.1 ATR), target 1R / 2R; mirror; 09:35-14:00, ≤ 3/day | 2 |

Candidate if ALL hold: t ≥ 2 after cost over the fit period, both fit eras ≥ 0 (P1: both 2023-24 and 2025-26 ≥ 0 and t ≥ 2 overall,
flagged as short-sample), 2025-26 same sign, random-direction control ≥ 95 %, PF ≥ 1.2 for R-trades. 13 reads. Not re-tuned.

## Results (appended after the run)
Run 2026-11-02 13:50 ET, as registered. Full table `research/programs/out/practitioner_round.txt`.

| id | result | verdict |
|---|---|---|
| P1 morning OFI decline (2023-03 → 2026-03, 743 days) | every k, raw or normalised, LOSES: −0.3 … −80 pts/day vs a long-every-day base rate of +1.4 / +0.9; control 11-24 % | FAIL (and it cannot meet the era gates: 3 years of data) |
| P2 14:00 continuation | ≥ 1 %: +0.2 / +4.7 / −6.3 pts, t 1.4; **≥ 1.5 %: +1.5 / +10.3 / +11.8 pts on 223 / 328 / 59 days, t 2.40, PF 1.39, win 50-57 %, control 99 %**; ≥ 2 %: −0.1 / +12.1 / +15.7, t 1.7, control 94 % | **1.5 % PASSES every registered gate** (the middle of three thresholds — one read of three; the 2 % neighbour agrees in sign and 2019+ size). ≈ 55 trades/yr since 2019, a 14:00-15:55 leg that does not overlap the morning legs. → edge_lab spec `p2_cont1400` + readiness v2, ES confirm, before anything else |
| P3 midnight open | retrace rate 66-74 % every era (Edgeful's 74 / 62 % reproduced in kind) — but the 1:1 fade toward it loses: −0.10 / −0.00 / +0.06 R, t −2.4, PF 0.88 | FAIL — a level that is often touched is not a trade |
| P4 engulfing 5m | 1R: −0.22 / −0.08 / −0.11 R, t −16; 2R: t −10.6 | FAIL — Edgeful's 65 % / PF 1.6 was an optimised 12-month fit |

**P2 follow-up, edge_lab + readiness v2 (2026-11-02 14:30 ET; spec `research/ideas/p2_cont1400.json`, k 1 / 1.5 / 2 %, stop 0.5 / 1.0
ATR, flat 15:55; in-sample report `data/edge_lab/reports/p2_cont1400.md`, readiness in the session scratch `p2/ready/`).**
In-sample (2010-24): **PASS** all five gates — screen best k 1.5 % / stop 1 ATR +9.25 pts/trade t 3.3; walk-forward 622 trades +7.04
pts net PF 1.38 t 2.6 (37.7/yr, win 55 %); controls 100 / 100 / 100 %; robustness 7/7 (eras +1.4 / +13.8 / +1.9 pts, cost ×1.5 ok,
1 bar late ok, ES confirms +497 pts on 462); years positive 7/14 with the money in 2018, 2020, 2022, 2023 (the high-volatility years —
the same state the gamma / intraday-momentum literature names). Full history + sealed holdout (readiness v2): **NOT READY** — R1
PASS, R2 FAIL, R3 PASS, R4 FAIL (periods +0.063 / −0.001 / +0.035 R, 7/14 years), R5-R7 PASS, R8 PASS sealed (holdout 31 trades, PF
1.48, +0.046 R, t 0.8; 2025 +548 pts on 24, 2026 −208 on 7), R9 FAIL (t 2.2 < 3), R11 FAIL (a 1-ATR stop risks $517 per micro today;
95 % one-year drawdown $2,358 → 0 micros fit a 50K). The per-point edge is real; the per-RISK edge is +0.026 R because the trade
only works with a stop as wide as the day (0.5 ATR cuts it to PF 1.37 / t 2.4 in-sample). Verdict: a research-level, high-volatility
continuation effect — the leveraged-fund rebalancing story holds up — but not a prop-account leg: it would risk a quarter of the
drawdown per trade for $14 per micro. Keep as a note; re-read if a volatility-regime gate ever passes.
