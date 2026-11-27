# 2026-11-06 — Flags on the account: size tilt, concurrent charts at half size, flags + hold together; DSR update (written before the run)

Founder: "more tests". Read-only; research/programs/flag_battery6.py. Audited Lucid Flex 50K model (account_per_strategy.account; 50 %
add-on, DLL on, fee $90.20), 2019-24 and 2025-26 (windows ending by 2026-01-28), edge kept 50 % and 0 %. Flags day function = the
lineup_combos.py convention (risk-sized contracts round(risk ÷ (stop at today's ATR × $2)), 1-10 MNQ (1-20 for the tilt), worst = each
trade at its full stop), trades from the replays already on disk.
Z1 SIZE TILT — $260 risk on falling-then-rising-volume flags (W2 of 2026-11-06_flag_web_ideas.md), $130 on the rest; vs flat $130.
Z2 CONCURRENT CHARTS AT HALF SIZE — every chart its own instance (out/flag_battery4/chart1-5.csv) at $65 each, vs the base at $130.
Z3 FLAGS + HOLD IN ONE ACCOUNT — flags $130 + the Globex weakness hold 1 MNQ in the same account (day results summed) vs flags alone.
Plans for Z1-Z3: the flags-only account, and the lineup M · M · C · F (F = the variant).
Decision (each): adopted as a paper candidate only if, at 50 % edge, P(never) is ≥ 3 points lower in BOTH periods and P(paid ≤ 6 months)
not lower, and the zero-edge rows do not show the same gain.
Z4 DSR UPDATE (report only): the gap-side rule's Deflated Sharpe at N = the trials counted through 2026-11-06 (≈ 250 before plus this
week's flag tests), with V_null.
Z5 FORWARD REVIEW (report only): every dry flag arm, Book M and the flag paper variants since they started; the founder's journal.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_battery6.py → out/flag_battery6.txt; 1,452 base trades, 158 W2; 2,528 every-chart trades).
**Z1-Z3: nothing adopted.** At 50 % edge, P(never) 2019-24 / 2025-26:
- flags ALONE: base 75 / 100 %, Z1 tilt 78 / 100 %, Z2 every chart $65 74 / 100 %, Z3 flags + hold 83 / 27 % (2025-26 better, 2019-24
  worse — and the ZERO-edge row gets the same 27 % in 2025-26: luck of the 30-start window, not edge).
- in M · M · C · F: base 6 / 27 %, Z1 9 / 27 %, Z2 10 / 27 %, Z3 10 / 27 % — none lower than the base.
Z4 DSR (V_null, monthly series of the base rule, out/flag_dsr.txt): with this week's flag searches the count is ~480 (≈ 250 before + PBO
exits 23, sprint 168, earnings 1, pullback 2, batteries 2-6 33, chart / driver tests 5); DSR at N 500 = 0.853, at N 1000 = 0.795 — the
rule's backtest stays NOT significant after the search (it held only to N ≈ 96). Forward data decides.
Z5 forward (through 2026-11-05, one session): every dry flag arm and Book M took one trade, all winners (+$961 … +$2,884; Book M +$1,366);
14 of 16 flag paper variants +$959, wf_gap_t125 +$1,200, wf_2to5 / wf_gap_2to5 −$126; founder journal 2 trades (+$785 gross).
