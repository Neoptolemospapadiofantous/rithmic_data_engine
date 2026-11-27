# 2026-11-03 — CFTC positioning (Traders in Financial Futures) as a weekly NQ bias (web round 4)

Written BEFORE the data was downloaded or looked at. Founder: "keep going in a loop and keep searching". Online sources
(thetrading.tools NQ COT, arkolith 2026-08) claim crowded leveraged-fund shorts in E-mini Nasdaq-100 "precede squeezes"; no
tested study found. Free data: CFTC Traders in Financial Futures (futures only) history files, NASDAQ-100 (E-mini / consolidated
codes 209742 / 20974+ — the E-mini line is used; if both exist the row with the larger open interest per week).

## Signal (known at use time)
Positions are as of Tuesday and published Friday 15:30 ET → the signal is used from the NEXT Monday's session through Friday
(5 sessions), never earlier. Two series, each as share of open interest:
- LF = leveraged funds net (long − short) / OI
- AM = asset managers net / OI
Percentile of the latest value within the trailing 156 weeks (3 years) of reports, known at publication. Extremes fixed now:
bottom 10 % (crowded short) / top 10 % (crowded long).

## Trades (NQ 1m cache, ET wall clock, ends 2026-10-16)
Rule for each week after an extreme report: contrarian = long after a bottom-10 % LF reading, short after a top-10 % LF reading.
Two holding shapes, each judged separately:
1. DAY: every RTH session of the week, 09:30 open → 15:55 close (prop-legal).
2. WEEK: Monday 09:30 open → Friday 15:55 close, close-to-close incl. nights (research only; illegal on prop).
Also the same for AM, and the momentum sign (with the crowd) as the mirror read. 2 series × 2 shapes × 2 signs = 8 reads.
Fit 2011-24 (eras 2011-18 / 2019-24), holdout 2025-01 → 2026-10.

## Cost
REAL 1.5 pts per round trip at that day's price (DAY: per session; WEEK: one). v2 view (× day ATR ÷ 400) shown alongside only.

## Bar (fixed now)
Candidate if on 2011-24 at REAL cost: t ≥ 3.0 (DAY: on weekly sums), mean > 0 in both eras, ≥ 6 signal weeks a year,
holdout mean > 0, and it beats the unconditional drift: the long-only all-weeks baseline is subtracted for long trades
(a long-biased market makes any long look good) — the excess over the same-shape baseline must be ≥ 2 SE.
8 reads. A candidate becomes a sizing/filter input for the plan legs, tested in edge_lab before any use.

## Results (appended after the run)
Run 2026-11-03 as written. Data: 1,064 weekly reports 2006-06 → 2026-10-27 from the CFTC public reporting API (dataset gpe5-46if,
code 209742; the cftc.gov zip files sit behind a bot check and were NOT used). Output `research/programs/out/cot_positioning.txt`.

**No candidate — 0 of 8 reads.** Best excess over the long drift is t +0.59 (LF contrarian, whole week, +11 pts/week over drift).
| read | weeks/yr | net/week real | excess vs drift (t) | 2011-18 / 2019-24 | holdout |
|---|---|---|---|---|---|
| LF contrarian DAY | 12.6 | −9.3 | −4.4 (−0.25) | +11.0 / −31.8 | +17.6 (18) |
| LF contrarian WEEK | 12.6 | +17.6 | +11.0 (+0.59) | +22.3 / +12.5 | +57.7 (18) |
| AM contrarian DAY / WEEK | 20.6 | −2.6 / −10.4 | +6.2 / −2.4 | flips by era | no extremes since 2025 |
Crowded leveraged-fund shorts do not precede squeezes beyond NQ's normal upward drift; the "contrarian" weeks that look good are mostly
long weeks in a rising market. Asset-manager extremes flip sign between eras. Positioning is closed as a bias for NQ.
