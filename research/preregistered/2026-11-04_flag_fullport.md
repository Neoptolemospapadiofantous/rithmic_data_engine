# 2026-11-04 — Trail flags, 1-2 a day, full size just under the daily loss limit (written before the run)

Founder: "the flags with trail. 1-2 trades a day. full port. just below max daily drawdown". Read-only. Program
research/programs/flag_fullport.py on the audited account model (final_audit_accounts.py lucid50: Lucid Flex 50K, published rules +
50 % consistency add-on, DLL $1,200 soft, $2,000 EOD MLL, real session clock, ≤ 4 purchases per slot, $45.15 fee).

## Trades (honest: the bot's own path, incl. 1-minute flags stopped inside their first minute)
research/programs/wick_flag_replay.cpp in trail mode (the research's trail exit: once a 1-min close ≥ +1 R, stop 1 tick past the
previous completed chart bar, ratcheting; no target; flat 15:55) on the arm-A rules with max 2 trades a day and stop once green — i.e.
take the first flag; a second only if the first lost → out/wick_flag_replay_trail_max2.csv. Gross before the run is already known:
+0.02 R/trade 2010-24, +0.17 R 2025-26 (cost ≈ 0.085 R today).

## Sizing ("full port, just under the max daily drawdown")
Contracts per flag = round(risk ÷ (stop today × $2)), 1 … 20 MNQ (Lucid's scaling plan: 20 micros below $1,000 of profit).
- P575: $575 per flag, ≤ 2 a day → worst day ≈ 2 × $575 + cost ≈ $1,170, just under the $1,200 DLL.
- P1150: $1,150 on the FIRST flag only (1 a day).
Funded: the same size, or $130 per flag. Stop today = stop × 307 ÷ the day's ATR; net = (gross R × stop today − 1.36 − 0.5 on stop
exits) × $2 × contracts; every trade assumed to touch −1 R before resolving. Half edge / zero edge as in every account sim.

## Reads (1 account ≤ 4 buys, and 4 accounts same flags 5 sessions apart; 2019-24 every 10 sessions, 2025-26 every 5; 12 months)
P(paid ≤ 3 / ≤ 6 months), P(none), median net $ (payouts − fees). Benchmark: Book M on the same model.

## Decision
Worth a plan only if, at half edge, it beats Book M on P(paid ≤ 6 months) by ≥ 10 points with P(none) not higher, in 2019-24 AND
2025-26, and beats its zero-edge control by ≥ 10 points. Otherwise: no.

## Results
(appended after the run)
Run 2026-11-04 ~16:25 ET as written (out/flag_fullport.txt; 2,542 trail flags on 1,896 flag-days).
Half edge, P(paid ≤ 6 months) / none: Book M 1 account 52 % / 30 %, 4 accounts 63 % / 16 %. Trail flags full size: 1 account 4-7 % /
93-95 %, 4 accounts 6-8 % / 87-93 %; median net = every purchase lost (−$181 one slot, −$722 four). 2025-26: 0 % paid in every cell.
Zero-edge control the same or better (P1150 4 accounts 11 % ≤ 6 months) — no edge visible at all.
**Verdict: FAIL on every cell.** At $575-1,150 a flag the $2,000 EOD trail is two to three losing flags away, and with ~40 % winners
and a gross edge of ≈ +0.02 R (2010-24) the losing runs arrive long before $3,000. Full size buys blow-ups, not payouts.
