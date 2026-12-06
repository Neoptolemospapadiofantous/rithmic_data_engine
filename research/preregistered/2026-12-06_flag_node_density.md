# Fat and thin zones of the volume profile on the evaluation's flags — pre-registered 2026-12-06, before any run

Founder 2026-12-06: "also lets test" + Instagram post DgkOn6GNFJ- (bpt.nq) → "do the tests as well", "hopefully to improve our
strat". The post: fat zones (high-volume nodes) = price chops, do not trade there; thin zones (low-volume nodes) = price flies
through; target the next fat zone.

Already closed in research/README.md and NOT re-run: profile shapes P / b / D and thin / double (2026-11-22, 11-24), value-area and
POC levels as trigger, filter and target (10-27, 11-01, 11-02, 11-03, 11-08), levels under the flag (11-25), LVN traverse (11-02).
The "put wall" needs weekly options data we do not have.

Not yet asked of the CURRENT list (arm F, `edge_lab_live/flags_abkcfg_trades.csv`, 3,199 flags 2010-07 → 2026-12-02): how much
volume traded at the flag's own entry price, and in the path to its target. That is this test.

## Measures (all known at the entry minute)
Profile = 1-minute NQ bars (edge_lab_live cache), each bar's volume spread evenly over its low → high, bins of 1/50 of the mean day
session range of the previous 14 sessions (at least 1 pt). Two profiles per flag: TODAY = 09:30 → the minute before the entry (flags
with under 15 minutes of profile are left out of the TODAY reads); YESTERDAY = the previous session 09:30 → 16:00.
- ENTRY density = volume in the entry price's bin ÷ the busiest bin. FAT ≥ 0.70, THIN ≤ 0.30 (a price outside the profile is 0).
- PATH density = mean bin volume between the entry and the target (capped at 3 R from the entry) ÷ the busiest bin. FAT ≥ 0.50,
  THIN ≤ 0.15.
Result per flag = net R: (points − 0.25 cost − 0.25 slip − 0.25 more when the exit was the stop) ÷ |entry − stop|.

## Judged: 4 reads (ENTRY and PATH × TODAY and YESTERDAY), the post's direction: THIN better than FAT
A read PASSES only if ALL hold:
- at least 100 flags in each class in each period (2010-19 and 2020-26);
- THIN mean R − FAT mean R > 0 in BOTH periods, with Welch p < 0.05 one-sided in each, Holm over the 4 reads on the pooled p;
- the pooled difference is larger than with the profile moved by −1.0, −0.5, +0.5 and +1.0 session ranges (all four);
- skipping the FAT class does not lower the list's total R in either period.
Only for a read that passes: the Lucid evaluation pass rate with the skip, through prop_pipeline.

VERDICT: PASS n of 4 / FAIL. Program research/programs/flag_node_density.py → out/flag_node_density.txt. Read-only; nothing here
changes the bot.
