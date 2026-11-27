# Flag size by yesterday's volatility, judged at the account level (pre-registered 2026-11-11)

Founder: "we do 1-2" (the left-over list; this is the item the quant tier list of 2026-11-09 left as "for sizing (not tested)").
Program: research/programs/flag_vol_sizing.py → out/flag_vol_sizing.txt. Written BEFORE any run. Never edited after; dated addenda only.

## What is already known (so this is not re-tested)
- Inverse-volatility sizing (fewer contracts when volatility is high): launch_cost_sizing (3) FAIL, quant_r3 T3 FAIL, 1/σ noise.
- Skipping low-volatility days as a FILTER lowers total dollars (skipped flags still earn).
- Arm F flags earn more per trade on high-volatility days (quant_tier_flags). Untested: using that to choose SIZE on a prop account.

## Signal (known before the open, no fitted parameter)
RV_d = sqrt(sum of squared 1-minute log returns 09:30 → 15:59) on the hole-filled NQ bars. RANK_d = share of the 250 sessions before
yesterday whose RV is below yesterday's RV. LOW day: RANK < 1/3. HIGH day: RANK > 2/3. (The quant-tier rule: "yesterday's RV below its
trailing-250 33rd percentile".) Sessions without 250 prior sessions use the base size.

## Engine
research/programs/account_distributions.py unchanged (same trades: flags_abkcfg_trades_filled.csv, weak-day, cascade; same Lucid Flex
50K simulator, default product, LV1; same fresh starts every 5 sessions over 252 sessions; same paired comparison and block-bootstrap
confidence intervals). Baseline = Lucid 3/1/3 (flags / weak-day / cascade, MNQ). Only the FLAG leg's size changes, per day:
- V1 cut low:  1 on LOW days, 3 otherwise
- V2 tilt:     2 on LOW, 3 middle, 4 on HIGH
- V3 skip low: 0 on LOW, 3 otherwise
- V4 up high:  3, 3, 5 on HIGH
Headline frame S ($2.50 per MNQ), frame U (real dollars) next to it.

## Decision rule (the one account_distributions used)
A variant WINS if, paired on the same fresh starts, the 90 % confidence intervals of BOTH Δnet and ΔP(net > 0) exclude 0 on the
positive side in 2020-26 AND in 2024-26, frame S. Extra condition here: frame U mean Δnet ≥ 0 in both periods. LOSES = both intervals
negative in both periods. Anything else = no detectable difference → keep fixed size. Four variants: one lone WIN is a candidate for
the forward record, not a config change.

## Description (no PASS)
Flags by tercile (LOW / middle / HIGH) per period 2010-19, 2020-26, 2025-26: trades, R per trade, $ per trade at 1 MNQ in real dollars
and in frame S; share of days in each tercile.

## Look-ahead control
RANK_d uses RV up to yesterday only. Sizes are fixed before the open. Nothing else in the engine changes.
