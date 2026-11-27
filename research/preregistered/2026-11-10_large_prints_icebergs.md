# Large prints and icebergs on the NQ order book (pre-registered 2026-11-10)

Founder: "what other strategies can we test that are not lagging" → "test all". Part 1 of the non-lagging round.
Program: research/programs/large_prints_icebergs.py (+ C++ streaming helper research/programs/lp_ice_scan.cpp, built in
build-exp) → out/large_prints_icebergs.txt. Written BEFORE any run; never edited after (dated addenda only).

## Data
Owned Databento GLBX.MDP3 MBO, NQ.c.0, 2023-03 → 2026-03-19 (read-only), replayed with src/history/mbo_feed.hpp (MboFeed:
one tick per MBO trade record 'T' with the aggressor side, one quote per complete book event). Forward prices from the 1-minute
bar cache data/edge_lab/cache/NQ.csv (NY wall-clock bar starts). Cost $5 per contract = 0.25 pt per round trip.
Periods: DISCOVERY 2023-03-01 → 2024-06-30, JUDGE (sealed) 2024-07-01 → 2026-03-19. Thresholds and splits are chosen on
discovery only. RTH window for events: 09:35-15:30 ET (forward windows may run to 16:00).

## H1 — large prints
- Aggressor event = consecutive trade records with the same timestamp and the same aggressor side (one aggressing order sweeping
  one or more price levels); size = their summed contracts; price = the last trade's price.
- Large = size ≥ N, N = the 99.5th and the 99.9th percentile of RTH aggressor-event size on DISCOVERY.
- Cluster = ≥ 3 large events (99.5th) on the same side within 60 s; the cluster time = the third event.
- Outcome: signed return in the aggressor's direction from the event price to the close of the 1-minute bar containing
  event + h, h = 1 / 5 / 15 / 30 min, minus 0.25 pt. Overlapping events are kept (reported per event; t uses day-clustered
  standard errors).
- Controls: (1) random RTH times, same count, matched by 30-minute time-of-day bucket, direction random → expected ≈ −cost;
  (2) MOMENTUM: at the same timestamps, the trade in the direction of the prior 5-minute return. "Beats momentum" = mean(H1) −
  mean(momentum) > 0 with paired day-clustered t ≥ 2 on JUDGE.
- PASS: for some (N, single/cluster, h): JUDGE net > 0 with t ≥ 3, DISCOVERY net > 0, and beats momentum on JUDGE.
  2 sizes × 2 (single/cluster) × 4 horizons = 16 cells → about 1 would show t ≥ 2 by chance.

## H2 — icebergs (refilled best levels)
- Track the best bid (ask) price P from the quote stream. A level episode starts at the first sell (buy) aggressor trade at P
  while P is the best bid (ask); D = displayed size at P just before that first hit; V = sell (buy) aggressor volume traded at P
  since then. The episode ends when P stops being the best price.
- ICEBERG: V ≥ 3 × D within 60 s of the first hit while P is still best (detection time = the trade that makes V ≥ 3D).
  Bid icebergs = support, ask icebergs = resistance. One per episode.
- CONTROL: an ordinary hit level — an episode whose V reaches ≥ 1 contract but that is still best with V < D at 10 s after the
  first hit (detection time = first hit + 10 s). Same RTH window.
- (a) HOLD: from detection, P is NOT traded through (a trade at P − 1 tick for a bid, P + 1 tick for an ask) within 15 / 30 min.
  Measured on the trade stream in the helper. PASS: iceberg hold rate − control hold rate ≥ +5 pp with day-block bootstrap
  95 % CI excluding 0 in DISCOVERY and in JUDGE.
- (b) BREAK-RUN: when the level is finally traded through (within 60 min of detection), trade in the break direction from
  P ∓ 1 tick to the close of the 1-minute bar at break + 15 min, minus 0.25 pt; same for control-level breaks. PASS: iceberg
  break trade net > 0 with t ≥ 3 on JUDGE, DISCOVERY same sign, and above the control-break trade.

## Checks
Shuffled side (H1) and shifted-by-1-day prices give ≈ −cost; a t > 10 result means a bug. Row counts per month reported.

## Addendum 2026-11-10 20:55 (before ANY outcome was computed — only event COUNTS of one month, 2023-03, were looked at)
- The 10-second CONTROL is empty in practice (0 of 2023-03's hit levels are still best 10 s after the first hit with V < D:
  NQ's best level changes several times a second). The control detection time is changed to **first hit + 1 s** (still best,
  V < D at that moment). Hold rates are also reported for icebergs with tau ≥ 1 s only (time-matched to the control).
- Icebergs as defined (V ≥ 3 D within 60 s) are common — ~100k RTH episodes in 2023-03 — because visible orders joining the level
  count towards V as well. The definition is NOT changed (it is pre-registered); a stricter cut V ≥ 10 D is reported as a
  description only, not a test.
