# Flags taken while price is calm and following the EMA — pre-registered 2026-12-08, before any run

Founder 2026-12-08: "how can we identify when price is calm and follows the ema correctly" → "test it. and smaller intervals if we see results".
Already closed and NOT re-run: EMA 14 touch entries, EMA 9 + VWAP, EMA × VWAP, rising-VWAP-slope flag arm, the 10:00 straight-path read.
New: the state of the last W one-minute bars before a flag's entry, as a filter on the evaluation's flags.

List: `edge_lab_live/flags_abkcfg_trades.csv` (arm F, 2010-07 → 2026-12). Bars: `edge_lab_live/cache/NQ.csv`, 1-minute, ET wall-clock
epochs, all hours. Result per flag = net R: (points − 0.25 cost − 0.25 slip − 0.25 more on a stop exit) ÷ |entry − stop|.
EMA = 20-bar EMA of 1-minute closes. Window = the W bars that closed before the entry minute (all inside the previous W + 15 minutes,
else the flag is unclassified). Main run W = 30.

## Measures (flag side = +1 long, −1 short)
- STRAIGHT: side × (last close − first close) ÷ Σ|close-to-close moves| (−1…+1; high = a straight path in the flag's direction).
- SIDE: share of the W closes on the flag's side of the EMA.
- HUG: mean |close − EMA| ÷ mean bar range (low = close to the EMA).
- RULE (fixed thresholds, stated to the founder before the test): STRAIGHT > 0.5 AND SIDE ≥ 0.85 AND mean bar range of the window ≤
  mean bar range of the 120 bars before it.
Classes: STRAIGHT and SIDE — CALM = above the 75th percentile of the previous 250 flags' values (walk-forward); HUG — CALM = below the
25th percentile; RULE — CALM = rule true. REST = all other classified flags.

## Judged: 4 reads at W = 30, one direction: CALM flags are better than REST
A read PASSES only if ALL hold:
- at least 100 flags in each class in each period (2010-19, 2020-26); for RULE at least 60;
- CALM mean R − REST mean R > 0 in BOTH periods with Welch p < 0.05 one-sided in each, and Holm on the pooled p over every read executed;
- the pooled difference is larger than the twin's: the same measure taken at the same clock minute of the PREVIOUS session (today's
  flag side) — keeps time-of-day effects, removes today's information;
- CALM flags' total R is positive in both periods.
## Smaller windows — only "if we see results"
W = 15 and W = 10 are run ONLY IF some W = 30 read has a positive difference in both periods and pooled one-sided p < 0.10. If run,
the same four reads at each W are judged by the same bar and join the Holm count (12 reads). If not run, say so.
Only for a read that passes: the Lucid evaluation pass rate with the filter.

VERDICT: PASS n of N / FAIL. Program research/programs/calm_ema_flags.py → out/calm_ema_flags.txt. Read-only; nothing changes the bot.

## Addendum 2026-12-08, written after the 12 reads above (FAIL 0 of 12) and before this run
Founder: "so 30m is a good edge what about 1h". STRAIGHT only, at W = 45, 60, 90, 120 minutes (for most flags the window reaches into
the pre-market). Same classes, same bar. These 4 reads are chosen AFTER seeing the result, so Holm counts all 16 reads and a pass here
is a lead for a forward record, not a rule. Output appended to out/calm_ema_flags.txt.
