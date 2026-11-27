# 1m all-flags breakout as a tiny 1:1 scalp, 1-5 point stops (pre-registered 2026-11-11, before any run)

Founder: "what about testing 1m all flags breakout and making it like 1/1 very small full port 1-5 points".

## Question
Take EVERY 1-minute flag the detector finds in NY (flag_1m_select.cpp FLAG1M_EXPORT, both tiers, both sides — the
same 1m flag set out/flag_1m_tick/trades.csv already holds) and trade only the breakout: buy/sell stop 1 tick beyond the
pole extreme (the existing trigger), then a FIXED stop of S points and a FIXED target of S points (1:1), S = 1, 2, 3, 4, 5.
Does any S make money after real fills and $5 per contract?
Seen before (do not re-litigate): flags at their own 1R target win 51-53 % ≈ break-even after cost (arm D, 2026-11-08);
1m flags on MBO ticks with their own stops ≈ 0. Nothing about fixed 1-5 point brackets.

## Arithmetic known before the run
$5 per contract = 0.25 pt round trip. Break-even win rate at 1:1 before slippage = 0.5 + 0.125/S:
S=1 62.5 %, S=2 56.3 %, S=3 54.2 %, S=4 53.1 %, S=5 52.5 %. Entry is a stop order into the breakout and the stop is a
stop order, so real fills cost extra; that is exactly what the tick replay measures.

## Method
flag1m_tick.cpp (unchanged engine, Databento MBO, front contract by prints): entry = first print at/through the trigger
within 60 s of the flag minute; real entry fill = worst of trigger / print / best offer (long) or bid (short) before it;
stop / target from the IDEAL trigger ± S; target needs a print 1 tick THROUGH it (conservative), touch reported too;
real stop fill = worst of stop / print / best bid-offer; flat 15:55. Period 2023-03-01 → 2026-03-19 (the MBO months; the
2026-03 split file is missed by the month key, as before). Control: the same flag's random-minute twin (same window,
same side), market entry, same S bracket (mode 1).
Scoring: one position at a time across all flags (a flag that triggers while a trade is open is skipped), per S.
net pts/trade = real exit − real entry (signed) − 0.25. Also ideal (exact prices, tick order only) − 0.25.

## Verdict rule (fixed now)
An S PASSES if real net pts/trade > 0 with t ≥ 2.0, both halves (2023-03 → 2024-09, 2024-10 → 2026-03) > 0, AND it
beats its own random-entry control (difference t ≥ 2). Five S values tried → a lone pass at t < 2.6 is a candidate only.
t > 10 means a bug. "Full port" sizing is read only if an S passes (sizing a negative expectancy only loses faster);
then: contracts so that one stop = the account's per-trade risk, at account level.

## Addendum 2026-11-11 (founder: "also test it in london and asia sessions") — written before any result was read
Same rule, same S = 1-5, same scoring and verdict, on the overnight 1m flags of the same export: ASIA (registered 18:15-03:00 ET)
and LONDON (03:00-09:00 ET), flat 09:25 ET. Each session judged on its own (15 S × session cells in total now → a lone pass at
t < 2.9 is a candidate only). One-at-a-time proxy (exit times are not in the engine's output): a flag triggering < 5 min after the
last kept one in the same session is skipped.

## Addendum 2 (founder: "also test it on ES"; "so we can test 1 MNQ to 40 MNQ or 4 NQ") — before any result was read
ES has NO tick / MBO history on disk (bot/data/raw/mbo and trades are NQ only); the collector has ES ticks only since 2026-09.
So ES is judged on 1m BARS 2010-07 → 2026-11, flags from the same detector run on the ES cache (flag_1m_select, symbol ES,
FLAG1M_EXPORT), with BOUNDS for the same-minute order: PESSIMISTIC (stop first whenever stop and target sit in the same bar,
including the fill bar) and OPTIMISTIC (target first). Fill = the trigger, when a bar trades through it within the entry minute.
Cost $5/contract = 0.10 ES pt. S = 1, 2, 3, 4, 5 ES pts literally (≈ 5-28 NQ pts by ATR — NOT the same relative size as NQ's).
Same verdict per S × session, using the PESSIMISTIC bound (a pass on the optimistic bound only = "decided by the minute order,
needs ticks"). Method check: the same bar bounds are run on NQ 2023-03 → 2026-03, and the tick result must sit inside them.
Sizing: reported in dollars for 1 / 10 / 20 / 40 MNQ (measured 1.82 $ = 0.91 pt round trip per micro) and 1 / 2 / 4 NQ
(0.25 pt), and for ES 1 / 4 ES and 10 / 40 MES (MES ≈ 0.6 pt measured-style cost, edge_lab's figure). Sizing scales a
per-trade expectancy; it cannot turn a negative one positive, and 40 MNQ pays ~3.6× the fees of 4 NQ for the same exposure.

## Result 2026-11-11 (after the run; rules unchanged) — 0 of 20 cells pass
Output research/programs/out/flag_scalp_tiny.txt (scorer flag_scalp_score.py, ES bounds flag_scalp_barsim.py).
- **NQ NY** (MBO ticks, 3,222 trades per S): real net −0.27 / −0.27 / −0.23 / −0.27 / −0.37 pts per trade for S = 1-5,
  win 52.7 → 49.5 %, every half negative. IDEAL fills (exact prices, no slippage) still −0.16 to −0.30 after the $5:
  before any cost the break is worth +0.07 / +0.07 / +0.09 / +0.06 / −0.05 pts — no edge over the next 1-5 points.
  Breakdown at S = 1: +0.065 break, −0.086 slippage, −0.25 commission = −0.27 pts (4 NQ: +$5 −$7 −$20 = −$22/trade,
  ≈ −$23k/yr). t up to −13.9 (> 10 = a fixed cost on 3,222 near-coin trades, not a bug: the gross mean is ≈ 0).
- **NQ ASIA** (6,789 trades) real −0.36 to −0.40, **LONDON** (4,681) −0.38 to −0.44; win 48-50 %; both halves negative.
- Flag beats its random-minute control by +0.16 to +0.36 pts only because the control enters at market (pays the spread).
- **ES** 1m bars 2010-26: every session × S negative even on the OPTIMISTIC bound (−0.21 to −0.40 pts at 0.10 cost) —
  decided without ticks. Method check: on NQ the tick result sits inside the bar bounds, but NQ bounds are too wide to decide.
- Sizing: 4 NQ ≈ −$20-31k/yr NY; 40 MNQ ≈ −$75-87k/yr (micro fees 3.6× NQ's for the same $80/pt).
- Deviation: one-position-at-a-time was replaced by a 5-minute spacing proxy (the engine prints no exit time). 17 overnight
  rows with no price at the flat were dropped.
