# Evaluation: a trailing stop only on choppy / weak-momentum flags (2026-11-30)

Founder 2026-11-30, after eval_trail FAILED 0 of 5: "or today could have been avoided no?" → "or trail because it was choppy".
Idea: keep the live rule (no trail) on flags that form in a directional morning, trail only when the morning is choppy.
Both of today's flags were "mid" momentum (+0.08 and +0.13 ATR since the open).

Program research/programs/eval_trail_chop.py → out/eval_trail_chop.txt. Same account, costs, starts, trail mechanics and check
(LIVE 52 % / 48 %) as 2026-11-30_eval_trail.md. Conditions, known at the entry:
- MO: move since the 09:30 open in the trade's direction < 0.26 ATR (ATR = mean high−low of the prior 14 NY sessions) — not a strong-momentum flag.
- CH: (entry − 09:30 open) in the trade's direction ÷ (session high − low so far) < 0.5 — the morning has gone back and forth.
When the condition holds the flag is trailed with rule A (0.5 R from the entry), B (1 R) or D (after a 1-minute close at +2 R: 1 R);
otherwise the live rule. 6 variants: MO-A, MO-B, MO-D, CH-A, CH-B, CH-D.

Decision rule, fixed before the run: RECOMMENDED only if pass rate ≥ LIVE + 5 points on MAIN and on RECENT, median sessions ≤ LIVE + 5,
pass rate ≥ LIVE in at least 4 of the 5 start years 2022–2026. Today's trades suggested the idea and are not evidence for it.
