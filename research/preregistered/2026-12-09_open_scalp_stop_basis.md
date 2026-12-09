# The open scalp: what the stop (R) is measured from — ATR or a price level — pre-registered 2026-12-09 06:40 ET, before any run

Founder 2026-12-09: "can we calculate the R based on ATR and/or levels?" Today R = 1.5 × ATR14 of 1-minute bars. This compares other
ways to set the stop on the SAME entries (tape, 2023-03 → 2026-03, market entry at the ask 250 ms after the signal close, every signal
on its own, honest stop fills at the triggering trade's price, fee 0.288 pt, out at 30 minutes).
  A075 / A10 / A15 / A20   0.75 / 1.0 / 1.5 (as it is) / 2.0 × ATR14(1m)
  D05 / D10                0.05 / 0.10 × the day's ATR (mean range of the 14 regular sessions before)
  L1   one tick under the signal bar's low
  L5   one tick under the lowest low of the last 5 one-minute bars
  LE   one tick under the EMA 20 at the signal
  LV   one tick under the VWAP (since 18:00) + 1 SD band the close had to be above
A level stop closer than 2 points or wider than 60 points is not traded (printed as skipped).
Each is run two ways: target = 1 R (its own stop distance), and target = a fixed 10 points (the founder's use: 2 NQ × 10 points passes).

Nine alternatives against A15. PASS for one only if, with target 1 R: its paired difference from A15 in R a trade has t ≥ 2.8 on daily
sums AND its own mean is above zero with t ≥ 2.0. Printed for each, both targets: the stop's size in points (median, 10-90 %),
trades taken, win rate, points and R a trade, and for the 10-point target the win rate against the break-even it needs.
Program research/programs/open_scalp_stop_basis.py → out/open_scalp_stop_basis.txt.
