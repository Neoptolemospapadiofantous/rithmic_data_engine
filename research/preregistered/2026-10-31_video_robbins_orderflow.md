# 2026-10-31 — Video: "Trading WORLD CHAMPION Reveals the Orderflow Strategy That Won the Robbins Cup" (IQCapital, Chris Creamer)

Founder: "test all". Written BEFORE any result. Transcript: session scratchpad `yt/v2.txt`.

## His rules, as stated
1. **Environment** — higher-timeframe value structure: value up (value areas stepping higher), down, or sideways; naive GEX
   sign (negative gamma = bigger moves, positive = failed breakouts).
2. **Location** — in a value-up structure only buy in DISCOUNT: Fibonacci 0.705 / 0.788 / 0.886 of the last swing low → swing
   high, the zone must sit OUTSIDE (below) the value area, an internal swing point before it; a close below 0.886 = no trade.
   Premium mirror for shorts.
3. **Confirmation** (5-min footprint, NQ/MNQ, first 90 min of NY): candle A has heavy NEGATIVE delta and its POC at the lower
   extreme (sellers absorbed) and closes bullish; candle B pulls back, sellers fail again HIGHER (B's low above A's low), buyers
   flip it back with ≥ 400 % ask imbalances → long; stop below the failed sellers; target swing high / POC, trail; ~1.5–2R
   realised. Claimed **60–65 % win rate, PF ≈ 1.8**.
4. Filters: no trade when MNQ volume < 20,000 per 5-min candle; entries only in the first 90 min; stop after 2 losses in a row.

## Data
Databento MBO NQ.c.0 2023-03 → 2026-03-19 (trades with aggressor side; `bot/data/raw/mbo`), 5-min bars and footprints
(volume / aggressor delta per 0.25 price level) built from trades. **Discovery 2023-03 → 2024-12. Confirmation 2025-01 →
2026-03-19, judged once.** Extra unseen check: collector NQ ticks 2026-09-21 → 2026-10-30 (`ticks`, is_buy).
Roll: a session whose prior 3 sessions cross a contract roll (NQ.c.0 instrument switch / >1 % close-to-open jump at a roll
Thursday ± 3 days) is skipped for the value-area tests. Cost **1.0 NQ point per round trip** (edge_lab standard); also
reported at 1.5 (live-cost stress).

## Operational definitions (fixed now)
- **Value area** = 70 % of RTH (09:30–16:00) volume around the POC, per session, from trades at 0.25 resolution.
- **Value up** = prior session POC > POC two sessions back AND prior VAL > VAL two sessions back (mirror = value down);
  else sideways (no trade in the full chain).
- **Swing / fib** (long): swing high H = highest 5-min high from the prior session's 09:30 to the decision; swing low L = lowest
  low BEFORE H in the window prior-session 09:30 → H. Zone = [H − 0.886·(H−L), H − 0.705·(H−L)]. Requires H−L ≥ 0.5 × ATR14
  (a real swing). Location true when candle A's low is inside the zone, the zone top is below the prior session's VAL, and no
  5-min close below H − 0.886·(H−L) since H. Mirror for shorts in value down (zone above prior VAH).
- **Confirmation** (long; mirror for short), on completed 5-min bars A then B:
  A: close > open; lower-third delta ≤ −0.15 × A's volume (sellers aggressive at the low); A's POC in its lower third.
  B: B low > A low; B's low below B's open (it pulled back); B close > open; B has ≥ 1 price level in its upper half with a
  diagonal buy imbalance (ask volume at p ≥ 4 × bid volume at p − 0.25, ask volume ≥ 20 contracts).
  Entry = open of the bar after B. Stop = B low − 0.25 (one tick beyond the failed sellers); if the stop is < 4 pts it is set
  to 4 pts. Targets: **1.5R** and **2R** (two variants only). Flat 11:30 at the latest. One position at a time.
- **Volume filter** = A's volume ≥ 0.5 × the median 5-min volume of 09:30–11:00 bars over the prior 20 sessions (≈ his
  20k MNQ: today MNQ median 40k, ratio MNQ/NQ ≈ 4.5).
