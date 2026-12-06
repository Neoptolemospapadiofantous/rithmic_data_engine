# Live evaluation sizing in the current market (2026-11-30)

Founder 2026-11-29 ("do all", test 1 of 4). The live Lucid Pro 50K evaluation trades NY flags at 20 MNQ, ≤ 2 a day, and skips any
flag whose stop is over 30 pts (31 pts × $40 > the $1,200 daily limit). NQ's daily ATR is ~760 in late Nov 2026 (~307 in October);
75 % of November's flags had stops over 30 pts.

Program research/programs/eval_sizing_now.py (its docstring fixes the variants, costs and account logic) → out/eval_sizing_now.txt.
Variants: LIVE, NOSKIP20, N10, RISK1000 / RISK800 / RISK600 (risk-sized MNQ, cap 20). Coin-flip control: 200 seeds of flipped sides.

Decision rule, fixed before the run: a variant REPLACES the live sizing only if, against LIVE, it passes ≥ 10 points more on
LATER starts (2025-11 →) AND on HIGH-VOL starts (2026-05 →), AND beats its own coin flip on both, AND is not worse than LIVE by
more than 5 points on starts → 2023 and 2024 → 2025-10. Otherwise LIVE stays. A replacement is a recommendation to the founder;
nothing here changes a config.
