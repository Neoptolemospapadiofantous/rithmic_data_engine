# 2026-11-19 — The first half hour, while the VWAP SD is still small

Written BEFORE the run (founder, looking at the /flags chart at 09:36 ET: "at the beginning can we test any strategies when the
SD is still small?", "can we take advantage of that"). Every earlier VWAP-band test here armed 30 minutes after the anchor
(fade2sd, vwap_sd_1to1 from 09:45, the wave setups), so 09:35 → 10:00 with a small, fast-widening SD is an untested window.

Data: NQ and ES 1m edge_lab caches (ET epochs), day session. Session VWAP from 09:30 (typical price × volume); SD = volume-weighted
standard deviation of typical price around it (the chart's definition). Script `research/programs/early_vwap_sd.py` →
`out/early_vwap_sd.txt`. Read-only.

## A. Trading the first band break, 09:35 → 10:00

Event: the first 1m CLOSE beyond VWAP ± k SD with the previous close inside that band, bars 5 … 30 after 09:30. One trade a day per
cell. Entry at that close. s = the SD at the entry bar, floor 2 pts.

| cell | band k | direction | exit |
|---|---|---|---|
| F1a / F1b | 1 | with the break | a: stop 1 s, target 1 s, out at 11:00 if neither · b: stop 1.5 s, no target, out at the 11:00 close |
| F2a / F2b | 2 | with the break | same two exits |
| R1a / R1b | 1 | against the break (fade) | same two exits |
| R2a / R2b | 2 | against the break | same two exits |

Stop first when one bar touches both. Cost 0.25 pt NQ / 0.10 pt ES per round trip ($5 a contract); 1.0 pt NQ shown as a stress line.
Control: each trade's twin on 5 random OTHER days — same minute, same direction, bracket = that day's own SD at that minute (same
floor), same exit — so the control has the same drift, time of day and bracket shape but not the band-break event. The read is the
paired difference (trade − mean of its twins).

Candidate if ALL hold for a cell: n ≥ 150 in 2010-24; net > 0 and t ≥ 2 over 2010-24; net ≥ 0 in both 2010-18 and 2019-24;
2025-26 same sign (never tuned on); paired difference vs twins > 0 with t ≥ 2; the same cell net > 0 on ES. 8 cells: one cell at
t ≈ 2 is expected by chance about once in six such tables and is not evidence alone.

## B. The SD width at 09:45 as a read on the day

W = SD at the 09:45 close ÷ the mean day-session range of the prior 14 sessions (known before the open). Each day is put in a
tercile against the previous 250 sessions' W (no look-ahead): narrow / middle / wide.

Per tercile, per era (2010-18, 2019-24, 2025-26), NQ and ES:
1. Continuation: sign(09:45 close − 09:30 open) × (15:55 close − 09:45 close), points.
2. Rest-of-day range (09:45 → 15:55 high − low) ÷ the 14-session mean range.
3. A PROXY of the 10:00 momentum trade (not the live rule, which also has a path filter): side = sign(10:00 close − 09:30 open),
   entry at the 10:00 close, stop 30 pts, target 15.25 pts (ES: 7.5 / 3.75), flat 15:55, after cost.

Useful if: the wide − narrow gap in (1) or (3) has the same sign in all three eras on NQ AND on ES, and its t over 2010-24 is ≥ 2.
Then it becomes a filter candidate to test on the real setups through edge_lab; nothing here goes to paper or live directly.

## Results (appended after the run)
Run 2026-11-19 ~09:39 ET, as registered. Full table `research/programs/out/early_vwap_sd.txt`. NQ 3,850 and ES 3,875 day sessions.

**A — none of the 8 cells is a candidate.** With-the-break and fade both lose or sit at zero after $5 cost on NQ (best cell F1b
+0.35 pts/trade, t +0.7; fades with a target R1a / R2a −0.65 / −0.73, t ≈ −4) and every cell is negative on ES. No cell beats its
other-day twins (paired t between −0.9 and +0.9): the band break carries no information beyond "this direction at this minute".

**B — the SD width at 09:45 predicts how much the rest of the day moves, not which way.** Rest-of-day range ÷ normal: narrow 0.82 /
middle 0.93 / wide 1.09 on NQ, the same on ES; wide − narrow +0.26 (t +13) NQ, +0.32 (t +15) ES, same sign in all three eras.
Continuation of the first 15 minutes and the 10:00-momentum proxy do not differ by tercile in a stable way (signs flip between eras).
So it is a volatility read (useful for stop / target distance and for expecting a quiet day), not a direction filter.

## Addendum, written BEFORE its run — the same read in every session (founder: "test the SD along side the each session with each categorization")

Read as: anchor the VWAP at each session's start, class the SD width 15 minutes in as narrow / middle / wide, and look at what each
class does in that session. Script `research/programs/early_vwap_sd_sessions.py` → `out/early_vwap_sd_sessions.txt`. NQ + ES, 1m.

Sessions (ET, trading day from 18:00): Asia 18:00→03:00 · China/HK 21:30→03:00 · London 03:00→09:30 · pre-market 07:00→09:30 ·
08:30→09:30 · NY 09:30→15:55 · midday 12:00→15:55 · last hour 15:00→15:55. A session counts when its first 31 minutes have at
least 25 printed bars; a missing minute carries the last close with no volume.

W = SD at minute 15 ÷ the mean range of that same session over the prior 14 days; tercile vs the previous 250 days' W.
Per session × tercile × era (2010-18, 2019-24, 2025-26):
1. rest-of-session range ÷ that session's 14-day mean range;
2. continuation: sign(minute-15 close − session open) × (session-end close − minute-15 close);
3. with the first band break (±1 SD, minutes 5-30): stop 1.5 SD, out 90 minutes after the session start or at its end if sooner;
4. against the first band break: stop 1 SD, target 1 SD, same time-out.
Trades after $5 a contract (NQ 0.25, ES 0.10 pt), with the paired other-day twin control of part A (same session).

That is 8 sessions × 3 classes × 3 direction reads = 72 looks per market, so the bar is higher than part A: a cell is a candidate
only with n ≥ 150 in 2010-24, t ≥ 3 over 2010-24, the same sign in both fit eras AND in 2025-26, the same sign on ES, and for the
trade cells a paired difference vs twins with t ≥ 2. The range read (1) is reported for every session but is not a trade.

### Addendum results (appended after the run)
**First run VOID for the trade rows (look-ahead, found before any conclusion was drawn).** The addendum classed each session by the SD
at minute 15 but took the first band break from minute 5. A break at minute 6 that runs makes the minute-15 SD wide, so "wide →
with-the-break wins, narrow → loses" was partly the trade's own outcome leaking into its class. It produced 4 "candidates" (NY wide
with-break +8.17 pts t +5.8, London wide with-break, London narrow fade, last-hour wide with-break) that must not be used. The
other-day twins could not catch it because the twins were not classed. Output kept as `out/early_vwap_sd_sessions_v1_lookahead.txt`.

**Correction, written before the rerun:** the band break is only taken from minute 16 (first close beyond ±1 SD at minutes 16-30
with the previous close inside), so the class is fixed before any entry; twins are drawn only from sessions of the SAME class.
Everything else as registered. The range and continuation rows were never affected (both start at minute 15).
Rerun 2026-11-19 ~09:42 ET with the correction. Full table `research/programs/out/early_vwap_sd_sessions.txt`.

**No candidate in any session (0 of 72 looks per market).**
- The four first-run "candidates" disappear once the class is fixed before entry: NY wide with-the-break falls from +8.17 to
  +2.77 pts (t +1.9) on NQ and is 0.03 on ES; it does not beat same-class twins (t +1.0).
- Fading the first band break loses in every class at the NY open on NQ (−0.82 / −1.46 / −2.69 pts, t −3.1 to −3.9) and loses or is
  flat everywhere else. Trading the opposite is not implied: with-the-break is not positive either, and cost is paid both ways.
- Continuation of the first 15 minutes does not differ by class in a stable way in any session.

**What does hold, in all 8 sessions, all 3 eras, NQ and ES:** the SD width 15 minutes in predicts that session's remaining range.
Narrow ≈ 0.6-0.85 × the normal range, middle ≈ 0.8-1.0 ×, wide ≈ 1.05-1.4 × (t of each class mean 15-70; e.g. NY 0.80 / 0.94 / 1.13,
Asia 0.80 / 0.94 / 1.24, 08:30 0.64 / 0.77 / 1.06, last hour 0.67 / 0.84 / 1.17). It is a size-of-move read, not a direction read:
usable for stop / target distance and for standing aside on a narrow day, to be tested on the real setups through edge_lab before
anything is changed.
