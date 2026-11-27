# Weakness × VIX overnight book — re-validation on hole-filled data, personal-account sizing (pre-registered 2026-11-23, before the run)

Founder: "I want to find THAT EDGE" → yes to: re-validate the overnight weakness-and-VIX book on the hole-filled data with
account-level sizing for a personal account. The rule is FROZEN as written in docs/strategy_weakness_vix_book.md (2026-10-11);
nothing is tuned here. Program research/programs/weakness_vix_overnight.py → out/weakness_vix_overnight.txt. One run.

Data: hole-filled 1-minute NQ and ES caches (databento_20261110/edge_lab_filled/cache, ET wall-clock), VIX closes
data/regime/VIX_History.csv. Periods 2010-19 | 2020-24 | 2025-26.
Session = a weekday with ≥ 180 one-minute bars 09:30–15:59; open = first bar's open, close = last bar's close, range = high − low.
ATR14 = mean of the previous 14 session ranges.

## The rule (frozen)
Signal at the close of session D — ANY of: (a) IBS = (close − low) / range < 0.3; (b) 2-period Wilder RSI of session closes < 20;
(c) two consecutive lower closes; (d) fear day: close ≤ open − 1 × ATR14.
Gate on the VIX close of D — ANY of: VIX ≥ 18; VIX up > 10 % over 5 sessions; VIX in the top third of its trailing 252 closes.
Entry: long at the open of the first bar at or after 18:00 on D (Friday → Sunday 18:00; no bar before 19:00 = no trade).
Exit: close of the last bar at or before 15:55 of the next session. No stop.
Cost: $5 per contract round trip = 0.25 pt NQ, 0.10 pt ES. Stress line at 2.5 pt NQ (the October document's cost).

## Contract rolls (found before the run, while checking the data)
The continuous series switches contract over the weekend after each quarterly third Friday (that Friday has no day session in
the cache) and the Sunday 18:00 open then carries a jump of up to ~600 points that no account earned. Therefore:
a trade whose hold contains that Sunday reopen is DROPPED; legs (b) and (c) use close-to-close changes, so the change across
a roll is set to 0 for the RSI and legs (b), (c) cannot fire on the first two sessions after a roll. Legs (a), (d) are unaffected.

## Pass (all must hold) — PRIMARY = any weakness AND gate, NQ
1. Net points per trade > 0 and profit factor ≥ 1.2 in each of the three periods.
2. Above plain drift: mean per trade above the mean of the SAME hold (18:00 → 15:55, same cost) taken on every session, in each period.
3. ES twin (same rule on ES bars, ES cost): net > 0 in each period.
Otherwise FAIL. A PASS re-confirms the October result on today's data; it is not a new discovery (the rule was chosen on 2010 – 2026-10).

## Reported only (no verdict, no selection afterwards)
- Trades/year, average $ per MNQ ($2/pt), profit factor, positive years, worst year, per period and overall.
- Rows: any weakness without the gate; any weakness AND VIX ≥ 20; gate ON but NO weakness (does weakness add?);
  day-only form (09:30 open → 15:55 of the next session, any weakness AND VIX ≥ 20).
- Sessions since 2026-10-12 (after the rule was written down) shown separately: count, total, mean.
- Personal account, primary rule, $25,000 start, MNQ, contracts = floor(L × equity / (2 × entry price)) with L = 0.5, 1, 2
  (position value as a multiple of the account), compounding, one run 2010 → 2026 and one per period: yearly growth rate,
  deepest drawdown from a peak marked on 1-minute lows inside trades, worst single trade, worst year.
  Also 1 MNQ fixed: deepest drawdown in $ and the worst open loss inside one trade.
  Not modelled: the broker's overnight margin, taxes, financing (futures carry it in the price), fills worse than the 18:00 open.
  MNQ began trading in 2019; earlier years are a what-if at MNQ's point value.
