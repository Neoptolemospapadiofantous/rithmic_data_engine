# The three leads of 2026-11-26 — confirmation on ES (pre-registered 2026-11-26, before any run)

Founder: "continue". Yesterday's two runs left three leads, all found on NQ lists. A lead found on one list is confirmed or
dropped on data it has not seen: the same rule on ES.

## Leads (definitions frozen from the NQ runs; the credit one with the honest publication lag)
- L1 CASCADE after credit widened: Moody's Baa − 10-year spread up over 5 sessions, last observation dated at least 2 calendar
  days before the trade (the follow-up check's lag) → take-only. NQ: +0.21 / +0.18 R vs +0.06 / +0.10.
- L2 FLAGS in VIX backwardation: VIX ÷ VIX3M ≥ 1 at the prior close → better. NQ: +1.19 / +1.12 vs +0.31 / +0.43 R.
- L3 FLAGS in option-expiry week (Monday-Friday of the 3rd Friday) → worse. NQ: +0.21 / −0.21 vs +0.41 / +0.67 R.

## Data
ES lists, results unchanged: es_cascade__full.wf_trades.csv (edge_lab_filled) for L1; out/flags_abkcfg_trades_ES.csv (the arm F rule
on ES bars) for L2 and L3. Cost $5 a contract = 0.10 ES point. R = (points − 0.10) / stop distance. P1 2010-19, P2 2020-26.

## Verdict per lead — CONFIRMED needs all, else DROPPED
1. ≥ 30 kept and ≥ 30 rest trades in each period.
2. kept − rest has the lead's sign in P1 and in P2.
3. 2010-26 pooled, one-sided random-drop p (5,000 draws, seed 20261126) ≤ 0.05 after Holm over the three leads.
A confirmed lead becomes a forward watch line in the daily report (no rule change); a dropped lead is closed.

Program research/programs/leads_confirm_es.py → out/leads_confirm_es.txt. One run. No rule changes after.
