# 2026-11-02 — Midday dip-buying only while corporate buyback desks are active (new family)

Written BEFORE the run.

**Why (who is forced):** S&P / Nasdaq-100 companies buy back ~$1T a year through 10b5-1 programs that brokers execute
intraday, typically "buy more on weakness" VWAP-style. Each company is in a self-imposed BLACKOUT from ~2 weeks before quarter
end until ~2 days after its earnings; for the mega-caps that dominate NQ this puts most of the index in blackout from mid-third
month of the quarter to the end of the first month after it, and most of it OPEN from early in the second month to mid third
month. In the open window a midday dip meets a price-insensitive, schedule-bound buyer; in blackout it does not.
Not in the ledger: midday / VWAP-band / range fades all FAIL (2026-10-18_range_day_mr, 2026-11-01_second_edge_choppy_mornings,
reversal_set) — they were never conditioned on the buyback calendar.

Calendar proxy (fixed before the run, no fitting): q = month − 3·floor(month/3) (Jan 1, Feb 2, Mar 0 …).
OPEN = (q == 2 && tdom >= 4) || (q == 0 && tdom <= 10); BLACKOUT = (q == 0 && tdom >= 12) || q == 1.
**Rule `bb_dip_open`:** scan 5-min opens 11:00–14:00, first time px < open − k·ATR and px < vwap on an OPEN day → long, stop
s·ATR, target rr (0 = hold), flat 15:55. Grid k ∈ {0.3, 0.5}, s ∈ {0.25, 0.4}, rr ∈ {0, 1} → 8 variants.
**Complement `bb_dip_black`:** identical on BLACKOUT days (8 variants) — reported, not traded.
PASS = `bb_dip_open` meets the lane bar (see 2026-11-02_month_end_rebalance.md; random-DAY control) AND its walk-forward net
per trade is ≥ 2 × the complement's (else it is generic dip drift, not the buyback desk).

## Result (2026-11-02, 8 + 8 variants) — FAIL at screen
Open window −7.87 pts/trade WF, PF 0.64, 16.6/yr, 3/12 years; blackout complement −3.67, PF 0.82. Dip-buying loses in BOTH
windows and loses MORE in the open window — no buyback-desk footprint at this calendar resolution. Reports + trade lists: session scratchpad newfam/out/reports/ (specs newfam/specs/).
