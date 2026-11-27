# Flags — four reads the rule has never seen (pre-registered 2026-11-22, before the run)

Founder: "on /flags we want to find the final edge. what other ideas can we test" → "do all four".
Today's finding it follows from: flags earn ≈ +2 R on TREND days and lose on RANGE days (hindsight label), and NQ's own
bars do not tell the day type at entry (2026-11-22_day_type_markov.md, backlog batch 1 T2). Already closed on flags: skip
filters, exits, trails, time stops, partials, re-entries, failed-flag fades, higher timeframe, volume, order flow inside
the candle, sessions, volatility sizing, the EMA-touch entry, megacap LEAD at minutes on NQ itself (2026-11-11).

Flags: the replay's own list (arm F, abk_flags config, hole-filled NQ cache, 3,178 flags; programs/inputs_20261122/flags_filled.csv),
R = (pts − 0.25) / |entry − stop|. Program research/programs/flags_outside_info.py → out/flags_outside_info.txt.
Every read is taken at the close of the minute BEFORE the flag's entry minute.
Group rule (as before): a group is a FILTER if it loses (< 0 R) in all periods with ≥ 40 / 40 / 20 flags; a SIZE HINT if it is
≥ 0.15 R below the other flags in all periods (same counts); otherwise read only. A read PASSES if any of its groups is a FILTER or SIZE HINT.

## F1 — megacap leadership (NVDA AAPL MSFT AMZN META GOOGL AVGO TSLA, XNAS 1-minute, 2018-05 →; periods 2018-19 | 2020-24 | 2025-26)
Number of the 8 stocks WITH the flag's side, three reads: (a) price vs the stock's own RTH VWAP; (b) price vs its 09:30 open;
(c) its change over the last 15 minutes. Groups: STRONG ≥ 6 of 8, WEAK ≤ 3 of 8, MIDDLE.

## F2 — the 10-year note at entry (ZN 1-minute continuous; periods 2010-19 | 2020-24 | 2025-26)
(a) ZN's change over the last 30 minutes, (b) ZN's change since 09:30: UP WITH the flag's side (ZN price moves the way the flag
points), AGAINST, FLAT (|change| < 1/64). Either direction may pass.

## F3 — a trend-day read from other markets (periods as F1)
At T = 10:00 and 10:30: AGREE = NQ has moved ≥ 0.25 × ATR14 from its open AND ≥ 6 of the 8 megacaps are on the same side of
their own open AND ES is on the same side of its open. Reported: share of AGREE days that end as TREND days (the Markov
test's label) vs all days. Test: flags entered at T or later on AGREE days vs the other days — group rule on the OTHER days.

## F4 — a better entry price (periods 2010-19 | 2020-24 | 2025-26)
After the flag's stop entry triggers at E (risk R to the wick stop S), a limit order rests half-way back, at E − 0.5 R on the
flag's side, for 10 minutes; same stop S and same target; flat 15:55. Conservative fills: on the entry minute the limit fills
only if the stop S is also touched there (then it is a loss of 0.5 R); from the next minute it fills when traded through;
cancelled when the target is reached first or 10 minutes pass. A bar touching stop and target counts as the stop.
First the base trade is re-simulated on 1-minute bars and compared with the replay (parity line).
PASS = net points per ORIGINAL flag (a missed flag counts 0) above the re-simulated base in all three periods.
Also reported: fill rate, and how the flags that never came back did on the base entry.

One run. No other stocks, thresholds, windows or limit distances after it.
