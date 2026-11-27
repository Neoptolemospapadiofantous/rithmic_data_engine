# 2026-11-04 — Forward test: NY wick flags, fixed 3 MNQ vs risk-sized, side by side (dry run)

Founder: "both, run them side by side". Written before any forward trade. The two dry-run executors trade the SAME rule (trend mode
wick_flag: 1-5 min charts, both sides, entries 09:45-11:00 ET, stop past the wick, measured-move target, one position at a time, stop
once the day is green, −$300 closed, ≤ 5 trades) on the collector's feed:
- A `lucid50flex_flags` (tag WICK_FLAG_LUCID50F): 3 MNQ every flag.
- B `lucid50flex_flags_risk` (tag WICK_FLAG_RISK_LUCID50F): $130 of risk per flag at its own stop, 1-10 MNQ.
Nothing is tuned during the test. Only sessions from the first one both run onward count (the 2010-26 history is NOT used to judge).

## Reads (after 60 flag-days, ≈ 7 months; interim look at 30 with no decision)
(Duration corrected 2026-11-04 evening, before any forward trade: the engine finds a flag on ~105 sessions a year, so 60 flag-days ≈
145 sessions ≈ 7 months, not 3. Decision rule unchanged.)
Per arm: trades, flag-days, net $ per flag-day and per trade, % green flag-days, worst day, max drawdown, and net R per trade (P&L ÷
the trade's own risk). Fill check: each dry fill vs the replay of the same session (multi_parity-style) — a signed gap > 1 pt median
means the dry fills are not trustworthy and the comparison waits.

## Decision
- The flags earn a prop slot only if an arm is net positive over the 60 flag-days with net R per trade > 0 at t ≥ 1.5 (forward data is
  short; this is a "not dead" bar, not proof) AND its worst day stays above −$400.
- B replaces A if B's net R per trade beats A's and B's max drawdown is not larger than A's by more than 25 %.
- Neither passes → the flags are retired to research (ledger line), the bot mode stays in the code.

## Amendment 2026-11-04 evening — arm C (book fade), written before any forward trade
Founder: "can we use the book or orderflow to see if we can improve the edge" → "yes add arm C". History cannot answer it cleanly: the
MBO data (2023-03 → 2026-03) contains the failed 2025-26 holdout, and the 49-feature in-flag sweep (2026-10-24) confirmed nothing;
the near miss seen three times is "fade the book" (book leaning AGAINST the trade, +0.31 R, p 0.09). So it is tested forward only:
- C `lucid50flex_flags_book` (tag WICK_FLAG_BOOK_LUCID50F, config/lucid50flex_flags_book_config.json): arm A exactly + the paper
  fleet's standard book-fade gate `imbalance_max 0.45` (not tuned: the value all 119 fleet `__inv` overlays use). At the signal
  (the stop order triggering) the top-of-book bid share must be ≤ 0.45 for a long / ≥ 0.55 for a short, else the flag is skipped
  (log "Signal SKIPPED — gate 'imbalance_inv'"). Top of book at the trigger, not the in-flag average the sweep measured.
- Read with A: on the SAME flags (A's trades), C's taken vs skipped. C beats A if its net R per trade is higher with t ≥ 1.5 on the
  taken-vs-skipped difference AND it keeps ≥ 40 % of A's flags; else the book gate adds nothing. Judged at the same 60 flag-days.

## Amendment 2 — 2026-11-04 evening, arm D (gap side), written before any forward trade
Founder: "test confluences as well" → the one market confluence that passed its pre-registered test is the morning gap
(2026-11-04_flag_confluence_context.md: flags on the gap's side +0.29 R vs −0.26 R against it on 2023-26; walk-forward picked it every
year, +0.15 R over all flags, 20/20 shuffles). Bot replay 2010-26 with the filter: +0.23 / +0.42 / +0.13 R per trade (2010-18 /
2019-24 / 2025-26) vs +0.09 / +0.18 / +0.08 for all flags, about half the flags.
- D `lucid50flex_flags_gap` (tag WICK_FLAG_GAP_LUCID50F, config/lucid50flex_flags_gap_config.json): arm B exactly ($130 risk per flag,
  1-10 MNQ) + `wf_gap true`. Judged by the same rule at 60 flag-days OF ITS OWN (≈ 12 months: a gap-side flag comes ~1 session in 4);
  interim at 30. D beats B if its net R per trade is higher with its max drawdown not > 25 % larger.
