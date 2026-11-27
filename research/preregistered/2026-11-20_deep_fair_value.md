# The "deep fair value play" — Daily Cammy, Day 70 (pre-registered 2026-11-20, before the run)

Founder: "https://www.youtube.com/watch?v=uTtyOlBMPfs transcript this" → "yes" (test it). Transcript:
research/programs/inputs_cammy/uTtyOlBMPfs.txt. What he states: price trades BEYOND the value-area edge (below "discount"), volume
builds there (value is shifting), price RETURNS to fair value → trade WITH the shift (short after acceptance below; long mirrors).
His trade: NQ, Asian session, 100-tick stop, added in profit, stop to entry, held as a runner. He gives no acceptance length, no
definition of "fair value" (edge or POC), no target, no win rate. Every number below is OURS.

Already closed and NOT re-run: first-touch fades of stacked Cammy zones incl. break-and-retest (2026-11-08_cammy_vp, _cammy_wide_stop),
entering AT acceptance outside value (2026-11-03_auction_theory setup 2), value-area break / 80 % rule, level probability map. New
here: the SEQUENCE acceptance beyond the edge → return to fair value → entry with the shift.

Program research/programs/deep_fair_value.py → out/deep_fair_value.txt. Read-only. NQ 1-minute hole-filled cache
(/media/…/databento_20261110/edge_lab_filled/cache/NQ.csv, ET wall-clock epochs), 2010-07 → 2026-11-05.

## Rule (short described; long mirrors at the value-area high)
- PROFILE: 1-minute volume spread evenly over each bar's range, bin = 0.02 × ATR14 (mean RTH range of the last 14 full sessions,
  rounded to the tick); POC = busiest bin, value area = 70 % grown outward from the POC.
  (P) the PRIOR full RTH session's profile, fixed; (D) the DEVELOPING profile of the traded session, recomputed every 5 minutes from
  completed bars, usable after 60 minutes — at the first 1-minute close below its VAL the VAL and POC are FROZEN for that side.
- ACCEPTANCE: ≥ 15 one-minute closes below the edge (cumulative) AND a low ≥ 0.5 R below it.
- RETURN: after acceptance, a resting sell limit at the level L — (E) the edge itself, or (C) the POC. Fill at L (at the open if the
  bar opens above L). Entry no later than 60 minutes before the session's flat time. First fill of the session only, either side.
- EXIT (the /flags 10:00 bracket): 1 R = 0.15 × the mean range of that session type over the last 14; stop 1 R; half off at +1 R, the
  rest stop to entry; flat 6 minutes before the session end. Stop first in a shared minute; a stop hit in the entry bar is a loss.
- SESSIONS: RTH 09:30-16:00; ASIA 18:00-02:00 (his session; profile P = the RTH that ended two hours earlier).
- Cost 0.25 pt per contract round trip ($5). Net R per trade.

## Cells: profile P / D × level E / C × session RTH / ASIA = 8 verdict looks (≈ 0.3 false PASS by chance)
CONTROL per cell = the same entry WITHOUT acceptance (one close beyond the edge, no extension) — is the "value shifted" part doing
anything, or is it just a level touch?

## Pass
Net R per trade > 0 in 2010-19, 2020-24 AND 2025-26, t ≥ 2 on 2020-26, ≥ 20 trades a year, AND above its control on 2020-26.
A PASS is a candidate for a forward record, not a rule. Also printed: win rate, trades a year, short vs long.

## Results
### Run 2026-11-20 (out/deep_fair_value.txt)
**0 of 8 cells pass.** Net R per trade 2010-19 / 2020-24 / 2025-26 (t on 2020-26):
RTH prior-profile edge −0.033 / −0.038 / −0.031 (t −0.97) · RTH prior POC −0.049 / −0.028 / +0.124 (+0.23) · RTH developing edge −0.072 / +0.092 / −0.081 (+1.41) ·
RTH developing POC −0.149 / −0.043 / −0.126 (−1.68) · ASIA prior edge −0.071 / +0.038 / −0.090 (−0.03) · ASIA prior POC −0.115 / −0.083 / −0.251 (−1.91) ·
ASIA developing edge −0.133 / −0.050 / +0.082 (−0.41) · ASIA developing POC −0.104 / −0.069 / +0.052 (−1.00). Win rate 45-54 %, 23-205 trades a year.
Control (one close beyond the edge, no extension) on 2020-26 is equal or better than the acceptance rule in all 8 cells (pooled from the printed
period means; RTH developing edge ties at +0.047). Shorts are no better than longs. The sequence is a level touch with extra waiting; closed.

