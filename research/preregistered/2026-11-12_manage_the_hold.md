# Manage the 10:00 hold instead of letting it ride (pre-registered 2026-11-12, before any run)

Founder: "instead of just letting it ride can we manage it?". Base = research/programs/inputs_hold/hold_m1_1000.json (edge_lab PASS,
walk-forward 468 trades +18.89 pts/trade net at the 1.0-pt cost, PF 2.14). All runs: edge_lab on the hole-filled cache, same entries.
M1 THESIS EXITS — `edge_lab exits` on the base spec: the fixed menu (vwap, open, stall, vwap+stall, runners vwap / open / 15-min trail,
flow, mext, liq, orbt) with edge_lab's own controls (timing / stop-width / target-distance twins). An exit PASSES if edge_lab marks it
better than the base with its control, per its report. No new menu items.
M2 MANAGED KNOBS — three specs, each the base rule with b = 1 (break-even at +1R) and s ∈ {0.15, 0.25}, one knob each:
  hold_trail   trail_r ∈ {1, 2, 3}  (after +1R the stop trails the best price by k R)              6 variants
  hold_partial partial_r ∈ {1, 2}   (half off at +k R, the other half's stop to entry, held)        4 variants
  hold_add     add_r ∈ {1}          (one more unit at +1R, both stops to entry)                     2 variants
  A knob PASSES if edge_lab's verdict is PASS AND its walk-forward net pts/trade beats the base's +18.89 (for hold_add: per unit, i.e.
  the sum ÷ 2 is not used — the add is judged on its SUM vs the base, since it doubles exposure only after +1R) AND its 2023-26 era is
  positive. Also reported: walk-forward PF, win rate, years positive and edge_lab's prop break-even fee vs the base.
Specs research/programs/inputs_hold/hold_{trail,partial,add}.json → out/hold_manage/. 15 variants beyond the base: a PASS with
walk-forward t < 3 is a candidate only. No rule changes after the run.

## Result 2026-11-12 (after the run; rules unchanged) — out/hold_manage/
M1 FAIL: no thesis exit passes (base +18.45 pts/trade in this run): vwap +15.27, stall +17.74, 15-min trail runner +12.52, flow +17.43,
liq +16.19, orbt +9.53; open +18.48 and mext +24.24 fail the timing control (mext = the wider stop, as on the cascade).
M2: all three edge_lab PASS. trail +18.75 pts/trade (PF 2.32, t 5.10, 15/16 years, max DD 425 pts) — FAILS the "beats +18.89" bar by
0.14 pts: same money, steadier. partial +15.33 (PF 2.06, win 46 %, 14/16 years) — FAIL. add +28.35 (sum of 2 units, PF 2.06, t 3.98,
win 26 %, 12/16 years, max DD 807 pts) — PASS by the letter, a CANDIDATE: 2026 alone +3,111 pts of it, 2025 +532 vs the base's +1,240,
2010-18 +0.96 / trade; it doubles exposure into the biggest trend days. 2025-26 per trade: add +49.2, base +40.3, trail +36.2, partial +33.0.
