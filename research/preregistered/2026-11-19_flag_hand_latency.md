# Wick flags traded BY HAND — what a late entry costs (pre-registered 2026-11-19)

Founder will trade the deployed flag rule (config/abk_flags_config.json, arm F, target 2 × pole, ≤ 2 a day) by hand from a web
page. The bot rests a stop order at the trigger the instant the flag registers (a 1-minute candle close); a person sees the flag
5-60 s later. In the 4 forward dry-run flags the bot filled 1-12 s after registration in 3 of 4. Program
research/programs/flag_hand_latency.py → out/flag_hand_latency.txt. Written BEFORE the run; never edited after (dated addenda only).
Research only: no config, src/, scripts/ or service is touched; Postgres read-only.

## Inputs
- Registrations: the replay's stderr of the deployed config over 2010-07 → 2026-11-05 (data/flags_forward/wick_flag_replay,
  6,449 registration lines) and its trades file (3,068 trades). 1-minute bars data/edge_lab/cache/NQ.csv (ET wall-clock epochs).
- Structure read from the code and the two files before writing this (no outcome computed): the registration stamp HH:MM is the
  minute that STARTS at the registration ("registration minute" R); the bot's order is live ONLY during minute R
  (trend_strategy.hpp until_us = wick bar + 2 min) and is cancelled if the stop price prints first; all 3,068 trades have entry
  minute = R. The printed target is 1 × pole; the real target = trigger ± 2 × |printed target − trigger|.
- Ticks: Postgres `ticks` NQ from 2026-09-21; flags after 11-05 from the same replay binary on a bars_1m export in the scratch dir.

## Engine (bars)
My own state machine over ALL registrations, per variant: flat-only, ≤ 2 trades a day, no entry once the day's closed P&L at
10 MNQ ≤ −$1,500 (the config), tick path inside a bar = open, low/high, high/low, close (close ≥ open → low first), stop checked
before target on every print after the entry print, flat at the close of the 15:54 bar. Stop and target PRICES are always the
flag's own. Net R = (pts − 0.25) / |trigger − stop| — the ORIGINAL risk, also for late entries. Cost $5 per NQ round trip =
0.25 pt, never scaled. $/yr = Σ net R × $130 ÷ years in the period. Win = net R > 0. Periods 2010-19 / 2020-26 / 2025-26.

Variants
- **(0) BOT**: stop order during minute R, cancelled if the stop price prints first, filled at the trigger. Must reproduce the
  trades file (count, and mean gross pts / mean net R within rounding) — stated in the output; if it does not, say so and stop
  reading B.
- **(1) LATE-MARKET** (the 60-second worst case bars allow): if (0) fills in minute R → instead buy/sell at the OPEN of minute
  R+1 at that price; skipped if that open is at or beyond the stop or the target (or the bar is missing). Flags not triggered in
  R: nothing (the bot's order has expired too).
- **(1b)** descriptive only, not in the verdict: (1) but also skipped when the stop price traded anywhere in minute R after the
  fill (the bot's trade is already dead when the person looks).
- **(2) SKIP-IF-GONE**: only flags where neither the trigger nor the stop price traded in minute R; a stop order at the trigger
  placed at the end of R, live during minute R+1 only, cancelled if the stop prints first. (The bot takes none of these.)
- **(1+2)** descriptive only: both hand rules together in one account.

## Part A — description
Per period, of all registrations and of the flags the bot takes: trigger hit inside minute R / first hit in minute R+1 (order
gone) / stop price first / neither within the two minutes. (For taken flags "inside R" is 100 % by construction — reported so.)

## Part C — ticks (description; small sample, said so)
Every registration from 2026-09-21 on that the bar replay takes (and, separately, all registrations): seconds from the minute
boundary R:00 ET to the first tick through the trigger: ≤ 5 s, ≤ 15 s, ≤ 30 s, ≤ 60 s, later (within 120 s), never / stop first.
Slippage in points against the trader vs the trigger for a market order sent 10 / 20 / 30 / 45 s after the boundary (last tick
at or before that second), only where the trigger had already been hit; mean, median, share worse than the trigger, share where
the stop price had already printed. The 4 forward `lucidflex_abk_flags_dry` fills listed next to it.

## Part D — control
Variants (0), (1), (2) with the direction flipped at the same entry time and price: stop = the original risk on the other side,
target = the original target distance on the other side, same cost. Expected ≈ 0 or negative in every period. If a flipped
late entry is ≥ +0.10 net R in 2020-26, B is not to be read as evidence for the late entry (the machine, not the flag, is paying).

## PASS RULE
Hand trading is **"viable as designed"** only if variant (1) OR variant (2) keeps mean net R ≥ **+0.20 per flag in ALL THREE
periods** (2010-19, 2020-26, 2025-26). Otherwise: FAIL — say plainly that hand entry loses the edge and by how much (variant
minus the bot, R per flag and $/yr at $130).

## Caveats fixed in advance
- Bars cannot place an entry inside the minute: (1) is the 60-s worst case, the bot the 0-s best case; a 5-30 s person is
  somewhere between, and only part C (a few weeks of ticks) can say where.
- The registration list is the BOT's: flags that would have registered while the bot was in a trade but the hand trader was flat
  are missing from (1), (2). It lowers n, direction of bias unknown.
- Open-of-bar fills are ideal (no spread, no reaction time beyond the minute); gap opens through the trigger fill the bot at
  the trigger in the replay (optimistic for the bot, as in every flag study here).
- 2025-26 is inside 2020-26. No other latency, entry or skip rule is tried on this history if this fails.

## Addendum 2026-11-19 (after the run; nothing above changed)
- The control sentence in Part D was written for "a flipped late entry" without saying per variant. Result: flipped (1) is negative
  in all three periods (−0.157 / −0.027 / −0.129); flipped (2) is +0.611 in 2020-26 on 106 trades (±0.3 R of noise at that n).
  Read per variant: (1)'s control holds; (2)'s does not, so (2) is unreadable in either direction (it also fails the pass rule on
  its own: 2025-26 −1.02 R on 21 trades). The pass rule and its thresholds are unchanged.
- A ±1 SE column was added to the B / D tables (descriptive).
- Not done, not to be read into C: no tick-level re-simulation of outcomes (only timing and entry slippage were registered).
