# 2026-11-05 — Choose the flag chart by the morning's volatility / volume (written before the run)

Founder: "each set up on each chart should be determined by how much volume and volatility there is in the market. so for example
today the set up is obviously on the 3m" (a 3-minute gap-side flag at 12:24 ET on 2026-11-04). Read-only;
research/programs/flag_tf_by_vol.py.

## Data
Arm D's rule (gap-side wick flags, measured move, $130 risk, one position at a time, stop once green) replayed by wick_flag_replay.cpp
2010-26 three ways (out/flag_tf_series/): all charts 1-5 m (tf_12345 = the rule), only 1-2 m (tf_12), only 3-5 m (tf_345). Net R per
trade on its own stop at today's cost (the flag_pbo.py formula); a day's result = the sum of that day's trades (0 if none).
Known at 09:45 ET (before every entry — the window opens 09:45): VOLA = the 09:30-09:44 range ÷ the mean of the same range over the
previous 20 sessions; VOLU = the 09:30-09:44 volume ÷ the same mean. Bars: data/edge_lab/cache/NQ.csv.

## Rule (fixed now; parameters chosen on 2010-18 only)
For each feature separately: threshold = its 2010-18 median; the mapping (high → 3-5 m & low → 1-2 m, or the reverse) = whichever has
the higher mean day result on 2010-18. Then applied unchanged to 2019-26.

## Judged on 2019-26 (and its halves 2019-22, 2023-26)
Mean day result (R per session) of: RULE, ALL (1-5 m, the current rule), ALWAYS 1-2, ALWAYS 3-5, and RANDOM (each day's chart group
by a coin flip, 5,000 runs). Two features are tested → each must reach p ≤ 0.025 (Bonferroni).
PASS: RULE > ALL and RULE > the better ALWAYS, in 2019-22 AND 2023-26, and RULE beats RANDOM with p ≤ 0.025 on 2019-26.
A pass becomes a paper variant only (wick_flag with a per-day chart choice needs an engine knob); nothing changes in any arm.
Reported, not decisive: the same split by chart group per volatility tercile.

## Results
(appended after the run)
Run 2026-11-05 as written (research/programs/flag_tf_by_vol.py → out/flag_tf_by_vol.txt; 3,800 sessions, 964 flag-days).
**Both FAIL.** VOLA (range): 2010-18 picked high → 1-2 m; 2019-26 RULE +0.115 R/session vs ALL +0.141, ALWAYS 1-2 +0.139, p 0.32
vs random. VOLU (volume): 2010-18 picked high → 3-5 m (the OPPOSITE mapping — itself a sign there is nothing stable); 2019-26 RULE
+0.115 vs ALL +0.141, p 0.33. Watching every chart (the current rule) beats choosing a chart group in every period.
Descriptive only, not acted on (needs its own pre-registration): flag days after a WIDE 09:30-09:44 range (top tercile vs the prior
20 sessions) earn the most on every chart group — all charts +0.234 R/session vs +0.096 (low) and +0.005 (middle).
