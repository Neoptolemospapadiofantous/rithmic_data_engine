# 2026-11-01 — Cross-market context from Europe and Asia on NQ (founder: "we need to do more research")
Written before the run. Never tested here: what the European and Asian cash sessions did BEFORE the US open, from the HistData CFD
1-minute files (DAX GRXEUR, FTSE UKXGBP, Nikkei JPXJPY, 2010 → 2026-10; file clock = New York local time with DST).
Features known at 09:29 ET: eu = DAX return 03:00 → 09:25 ET (Frankfurt 09:00 → 15:25) in ATR units of DAX's own 14-day range; ftse the
same; nk = Nikkei full-session return (Tokyo 09:00 → close, = 20:00 → 02:00 ET) in its own ATR units.
Tests:
T1 standalone: NQ long/short 09:30 → 15:55 in the direction of eu when |eu| ≥ 0.3 ATR (and ≥ 0.5); same for nk. Cost 1 pt, 2010-24 / 2025-26.
T2 filter: gap retest and 10:00 pair trades split by eu agreeing / disagreeing with the trade (and nk); R per trade and win % by period.
T3 the European close: NQ move 09:30 → 11:30 ET (DAX close 11:30 ET) → continue or reverse 11:30 → 15:55? at 11:30 go with the move
(≥ 0.3 ATR) vs against.
PASS (T1/T3) = positive in 2010-18, 2019-24 and 2025-26 and t ≥ 2.5 over 2010-24 (standalone day trades on ~250 days/yr need that);
USEFUL (T2) = agree − disagree ≥ 0.10 R in both 2011-24 and 2025-26 with ≥ 15 trades/yr on the kept side.

## Results (out/cross_market_eu_asia.txt)
T1 FAIL: NQ day in Europe's / Asia's direction — DAX −4.1 / −1.2 / +33.0 (2010-18 / 2019-24 / 2025-26), FTSE +4.9 / −1.9 / +4.9, Nikkei
+13.1 / +0.1 / −14.6; nothing stable, t ≤ 1.3. T2: only the NIKKEI filter on the gap retest is consistent — agree +0.166 R (n 575) vs
disagree +0.057 (2011-24), 2025-26 +0.162 vs −0.122 → USEFUL by the rule (~41 agree trades/yr), but we have no live Nikkei feed (HistData
is history only) — a forward implementation needs a Nikkei futures/CFD quote at 09:29 ET. DAX/FTSE filters flip sign between periods.
T3 → promoted to edge_lab `eu_close_cont` (11:30 ET go with the 09:30–11:30 move ≥ k ATR, stop stopk ATR, flat 15:55): **PASS** 2010-24
(899 trades, +5.24 pts/trade, PF 1.26); walk-forward by era +2.2 (45 % win) / +8.0 (52 %) / 2025-26 **+23.1 on 140 trades (52 %)**.
Same opening-direction family (the morning move set with Europe's participation carries into the afternoon), but a DIFFERENT entry time
(11:30) and a day-session hold — it adds an afternoon leg the current book lacks. Candidate for paper.
