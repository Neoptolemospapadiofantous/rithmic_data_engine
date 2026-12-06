# VXN gate for the Lucid Pro 50K evaluation (2026-11-29)

## Question
Does trading the evaluation's NY flags ONLY on days when implied volatility (VXN, the Nasdaq-100 volatility index) is not
compressed raise the evaluation pass rate — beyond what simply trading fewer days does? Prior from earlier work: volatility
regimes mostly change SPEED, not pass ODDS (a +$3,000 target against $2,000 of room passes ~40 % at zero edge at any size).

## Data (fixed before the run)
- VXN: Cboe daily file `VXN_History.csv` (cdn.cboe.com, fetched 2026-11-30, last close 2026-11-27) → `data/regime/VXN_History.csv`.
  Only the PRIOR close is used: for session d, the last VXN close dated before d.
- NQ price for the expected move: the last RTH (09:30–16:00 ET) 1m close of the prior session, refreshed cache
  `edge_lab_live/cache/NQ.csv` (ET wall-clock epochs).
- Expected move in points EM(d) = price × VXN / 100 / √252.
- Trades: `prop_pipeline.lists(live=True)['flags']` (flags_abkcfg_trades.csv, last 2026-11-26), `flag_days(L, slip=1)`.
- Account: `prop_pipeline.LUCID_PRO_50K` evaluation only (target +$3,000, $2,000 end-of-day trailing floor locking at +$100,
  daily loss limit $1,200, passes the moment the closed balance reaches the target) — the eval branch of `run_pipeline()`,
  checked against `run_pipeline()` itself in the program. 2 NQ = $40 a point.
- Starts: every session 2021-11-01 → the last start with a full 60-session window (sessions end 2026-11-26). At most 60 sessions
  per evaluation; outcome PASS / FAIL / OPEN (neither by session 60). Days to pass = sessions from start, start = 1.
- Eras: starts < 2024-01-01 ("early") · starts ≥ 2024-01-01 ("late") · starts ≥ 2025-11-01 (shown, no verdict).

## Note found before the run (gate variable only, no outcome looked at)
The requested absolute gate EM ≥ k × 75 pts (75 pts = $3,000 at 2 NQ) is VACUOUS for k ∈ {0.5, 1, 1.5, 2}: since 2021 the
lowest EM/75 is 2.11 (median 3.34; 2026 median 5.7). Every day passes it. So those cells are printed and equal "no gate" by
construction; k ∈ {2.5, 3, 4} are printed for context (they mostly gate on the price level, i.e. on the calendar).

## Frozen cell (the verdict rests on this alone)
G_T: trade the evaluation's flags only on sessions where the prior VXN close is NOT in the bottom tercile of its own trailing
252-session VXN closes (percentile ≥ 1/3; no look-ahead). Stand-aside day = the evaluation account is open but takes no trades.

## Comparisons
(i) No gate. (ii) CONTROL: the same number of stand-aside sessions per calendar year as G_T, chosen at random among that
year's sessions, 200 seeds, mean (and the seed spread) reported.

## PASS (both, in BOTH eras early and late)
1. G_T pass % ≥ no-gate pass % + 10 points.
2. G_T pass % ≥ control mean pass % + 10 points.

Context only (no verdict): top-tercile gate, absolute k cells, a START gate (start evaluations only on G_T days, trade every
day) vs random starts, fail %, median days to pass. Research only; nothing changes a live or dry config.
