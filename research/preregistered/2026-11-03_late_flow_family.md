# 2026-11-03 — Late-day forced-flow family scored as ONE hypothesis (audit item 6; founder: "test all")
Written BEFORE the run. Read-only: existing walk-forward trade files (data/readiness/all/reports/*__full.wf_trades.csv); no edge_lab runs.

## Hypothesis
Price-insensitive flows executed into the US close (daily-reset leveraged/inverse ETF rebalancing, vol-control de-leveraging, pension /
CTA / dealer flows into the closing auction) push NQ in a predictable direction between 14:00 and the close. Each member failed R9 alone;
here the family is one hypothesis.

## Multiple-testing count (fixed now, from research/ideas/*.json + scratch reads in the preregs)
Every NQ spec that enters at or after 14:00 and is flat by the close with a flow-into-the-close rationale (bdh_1550, exhaustion_fade,
exhaustion_fade__tape_rev, fri_pm_go, friday_derisk, half_hour_last, last_hour, last_hour_all, late_hv_pool, m3_volctl_close,
m4_eod_delta, m6_qr_gao_vix, opex_pm_fade, opex_pm_go, p2_cont1400, p2_cont1400_ss, quad_close, rv_close, ta_letf_1545_close,
ta_letf_1550_close, td_afternoon, w2_mend_close, wi_on_lasthalf, x23_intraday_mom, x23_letf_close_1530, x23_letf_close_1545)
+ scratch reads (practitioner P2 1 / 1.5 / 2 %, m3_volctl_d2 ×4, m3_cta_close ×4). Counted as IDEAS (spec ids + scratch ideas) and as
VARIANTS (parameter cells). Excluded: FOMC-afternoon specs (news, not flow), overnight / post-close specs.

## Family test (fixed now)
- Trades: each member's walk-forward trade file (each month traded with the variant best before it — no hand-picked parameter), first
  trade of the day. Pools, ONE trade a day, EARLIEST ENTRY wins (ties: list order):
  - **A (primary, decides):** p2_cont1400, m3_volctl_close, x23_letf_close_1545 (the three named forced-flow mechanisms; late_hv_pool is
    itself a pool of the first two and is not a member).
  - B (check): A + x23_letf_close_1530 + last_hour (every LETF/vol-control spec with a WF file).
  - C (check): every family member with a WF file except pure duplicates (late_hv_pool, p2_cont1400_ss, last_hour_all,
    exhaustion_fade__tape_rev) and quad_close (untestable).
- Cost main: 1.36 pts per MNQ round trip at today's size (+0.5 pt on stop exits); view 2 = readiness v2 (0.91 + 0.45 + 0.002 × 307 ATR,
  +0.5 on stops). Today's size = points × 307 / ATR.
- Statistic: t of per-trade net ÷ that day's ATR (as readiness), and R = net ÷ (stop × 307/ATR). Eras 2011-18 / 2019-24 / holdout
  2025-26. Sign-randomisation control (2,000 random direction flips, gross mirrored): share of flips with t ≥ observed.
- Bars: R9 t ≥ 3.0; family-adjusted bar = one-sided Bonferroni over the family's idea count (z at 0.05 / N_ideas); variant-count bar
  reported too. PASS = pool A t ≥ the family-adjusted bar AND every era > 0 AND holdout ≥ 30 trades with net > 0.
- Risk fit at 1 MNQ: stop $ (mean, 95th pct) vs 20 % of $2,000; 95th-pct one-year max drawdown (bootstrap of sessions, zero days
  included, 2,000 years) vs 50 % of $2,000.

## Results (2026-11-03; programs/late_flow_family.py → out/late_flow_family.txt; 5 s)
- Count: 26 spec ids + 3 scratch ideas = **29 ideas, 138 variants**. Bars: R9 t ≥ 3.00; family-adjusted (0.05/29) **t ≥ 2.92**; over 138
  variants t ≥ 3.38. Seven ids have no WF file (m4_eod_delta, m6_qr_gao_vix, quad_close, ta_letf_*, w2_mend_close, wi_on_lasthalf) —
  counted, not pooled.
- **Pool A** (p2_cont1400, m3_volctl_close, x23_letf_close_1545; earliest entry), main cost 1.36: 1,126 trades (74/yr), +7.3 pts =
  **+$14.6 per MNQ per trade**, R +0.038, **t 2.75**, PF 1.26, 10/16 years positive. Eras: 2011-18 +$14.2 (t 1.25) · 2019-24 +$14.1 (t 2.34) ·
  holdout 2025-26 +$22.6 on 65 (t 1.05). Sign-randomisation: 0.1 % of random-direction pools reach t 2.75. Readiness v2 cost: t 2.52.
- Risk at 1 MNQ: stop mean $350, 95th pct $614 (R11 needs ≤ $400); 95th-pct one-year drawdown **$2,422** (needs ≤ $1,000; median $1,136)
  for a mean year of +$1,079. It does not fit a 50K even at 1 micro.
- Checks: pool B (+ x23_letf_close_1530 + last_hour) t 2.94 but holdout −$1.3 on 116; pool C (the whole family, 15 members) t 1.54,
  2011-18 −$3.9, holdout −$3.1 — the family as a whole has no edge; what there is sits in the 14:00 LETF continuation and the
  vol-control short, the two members that were pooled BECAUSE they were the near misses (so pool A's t is itself optimistic).
- **Verdict: FAIL** — t 2.75 < family bar 2.92 (eras > 0 and holdout ≥ 30 net > 0 do pass), R +0.038 is half the 0.08 R floor, and the
  risk fit fails by 2.4×. Real in points, too thin per unit of prop risk. Closed as a family; m3_volctl_close forward paper record unchanged.
