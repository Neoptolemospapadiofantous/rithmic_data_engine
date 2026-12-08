# Five untested ideas for Asia and London — pre-registered 2026-12-08 09:30 ET, before any run

Founder 2026-12-08: "so what else can we test for asia and london" → "test all 5 after the close".
Already closed and NOT re-run (research/README.md): London-open ORB and fade, session flags, VWAP ± SD waves / volume profile, overnight
fade grid at market entries, EMA follow, BOS + EMA pullback, session model, volume shocks, pre-session levels, London path × direction,
DAX / FTSE / Nikkei direction. Known fact the tests build on: overnight NQ mean-reverts a little (variance ratio 0.82–0.91) and every
fade lost $3–6 a trade after cost.

Data (read-only): NQ 1-minute bars, all hours, ET wall-clock epochs, `edge_lab_live/cache/NQ.csv` (2010-07 → 2026-12-03) on the second
drive. Sessions = 18:00 → 17:00 ET. ATR = mean high−low range of the previous 14 sessions (known at 18:00). Periods: A = 2010-07 →
2019-12, B = 2020-01 → end. Cost on NQ in points: 0.25 per round trip + 0.25 slippage per MARKET round trip + 0.25 more when the exit
is a stop. A resting limit that fills pays no slippage on that side.

Common bar for every read (a read PASSES only if ALL hold):
- at least 60 trades in each period (30 for the event test T2);
- mean net points per trade > 0 in BOTH periods;
- pooled one-sided t ≥ 2.5, and Holm at 0.05 over ALL reads of this file (9, after T4 and T5 were withdrawn);
- better than its control (named per test) by a one-sided Welch p < 0.05.
Nothing here changes a bot. A pass is a lead for a forward record, not a rule to trade.

## T1 — overnight fade entered with a RESTING LIMIT (4 reads) — night_limit_fade.py
VWAP and its volume-weighted SD, anchored at 18:00. From 60 minutes after the anchor, after each 1-minute bar closes with no position:
rest a buy limit at VWAP − k·SD and a sell limit at VWAP + k·SD for the NEXT bar only (levels from the closed bar).
Fill = the next bar trades THROUGH the level by one tick (low ≤ level − 0.25 for a buy); a touch is not a fill. A bar that opens
beyond the level fills at its open. Target = the VWAP of the signal bar (resting limit, same trade-through rule, no slippage).
Stop = 1.0 × SD beyond the entry (market, +0.25). Same bar hits both → stop. Flat at the window end at the close (market). Max 3 per window.
Windows: Asia 19:00–02:00, London 03:00–08:00 (London VWAP still anchored 18:00). k = 1.5 and 2.0. → 4 reads.
Control = the SAME signals entered at MARKET: when a bar closes beyond the level, enter at the next open (the version that failed before).
Also printed, not judged: fill rate, share of fills that were followed by a stop, mean points saved against the market twin.

## T2 — central-bank decision days outside the US (3 reads) — night_cb_days.py
Dates: `research/programs/inputs_20261208/cb_dates.csv` (ECB, BOE, BOJ announcement days, collected from the banks' own pages today;
the program prints the count per bank per year so a bad list is visible). Times in New York via the time zone database:
ECB 13:45 Frankfurt to 2022-06, 14:15 from 2022-07-21; BOE 12:00 London; BOJ has no fixed time.
- ECB and BOE: 15 minutes after the announcement, if |move since the announcement minute| ≥ 0.03 ATR, go WITH it at the next open;
  stop 0.15 ATR; flat 09:25 ET.
- BOJ: at 02:00 ET on the announcement day, go WITH the move since 18:00 if it is ≥ 0.10 ATR; stop 0.20 ATR; flat 09:25 ET.
Control = the same rule on the same weekday one week before and one week after each event (non-event days).
Not covered: UK inflation and the survey releases — no dated list on this box; said, not guessed.

## T3 — the 10-year note leading NQ overnight (2 reads) — night_zn_lead.py
ZN 1-minute bars (`zn_1m`, UTC, converted to ET). Every 30 minutes on the half hour inside the window: ZN's 30-minute return,
z-scored against the same clock slot over the previous 20 sessions; NQ's 30-minute return likewise.
Signal: |z_ZN| ≥ 1.5 and |z_NQ| < 0.5 (rates moved, NQ has not). Side = sign(ZN move) × sign of the 60-session rolling correlation of
the two 30-minute returns in that window (the stock–bond sign flips over the years; |corr| < 0.05 → no trade).
Enter NQ at the next open, flat 30 minutes later, stop 0.10 ATR. Windows: Asia 19:00–02:00, London 03:00–08:00. → 2 reads.
Control = the same rule with the ZN return taken from the PREVIOUS session at the same clock time.

## T4 and T5 — WITHDRAWN before any run (same morning)
Writing the programs I found both were already tested under other names, and both failed:
- T4 mega-cap results into the night = `2026-11-06_earnings_night.md` (319 nights, continuation and reversal both FAIL).
- T5 Sunday reopen gap = `2026-11-02_weekend_gap_fade.md` (8 variants, nothing passes).
They are not re-run; a second look at a failed family is a re-roll. Three tests remain: T1, T2, T3 = 9 reads.

## Amendment before any run (same morning, after a dry run on a 2010 sample that printed trade COUNTS only, no results)
- T2 threshold 0.05 → 0.03 ATR and minimum 30 trades per period: about 130 decision days per bank exist in all, and in the sample
  only 1 in 3 moved 0.05 ATR in 15 minutes, so the read could not have reached its own minimum. Chosen on move size, not on outcome.
- Thin overnight minutes have no bar: prices are read from the last bar within 5 minutes before a time, entries from the first bar
  within 5 minutes after it (T2 and T3).

- Dates file arrived 10:00 ET (475 rows: ECB 150, BOE 158, BOJ 167, from the banks' own pages; notes beside it). The 7 UNSCHEDULED
  announcements it lists are excluded (ECB 2020-03-18; BOE 2020-03-11, 2020-03-19; BOJ 2010-08-30, 2011-11-30, 2020-03-16,
  2020-05-22): the rule needs the fixed release time. Decided before any run.

VERDICT per program: PASS n of N / FAIL, last line. Outputs research/programs/out/night_*.txt. Run once, after the close, by
scripts/research_run.sh; this file is the registration for all three (each program names it).
