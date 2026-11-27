# Futures open interest with price: new positions vs covering (pre-registered 2026-11-10)

Founder: "what other non lagging studies can we test" → picked 6 (futures open interest with price).
Program: research/programs/futures_oi_price.py → out/futures_oi_price.txt. Written BEFORE the statistics files were downloaded
(only Databento's cost / record-count answer was seen: NQ.FUT 8.45 M records $0.63, ES.FUT 6.09 M records $0.45). Never edited after;
dated addenda only. Allowed before the run: file header, first rows, row counts, and the publication-time table of step 0.

## Data
Databento GLBX.MDP3 `statistics`, parent NQ.FUT and ES.FUT, 2010-06-06 → 2026-11-10, CSV, in
/media/theone/381C48C51C48803C/databento_20261110/{nq_fut_stats,es_fut_stats}/. Open interest = stat_type 9 (quantity), per instrument.
Outright contracts only (symbols with "-" or ":" = spreads are dropped). Prices: the hole-filled copies of the front-month caches,
/media/theone/381C48C51C48803C/databento_20261110/cache_filled/{NQ,ES}.csv (NY wall-clock epochs; no RTH on quarterly expiry Fridays).
Cost $5 per contract round trip = NQ 0.25 pt, ES 0.10 pt, in bp of the entry price.

## Step 0 — when is open interest known? (description, decides nothing)
Histogram of the NY clock time of ts_recv of open-interest records, per era (2010-14, 2015-19, 2020-26), and the share of sessions with a
fresh record before 09:00 ET.

## Signal (known at 09:00 ET of session D, nothing later)
OI_D = sum over outright contracts of each contract's latest open-interest record with ts_recv < 09:00 ET on D (a contract whose latest
record is older than 5 calendar days counts 0). dOI_D = OI_D − OI_{D−1} (previous session with a price day).
r_{D−1} = previous session's RTH move, 09:30 open → 15:59 close, front-month cache.
S_D = sign(r_{D−1}) × sign(dOI_D): +1 = yesterday's move came with NEW positions, −1 = with positions CLOSING (short covering / long liquidation).
z_D = dOI_D / root-mean-square of dOI over the prior 60 sessions.
Dropped sessions: dOI_D = 0 or r_{D−1} = 0; any D within 5 sessions after a quarterly third Friday or 8 sessions before it
(expiry removes the expiring contract's open interest and the roll moves it; neither is positioning); sessions with fewer than 200 RTH bars.

## Hypothesis
H: moves made on new positions continue, moves made on closing positions reverse → trade direction on D = S_D × sign(r_{D−1})
(continue yesterday when S = +1, fade yesterday when S = −1), which equals sign(dOI_D): long after open interest rose, short after it fell.
Entry at the 09:30 open.
Four cells: exit {15:55 close, 10:30 close} × sessions {all, |z_D| ≥ 1}. One position per day, no stop.

## Reported next to it (description, no PASS)
- The four classes separately: (yesterday up/down) × (OI up/down) → mean signed return of D on yesterday's side, n, t.
- Baselines on the same sessions: "continue yesterday" for every session, "fade yesterday" for every session, always long.
- ES computed the same way with its own open interest.

## Control
The dOI sign shuffled across the kept sessions inside each calendar year (keeps yesterday's direction and the year's mix), 1,000 runs.

## Periods and PASS
Discovery 2010-19; judge 2020-26 and 2025-26.
PASS (one cell): net bp per trade > 0 in all three periods; t ≥ 3 in 2010-19; above the control's 95th percentile in 2010-19 and above its
median in 2020-26; ES net > 0 over 2010-26 in the same cell. 4 cells, no correction beyond the control — a single PASS at t < 3.5 is called
"candidate, needs forward data", not an edge.

## Controls against look-ahead
Only records received before 09:00 ET of D enter OI_D; r_{D−1} ends at 15:59 of the prior session; entry 09:30 of D. A result with t > 10
means a bug. If step 0 shows open interest for D−1 is not published before 09:00 ET of D in an era, that era's signal is by construction
one day older — reported, not repaired.
