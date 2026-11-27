# 2026-11-05 — Gap-side flags: robustness and accounts (written before any run)

Founder: "fair. what else can we test" → "test all". Read-only (tests 1-6); test 7 is a validation-script fix. Trades: the bot's rule
via research/programs/wick_flag_replay.cpp; accounts via the audited model (final_audit_accounts.py lucid50: Lucid Flex 50K published
rules + 50 % consistency add-on, real session clock, ≤ 4 purchases, $45.15 fee, half edge / zero edge). Net R = own stop, today's cost.

1 ES, GAP SIDE. Arm D's rule on the ES 1-minute cache (unchanged settings; cost 0.5 pt + 0.25 on stops, today's ES ATR 57). PASS
  (second market for the gap finding): gap side net R > 0 in 2010-18, 2019-22 and 2023-26, pooled t ≥ 2, and gap side − all flags > 0.
2 AFTER 11:00. Arm D's rule with entries to 15:00 (wf_to 330); net R by entry window 09:45-11:00 / 11:00-13:00 / 13:00-15:00.
  Extend the window only if a later window is > 0 on 2010-22 AND 2023-26 with pooled t ≥ 2.
3 GAP STILL OPEN AT ENTRY. Gap-side flags split by whether the entry is still beyond the prior RTH close (bull: entry > prior close).
  A filter only if on 2023-26 open − filled ≥ +0.15 R with ≥ 40 trades a side and the same sign on 2010-22.
4 GAP FLAGS AS AN ACCOUNT. 1 and 4 accounts trading arm D (evaluation $130 and $260 per flag, funded $130 or the gap retest).
5 BOOK M + GAP FLAGS ON ONE EVALUATION. Each evaluation day = Book M's trade + arm D's flags (day P&L summed), 4 accounts; funded =
  gap retest.
6 LINEUP. Book M · Book M · cascade · gap flags (funded gap retest) vs the current best (M · M · cascade · all-flags) and M×4.
  Tests 4-6 replace a lineup / plan only if at half edge P(≥ 1 paid ≤ 3 months) rises ≥ 5 points or the median first payout falls
  ≥ 0.5 month, with P(none) not higher, in 2019-24 AND 2025-26, and the gain beats the same change at zero edge.
7 PARITY ON FILLS. scripts/multi_parity.sh compares the dry book's FILLS (live_trades) with the replay, not only the logged signals
  (2026-11-04: signal logged, entry refused by the daily loss limit, parity said OK).

## Results
(appended after the run)
Run 2026-11-05 ~02:00 Cyprus as written (out/gap_flags_es.txt, gap_flags_window.txt, gap_flags_open.txt, flag_gap_accounts.txt).
1 ES GAP SIDE — FAIL. ES arm-D rule: −0.081 / −0.006 / −0.183 R (2010-18 / 2019-22 / 2023-26), all −0.085 (t −1.3); all ES flags −0.119.
  The gap side is better than all flags on ES too, but not positive after ES's cost (its tick is ~5× larger vs its range).
  The gap finding stays an NQ-only result.
2 AFTER 11:00 — PASS for 11:00-13:00 (borderline): +0.197 R (2010-22, t 1.6) / +0.366 (2023-26, t 1.4), pooled +0.227 (t 2.0);
  13:00-15:00 −0.163 / +0.178, pooled −0.101 — no. (09:45-11:00 +0.298 / +0.304.) → paper variant wf_gap_1300 (forward), not the arms.
3 GAP OPEN AT ENTRY — not testable: every gap-side flag has the gap open at entry by construction (the context requires price beyond
  the 09:30 open on the gap's side, and the open is beyond the prior close).
4 GAP FLAGS AS AN ACCOUNT — FAIL. 1 account $130: paid ≤ 6 mo 5 %, none 75 % (2019-24); $260: 20 % / 54 %; 4 accounts 18 % / 49 %.
5 BOOK M + GAP FLAGS ON ONE EVALUATION — FAIL. 1 account none 30 → 44 % (2019-24), 28 → 61 % (2025-26) at the same 3.7-month first
  payout; 4 accounts none 16 → 32 %.
6 LINEUP — no change. M · M · cascade · gap flags 29 % / 65 % / none 6 % / 4.2 mo vs all flags in that slot 31 % / 67 % / 7 % / 3.8 mo
  (2019-24); 2025-26 none 22 % both.
7 PARITY ON FILLS — DONE. scripts/multi_parity.sh now reports the book's fills (live_trades) and names the refusal; 2026-11-04 now
  reads "FILL MISMATCH: replay entry not filled: path_dir LONG 10:00 — [OM] Signal rejected by risk: daily_loss_limit". flags_daily.sh
  counts fills per arm against the replay.
