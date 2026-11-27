# The two hand trades on prop accounts, one new account a week, blowing is fine (pre-registered 2026-11-19, before the run)
Founder: "ok how can we do this with prop firms" → "if we blow its okay" → "I can do 1 account per week". Program
research/programs/hand_prop_sim.py → out/hand_prop_sim.txt. An ACCOUNT simulation, not an edge test.

Trades, real dollars, NOT rescaled to today's volatility: arm F flags (wick_flag_replay on the hole-filled cache + the last two weeks from
bars_1m) sized at a dollar risk per flag (micros from the flag's own stop, 1-40); the 10:00 trade with the day-scaled scale-out (1 R =
0.15 × ATR14, part off at +1 R, runner stop at entry, 15:54), micros for a dollar risk (≥ 2). Cost $2.32 per micro round trip.
Clock: every NQ day session 2020-01-02 → 2026-11-18 (not only days with trades).
Firm: Lucid Pro 50K as recorded 2026-10-23 (re-verify before buying): eval +$3,000, $2,000 end-of-day trailing drawdown, no consistency
rule, $100 per eval; funded: drawdown trails end-of-day to a lock at $50,100 once the balance has reached $52,100; payout when the balance
is ≥ $52,600 and the best day of the cycle is ≤ 40 % of the cycle's profit; first payout ≤ $2,000, later ≤ $2,500; 90 % to the trader; 5
payouts, then the account leaves the simulation. Breach tested on the running closed P&L inside the day (open loss between entry and stop
is NOT modelled: optimistic for the trailing level by up to one stop).
Operation: buy one evaluation every 5 sessions while fewer than CAP accounts are alive (CAP 5 and 10); all accounts take the same trades.
Grid: eval size (flag risk × 10:00 risk) ∈ {65, 130, 260, 400} × {0, 300, 600, 1000}; funded size ∈ {(65, 300), (130, 600), (260, 1000)}.
Reported per cell: net $ a year (payouts × 0.9 − fees), payouts a year, evals a year, share of calendar months with a payout, for 2020-23,
2024-26 and 2025-26. The cell is CHOSEN on 2020-23 net and READ on 2024-26. Also from staggered starts (every 20 sessions, 252 sessions
each): sessions to the first payout, 12-month net, share of starts with net > 0.
Reference: the same trades on an own account (net $ a year, deepest drawdown).
Known from the ledger (2026-11-10, a different book — flags + weak-day + cascade): "prop is worth it" failed; first year about a coin flip.
