# 2026-11-05 — What makes a flag day? Three pre-open / pre-entry drivers (written before the run)

Founder, after the 2026-11-05 sell-off (NQ gapped −364 pts while ES gapped −14; NQ −5.2 % open→close, 1,510-pt range = 3.3 × ATR; AI /
chip rout, Qualcomm earnings the evening before; every flag book took the 09:51 1 m short to its +6 R target): "what are the
characteristics of the day and can we find a way to identify what pulled the price down" → "do all". Read-only;
research/programs/flag_day_drivers.py. Three tests → each must reach p ≤ 0.0167 (Bonferroni over 3).

## Common data
Gap-side flags = arm D's rule (out/flag_tf_series/tf_12345.csv, 2010-26), net R per trade on its own stop at today's cost (flag_pbo.py
formula). Outcomes: R per trade, and R per SESSION (sum of the session's trades, 0 when none — so frequency counts). Sessions = RTH
days of data/edge_lab/cache/NQ.csv. Cut points are fixed on 2010-18; verdicts read 2019-22 and 2023-26 separately.
Permutation p: the feature's label shuffled across sessions within each year (5,000), two-sided on the diff.

## T1 — tech-led gap (known at 09:30)
EXCESS = sign(NQ gap) × (NQ gap % − ES gap %), gap % = 09:30 open vs the prior full RTH session's last close (15:59 bar), each market
its own. A large EXCESS = NQ gapped further than the broad market in its own direction (2026-11-05: about +1.1 %).
PASS: top 2010-18 tercile of EXCESS vs the other two: R per session diff ≥ +0.10 in BOTH 2019-22 and 2023-26 and p ≤ 0.0167
(2019-26). Then: a paper variant / a /flags marker — never an arm change.

## T2 — wider earnings list (known before 09:30)
Results releases (SEC EDGAR 8-K item 2.02, the same method as inputs_earnings/megacap_earnings_edgar.txt) of 15 more large NQ members
that file 8-Ks: AVGO COST NFLX AMD QCOM ADBE PEP CSCO TMUS INTC AMAT TXN INTU MU LRCX, mapped by the engine's rule (prior full
session's 16:00 → this session's 09:30). X = sessions reached by one of these and by NONE of the 7 mega-caps (those are already
skipped by wf_skip_news). Gap-side flag trades on X sessions vs on sessions with no release at all, R per trade.
PASS (two-sided): |diff| ≥ 0.15 R, n(X) ≥ 80, same sign in 2010-18 and 2019-26, p ≤ 0.0167. Worse → candidate to extend the skip;
better → candidate marker. Either way a paper variant first.

## T3 — wide opening → size up (known at 09:45, before every flag entry)
VOLA = the 09:30-09:44 range ÷ the mean of the same range over the previous 20 sessions. W = top 2010-18 tercile.
Step 1 (per unit of risk): gap-side flag trades on W sessions vs others, R per trade. PASS: diff ≥ +0.15 R in BOTH 2019-22 and
2023-26, p ≤ 0.0167. Sizing only helps if a W trade earns more PER UNIT OF RISK, not just more often.
Step 2 (only reported if step 1 passes): the audited Lucid model (account_per_strategy.account) — flags-only account and the L0 lineup's
flags slot at $130 normally and $260 on W sessions vs $130 always, P(paid ≤ 6 months) and P(never), 50 % and 0 % edge.

## Results
(appended after the run)
Run 2026-11-05 as written (research/programs/flag_day_drivers.py → out/flag_day_drivers.txt). New input:
inputs_earnings/nq_large15_earnings_edgar.txt (1,059 releases 2010-26, ~4 a year per company). **All three FAIL.**
- T1 tech-led gap: top tercile (NQ gap ≥ 0.111 % beyond ES) vs rest, R/session: +0.058 (2010-18), −0.007 (2019-22), −0.133 (2023-26);
  p 0.50. A tech-led gap does not make a better flag day. (2026-11-05 itself is not in the bar cache, which ends 2026-10-16.)
- T2 wider earnings list: +0.43 R/trade 2019-26 on the 15-company sessions (n 131) but −0.25 in 2010-18 — the sign flips, and p 0.21.
  Unlike the 7 mega-caps (where flags lose), nothing stable here. No skip, no marker.
- T3 wide opening: per trade +0.517 (2010-18) and +0.443 (2019-22) but only +0.075 in 2023-26; p 0.28 → FAIL. Per session +0.22 /
  +0.23 / +0.04. The effect is real-looking in the older data and has faded in the last three years; no sizing rule. Keep watching it
  forward — it is the closest of the three.
