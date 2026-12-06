# Pre-registration — settle `desk_regime_gor_earn` (written 2026-11-29, BEFORE the holdout and random-keep runs)

The StarNet desk's best lead: the gap retest (edge_lab `gap_or_retest` shape) taken only on big-tech earnings-reaction
sessions. Spec UNCHANGED from `~/starnet-work/desk/2026-11-25-1654-RESEARCHER-REGIMES.md` (NQ, confirm ES, scan 5m
09:35–14:00, `earn && !rollwin && abs(gap) >= 0.1 && <retest of the 15-min range on the gap side>`, dir sign(gap),
1 trade/day, stop stopk × ATR with stopk ∈ {0.25, 0.35}, target 2 R, flat 15:55, min_trades 40), edge_lab's own cost
(1.00 pt/contract round trip, as the desk ran it), binary = the desk's copy (`~/.local/share/rithmic-desk/edge/bin/edge_lab`,
identical to `build-exp/edge_lab`).

In-sample (2010-07 → 2024-12, desk, 2026-11-25): PASS — 127 walk-forward trades, +17.62 pts/trade net, PF 2.02; 2020 +
2022 + 2024 carry most of it, 2010-18 era +0.46 pts/trade; SKEPTIC: FRAGILE. Complement `desk_regime_gor_earn_not`:
1,082 walk-forward trades, +7.31.

## Why the desk's holdout showed 0 trades (found before any run)
Not the earnings file: `data/edge_lab/cache/events.csv` already runs to 2026-03-05. The idea spec carries
`"to": "2024-12-31"`, so the desk's "full history" run stopped at the sealed date too (the complement shows 0 as well).
The holdout run here removes ONLY that `to` key. Nothing else in the spec changes.

## Data
- Bars: `/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache` (NQ/ES to 2026-11-27, no 2026 hole),
  symlinked into a scratch dir; nothing in `data/edge_lab/` or the live cache is written.
- Earnings: the live `events.csv` (AAPL MSFT AMZN META GOOGL NVDA AVGO, SEC EDGAR 8-K item 2.02; CHANGES.md 2026-10-16)
  kept as is through 2026-03-05, then reaction sessions rebuilt from the same 7 tickers' 8-K 2.02 acceptance times
  (research/programs/inputs_earnings/*_edgar.txt, re-checked against data.sec.gov submissions today) with the file's
  convention (release at/after 09:30 ET → next session; before 09:30 → that session). The rebuild must reproduce the
  live file's 2024 and 2025 days exactly before it is used. Program: `research/programs/gor_earn_settle_events.py`.

## Tests
(a) HOLDOUT, 2025-01-01 → 2026-11-27, walk-forward trades (each month = variant best over the previous 12 months, the
    report's year table, years ≥ 2025), the desk's rule: **PASS = ≥ 30 trades AND net > 0**.
    Stated up front: at ~9 trades/yr the holdout (~1.9 yr) should hold ~15–20 trades, so it **cannot reach 30**; by the
    desk's letter this is a FAIL by construction. Reported alongside (not a gate): net, pts/trade, PF of those trades, and
    the complement's holdout per-trade net, so the reader sees whether the earnings days kept their premium.
(b) RANDOM-KEEP TWIN, in-sample only (2010-07 → 2024-12, the desk's sealed cut). Pool = every session on which the
    gap-retest signal without the earnings condition fires (union of the screen trade days of `gor_earn` and
    `gor_earn_not`). Each of **200 seeds** keeps K random pool days, K = the number of real earnings signal days in the
    pool (≈ 1 in 8–10), writes them as the `earn` set, and runs the unchanged spec (`--quick`, walk-forward only).
    **PASS = the real filter's walk-forward net total beats ≥ 95 % of the 200 random keeps.** Also reported: the
    percentile on walk-forward pts/trade.

Verdict: the lead is promotable to a forward watch only if (b) PASSES and (a)'s holdout is net > 0 with pts/trade above
the complement's; otherwise it closes. No re-runs with other parameters, stops, ticker sets or date ranges.

## Results
(appended after the runs — tests unchanged)
Earnings rebuild: the 7-ticker rule reproduces the live file's 2024 (21/21) and 2025 (20/20) sessions exactly; 14
sessions added 2026-04-30 → 2026-11-18 (all after-close releases, re-checked against data.sec.gov today). Output
`research/programs/out/gor_earn_settle_events.txt`, file `…/out/gor_earn_settle_events_ext.csv`.

| test | result | verdict |
|---|---|---|
| (a) holdout 2025-01 → 2026-11-27, walk-forward | 4 trades, −451 pts (−112.7/trade, 0 wins); the walk-forward stands aside from 2025-04 because the trailing 12 months turned negative for both variants | **FAIL** (< 30 trades, net < 0) |
| (a) same, frozen best in-sample variant stopk 0.35 (reported, not a gate) | 26 trades, −1,090 pts, −41.9/trade, PF 0.49, win 27 % | negative |
| complement `gor_earn_not` holdout | WF 198 trades +10.84/trade PF 1.20; frozen 198 trades +14.74/trade PF 1.25 | the earnings days lost their premium — they are now the WORST gap-retest days |
| (b) random-keep twin, 200 seeds, K = 174 of 1,575 pool days | real WF net +2,238 beats 91.5 % (per trade +17.62 beats 88.0 %); random mean +990, 95th pct +2,504 | **FAIL** (< 95 %) |

Verdict: **CLOSED.** In-sample the earnings filter is not separable from keeping 1 in 9 gap-retest days at random, and
out-of-sample those days lost money while the other gap-retest days kept their edge. The gap retest stays unconditional.
Desk finding: idea specs with `"to": "2024-12-31"` get NO holdout look from `desk_edge.sh` (the full-history run obeys
`to`) — every such PASS in the desk registry shows a false 0-trade holdout FAIL.
Files: `research/programs/out/gor_earn_settle_{events,holdout,randkeep}.txt`, `gor_earn_settle_randkeep.csv`.
