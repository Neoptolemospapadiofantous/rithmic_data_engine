# 2026-11-06 — Gap-side wick flags: battery 8, the target chosen by regime (written before the run)

Founder: "can we switch profit takes based on atr. or how more propable the day will be continuation … or session". Base = arm D,
NQ 2010-07 → 2026-11-05, wick_flag_replay.cpp, net R at today's cost (flag_battery7.py formula). Read-only;
research/programs/flag_battery8.py.
Target menu: k × the pole, k ∈ {0.75, 1 (the bot), 1.25, 1.5, 2} (replays EXIT_TGT=k; k = 1 = the base replay).
Four regime splits, each known at the entry, each into terciles with cuts from 2010-18:
T1 ATR REGIME — the day's edge_lab ATR ÷ its median over the prior 250 sessions.
T2 FORECAST SESSION SIZE — the M_OPEN range forecast of 2026-11-06_range_forecast_gate.md (fit on 2010-18).
T3 CONTINUATION SO FAR — at the entry minute, the trade-direction move from the 09:30 open to the last completed 1-minute close ÷ the
   session's high − low so far (the path's efficiency in the trade's direction).
T4 SESSION TIME — entry 09:45-10:14 / 10:15-10:44 / 10:45-11:00 (fixed buckets).
Rule: per bucket, the k with the best R per trade on 2010-18; frozen; applied to 2019-22 and 2023-26 (a trade's R comes from the replay
of its bucket's k, matched by date + entry minute + chart; a trade missing from that replay counts 0).
PASS (each split, 4 tests → p ≤ 0.0125): per session vs the base > 0 in BOTH 2019-22 and 2023-26, paired session bootstrap p ≤ 0.0125,
AND per session vs the single best k chosen on 2010-18 > 0 in both eras (else it is a target size change, not a regime switch).
Descriptive: R per trade by bucket × k for every era.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_battery8.py → out/flag_battery8.txt; replays out/flag_battery8/k{0.75,1.25,1.5,2}.csv, k1 = the
base). **All four FAIL.** Every split beats the bot's k = 1, but none beats one bigger target for all trades (k = 2, the best single k
on 2010-18), so the regime adds nothing over simply aiming further:
| split | vs base 2019-22 / 2023-26, p | vs single k 2 2019-22 / 2023-26 |
|---|---|---|
| T1 ATR regime | +0.078 / +0.001 R/session, p 0.024 | −0.025 / −0.065 |
| T2 forecast session size | +0.055 / +0.065, p 0.009 | −0.048 / −0.001 |
| T3 continuation so far | +0.059 / +0.015, p 0.050 | −0.045 / −0.051 |
| T4 session time | +0.092 / +0.072, p 0.003 | −0.011 / +0.006 |
Descriptive, R per trade (2010-18 / 2019-22 / 2023-26): k 0.75 +0.14/+0.31/+0.19, k 1 +0.26/+0.44/+0.34, k 1.25 +0.19/+0.59/+0.50,
k 1.5 +0.25/+0.69/+0.53, k 2 +0.32/+0.72/+0.51. The target size itself was already searched (2026-11-05_flag_level_opt.md L4,
flag_pbo.md → wf_tgt_k 1.25 on paper, arm E); this battery does not re-open that choice.
