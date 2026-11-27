# 2026-11-04 — Wick flags: forward variants on the paper fleet (written before any forward trade)

Founder: "how can we overview validate and optimize" (the flags) → "do all". History cannot pick improvements honestly (2025-26 seen,
the family searched ~250 times), so candidate changes run FORWARD, side by side, on the paper engine (same sessions, no extra
executors, no money). Each candidate was suggested by EARLIER research, not by today's data.

## Paper ids (config/paper_fleet.json, family "flags", engine trend mode wick_flag, 1 MNQ per strategy, fleet costs)
| id | change vs the base rule | where the idea came from |
|---|---|---|
| wf_base | none — paper twin of dry arm A (1-5m, 09:45-11:00, measured move, green stop, ≤ 5) | docs/flags_playbook.md |
| wf_book | + imbalance_max 0.45 (paper twin of dry arm C) | 2026-10-24 order-flow sweep near miss "fade the book" |
| wf_2to5 | wf_tfs "2,3,4,5" (no 1-minute chart) | 2026-11-04 parity: 1m same-minute stop-outs; 1m alone t 1.2 |
| wf_first_pb | wf_first_pb true (first flag of the leg on its chart) | flag_review2 (2026-10-20): the strongest filter both sides |
| wf_one_day | max_daily_trades 1 | flags_green_stop: most of the money is the first flag of the day |
| wf_be1r | be_r 1 (stop to break-even at +1 R; paper only, the executor refuses be_r) | flag exits research: trailing helped |

Paper vs dry: the paper fleet's own per-strategy loss halt (−$250 per MNQ) replaces the arm's −$300 at 3 MNQ, and fills are the paper
broker's; so variants are compared with wf_base, never with the dry arms in $.

## Decision (at 60 flag-days of wf_base, ≈ 7 months; interim look at 30, no decision)
Per variant vs wf_base, on net R per trade (P&L ÷ the trade's own risk): a variant WINS if its net R per trade exceeds wf_base's by a
margin with t ≥ 2.2 (Bonferroni for 5 comparisons at one-sided 5 %, 2.33 ≈ 2.2 with the forward-data allowance) AND it keeps ≥ 30 %
of wf_base's flags AND its worst day is not worse. A winner earns a dry executor arm (then 40 forward trades before any account).
wf_base itself is judged like arm A (net positive, net R > 0 at t ≥ 1.5). No parameter of any variant changes during the test.

## Amendment — wf_gap (2026-11-04 evening, before any forward trade)
wf_gap = wf_base + `wf_gap true` (flags only on the side of the morning gap; source 2026-11-04_flag_confluence_context.md). Judged
with the other variants (6 comparisons now; the t bar stays 2.2).

## Amendment — wf_gap_1300 (2026-11-05, before any forward trade)
wf_gap with entries to 13:00 (wf_to 210), from 2026-11-05_gap_flags_battery.md test 2. Compared with wf_gap (not wf_base) by the same rule.

## Amendment — variants re-based on the gap rule (2026-11-05, before any forward trade)
Founder: "we must optimize the flags as much as possible" — "no overfit". The gap side is now the rule (arm D), so the tweaks are tested
ON TOP of it, each against wf_gap (not wf_base), by the same rule (Bonferroni: 6 comparisons, t bar 2.2, keep ≥ 30 % of wf_gap's flags,
worst day not worse), judged at 60 of wf_gap's flag-days (≈ 12 months; interim at 30):
| id | change vs wf_gap | evidence before the forward test |
|---|---|---|
| wf_gap_t125 | target 1.25 × the pole (wf_tgt_k 1.25) | PBO 0.07 (2026-11-05_flag_pbo.md): the longer target is the in-sample pick 90 % of splits and holds OOS; +0.04 R/trade 2010-26 |
| wf_gap_book | + imbalance_max 0.45 | book-fade near miss (2026-10-24), arm C on the gap rule |
| wf_gap_2to5 | no 1-minute chart | 1m same-minute stop-outs |
| wf_gap_firstpb | first flag of the leg only | flag_review2 strongest filter (2026-11-05 levers: = base on history) |
| wf_gap_be1r | stop to break-even at +1 R (paper only) | 2026-11-05: worse on history (+0.17 vs +0.29) — kept as the forward control for "managing" trades |
| wf_gap_oneday | one flag a day (max_daily_trades 1) | most money is the first flag of the day |