- **Window** = A closes 09:35 … 11:00 (B closes ≤ 11:05). **Discipline** = max 3 trades/day, stop after 2 losses in a row.

## Tests (each 1.5R and 2R; verdict on discovery, then confirmation once)
| id | rule |
|---|---|
| R1 | confirmation alone (both directions, any location, window) |
| R2 | R1 + volume filter |
| R3 | R1 + location (discount/premium zone outside value, any environment, direction from the zone) |
| R4 | R3 + environment (value up → longs only, value down → shorts only) = full chain without volume |
| R5 | R4 + volume filter = **full chain** |
| R6 | R5 + discipline (≤ 3/day, stop after 2 losses) |
| R7 | location + environment WITHOUT confirmation: enter at the open of the first bar after a 5-min close inside the zone (does the footprint add anything?) |
| R8 | "absorption" alone (A only, enter after A) — does the second failure (B) add anything? |

## Pass rule (all must hold)
1. Discovery: ≥ 30 trades, net > 0 at 1.0 pt, PF ≥ 1.1.
2. Controls (500 seeds): beats **random direction** (same entries/stops/targets, coin-flip side) ≥ 95 %, AND beats a
   **random-time twin** (same day, a random 5-min bar in the same window, the rule's direction, the same stop distance
   and R) ≥ 95 %.
3. Confirmation 2025-01 → 2026-03: net > 0 at 1.0 pt.
Reported always: trades, win %, PF, pts/trade, R/trade, vs his 60–65 % / 1.8. Two targets × 8 tests = 16 cells → a best-of-16
luck bar; a single PASS among neighbours that fail is called a candidate, not an edge.

## Not testable on owned data
- **GEX** (naive gamma exposure): needs historical QQQ/NDX option open interest by strike — we own none (the founder's
  no-new-expenses rule, 2026-10-16). Earlier pre-open GEX regime checks (flags work 2026-10-22) found no day-type signal.
- Discretionary trailing / "orders clustering on the book" targets, and his judgement of "internal structure".

## Amendment 1 (2026-10-31, after a FREQUENCY check only — no P&L of R1–R6/R8 was readable: they had 0–7 trades)
The first run gave candle A on 9 of 14,059 bars: a bar's lower third is almost ALWAYS net sold (median lower-third delta
−2.4 % of the bar's volume, 2023–24 discovery bars; prints at a bar's low are mechanically mostly sell aggressors), so
"≤ −15 %" never happens. Replaced by the bar's own distribution: **A long = lower-third delta ≤ −0.056 × volume (the 10th
percentile of all discovery bars); A short = upper-third delta ≥ +0.060 × volume (the 90th percentile).** Everything else
unchanged. Thresholds come from the discovery feature distribution, chosen before any trade result of the changed rules.
First-run R7 (no footprint, unaffected by this change) is reported as it came out.

## Results (2026-10-31, after amendment 1 — out/video_robbins_orderflow.txt)
- Candidate bars 14,059 (782 sessions). Candle A long 86 / short 97; A + B 15 / 24; location bars 165 / 210.
- **R3–R6 (the full process): 0 trades** — confirmation and location never coincide.
- R1 1.5R: 18 trades, win 27.8 %, PF 0.45, −8.67 pts/tr, beats random direction 26 % / random time 10 %. 2025-26 19 trades +2.02.
- R2 1.5R: 11 trades, PF 0.80, −2.77. R8 1.5R: 95 trades, PF 0.79, −2.50, random time 8 %.
- R7 2R: 78 trades, PF 1.47, +3.53 pts (R/tr −0.015), controls 0.99 / 1.00, 2025-26 88 trades +0.35 (PF 1.02) → passes the
  letter of the rule; 1.5R neighbour fails 2025-26 (−1.11); collector 3 trades −46.9 each. Verdict: no edge.
- His claimed 60–65 % win rate / PF 1.8 is not reproduced by any mechanical version (best win rate 48 %, R7 1.5R discovery).
