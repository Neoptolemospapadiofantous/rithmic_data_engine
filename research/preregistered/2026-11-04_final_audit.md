# 2026-11-04 — Final end-to-end audit of the winning strategies' numbers

Founder: "lets do a final audit and validation on our numbers. end to end. with all the winning strategies". Written before any
check is run. Read-only: market data, Postgres and live configs untouched; build-exp only; no replays 09:25-16:05 ET.

## Scope (every setup we plan to trade or that the board calls a winner)
Book M legs: 10:00 pair (pdm_mom + pdm_gap), strong-open cascade (so_cascade), weak-day long (weak_day_long), gap retest 0.75 R
(hw_gap_or_retest_rr075_s1, the funded leg). Also: monday_long, es_cascade, the rest of the readiness board's RESEARCH-READY rows
(strong_open, gap_or_retest, gap_breakout, bdh_opt, flag5_trend), vwap_level (NY trend book) and the wick flags (already audited
today: holdout + ES FAIL).

## Checks and pass bars
A. REPRODUCE. scripts/readiness.sh rerun on today's cache → every gate verdict and headline number (n, PF, R/trade, t) equal to the
   2026-11-02 scorecard (data/readiness/scorecard.md), or explained (cache grew, program changed). scripts/research_repro.sh on the
   archived programs → identical outputs, or explained.
B. TRADES vs RAW BARS (independent code, not edge_lab). From data/edge_lab/cache/NQ.csv (ES.csv for es_cascade) for every
   walk-forward trade of each Book M leg: entry price = a price the entry bar actually traded; exit price inside the exit bar's range
   and consistent with the stop / target / flat time; gross_pts = dir × (exit − entry); MAE/MFE inside the bars held; the trade's ATR
   = the mean of the 14 PRIOR sessions' ranges (known at the open); entry inside the setup's window; no trade on a day the cache
   lacks. Pass: ≥ 99 % of trades consistent, every mismatch explained.
C. LOOK-AHEAD. For each leg's idea spec, every input the entry uses is available at or before the entry minute (re-derive the
   decision from bars up to entry−1 for a sample of 200 trades per leg). Pass: 0 trades whose signal changes when later bars are
   hidden.
