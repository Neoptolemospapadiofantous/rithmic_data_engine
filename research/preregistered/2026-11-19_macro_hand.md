# Macro conditions known before the open, on the two hand trades (pre-registered 2026-11-19, before the run)
Founder: "is there anything we can do macro wise" (after the seasonality result). Program research/programs/macro_hand.py →
out/macro_hand.txt. Trades: arm F flags (out/flags_abkcfg_trades.csv) and the 10:00 momentum trade (card rule + 0.15 ATR scale-out),
net R at $5. Data: data/regime/VIX_History.csv, VIX3M_History.csv, data/edge_lab/cache/macro.csv (date, 10-year, 2-year, dollar, VVIX,
SKEW; ends 2026-10-15), NQ RTH closes from data/edge_lab/cache/NQ.csv (continuous contract: roll jumps blur the averages a little).
Every condition uses the PRIOR session's close only.

Seen before (ledger): on OTHER bases — "VIX fell ≥ 3 % yesterday" passed on gap retest / ORB15 / 5m flag (2026-11-01); exploratory
on older flag lists: side of the 50- / 200-day average, last 20 sessions with the trade, higher VIX (flag_regime). Never run on arm F's
list or on the 10:00 trade. Those priors make C1, C6, C7, C8 confirmations, not blind tests.

Conditions: C1 VIX fell ≥ 3 % · C2 VIX rose ≥ 3 % · C3 VIX ≥ 20 · C4 VIX < 15 · C5 VIX > VIX3M · C6 trade on the side of the 200-day
average · C7 trade on the side of the 50-day average · C8 last 20 sessions' move with the trade · C9 10-year yield moved ≥ 5 bp
(either way) · C10 VVIX ≥ 100 · C11 yesterday closed in its top or bottom fifth on the trade's side (IBS ≥ 0.8 long / ≤ 0.2 short).
For each condition and each trade, two verdicts:
- SIZE-UP PASS: net R per trade inside the condition > all trades in 2010-19, 2020-24 AND 2025-26 (≥ 20 trades each) AND the
  inside-minus-outside difference has t ≥ 2 over 2010-26.
- SKIP PASS (skip the condition's days; the 2026-11-10 filter rule): inside net R < 0 in 2010-19 AND 2020-26, outside > all in both,
  2025-26 outside ≥ all, outside total ≥ 90 % of all in 2020-26.
44 looks (11 × 2 trades × 2 verdicts): about 1 false PASS expected by chance; one isolated PASS is a lead. A PASS here is a sizing
candidate for the forward record, not a rule.
