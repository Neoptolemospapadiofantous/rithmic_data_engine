# The 10:00 hold with the 60-minute trend — confirmation on ES (pre-registered 2026-11-27, before any run)

Founder 2026-11-27: "0.2 is still a lot no?" (on the one lead of `2026-11-27_htf_bias_confirmation`) → offered an ES check → "yes do number 2".
Lead on NQ (post hoc there, not a pass): the 10:00 hold earned more when its side agreed with the 60-minute trend at 09:30 —
kept − rest +0.28 / +0.36 / +0.41 R (2010-19 / 2020-26 / last 2 years), p 0.24 / 0.22; and with the 50-session trend since 2020 (+0.53 R, p 0.081).
ES has not been looked at for either read.

## ES trade list
The same rule on ES: research/programs/inputs_hold/hold_es.json = hold_m1_1000.json with symbol ES, cost 0.10 pt ($5 a contract), confirm NQ;
`build-exp/edge_lab run` on the hole-filled cache → out/hold_es_edge_lab/reports/hold_es.wf_trades.csv. R = (gross points − 0.10) / stop distance.
(The lab also prints its own verdict on the ES trade itself — reported, not part of this test.)

## Biases (from ES 1-minute bars, known at 09:30 ET; the trade enters at 10:00)
- **H1** — the 09:30 open above / below the 20-bar EMA of 60-minute closes, bars completed before 09:30.
- **D50** — the prior 16:00 close above / below the average of the last 50 session closes.
kept = the trade's side agrees with the bias.

## Verdict per read — CONFIRMED needs all, else NOT CONFIRMED
1. ≥ 30 kept and ≥ 30 rest trades in P1 (→ 2019-12-31) and in P2 (2020-01-01 →).
2. kept − rest > 0 in P1, P2 and L2 (2024-11-06 →).
3. Two-sided random-drop p (5,000 draws, seed 20261127) over ALL ES trades ≤ 0.05 after Holm over the two reads.
If H1 is confirmed it becomes a forward-test candidate for the 10:00 trade (its own registration before any config change). If not, the
NQ lead is closed as chance.

Program research/programs/hold_h1_bias_es_confirm.py → out/hold_h1_bias_es_confirm.txt. One run.