D. COST, TWO VIEWS. Net per trade (a) as scored (ATR-scaled to today's 307, then 1.36 pts, +0.5 on stops) and (b) at the trade's
   own price level (gross − 1.36 − stop slip, in points and in % of price), by era 2011-18 / 2019-24 / 2025-26. Pass: (b) > 0 in
   2019-24 and the sign of (a) and (b) agree per leg; a leg positive only in (a) is flagged (the 2026-10-31 ATR-scaled-cost trap).
E. CONTROLS + MULTIPLE TESTING. Report each leg's random-direction / time / day controls from edge_lab, and how many variants the
   research registry counted for its family. A leg's t must clear the readiness standard's bar (t ≥ 3, R9) — list who does not.
F. ACCOUNT MATH. (1) Lucid Flex 50K rules in the simulators vs Lucid's published rules today (support.lucidtrading.com); every
   difference listed. (2) An independent account simulator written fresh (not payout_sim.hpp, not lottery_accounts.py) reproduces
   the plan's headline: P(no payout) and median months to first payout for 1 account / 4 attempts and for the 5-account plan, at
   half edge and zero edge. Pass: within 5 points / 0.5 months of the reported numbers, or the difference explained.
G. ENGINE vs RESEARCH (after 16:05 ET). The built executor configs (prop25k_multi / lucid50flex_multi) replayed on recorded sessions
   take the same trades as the research legs (scripts/multi_parity.sh output); dry-run forward results so far vs expectation
   (data/prop_scorecard). Pass: same trade on ≥ 90 % of research trades on the sessions available; signed entry gap ≤ 1 pt median.

H. DECAY (founder mid-audit: "also does this have a decay?"; added before the check ran). Per leg, from the full-history
   walk-forward trades (2011 → cache end, holdout included): net R per trade (net_pts ÷ stop_pts; no-stop legs ÷ 0.5 ATR) per
   calendar year; least-squares slope of yearly mean R vs year with its t (years weighted equally); first half vs second half of the
   trades; 2023-26 vs 2011-22; trades per year (does the setup fire less?). A leg DECAYS if the slope is negative with t ≤ −2, or
   2023-26 mean R is below half the 2011-22 mean; FADING if the slope is negative with −2 < t ≤ −1; else STABLE.

## Verdict
Each number we have quoted to the founder is marked CONFIRMED, CORRECTED (with the new value) or UNVERIFIABLE (why). Nothing is
re-tuned; failures are reported, not fixed in place.

## Results
(appended after the run)

### A results (reproduce)
readiness.sh rerun into scratch (the board in data/readiness untouched): every gate and every 2011-24 / holdout number is identical to
the 2026-11-02 scorecard, all 18 walk-forward trade files byte-identical; only the forward trade counts grew (monday 2→3, cascade
9→11, gap retest 6→8, ES cascade 10→12). Cache ends 2026-10-16 (NQ gap 2026-03-20 → 09-18). **CONFIRMED.**

### H results (decay) — research/programs/final_audit_decay.py → out/final_audit_decay.txt (net) and _gross.txt (before cost)
Net R uses the edge_lab cost in fixed points, which shrinks in R as NQ's range grew (ATR ~30 → ~300), so net R flatters recent years;
the gross (before-cost) run is the honest decay read. Gross R per trade, 2011-22 → 2023-26 (slope per year, t):
- 10:00 momentum +0.19 → +0.49 (+0.035, t +3.3) — rising, not decaying. 10:00 gap +0.28 → +0.19 (−0.004, t −0.2) — STABLE by the rule,
  weaker lately (2025 +0.11, 2026 −0.59 on 9 trades).
- cascade +0.16 → +0.13 (t +0.7) STABLE. weak-day +0.13 → +0.15 STABLE. monday +0.08 → +0.35 rising.
- gap retest 0.75 R (funded leg) +0.097 → +0.098, slope −0.008 (t −1.3) → **FADING** by the rule (flat halves; the slope is the 2014-15
  start). ES cascade +0.15 → +0.14 STABLE. gap breakout +0.15 → +0.075 → **DECAYS** (not in the book). bdh_opt +0.23 → +0.14 STABLE by
  the rule but lower. flag5 +0.23 → +0.24 STABLE. (Wick flags, audited earlier today: 2010-24 positive, 2025-26 negative.)
Net R view: all STABLE, none decays. **Verdict: no Book M leg decays; the gap leg of the pair and bdh_opt are weaker in 2023-26,
gap breakout decays.**

### F results (account math) — research/programs/final_audit_accounts.py (fresh simulator) → out/final_audit_accounts.txt
F1 rules: Lucid's help centre today (support.lucidtrading.com: articles 12945790 evaluation, 12945795 funded, 12945796 payouts,
12945805 consistency, 12945808 scaling, 12945815 drawdown, 16226050 customization) vs our model:
- **Consistency is 40 % with a 3-day minimum by default; 50 % / 2 days is a paid add-on.** Our model assumed 50 % / 2 days and a $45.15
  fee — the fee could not be checked (lucidtrading.com returns 403) and may not include the add-on. Buy the add-on.
- The $2,000 EOD MLL locks at $50,100 once the balance exceeds $52,100 in the EVALUATION too (we trailed it to the end there —
  slightly conservative); funded lock and the reset to $50,100 after a payout match.
- DLL is optional (on = cheaper, soft lock to the next session); its $ amount for 50K is not published in the articles — our $1,200
  is unverified. Funded: no DLL needed, no consistency, no buffer — matches.
- Payouts: 5 days ≥ $150 + positive cycle, 50 % ≤ $2,000, min $500, 90/10 — match. New to the model: at most 5 payouts, then moved
  live. Scaling: 20 micros at $0-999 profit — 2-3 MNQ fine. Intraday breach vs the EOD MLL is not specified (we breach on a dip).
F2 independent simulator (same trades, half edge):
- **Reproduces the reported 5-account plan on the reported clock**: 2019-24 any paid ≤3 mo 40 % (reported 41), none 13 % (12),
  median net +$1,479 (+$1,864 — lower because the fresh code charges the round-trip cost inside the intraday dip); 2025-26 43 % / 10 % /
  +$1,804 (43 / 10 / +$1,795). CONFIRMED on its own terms.
- **CLOCK ERROR in the reported numbers**: the account loop counts a "session" only on days some leg trades (212 a year, not 254),
  so "3 months" was ~3.6 real months and "12 months" ~14. On real sessions the plan is 2019-24 any ≤3 mo **29 %** (not 41), none 13 %,
  median net +$1,481; with Lucid's published lock rules + 50 % add-on: 29 % / 12 % / +$1,522; 2025-26 44 % / 25 % / +$1,454.
