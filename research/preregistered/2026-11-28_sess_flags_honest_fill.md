# Session flag books with the honest trail fill (pre-registered 2026-11-28, before any run)

Founder 2026-11-28: "re-run the session flags with the honest fill".

Why: `wick_flag_replay` booked a 0.5 R trail exit at the stop price even when the 1-minute close had already passed the new stop; the
executor exits at the market (dry trade 381, 2026-11-20). With `GAP_FILL=1` the NY arm F 0.5 R trail went from +1,469 to +28 pts over 5
years (out/trail_gap_fill_check.txt). The seven dry books `flags_sess_*` run on the research case of 2026-11-09_flag_sessions_quick_exit.md
(Correction: "0.5 R trail, both sides, NQ 2020-26 positive in every window at $5"), which used the optimistic fill.

## Run
The seven DEPLOYED configs `config/flags_sess_{asia,china,london,pre,0830,midday,last}_config.json` (both sides, 0.5 R trail, no target,
their own entry minutes), replayed by `build-exp/wick_flag_replay_gapfill` with `TRAIL_R=0.5 TRAIL_ARM=0 TRAIL_NOTGT=1`, the overnight /
pre-market windows via `SESS_START` / `SESS_LEN` = the config's `wf_sess_start` / `wf_sess_len` (the strategy then sees a 09:30 session, as
in the original research and on the /flags panel); midday and last hour inside the NY session. Data: the hole-filled cache
`databento_20261110/cache_filled` NQ and ES, 2010-07-01 → 2026-11-05. Each run twice: as before, and with `GAP_FILL=1`.
R = (points − cost) ÷ initial risk; cost $5 a contract = NQ 0.25 pt, ES 0.10 pt. Periods 2010-19 / 2020-26.

## Verdict per window, on the GAP_FILL=1 run only
- PASS: NQ R/flag > 0 in 2010-19 and in 2020-26, 2020-26 t ≥ 3.0, ES R/flag > 0 in both periods.
- CANDIDATE (what the books were started on): NQ 2020-26 R/flag > 0 with t ≥ 2.0.
- else FAIL.
Overall VERDICT line: the count of PASS / CANDIDATE / FAIL windows.

## Printed without a verdict
The as-before column (control: should be close to the 2026-11-09 numbers — $/trade 2020-26 at 1 NQ: 08:30 +46, Asia +22, London +13,
pre-market +11, China +9, midday +10, last hour +11; the cache now has the 2026 hole filled, so not identical), $ a trade and $ a year at
1 NQ, share of exits whose fill changed, years positive 2020-26, and the dry books' own forward record 2026-11-10 → 11-27 from live_trades.

No rule or book changes from this run; stopping a dry book is the founder's decision.
Program research/programs/sess_flags_honest_fill.py → out/sess_flags_honest_fill.txt. One run.

## Amendment 1 (2026-11-28, after the first start crashed with no result printed)
A relabelled window returned 0 trades: the deployed configs also carry the real clock in `win_start` / `win_end` / `session_open_*` /
`eod_flatten_*`. For the five relabelled windows these are set to the NY values (930 / 1555, 09:30, 15:55) along with `wf_sess_start` 930 /
`wf_sess_len` 390; every `wf_*` rule key stays the deployed one. Midday and last hour run the deployed file untouched. `SMOKE=1` prints
trade counts only. Nothing else changed; no result had been printed.
