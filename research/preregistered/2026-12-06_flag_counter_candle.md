# A big candle against the trade just before a flag entry — pre-registered 2026-12-06, before any run

Founder 2026-12-06, with a chart of a FLAG SELL near 27,1xx that stopped out: "before entering short the previous huge 1m buy
candle was an indication that we should not short. how can we test that."

List: arm F, `edge_lab_live/flags_abkcfg_trades.csv` (3,199 flags 2010-07 → 2026-12-02); 1-minute NQ bars of the edge_lab_live
cache. Net R per flag as in 2026-12-06_flag_node_density.md.

## Measure (known before the entry)
The five 1-minute bars that closed before the entry minute. COUNTER candle = a bar whose close is against the trade (up bar before
a short, down bar before a long); its size = |close − open|. For each flag take the largest counter candle of the five.
Two yardsticks: (a) ÷ the session's average 1-minute bar range from 09:30 to that bar; (b) ÷ the flag's own stop distance.

## Judged: 4 reads — BIG when (a) ≥ 2.0, (a) ≥ 3.0, (b) ≥ 0.75, (b) ≥ 1.0. Claim: BIG flags are worse; skip them.
A read PASSES only if ALL hold:
- at least 100 BIG flags in each period (2010-19, 2020-26);
- mean R of BIG flags below the rest in BOTH periods, Welch one-sided p < 0.05 in each, Holm over the 4 reads on the pooled p;
- skipping the BIG flags does not lower the list's total R in either period;
- control: the same test with the largest WITH-trade candle of the five (same thresholds) must NOT show an equal or larger gap —
  otherwise the reading is "big bars before the entry", not "a big bar against us".
Only for a read that passes: the evaluation pass rate with the skip.

VERDICT: PASS n of 4 / FAIL. Program research/programs/flag_counter_candle.py → out/flag_counter_candle.txt. Read-only.
