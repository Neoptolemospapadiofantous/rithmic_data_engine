# 2026-11-09 — Arm F flags only on 10:00 path-agree days? (written before the run)

Founder: "check online what we can use to make the flags with an edge that no one has" → "fix the flag config and test lets test all".
The web turned up no published intraday flag edge; the one owned-data idea left is picking the DAY, not the flag. Tonight's ORB
target test (2026-11-09_orb_target.md) showed ORB 15 gap side earns 3-5× more on 10:00 path-agree days. This asks the same of flags.

Trades: arm F exactly as now configured (config/lucid50flex_flags_wide_config.json after the 2026-11-09 06:00 ET fix: 1m wide rule,
gap side, ≤ 2 a day, no green stop, target 2.0 × pole, earnings + CPI skip, flat 15:55), replayed by wick_flag_replay.cpp over the
edge_lab NQ cache 2010-07 → 2026-11-06. R = (pts − 0.25) ÷ (|entry − stop|); 1.0 pt cost shown as a stress.

Day read at 10:00 ET (orb_path_book.py, unchanged, not tuned here): eff = |close of 09:59 − 09:30 open| ÷ (09:30-09:59 high − low,
min 1 pt); AGREE = eff ≥ 0.55 AND the 09:30→10:00 move is on the gap side (arm F only trades the gap side, so AGREE = the flag's side
too). Only flags entered at or after 10:00 can use it; earlier flags are reported but untouched by the rule.

Rule tested: skip flags entered ≥ 10:00 on non-agree days.
PASS (all): (1) R of ≥ 10:00 flags on agree days minus non-agree days ≥ +0.10 in BOTH 2010-19 and 2020-26; (2) skipping the
non-agree ≥ 10:00 flags raises total net points (not just R) in both periods; (3) that gain beats ≥ 95 % of 1,000 draws that skip the
same number of randomly chosen ≥ 10:00 flags in the same period; (4) same sign of the agree − non-agree difference on ES (arm F
config replayed unchanged on the ES cache, R only); (5) holds at 1.0 pt.
Descriptive only (no pass bar): eff 0.45 / 0.65, the 2025-26 slice, 2 × size on agree days instead of skipping, flags before 10:00
split by the day's later agree read (look-ahead, explanation only).
One rule, one threshold: no multiple-testing correction beyond the random-skip control.

## Result (2026-11-09, programs/flag_path_agree.py → out/flag_path_agree.txt; trades scratch fa/nq.csv, fa/es.csv) — FAIL
Arm F as configured replays 3,068 NQ flags 2010-07 → 2026-11 (1,931 at or after 10:00). Bars: (1) PASS — ≥ 10:00 flags on agree
days +0.627 vs +0.361 R (2010-19, diff +0.27) and +1.070 vs +0.257 R (2020-26, diff +0.81); (2) FAIL — the non-agree flags still
earn (+1,158 / +2,040 net pts), so skipping them LOSES money in both periods; (3) FAIL in 2010-19 (the skip beats 64 % of random skips;
98 % in 2020-26 — but a smaller loss than random is still a loss); (4) FAIL — ES 2010-19 has the opposite sign (−0.23), ES 2020-26
agrees (+0.38), and arm F loses on ES overall; (5) the R gap holds at 1.0 pt (+0.32 / +0.81). Agree beats not in 11 of 17 years;
2025-26 +0.21 vs +0.09 R (45 vs 110 flags). Descriptive (not tested, would need its own pre-registration + a random-size control):
2 × size on agree ≥ 10:00 flags instead of skipping → 2010-19 +2,376 → +2,799 net pts, 2020-26 +8,436 → +10,884.
Reading: the 10:00 read RANKS flags (agree days roughly 2-4× the R) but does not find losers to cut; as a skip rule it fails, as a
size rule it is an untested hypothesis. Arm F stays as configured.