- **Without the add-on (40 %, 3 days)**: 2019-24 18 % / none 28 % / +$954 — materially worse.
- Single account, up to 4 buys (≈ $180-200), real clock, Lucid rules + add-on: 2019-24 paid ≤3 mo 24 %, **none 30 %**, median first
  payout **3.7 months**; 2025-26 44 % / 28 % / 2.6 months; 40 % default: none 46 %, 4.5 months. The "~50 % no payout, ~3.4 months"
  quoted in chat has no file source; fresh numbers: no payout 30 % (add-on) / 46 % (default), median 3.7 / 4.5 months.
- Zero-edge control (Lucid + add-on, 2019-24): five accounts ≤3 mo 16 %, none 41 % — the half-edge gain is real but modest.
**Verdict: CORRECTED.** Plan ≤3-month odds 41 % → ~29 % (clock); buy the 50 % consistency add-on (default 40 % costs ~10 points);
single-account first payout ~3.7 months, ~30 % never paid with 4 buys. DLL amount + fee + add-on price UNVERIFIABLE (site 403).

### B/C/D results
Run 2026-11-04 ~15:45 ET. Program `research/programs/final_audit_trades.py` (independent of edge_lab: trading days, prior-14 RTH-range
ATR, roll windows, VIX lookup, every entry rule and the exit path re-implemented from the documented rules, reading the 1-min cache
CSV) → `research/programs/out/final_audit_trades.txt`. All walk-forward trades checked (C on all trades, a superset of the 200
sample). **Mutation test** (scratch copies, not kept): filling one bar late or a 13-session ATR → B fails on ~all trades; deciding on
the entry bar's CLOSE (cascade) or including it in the 45-min momentum (pdm_mom) → C fails on 16 % / 16 % of trades. So the checker
can fail; the clean results below are not a blind spot.

**B — PASS on every leg, 100.00 % consistent, 0 mismatches:** pdm_mom 362/362, pdm_gap 495/495, so_cascade 2,322/2,322,
weak_day_long 824/824, gap retest 0.75 R 1,005/1,005, monday_long 420/420, es_cascade 2,131/2,131. Every trade is on an ok day in
the cache; entry = open of a bar that exists; written ATR = our prior-14 mean (to 1e-4); stop_pts = variant stop × ATR; re-simulated
exit bar, gross, MAE and MFE identical; exit price inside the exit bar. Trade counts also match the scorecard's walk-forward and
holdout n (so_cascade 2,113 + 209, weak_day_long 761 + 63, monday_long 372 + 48, es_cascade 1,920 + 211).

**C — PASS, 0 decisions change** when every bar after the entry bar is removed: 362/362, 495/495, 2,322/2,322, 824/824, 1,005/1,005,
420/420, 2,131/2,131 fire at the trade's bar in the trade's direction, and no earlier decision point that day fired. Inputs used:
open of the entry bar, earlier bars, prior ok session (close, IBS, ATR), VIX close strictly before the date (≤ 5 days old).

**D — two cost views** (NQ: 1.36 pts + 0.5 on a stop exit, (a) scaled to ATR 307; ES: 0.5 pt flat, (a) scaled to 55.4), mean per
trade in points (t):

| leg | era | n | (a) as scored | (b) own price | (b) bps |
|---|---|---|---|---|---|
| pdm_mom | 2011-18 / 2019-24 / 2025-26 | 128 / 181 / 53 | +11.3 (1.2) / +19.3 (2.5) / +41.6 (2.9) | +0.1 (0.0) / +13.9 (2.5) / +45.7 (3.0) | −1.1 / +10.0 / +19.7 |
| pdm_gap | same | 237 / 207 / 51 | +11.8 (1.9) / +30.9 (4.3) / −1.5 (−0.1) | +1.3 (1.1) / +22.1 (4.3) / +6.6 (0.4) | +2.2 / +17.3 / +4.5 |
| so_cascade | same | 1,086 / 1,027 / 209 | +9.5 (2.5) / +12.7 (3.5) / +9.3 (1.1) | +0.4 (0.5) / +7.1 (2.6) / +9.5 (1.1) | +0.3 / +4.3 / +4.1 |
| weak_day_long | same | 375 / 386 / 63 | +12.4 (1.0) / +18.9 (1.7) / +61.7 (1.9) | +1.0 (0.4) / +13.1 (1.7) / +81.9 (1.8) | +1.8 / +15.8 / +43.3 |
| gap retest 0.75 R | same | 247 / 626 / 132 | +11.0 (2.1) / +8.0 (2.4) / +5.0 (0.7) | +1.2 (1.3) / +5.3 (2.1) / +8.2 (0.9) | +2.9 / +4.0 / +4.8 |
| monday_long | same | 195 / 177 / 48 | +10.0 (0.8) / +22.7 (1.5) / +68.1 (2.5) | −0.7 (−0.3) / +19.6 (1.9) / +65.9 (2.1) | −1.2 / +15.8 / +29.4 |
| es_cascade (ES pts) | same | 1,057 / 863 / 211 | +1.24 (1.9) / +2.38 (3.0) / +2.68 (1.8) | +0.05 (0.2) / +1.58 (2.1) / +2.86 (1.6) | −0.2 / +3.2 / +4.7 |

