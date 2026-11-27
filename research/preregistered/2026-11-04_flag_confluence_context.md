# 2026-11-04 — Wick flags × market confluences (written before the run)

Founder: "so what do we run now. test confluences as well". The flag-SHAPE search (2026-11-04_flag_clusters.md) found nothing; this asks
whether the REST of the market agreeing with the flag helps. Read-only; research/programs/flag_confluence_context.py. Trades and outcome
as in the cluster study (the bot's flags, out/wick_flag_replay_A_feat.csv; net R at today's cost). Every confluence uses only data
known before the flag's entry minute (NQ / ES 1-minute cache incl. overnight bars, CBOE VIX closes before the day, Book M's
walk-forward trades with an earlier entry).

## Confluences (each: AGREES with the flag's side / DISAGREES / n.a.)
K1 gap: 09:30 open vs the prior RTH close. K2 prior day: prior RTH close vs its open. K3 opening range: entry beyond the 09:30-09:44
high (long) / low (short). K4 prior-day level: entry beyond the prior RTH high / low. K5 overnight level: entry beyond the overnight
(16:00-09:29) high / low. K6 ES: ES's last close before the entry on the same side of its 09:30 open. K7 60-minute trend: the close
60 minutes before the entry below (long) / above (short) the entry. K8 Book M: the 10:00 pair or the cascade took a trade that day
BEFORE the flag, same side = agree, other side = disagree. K9 VIX level: prior close ≥ 20 (agree = elevated, for both sides).
K10 VIX change: prior close fell vs the day before (agree = fell). Plus SCORE = number of agreeing confluences among K1-K8.

## Reads and decision (same protocol as the cluster study)
Discovery 2010-22 / confirmation 2023-26: agree vs disagree mean net R, n, t; SCORE buckets. Walk-forward 2016-26: each year take the
flags on which the confluence chosen from earlier years (best agree − disagree, ≥ 100 trades each side) agrees. Chance: 20 shuffles
within year. A confluence counts only if on 2023-26 agree − disagree ≥ +0.15 R with ≥ 60 trades a side and agree > 0, AND the
walk-forward pooled taken − all ≥ +0.1 R beating ≥ 19 / 20 shuffles. Otherwise the flags stay unfiltered.

## Results
(appended after the run)
Run 2026-11-04 ~17:50 ET as written (out/flag_confluence_context.txt; 2,986 flags).
**K1 GAP PASSES.** Discovery agree +0.291 R (n 1,186, t 3.4) vs disagree −0.000; confirmation 2023-26 agree +0.294 (n 338, t 1.8) vs
disagree −0.255 (n 307), diff +0.55 R. Walk-forward chose K1 in every year 2016-26: taken +0.304 R (n 1,040, t 3.2) vs all flags
+0.152 → +0.152 R, beats 20/20 shuffles (shuffle max +0.072); better than all flags in 8 of 11 years (2016, 2020, 2026 not; 2026 = 32
trades). Same direction as the 2026-10 flag review (gap with the flag +0.33 / +0.42 R, against −0.09 / −0.20).
Others fail: K4 prior-day level passes the confirmation bar (+0.161 n 327 vs −0.084, t 1.0) but is never the walk-forward pick;
K2, K5, K10 +0.11-0.14 diffs; K3 opening range and K9 VIX ≥ 20 reverse on 2023-26; K6-K8 have too few disagreeing trades; the
confluence SCORE does not hold (7-8: +0.32 → +0.17 t 0.8).
**Verdict: one confluence — take a flag only when it is on the side of the morning gap.** Next: forward test as paper variant wf_gap
and dry arm D (arm B + gap filter), judged like the others; not applied to the running arms (they stay as pre-registered).
