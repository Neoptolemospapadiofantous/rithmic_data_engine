# 2026-11-04 — Daily breadth of all Nasdaq-100 members as an NQ signal (option A)

Founder: "can we find an edge there" → "do all". Written before the run. Read-only. Program `research/programs/ndx_breadth_daily.py`.
Data: Nasdaq.com public daily OHLC for the 101 CURRENT members (list as of 2026-11-04 12:11 ET), 2016-11 → 2026-11-03 (scratchpad
ndx/daily). ⚠ SURVIVORSHIP: only today's members — stocks that left the index are missing, and newer members only count from their
listing. Weights = today's market cap × (price on the day ÷ today's price), i.e. shares held constant (approximate).

## Signals (each known before the trade)
- D1 PRIOR-DAY BREADTH: % of members up on the prior day. Bull ≥ 70 %, bear ≤ 30 %.
- D2 NARROW DAY, bet with breadth: prior day cap-weighted up but < 50 % of members up → SHORT; cap-weighted down but > 50 % up → LONG.
- D3 PARTICIPATION: prior-day equal-weight minus cap-weight return. Bull > +0.5 %, bear < −0.5 %.
- D4 OPENING BREADTH: % of members opening above their prior close (09:30). Bull ≥ 70 %, bear ≤ 30 %.
- D5 OPENING DIVERGENCE, bet with breadth: NQ gaps up but < 50 % of members open up → SHORT; NQ gaps down but > 50 % open up → LONG.
Comparison: N1 NQ prior-day change, N3 NQ opening gap (as in 2026-11-04_top_stocks_direction.md).

## Reads, decision rule
Same as top_stocks_direction: A. direction alone (NQ 09:31 → 10:30 / 15:55, net 1.36 pts, random control, 2016-19 / 2020-22 /
2023-26) — counts if net > 0 in all three periods, t ≥ 3, random ≥ 97.5 %, and beats N1 / N3; B. filter on pair / cascade / weak-day /
gap retest 0.75 R — counts if AGREE − DISAGREE ≥ 5 pts in all three periods with ≥ 30 trades each side. Survivorship makes any PASS
provisional until re-run on point-in-time members (option C).

## Results
(appended after the run)
Run 2026-11-04 ~12:40 ET (out/ndx_breadth_daily.txt; 101 current members, 2016-11 → 2026-03 overlap with the NQ cache). The refactored
top_stocks_direction.py reproduces its earlier output exactly.

**A. Direction: 0 of 10 reads pass.** Best: D3 participation (equal-weight beat cap-weight yesterday → long) to the close +6.8 bps,
t +1.45, random 96 % — but all of it is 2020-22 (+22.8; 2016-19 −2.2, 2023-26 −2.7). Breadth to the close −6.8 bps (t −1.9) like NQ's own
prior day (−6.6, t −2.9): the same slight next-day reversal. Opening breadth −3.3 bps to 10:30 (t −2.2), as NQ's own gap. Narrow-day and
opening-divergence signals ≈ 0 on 265-347 days.
**B. Filters: none passes** — agree − disagree changes sign between periods on every leg; cells of the divergence signals have 1-58 trades.
**Verdict: FAIL** (and survivorship would flatter, not hide, an effect). Daily constituent data adds nothing to NQ's own daily move.
Intraday constituent questions (breadth vs index during the session, megacap lead) need minute data — options B (recorder) and C (purchase).
