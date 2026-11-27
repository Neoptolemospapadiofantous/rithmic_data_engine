# The order book at the flag break — forward log and its ONE judgement (pre-registered 2026-11-18)

Founder: "then do the order-book log". Program research/programs/flag_book_log.py → data/flags_forward/book_log.csv +
research/programs/out/flag_book_log.txt, run every evening from scripts/flags_daily.sh. Written BEFORE the first run; never edited
after (dated addenda only).

## Where this stands on history (so nobody reads the log as more than it is)
- book_lead (2026-11-10, MBO era 2023-03 → 2026-03): "fade the stack" FAILED wrong-signed — flags with the book stacked on OUR side
  did better in both halves (+0.49 / +0.50 R vs +0.20 / +0.16 R). Post-hoc.
- bbo_2010_23 (2026-11-10, 13 untouched years): the OPPOSITE sign (−0.12 R, judge −0.50 R). Ledger verdict: no stable sign,
  closed in both directions on history.
The forward record is the only data left. This file fixes how it is read, once.

## The log (one row per flag)
- Flags: live_trades rows of `lucidflex_abk_flags_dry` (arm F as deployed; the three *_abk_flags books take the SAME flags — one
  book only), from 2026-11-10. Entry minute = entry_time truncated to the minute, ET.
- Features, same definitions as book_lead Part 1, from minutes STRICTLY BEFORE the entry minute, Postgres book_1m / bars_1m (NQ):
  - IMB = avg_imbalance of the minute before entry, signed to the side (long: IMB − 0.5, short: 0.5 − IMB; + = stacked on OUR side).
  - dIMB = signed IMB (minute before) − signed IMB (6 minutes before).
  - AGG = our-side aggressor share over the 5 minutes before entry.
  - also logged, never judged: quotes in that minute, average spread.
- Outcome: net R = (pnl_points − 0.25) / |entry_price − sl_price|.
- The CSV is rebuilt from Postgres on every run (the inputs are kept for ever), so a late-filled bar or book minute corrects itself.
- Caveat: the MBO-era book_1m came from Databento top-of-book; the forward one from the Rithmic collector's quotes. Same formula,
  different feed — the split below may sit differently in the forward distribution; the share above / below is logged.

## The judgement — ONCE, when 100 logged flags have an IMB value
- Split: IMB at **−0.0009** (book_lead's discovery median, fixed). Hypothesis H: flags with IMB ≥ split earn MORE net R than below.
- PASS: above − below ≥ +0.15 R AND one-sided permutation p < 0.05 (5,000 shuffles), with ≥ 30 flags on each side.
- dIMB (split +0.0008, above = better) and AGG (split +0.4988) are printed with the same arithmetic, DESCRIPTIVE only.
- PASS → it earns a pre-registered paper gate (not a live rule). FAIL → the book at the flag break is closed for good, forward too.
- Before 100 flags the report prints the count and the running table marked "not judged"; nobody acts on it.
- No other split, feature, window or flag subset is tried on this record.
