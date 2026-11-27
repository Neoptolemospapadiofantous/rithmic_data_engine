# The smoothest flag exit at 1 NQ on a $50 account (pre-registered 2026-11-19)

Founder: "we want a smoother one with the flags because I will be trading it 1 NQ at a time. if I blow up I get another
account 50 usd". So: fixed 1 NQ per flag (not risk-sized), ONE 50K account at a time, replaced the next session for $50
after a blow-up or after the close-all at a 5th payout. Lucid Pro 50K verified rules (eval +$3,000, $2,000 end-of-day
trailing loss, funded lock, 40 % best-day rule, $2,000 / $2,500 payout caps at 90 %).

- Flags: the current rule's list re-simulated per exit (programs/flag_be_levels.py, parity 100.0 % / 99.3 %), 2020-01 →
  2026-11-05, $20 a point, $5 a contract; every flag is assumed to go to its stop before its result (pessimistic bound).
- Exits (fixed): BASE · breakeven at +3 R · breakeven at +5 R · lock +1 R at +3 R · lock +2 R at +5 R.
- Funded size: 1 NQ (as stated) and, for reference, 5 MNQ (half).
- Read-out: evaluation pass rate and sessions to pass or fail; from 150 staggered 252-session starts: first payout median,
  share paid within 2 / 3 months, accounts bought a year, 12-month net median / worst tenth / share > 0; whole run: net $/yr
  2020-23 and 2024-26, months with payouts > fees; own-account view at 1 NQ: $/yr, deepest drawdown, win rate, longest losing run.
- "Smoother AND not worse" = a higher share of starts with 12-month net > 0 than BASE and a 12-month median net not lower
  than BASE in both sub-periods of starts (before 2024 / from 2024). Otherwise it is reported as a trade-off.
