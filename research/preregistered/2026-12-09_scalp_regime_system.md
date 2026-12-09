# A structured scalp system: day regime × time × price action, for 10–20 point targets — pre-registered 2026-12-09 05:40 ET, before any run

Founder 2026-12-09: "for a scalping strategy lets create a structured system regime, or price action behaviour and/or time of the day
where we can enable it for super short term 10-20 points. if the slippage lets say its 1-4 [ticks] …".
The earlier scan (2026-12-09_scalp_conditions) used targets scaled to the 1-minute range (about 8 points now) and one cost. This one
uses the founder's fixed targets and adds the DAY's regime as a switch, and judges at three slippage levels.

Data: NQ 1-minute, 2020-01 → 2026-12 (fixed-point targets only mean the same thing at today's price level). Entry at the next minute's open.
Switches, all known at the signal minute:
  day regime  the prior regular session's range ÷ its 20-session average: quiet < 0.8 · normal · volatile > 1.2
  slot        13 half-hours 09:30–16:00 · London 02–05, 05–08 · pre-market 08–09:30 · Asia 18–22, 22–02
  trend       (close − EMA 20) ÷ ATR14(1m): below −1 · −1..0 · 0..+1 · above +1
  straight    10-minute efficiency: < 0.3 · 0.3–0.6 · > 0.6
  vwap        (close − VWAP since 18:00) ÷ SD: below −1 · −1..+1 · above +1
= 1,944 cells × long / short × three scalps: 10 / 10, 15 / 15, 20 / 20 points (target / stop); stop first inside a bar; out after 30 minutes.

Chosen on 2020-01 → 2023-06, judged on 2023-07 → 2026-12. A cell needs ≥ 300 trades on ≥ 100 days in each period.
Cost = fee 0.288 pt (5.76 USD a contract) + slippage a side of 1, 2 or 4 ticks (0.79 / 1.29 / 2.29 pts a trade).
Ranked on the first period by the t-statistic of the daily sum at 1 tick a side.
PASS only if the top cell is above zero on the second period at 2 ticks a side with daily t ≥ 2.0 AND ≥ 5 of the top 10 are above zero
at 2 ticks. Printed whatever the verdict: the top 12 with all three slippage levels, the win rate each needs to break even, the effect of
each switch, the best cell of every slot × day regime (the "when to enable" map), and hindsight cells (marked).
Program research/programs/scalp_regime_system.py → out/scalp_regime_system.txt (+ _cells.csv).
