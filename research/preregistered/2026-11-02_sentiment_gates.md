# 2026-11-02 — Free sentiment / positioning series as gates (founder: "Check online for more ideas"; data sweep of 20 free series)

Written BEFORE the run. The sweep verified which series are downloadable today with history: Cboe VIX9D (2011), Cboe equity and
total put/call CSVs (2006 → 2019-10-04 only; later needs a page-a-day scrape), AAII weekly sentiment (1987), FINRA daily short
volume (QQQ/SPY rows, 2018-08 →), CFTC COT (weekly, expected null — not run), Treasury auctions (results at 13:01 ET — afternoon
only, not run), CNN Fear & Greed (unofficial history, revised intraday — not run). Documented evidence at a one-day horizon is weak
or absent for all of them (Pan-Poteshman: no index-option put/call predictability; Brown-Cliff: AAII little near-term power;
short-volume evidence is stock-level only). Tested anyway because they are free and the gate test is cheap.
Script `research/programs/sentiment_gates.py` → `out/sentiment_gates.txt`. Objects: the gap retest walk-forward trades (R, fit
2011-24 / holdout 2025-26) and the day-session long 09:30 → 15:55 (pts after 1 pt cost). Every gate uses the value published BEFORE
the session (prior close / prior Thursday / prior day's file). Quintiles are rolling over the prior 250 observations (no look-ahead).

| id | series | gate |
|---|---|---|
| G1 | VIX9D / VIX at the prior close (short-dated fear vs 30-day) | < 0.9 / 0.9-1.1 / ≥ 1.1 (backwardation) |
| G2 | Cboe equity put/call, prior day (2006-11 → 2019-10 only — no holdout, flagged) | bottom / middle / top rolling quintile |
| G3 | AAII bull − bear spread, latest Thursday before the session | bottom / middle / top rolling quintile (of the last 52 weeks) |
| G4 | FINRA QQQ short volume / total volume, prior day (2018-08 →; holdout 2025-26 only) | bottom / middle / top rolling quintile |

Useful if: top-vs-bottom cell difference ≥ 0.05 R (gap retest) or ≥ 5 pts (day long) with Welch t ≥ 2 over the fit period AND the
same ordering in 2025-26 (G2: no holdout exists → at most "suggestive"). 4 series × 2 objects = 8 reads. No threshold re-tuned.

## Results (appended after the run)
Run 2026-11-02 14:10 ET (G1-G3; G4 waits for the FINRA download to finish — appended below when done). Table `out/sentiment_gates.txt`.

| gate | gap retest, fit top / bottom (t) → holdout | day long, fit top / bottom (t) → holdout | verdict |
|---|---|---|---|
| G1 VIX9D/VIX ≥ 1.1 vs < 0.9 | +0.283 (n 82) / +0.065 (n 383), t 1.4 → +0.68 (n 5) / +0.10 | +4.8 / +0.3 pts, t 0.5 → +136 (n 12) / −33 | FAIL the t ≥ 2 bar; backwardation days are rare (6 %) and the sign is the known VIX-fear direction |
| G2 equity put/call top vs bottom quintile (2006-19) | +0.215 / +0.030, t 1.2 → no holdout | +1.9 / −1.2 pts, t 0.9 → no holdout | FAIL (and untestable out of sample without a page-a-day scrape) |
| G3 AAII bull−bear top vs bottom | +0.083 / +0.206, t −1.2 → −0.33 / +0.10 | +3.3 / +1.9, t 0.2 → −64 / +13 | FAIL — contrarian direction on the gap retest in both periods but never t ≥ 2; day-long sign flips |
| G4 FINRA QQQ short-volume top vs bottom quintile (2018-08 →, 2,074 days) | +0.186 / +0.319, t −0.9 → −0.03 / +0.34 (n 33 / 12) | +4.3 / −4.5 pts, t 0.7 → +16.5 / −33.9, t 1.0 | FAIL — the gap retest is better after LOW short volume, the day long after HIGH; neither reaches t 2 and the two objects disagree |

**ALL FOUR FAIL.** None of the free sentiment / positioning series moves the gap retest or the day-session drift beyond noise, in line
with the published evidence (none of it is at a one-day horizon). Not worth the page-a-day put/call scrape or any paid series.