## Round 2 — the same entry WITH context (written 2026-11-20 before the run)
Founder: "well obviously we need to be taking trades with context, confluence, path, direction etc". RTH only (the context reads are
RTH reads). The four RTH cells above, each taken only when the trade side agrees with the day, read at the close of the bar BEFORE the fill:
- GAP: the trade side = the side of the 09:30 open vs the prior 16:00 close.
- PATH: the last close is on the trade side of the 09:30 open AND |close − open| ÷ (session high − low so far) ≥ 0.30 (a straight day).
- VWAP: the last close is on the trade side of the session VWAP (from 09:30).
- ALL: the three together (confluence).
A touch that fails the read is skipped; a later touch that passes is taken. 4 cells × 4 reads = 16 verdict looks (≈ 0.6 false PASS by chance).
TWIN per cell (does the LEVEL add anything to the context?): same acceptance, same read, but entered at market at the close of the bar
that completes acceptance — no waiting for the return.
PASS: net R > 0 in 2010-19, 2020-24 AND 2025-26, t ≥ 2 on 2020-26, ≥ 10 trades a year, AND above its twin on 2020-26. Candidate only.

### Round 2 run 2026-11-20 (out/deep_fair_value.txt, section ROUND 2)
**1 of 16 pass** (≈ 0.6 expected by chance). PASS: prior-RTH profile, return to the EDGE, ALL three reads — +0.156 / +0.348 / +0.087 R (n 166 / 95 / 24, 13-19 a year, win 54-60 %), t 2020-26 +2.46, twin +0.162.
Single reads do not rescue the level entry: GAP / PATH / VWAP alone are −0.03 … +0.07 R on the prior-profile edge, negative in 2010-19 and 2025-26 on the developing edge (2020-24 +0.09 … +0.18 only), and every POC cell fails.
THE TWINS CARRY THE RESULT: entering at market when acceptance completes, on the same reads, is positive in every cell in both 2010-19 and 2020-26 — ALL: prior profile +0.103 / +0.162 (n 814 / 596, t +2.88), developing +0.187 / +0.100 (n 897 / 678, t +2.20). In 15 of 16 cells the twin beats waiting for the return. The edge is the context (gap side + straight path + VWAP side = the 10:00 momentum family), not the level; the pullback to the level is the weaker entry except in the one PASS cell.

## Round 3 — is the context twin a NEW trade or the 10:00 momentum trade again? (written 2026-11-20 before the run)
Founder: "go for it". Twin = Round 2's market entry when acceptance beyond the edge completes, ALL three reads, RTH (prior-profile and
developing-profile versions). 10:00 trade = the /flags card rule on the same cache: at the 09:59 close, 45 one-minute moves with
efficiency ≥ 0.30, close on that side of the 09:30 VWAP and of the open; entry 10:00 open; the same bracket and R.
Each twin trade is put in one class: (A) 10:00-signal day, same side, twin entry BEFORE 10:00 · (B) same day and side, entry at or
after 10:00 · (C) signal day, opposite side · (D) NO 10:00 signal that day.
Printed per class and period: trades, net R, win rate; the 10:00 trade itself; and the book "10:00 trade + class D" in R per year.
VERDICT (2 looks, one per profile version): class D is a new trade if net R > 0 in 2010-19, 2020-24 AND 2025-26, t ≥ 2 on 2020-26,
≥ 10 trades a year. Otherwise the twin is the 10:00 trade seen again. Classes A-C are description (A = an earlier entry on a day the
10:00 rule only confirms later — it uses the 10:00 read from the future and cannot be traded as a class).

### Round 3 run 2026-11-20 (out/deep_fair_value.txt, section ROUND 3)
**Both versions FAIL as a new trade.** 10:00 trade on this cache: +0.206 / +0.579 / +0.278 R (33-43 a year, t +5.29).
PRIOR-PROFILE twin (median entry 09:45): class D (no 10:00 signal) −0.075 / −0.087 / −0.281 R on ~68 a year (t −2.62) — it LOSES without the 10:00 signal. All of its result is class A (entered before 10:00 on days the 10:00 rule then confirms: +1.0 … +1.3 R, win 87 %), which is defined with the future and cannot be traded. Book 10:00 + D: +1.6 / +15.4 / −7.4 R a year vs +6.9 / +21.1 / +12.0 alone — adding it hurts.
DEVELOPING-PROFILE twin (median entry 10:58): class D +0.201 / +0.078 / +0.010 R on ~84 a year, t 2020-26 +1.20 → below the bar and fading to zero. Class B (10:00-signal day, same side, entry after 10:00) +0.126 / +0.296 / +0.444 R, 12-16 a year, t +2.67 — description only: a later entry on a 10:00 day, the same lead as the late-entry rule already on the pad, not an independent trade.
The Round 2 PASS cell (level entry) was not classified here.
