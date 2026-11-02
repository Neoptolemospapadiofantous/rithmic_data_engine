# 2026-11-01 — Online round 3 (founder: "check online … strategies that could work and test on NQ"); candidates from the literature agent

Written BEFORE the run. edge_lab NQ 2010-07 → 2024-12, ES confirm, 2025-26 holdout; PASS = edge_lab PASS. Each with its control.
1. **Third-Friday SOQ reversal** (Baltussen–Terstegge–Whelan, "The Derivative Payoff Bias", SSRN 4562800: ES drifts up into the
   3rd-Friday 09:30 settlement and fully reverts by noon, +24 bps net per event, t 3.5, 16 of 19 years; also in the Nasdaq-100):
   `opex_soq` — on the 3rd Friday at 09:30 SHORT, flat 12:00; variants: all 3rd Fridays / quarterly only (`q`), only when the
   overnight leg was positive (`up`: open > prior close), stop none / 0.5 ATR. Control `opex_soq_not`: the same short on every
   NON-opex Friday. The prop-legal half only (the Thu-close → Fri-open long is overnight).
2. **FOMC announcement reversal** (Baglioni–Ribeiro, SSRN 4182628: at 13:50 on FOMC days fade the prior 24-h move, exit at the
   close; strengthened after 2011): `fomc_rev` — at 13:50 on FOMC days dir = −sign(px − prior close), flat 15:55, stop none / 0.5
   ATR. Control `fomc_rev_not`: the same on non-FOMC days.
3. **Lunch effect** (Dujava 2024, SSRN 4934614: short 11:00→12:00, long 12:00→14:00): `lunch_short`, `lunch_long`, no stop.
4. **Two-day deterioration of the opening order-flow imbalance → next-day long** (Quantpedia 2026-09-24, SPY 2021-26): Python on the
   NQ cache's aggressor volume (2023-03+): OFI = buy − sell volume 09:30-10:00; two consecutive daily declines → long next session
   09:30 → 15:55 (the prop-legal form) and 15:59 → next 15:59 (the paper's form, overnight). ~3 years only — a description, not a verdict.
Not testable here: the 60/40 rebalancing signal (needs 10-year note futures), the 0DTE net-gamma reversal (options OI), the retail TRF
share (Algoseek fields).

## Results (data/edge_lab/reports/*.md; scratchpad full/reports/opex_soq__full.*)
1. `opex_soq` **PASS on 2010-24 but thin and era-bound**: 67 OOS trades (4/yr), +16.7 pts/trade, PF 1.98, win 46 %, controls 97/100/96 %,
   6/7 robustness — yet 2010-18 is NEGATIVE (−7.8 pts/trade on 27, t −2.3), 2019-24 +33 (40 trades), and the 2025-26 holdout −2.2 on 9
   (2026: −117 on 2). The full-history run FAILS at controls. Control `opex_soq_not` (ordinary Fridays) −3.5 → the settlement does matter,
   but 4 events a year since 2019 cannot carry an account and the pre-2019 sign is wrong. Status: watch item, not a leg. (The `q`
   quarterly variants returned 0 trades — the DSL `month` fact is not what the spec assumed; the all-expiries result stands.)
2. `fomc_rev` FAIL at screen (−9.9 pts/trade on 65: the 13:50 fade LOSES on NQ FOMC days; control −0.4). Not transferable from ES 1997-2020.
3. Lunch effect FAIL both legs (−0.5 / −0.1).
4. OFI two-day deterioration → see below.
4. OFI two-day deterioration (out/ofi_2day.txt, 761 sessions 2023-03 → 2026-10, 129 signals): prop-legal form (next session 09:30→15:55)
   −9.0 pts (t −0.4); the paper's overnight form +52.7 vs +22.0 on all days (t 0.9). Noise on this sample; not adopted.
