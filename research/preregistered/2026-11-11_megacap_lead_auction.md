# Megacap stocks → NQ: do they lead at minutes, and does their auction imbalance say where NQ goes? (pre-registered 2026-11-11)

Founder: "test all" (after the list that priced these two pulls). Program: research/programs/megacap_lead_auction.py →
out/megacap_lead_auction.txt. Written BEFORE the batch jobs were submitted; nothing of the data has been seen (only Databento's
cost answer: bars $7.34, imbalance $12.97 for 8 symbols). Never edited after; dated addenda only. Allowed before the run: file
headers, first rows, row counts, and the timing table of step 0.

## Data
Databento XNAS.ITCH (Nasdaq TotalView), 2018-05-01 → 2026-11-10, symbols NVDA AAPL MSFT AMZN META GOOGL AVGO TSLA (META has no data
before its 2022-06 ticker change; the basket is then 7 names): `ohlcv-1m` and `imbalance` (Nasdaq's net order imbalance messages
for the opening and closing crosses: reference price, paired quantity, imbalance quantity and side). NQ / ES: cache_filled 1-minute
bars. Only intraday returns are used, so splits do not matter. Cost $5 per NQ contract = 0.25 pt, in bp of the entry.
Periods: DISCOVERY 2018-05 → 2021-12; JUDGE 2022-01 → 2026-11; 2025-26 shown.

## Part C — do the megacaps lead NQ at minutes?
MC return = equal-weight mean of the names' 1-minute log returns (names with a bar in both minutes), RTH 09:35-15:55.
(a) Regression, non-overlapping samples every h minutes: NQ return over the next h ∈ {1, 5} min on MC's return over the last
L ∈ {1, 5} min and NQ's own last-L return (bp; day-clustered t), per period.
(b) Trade: divergence D = MC 5-minute return − NQ 5-minute return at minute t ∈ [09:35, 15:25]; when |D| ≥ 2 sd (sd = root-mean-square
of D in the same 30-minute clock bucket over the prior 20 sessions) → NQ in the direction of D (NQ catches up) at that minute's close;
exit after 5 min, and separately after 15 min; one position at a time. Control: the same trades moved to a random minute of the same
day keeping their direction, 200 runs.
PASS (one hold): net bp per trade > 0 in DISCOVERY, JUDGE and 2025-26; t ≥ 3 in DISCOVERY; above the control's 95th percentile in
DISCOVERY and above its median in JUDGE.

## Part D — auction imbalance of the megacaps → NQ
Step 0 (description): when imbalance messages arrive (NY clock histogram per auction type), per era.
Signal for an auction on day d, taken at a cut time: for each name its LAST imbalance message for that auction received before the cut;
signed dollars = (+1 buy imbalance / −1 sell imbalance / 0 none) × imbalance quantity × reference price. S = sum of signed dollars over
the names / sum of paired quantity × reference price over the names. Days with fewer than 5 names reporting are dropped.
- D1 open: cut 09:29:30 → NQ in the direction sign(S), entry the 09:30 bar's open, exit the 09:59 bar's close.
- D2 close: cut 15:50:30 → NQ in the direction sign(S), entry the 15:51 bar's open, exit the 15:59 bar's close.
- D3 close, large only: as D2 on days with |S| ≥ the DISCOVERY median of |S|.
(If step 0 shows no closing messages before 15:50:30 in an era, that era uses the first second with ≥ 5 names reporting, entry the next
minute's open — stated in the output.)
Control: the sign of S shuffled inside each calendar year, 1,000 runs.
PASS (each cell): net bp per trade > 0 in DISCOVERY, JUDGE and 2025-26; t ≥ 3 in DISCOVERY and ≥ 2 in JUDGE; above the control's 95th
percentile in DISCOVERY and its median in JUDGE. ES reported next to NQ (0.10 pt cost), no bar.

## Look-ahead control
Signals use messages received strictly before the cut; entries are the next bar's open. Bucket sd uses prior sessions only.
A result with t > 10 means a bug. 4 cells with a PASS line (C best hold counts once; D1, D2, D3): a lone pass at t < 3.5 is a candidate.
