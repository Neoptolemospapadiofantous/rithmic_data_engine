# 2026-11-03 — SMB Capital "best scalping strategy": stretch ≥ 1 ATR from open and ≥ 0.75 ATR from VWAP, pullback into VWAP, buy the resume

Written BEFORE the run. Founder sent https://www.youtube.com/shorts/hG3YvFvr4sw ("check transcript"). Captions were rate-limited (429);
the rule is from the video description: in-play stocks that move ≥ 1 ATR from the open and ≥ 0.75 ATR from VWAP (incl. premarket),
gradual pullback into VWAP, enter when buying kicks back in; claimed 65 % win, "1.6 EV". Transferred to NQ (no in-play stock selection —
the main thing that does not transfer). Program `research/programs/smb_vwap_pullback.py`.

## Rule (both sides, mirror for shorts)
Data NQ 1m cache (ET wall clock), session 09:30-15:55; ATR = 14-session mean RTH range, known at the open.
VWAP anchors: (a) 09:30 RTH, (b) 04:00 ET (the "premarket" anchor). Both run, judged separately.
1. ARMED (10:00-13:30) when a 1m close is ≥ 1.0 ATR above the open AND ≥ 0.75 ATR above VWAP.
2. PULLBACK: after arming, a bar's low ≤ VWAP + 0.10 ATR, ≥ 10 bars after arming ("gradual").
   If price closes below VWAP − 0.25 ATR first → cancelled.
3. RESUME (entry): first 1m close above the previous bar's high within 15 bars of the touch, while the close is still ≤ VWAP + 0.25 ATR
   → enter at the next bar's open.
4. Stop = pullback low − 0.05 ATR. Exits fixed now: (i) 1R, (ii) 2R, (iii) target = the day's high before the pullback (the "HOD retest"),
   (iv) hold to 15:55. One trade a day.
Grid: 2 anchors × 4 exits = 8 reads. Thresholds 1.0 / 0.75 / 0.10 / 10 bars are the video's or fixed now — no tuning.

## Cost
REAL 1.5 pts per round trip at each day's price (+0.25 on stops); v2 (× ATR ÷ 400) shown only.

## Bar (fixed now)
Candidate if on 2011-24 at REAL cost: t ≥ 3.0, PF ≥ 1.2, mean > 0 in both eras (2011-18 / 2019-24), holdout 2025-26 mean > 0,
random-direction control ≥ 95 % (same entry/exit bars, mirrored stop/target), ≥ 10 trades/yr. Report win rate next to the claim.

## Results (appended after the run)
Run 2026-11-03 ~08:05 ET as written. Output `research/programs/out/smb_vwap_pullback.txt` (3,828 sessions).

**No candidate — 0 of 8 reads.** The setup is rare on NQ and does not pay:
| anchor | signals/yr | 1R win % (claim 65 %) | best read (net pts real / t) | holdout |
|---|---|---|---|---|
| 09:30 VWAP | 6.5 | 41.8 % | HOD target +0.72 / +0.18, 2011-18 −3.71 | −11.7 (15) |
| 04:00 "premarket" VWAP | 10.9 | 49.3 % | 2R −1.23 / −0.57 | +9.0 (24) |
Every read fails controls (18-48 %) and 2011-18 is negative in all eight. A day that runs ≥ 1 ATR from the open and ≥ 0.75 ATR from VWAP and
then pulls back to VWAP has usually turned: the resume is a coin flip at best. What does not transfer from the video: SMB picks IN-PLAY
STOCKS (news-driven names with their own buyers) and reads the tape for the buy program by eye — neither exists in a mechanical NQ rule.
Matches the ledger: VWAP is neither a magnet nor a trend engine; VWAP pullbacks only help as a side filter on the morning momentum trade.

## Amendment 1 — NQ-tuned settings, walk-forward (written BEFORE the run; founder: "settings for NQ could be different no")
The fixed-rule run above is the test of the video's numbers. This asks whether NQ-specific settings exist, honestly: a grid, and each year
trades the cell that was best over the PREVIOUS 5 years (needs ≥ 15 trades there; stand aside if its net ≤ 0). Only those out-of-sample
years count. Grid (36 signal sets × 3 exits = 108 cells): stretch from open ∈ {0.5, 0.75, 1.0} ATR × from VWAP ∈ {0.25, 0.5, 0.75} ATR ×
gradual ∈ {0, 10} bars × anchor ∈ {09:30, 04:00}; touch tolerance 0.10 ATR, resume rule and stop as above; exits {1R, 2R, HOD}.
Walk-forward years 2016 → 2026-10. Same cost and bar as above, applied to the walk-forward trade series: t ≥ 3, PF ≥ 1.2, 2016-20 and
2021-24 both > 0, 2025-26 > 0, random-direction control ≥ 95 %, ≥ 10 trades/yr. Also shown: the best cell in-sample over 2011-24 (the
number a back-fit would quote) next to its walk-forward — the gap is the overfitting. Program `research/programs/smb_vwap_wf.py`.

### Amendment 1 results (run ~08:20 ET, out/smb_vwap_wf.txt)
**FAIL — no NQ setting works, even in hindsight.** The BEST of all 108 cells over 2011-24, picked with full hindsight, makes +0.45 pts/trade
(t +0.32; 04:00 VWAP, 0.75 ATR from open, 0.5 from VWAP, HOD target). Walk-forward: from 2016 to 2021 NO cell had made money over the previous
5 years, so it stood aside six years running; 2022-26 it traded 124 times, +4.55 pts/trade, t +0.67, PF 1.19, 2021-24 −2.40, 2025-26 +11.73,
control 93 %. The 2025-26 gain rests on the recent strong-trend market, not on the rule. NQ settings do not rescue this setup.
