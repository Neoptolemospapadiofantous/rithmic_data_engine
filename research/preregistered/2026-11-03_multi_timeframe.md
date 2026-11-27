# 2026-11-03 — the same bar rules on 5m / 15m / 30m / 60m, alone and with higher-timeframe agreement (walk-forward)

Written BEFORE the run. Founder: "test multiple timeframes" (after the daily and 4h batteries, same day, all FAIL). Program
`research/programs/multi_timeframe.py`. NQ 1m cache (ET wall clock); RTH bars anchored at 09:30.

## Rules (same 7 as the 4h battery, on completed bars)
breakout follow (close beyond the prior bar's high/low) · breakout reversal · EMA-20 trend side (close vs a rising/falling EMA-20 of that
timeframe) · two-bar momentum · two-bar reversal · close-location follow (top/bottom 20 % of the bar) · close-location reversal.
Timeframes: 5m, 15m, 30m, 60m. Entry at the next bar's open, 09:35-15:00; hold ONE bar of that timeframe (and, as a second read, to 15:55);
stop 0.5 × that timeframe's 14-bar mean range; ≤ 3 trades a day per rule, one position at a time.
MTF variant: take a signal only when the NEXT higher timeframe's EMA-20 trend (5m→15m, 15m→60m, 30m→60m, 60m→daily 20-session mean) agrees.

## Selection / cost / bar
Per timeframe × {plain, MTF} × {1-bar hold, to-close}: each year 2016 → 2026 trades the ONE rule with the best net over the previous 5
years (≥ 100 trades; stand aside if ≤ 0). Real cost 1.36 pts per MNQ round trip at that day's price + 0.5 on stops, shown at today's
size; v2 shown. PASS: walk-forward t ≥ 3, PF ≥ 1.2, positive in 2016-20, 2021-24, 2025-26, random-direction ≥ 95 %, ≥ 50 trades/yr.
16 reads.

## Results (appended after the run)
Run 2026-11-03 ~10:15-10:45 ET as written. Output `research/programs/out/multi_timeframe.txt`.

**All 16 reads FAIL.** Every rule on every timeframe has PF < 1 over 2011-24 at real cost: 1-bar holds PF 0.43-0.77 (5m worst — cost
swamps a 5-minute move), holds to the close PF 0.62-0.89. Higher-timeframe agreement (MTF) does not help (5m MTF hold-to-close PF 0.69-0.74
vs plain 0.62-0.75; 60m MTF 0.72-0.89 vs 0.70-0.87). Walk-forward: no rule ever had a positive 5-year record before 2023 on any timeframe
(stood aside 2016-22 everywhere); 2023-26 picks then lost (best: 30m plain to-close PF 1.03, t +0.44). Together with the daily and 4h
batteries (same day): generic bar rules on 5m, 15m, 30m, 60m, 4h and daily have no edge on NQ after cost, with or without timeframe
alignment.
