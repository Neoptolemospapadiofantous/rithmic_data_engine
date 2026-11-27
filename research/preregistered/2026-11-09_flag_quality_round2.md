# 2026-11-09 — 1m flag quality, round 2 (written before the run)

Founder: "so we stick on the 1m. what else can we do to secure better trades" → "fix and test and make more research".
Base = arm F as now configured (1m, wide rule, gap side, 09:30-11:30, earnings + CPI skip, target 1.25 × pole, ≤ 2 a day, no green stop),
replayed by research/programs/wick_flag_replay.cpp on the edge_lab NQ cache 2010-07 → 2026-11 (scratch f5/tr_1cpi.csv). R = (pts − 0.25) /
risk, 1 NQ = $20/pt − $5. DISCOVERY 2010-07 → 2019-12, CONFIRMATION 2020-01 → 2026-11, cut points frozen from discovery.
Program research/programs/flag_quality_round2.py. Holm over the five tests Q2-Q6 in discovery.

Q1 TARGET by walk-forward: wf_tgt_k ∈ {1.0, 1.25, 1.5, 2.0}; each year from 2016 trades the k with the best mean R over the prior 5 years.
   ADOPT a change from 1.25 only if the walk-forward $/yr ≥ fixed 1.25 in 2016-20, 2021-24 AND 2025-26.
Q2 SECOND FLAG OF THE DAY: R of the day's second flag vs the first. Cap at 1 a day if the second flags' mean R < +0.10 in BOTH periods.
Q3 VIX (prior close, data/regime/VIX_History.csv): level terciles and 1-day change terciles; top − bottom mean R (Welch).
Q4 DAY OF WEEK: the worst discovery weekday vs the rest (Welch).
Q5 TIME OF THE FLAG: entry 09:30-09:59 / 10:00-10:29 / 10:30-11:30; the worst discovery window vs the rest.
Q6 FOMC DAYS (data/edge_lab/cache/fomc.txt): FOMC sessions vs the rest.
PASS for Q3-Q6 (a skip or a size rule): Holm-adjusted p < 0.05 in discovery AND the same sign with one-sided p < 0.05 in confirmation AND
the kept flags' $/yr not lower than all flags' in either period. A pass is a candidate for the dry arm, judged on the forward record.

## Results
(appended after the run)

### Addendum (written after Q1 picked k 2.0 — the largest value in the grid — and before the run below)
The winner sits at the grid's edge, so k ∈ {2.5, 3.0, hold to 15:55 (no target)} are replayed and the walk-forward is re-run over
{1.0 … 3.0, hold}. Decision for the dry arm: use the extended walk-forward's choice only if it beats k 2.0 in all three periods
(2016-20 / 2021-24 / 2025-26 $/yr) without a deeper 2020-26 drawdown; otherwise k 2.0.

### Run 2026-11-09 (programs/flag_quality_round2.py → out/flag_quality_round2.txt; trades scratch f5/tr_k*.csv; base 3,013 flags, CPI + earnings skip)
**Q1 PASS → target 2.0 × pole.** Walk-forward over {1.0, 1.25, 1.5, 2.0} picked 2.0 in every year 2016-26: $/yr 1 NQ +11.7k / +17.4k /
+24.2k vs fixed 1.25 +11.0k / +14.2k / +20.2k (2016-20 / 2021-24 / 2025-26); R +0.369 / +0.416 vs +0.196 / +0.305 (2010-19 / 2020-26);
drawdown 2020-26 $11.0k vs $11.2k, longest losing run 32 either way, win 14 % vs 16 %, 15 vs 13 of 16 years positive.
Addendum (k at the grid edge): 2.5 +13.5k / +17.6k / +27.3k (DD $12.9k), 3.0 +13.5k / +15.1k / +25.7k, hold to 15:55 +13.1k / +14.3k /
+23.2k; the extended walk-forward (picks hold, 3.0, 2.5) +13.5k / +14.3k / +27.3k, DD $12.9k — not better than 2.0 in every period and
deeper → **2.0 adopted on the dry arm F** (config/lucid50flex_flags_wide_config.json, 2026-11-08 18:45 ET, before its first trade).
2.0-2.5 is a plateau; nearer targets (1.0-1.5) are the weaker end, consistent with every earlier exit test.
**Q2 keep ≤ 2 a day.** Second flags +0.218 (2010-19) / +0.142 (2020-26) vs first +0.185 / +0.372 — weaker lately but above +0.10.
**Q3-Q6 0 of 6 pass.** VIX level Δ +0.01 / +0.01; VIX change +0.17 / −0.28 (flips); Monday −0.26 / −0.03; 10:00-10:29 −0.39 (Holm 0.034)
then +0.18 (flips); **FOMC days −0.95 R (Holm 0.003, n 30) then −0.57 R (n 31, one-sided p 0.10) — same sign, confirmation not
significant: logged as the leading candidate for a skip, judged on more data.**