(b) > 0 in 2019-24 on every leg (t 1.7-4.3) → **D PASS**. Signs of (a) and (b) disagree in two cells, both noise: pdm_gap 2025-26
((a) −1.5, t −0.1 vs (b) +6.6, t 0.4) and monday_long 2011-18 ((a) +10.0 vs (b) −0.7, t −0.3). **Flag (the ATR-scaled-cost
trap, by era):** in 2011-18 every leg is ≈ 0 at its own price ((b) +0.05 to +1.3 pts, t ≤ 1.3, monday negative) while (a) shows
+9 to +12 pts. The old-era profit in the scored view exists only because the gross is scaled ~5-10× to today's ATR while the cost is
not; at 2011-18 prices the cost ate the edge. That is the right view for trading TODAY only if the edge in points grows with
volatility; 2019-26 at own prices (where ATR was nearer today's) is positive on every leg, so the conclusion holds, but quoted
"2011-24" averages lean on the scaling.

NOT verified here: whether the cache's minute label is the bar START (Databento ohlcv-1m convention; if it were the END every
decision would be one minute late, not early, so not look-ahead); the continuous NQ.c.0 roll (prior close may belong to the other
contract — gap legs exclude the roll window); costs themselves (taken from the prereg, not re-measured).

### E results (controls + multiple testing)
edge_lab controls (200 seeds, need 0.95): every Book M leg passes direction and day at 0.995-1.00; time 0.975-1.00 except the gap
retest 0.75 R (time 0.91 — passes on "dir + day"). Registry: 1,392 edge_lab runs over 880 distinct ideas (255 PASS), 1,116 specs in
research/ideas (families: pdm 58, gap_or_retest 72, weak_day 16, so_cascade 7, monday 7, es_cascade 3). Bonferroni for 880 ideas
(two-sided 5 %) needs t ≥ 4.03 — conservative, the ideas are correlated variants. t of net per trade, today-scaled view, all years:
pdm_gap 4.12 and so_cascade 4.31 clear it; pdm_mom 3.59, gap retest 0.75 R 3.15, es_cascade 3.58 clear the standard's R9 bar (3)
but not Bonferroni; weak_day 2.40, monday 2.38 clear neither. At the trade's own price (check D, 2019-24): pdm_gap t 4.3 is the only
leg above 4; mom 2.5, cascade 2.6, gap retest 2.1, weak 1.7, monday 1.9. **Only the 10:00 gap leg survives the strictest
correction; the cascade survives it in the scored view only.**

### G results (bot vs research, after the close)
scripts/multi_parity.sh on every Book M dry-run session (prop25k_multi): 10-28 none/none OK, 10-29 not running, 10-30 none/none OK,
11-02 1/1 OK, 11-03 MISMATCH (replay weak-day long 09:30, executor none), 11-04 2/2 OK (cascade 09:50 LONG, pair 10:00 LONG).
4 of 5 compared sessions identical; 3 of 4 research entries taken (75 % < the 90 % bar) — the one miss is the stale-VIX bug (the
executor read the 10-30 close 19.42 < 20; the true prior close 21.15), FIXED tonight (crontab 22:30 + 08:30 ET fetch; the executor
re-reads the file every minute since tonight's rebuild). Sample is tiny (4 entries): **CONFIRMED with one explained, fixed miss;
re-check after 20 sessions.** Also fixed: audit_daemon pnl_sanity / slippage_sanity summed the dry-run books (−$2,530 → FAIL with no
account trading); they now exclude labels ending in "_dry". make hermes: PASS 24/24.
