# Overnight research 2026-11-03 (founder asleep: "keep doing and researching … until I wake up")
Read-only research on the NQ/ES 1m cache and readiness reports; build-exp/edge_lab only; nothing live touched, nothing committed.
Earlier the same night (before the loop): overnight Globex long through prop accounts (FAIL), pre-release drift (FAIL), four plan tests
(day stops FAIL, cascade_noon/mom_scan no flip, roll days real, Lucid Flex 25K FAIL) — see research/README.md.

## FINAL — morning of 2026-11-03 (all tests the founder asked for are done; nothing live touched, nothing committed)
- **No strategy with PF ≥ 2.5 exists in our data.** Best honest: the 10:00 momentum/gap family filtered on VIX-fall / gap-agree days,
  walk-forward PF 2.13, 18 trades a year, max drawdown $972 at 1 MNQ (pf25_search); trading only the yearly-best setup gives PF 2.03 but
  lost in 2025-26 (probability_map). Hindsight best PF 2.39 on 7 trades a year.
- **All 8 follow-up tests fail:** probability map (state helps skip weak setups but cannot pick among good ones), account-fitted book search
  (gains are the lottery shape, not edge), distance-to-target sizing (worse than fixed 3 MNQ under Lucid's 50 % consistency), funded-leg
  search (current gap retest 0.75R stays), late-day flow family (t 2.75 < 2.92, does not fit a 50K), v3 re-score (7 of 862 setups move,
  nothing becomes tradeable), conditioned time-of-day grid (0 of 8,910 cells), deep-book take/skip (0 of 24).
- **Later the same morning, also FAIL:** context take/skip on every leg, auction market theory (composite profile + VWAP), the level
  probability map (VWAP ±SD, prior-day and overnight POC/VA, 300 cells — touches bounce 50.0 %), higher-timeframe trend at levels, 1R at
  levels. VWAP / volume-profile levels do not predict direction on NQ in any framing tried.
- **Bug fixed:** the daily-loss-limit line in 13 Python account sims. Corrected: Lucid Flex 50K × book M still best, but at half edge about
  half of budgets never pay. payout_sim.hpp fixed (Growth end-of-day, Lucid $500 minimum on the payout, 90/10 on cash) — 35/35 tests in
  build-exp; `make hermes` after 16:05 ET.
- **Plan unchanged:** Lucid Flex 50K, eval 3 / funded 2 MNQ, book M, staggered accounts — expect a lottery-shaped first payout.
- **Founder decisions open:** v3 standard (docs/readiness_standard_v3_proposal.md — book-level R11 is the only change that could lift
  anything), Databento trades 2010-23 (~$70-350, quote needed), NQ Sep-2015 file, own-account holds (weak close + VIX ≥ 20, t 3.0 held to
  the close), the Flex config, commits.

## ⚠️ CORRECTION 08:40 ET — the account numbers below are too optimistic
A daily-loss-limit bug in the Python account sims kept trade recoveries after the loss limit was hit (the bot would have flattened). Fixed
re-run of the recommended setup, half edge, 2019-24: one Lucid Flex 50K never pays **34 %** of the time (not 16 %), EV +$461 (not +$703);
5 accounts a week apart: median +$831 a year, **35 %** of portfolios lose money. 2025-26 barely changes. Lucid Flex still beats Growth 25K
(audit agent's re-run). Every account table in §17-31 needs the same re-run (preregistered/2026-11-03_payout_levers_flex.md CORRECTION).

## MORNING SUMMARY (read this first)
**What changes the decision**
1. **Account choice:** under realistic assumptions the best set-up is **Lucid Flex 50K running the multi executor's book** (eval: 10:00 pair +
   cascade + weak-day at 4 MNQ; funded: gap retest 0.75R at 2 MNQ). About **35-48 % first payout within 3 months, 23-38 % of budgets never paid**.
   The current dry run, **Tradeify Growth 25K with the same book, is the weakest option**: 26-40 % within 3 months, **48-60 % of $300 budgets
   never paid** (§20-21). Re-checked with every-session starts and equal ~$360 budgets: Lucid loses about half as many budgets as Growth
   (17-29 % vs 41-51 %), but Growth is faster in 2025-26 (55-58 % vs 41-48 % within 3 months). **Size on Lucid Flex: eval 3 / funded 2 MNQ** is the best of 9 cells
   (≤ 3 mo 39 / 53 %, never paid 16-18 %). Funded at 1 MNQ is far too slow, because 1 MNQ rarely makes the $150 qualifying days (§22-23).
2. **Honest odds:** our setups keep a third to a half of their measured edge out of sample. Charging that, every plan's 3-month odds fall
   ~10-25 points. A zero-edge book still gets paid 5-30 % of the time; that part is the prop account's lottery shape, not skill (§17-18, §20).
3. **Tradeify Growth rules, from the official help centre:** trailing drawdown is END-OF-DAY (eval and funded), and the $600 daily loss limit
   PAUSES trading until 18:00, it does not fail the account. Both open questions for Tradeify are answered. `src/paper/payout_sim.hpp` still
   has Growth as intraday trailing; that is wrong and too pessimistic (§19).
4. **Lucid** says flat by 16:45 and trading resumes 18:00. It does NOT say outright that a position opened after 18:00 may be held into the
   morning. Ask support before any overnight leg (§19).

**Worth knowing**
- Overnight Globex long, funded phase only, 1 MNQ (on the 5-leg book; on the recommended Lucid × multi book it adds nothing and raises losses, §24): the strongest speed lever found (paid ≤ 2 months 19 → 31 %, 2025-26 27 → 51 %), but it raises
  the never-paid share and its 2025-26 strength is market drift. It FAILS our bar; it needs Lucid's OK and a forward record (§15).
- The plan's legs with the most statistical support (gap retest, opening cascade, 10:00 momentum) make a SLOWER plan than the current
  one. The current plan's speed rests on the weak-day long and eu_close_cont, which fail a strict luck bar (§10-11).
- Contract-roll data fix in research (`postroll`): the funded gap retest now passes the readiness bar (0.081 R); no plan decision changes (§1).
- The gap family is fading into 2025-26 while the 10:00 momentum side and eu_close_cont got stronger; not a 0DTE effect (§2).

**Closed tonight (all FAIL):** VIX-timed eval starts (§3), late-day high-volatility flows (§4-5), Nikkei gate at plan level (§6), S4 day short
(passes edge_lab, not ready; paper-record candidate) (§7), FX confirm (§8), weak-day long with a stop (§12), block prints from MBO (§14),
ES legs on empty days (§16). Earlier the same night: overnight long as a stand-alone strategy, pre-release drift, funded day stops,
Lucid Flex 25K, cascade_noon/mom_scan cost views.

**Nothing live was touched.** No configs, units, timers, builds of build/ or commits. Code changed: src/research/bars.hpp + edge_lab.hpp
(`postroll` fact, build-exp only). New idea specs: *_pr, p2_cont1400_ss, late_hv_pool, s4_day_short, weak_day_stop. Scorecard re-scored
(data/readiness/all; backup of the old one in the session scratchpad).

**Pro vs Flex (§27):** the existing config/lucid50_multi (Lucid PRO 8/6) pays faster and bigger when it pays (≤ 2 mo 38-53 %), but about half of
budgets never pay. FLEX 3/2 pays within 3 months as often and loses only 3-18 % of budgets. Choose certainty (Flex) or expected money (Pro).

**Suggested next steps (founder's call):**
(a) Point the account plan at Lucid Flex 50K + the multi book: config/lucid50_multi is Lucid PRO today, so it needs a Flex version.
(b) Fix payout_sim.hpp Growth trailing to end-of-day and re-run its tests.
(c) Ask Lucid support whether 18:00 → 07:30 positions are allowed.
(d) Paper records for m3_volctl_close, the S4 short (with a stop) and the funded-only night long.

## 1. Contract-roll data fix — `postroll`
The continuous NQ series switches contract after the quarterly expiry Friday, but `rollwin` (roll Thursday −3 … +6) ends before that,
so the first session after expiry carries a gap and prior-day levels that mix two contracts. New edge_lab day fact `postroll`
(src/research/bars.hpp + edge_lab.hpp; rollwin unchanged so the 584 specs using it and the live skip flags keep their meaning;
build-exp only). Eight gap specs re-run as `<id>_pr` with `!postroll` (research/ideas/*_pr.json), readiness re-scored (--all, SKIP_RUN):
| setup | before → with !postroll (wf R/trade, t, level) |
|---|---|
| hw_gap_or_retest_rr075_s1 (the FUNDED leg) | 0.0799, t 2.85, NOT READY → **0.0813, t 2.90, RESEARCH-READY** (holdout 0.038 → 0.024) |
| gap_or_retest | 0.1466 t 4.41 → 0.1461 t 4.32 (holdout 0.023 → 0.050) |
| hw_gap_or_retest_rr1_s1 | 0.0842 → 0.0807 |
| pdm_gap / pdm_gap_hw (pair gap side) | 0.255 → 0.243 / 0.208 → 0.206 |
| orbx15_gap | 0.155 t 3.50 → 0.184 t 4.14 |
| gap_breakout | 0.127 → 0.138, but holdout −0.07 → −0.13 → R8 FAIL |
| cascade_gap_agree | 0.286 → 0.288 |
Net: small and mixed (±0.03 R); walk-forward re-picks the stop per window, so a few days shift the whole trade set. It removes a
known data error and lets the funded gap retest clear R2, but it changes no plan decision. Live is not affected: the live roll is the
CME roll Thursday, inside rollwin, which the live gap legs skip (gr_skip_rollwin / pd_skip_rollwin). Recommendation: new gap specs
use `!rollwin && !postroll`.

## 2. 0DTE split at 2022-05-11 — no 0DTE step
142 ready setups: median R 0.229 (2019 → 2022-05) → 0.188 (2022-05 → 2024) → 0.065 (2025-26 holdout). Only 67 % fell after 0DTE (bar 70 %),
and by 18 % (bar 50 %). The big drop is the unseen holdout = selection shrinkage, not 0DTE. Inside the plan the 10:00 MOMENTUM side
(+0.15 → +0.38 → +0.54 R) and eu_close_cont (+0.03 → +0.11 → +0.19) got stronger, while the GAP side faded (pdm_gap +0.50 → +0.30 → −0.02;
gap_or_retest +0.24 → +0.20 → +0.03). Worth knowing for the funded leg: the gap family is what is weakening.

## 3. VIX-timed evaluation starts — no
Starting the Lucid Flex 50K eval only after VIX ≥ 25 looks great (68 % vs 45 % paid ≤ 3 mo, 2019-24) but 74 of 75 winning starts are 2020;
in 2022 high-VIX starts did WORSE (32 % vs 38 %), 2025 1/11. VIX ≥ 20 and VIX-rising: ±10 points, flipping sign between periods. Buy the
evaluation when ready; waiting for fear does not help. (Side finding: at 4 MNQ the pre-2019 years never reach $3,000 in era points — any
prop result quoted on 2012-18 trades in raw points is meaningless.)

## 4-5. Late-day high-volatility flows — not ready
14:00 continuation with small stops (0.15-0.35 ATR): fits the account but fails edge_lab's random-timing control (the small stop makes it
noise). Pooled late-day leg (14:00 continuation else 15:30 vol-control short): passes edge_lab, holdout +0.05 R on 74, but 0.053 R (bar
0.08) and t 2.45 (bar 3). The vol-control short alone passes everything except strength (t 1.6, 26 a year) — the only one worth a paper
record. None is a plan leg.

## 6. Nikkei-agree gate on the plan — no
Skipping the gap legs when the Tokyo session went the other way: leg differences t ≤ 1.2 in 2011-24 (the funded rr075 shape: none at all);
plan ≤ 3-mo odds 46 → 37 % in 2019-24, 51 → 68 % in 2025-26 — and 2025-26 is where the filter was found, so that gain is not evidence.

## 7. The orphaned S4 day-session short — not ready, paper-record candidate
Short 09:30 → 15:55 on opex Fridays / VIX 15-18 / big-tech earnings sessions, not after a weak close. First time through edge_lab: PASSES
(412 out-of-sample trades, +22 pts, PF 1.57, controls 100 %, ES confirms). Readiness: NOT READY. It lost in 7 of 15 years (all money is
2018-20, 2022, 2024-26), t 2.0, and with no stop it fits no account. Its strong 2025-26 (+0.30 R on 103) was in the sample that found it.
The book's only short with clean controls → forward paper record with a stop, nothing more.

## 8. FX as a confirm for the 10:00 pair and the gap retest — no
USDJPY / EURUSD direction 08:00 → 10:00 (or → 09:29 for the gap retest): agree vs disagree t between −0.8 and +0.9 in 2011-24, signs flip in
2025-26. Nothing.

## 10. Stricter honest bar
With t ≥ 3.73 (the luck level for 1,044 tried ideas) AND a holdout keeping ≥ 50 % of its walk-forward edge, 16 of 149 ready setups survive.
They form only ~4 real families: the conditioned gap retest (gap_or_retest_eff t 4.9, holdout kept 100 %; VIX-fall and low-term-structure
versions), the opening CASCADE (cascade_orb5_beyond t 4.4, kept 92 %; so_cascade; cascade_pibs_agree), 10:00 momentum with a wide stop
(m1_10am_wide t 4.0) and union_2r. Median holdout retention across all ready setups is 0.34. Of the CURRENT PLAN's legs: weak-day long t 1.8,
eu_close_cont t 1.8, pdm_mom t 2.3, gap_or_retest kept 16 % in holdout, pdm_gap negative in holdout. None passes the strict bar
cleanly (the 5m flag is t 3.9 but only 29 holdout trades).

## 11. A plan built from the strict survivors — slower
Gap retest (eff) + cascade + 10:00 momentum, earliest entry wins: paid ≤ 3 months 23 % vs the current plan's 46 % (2019-24). The cascade fills the
daily slot with small trades and there is no weak-day long. So the current plan's speed comes from legs with weak statistical support:
treat its ≈ 46-51 % ≤ 3-month figure as an UPPER bound; a fair expectation is ≈ 25-45 %.

## 12. The weak-day long with a stop — worse
0.35-1.0 ATR stops: 0.052 R, t 1.4 (no stop: 0.099 R, t 1.8). Its money is the crash-rebound years (2020 and 2025 carry nearly all of it).
No stop keeps the edge; in the account the daily loss limit is its stop. That is how it is modelled in the plan sim (Lucid soft DLL $1,200).

## 14. Block prints from the order book — no
Large aggressive orders (≥ 20 / ≥ 50 contracts, 09:30-09:59, 732 sessions of MBO): following their imbalance 10:00 → 15:55 makes +19 pts on 163
days (t 1.7) for ≥ 20 but +4.6 (t 0.6) for ≥ 50 — bigger blocks weaker = noise. As a pair confirm they nearly always agree already.

## 15-16. Add-ons to the Lucid Flex 50K plan
- **Overnight long, 1 MNQ, funded phase only (18:00 → 07:30):** the strongest speed lever found this week. Paid ≤ 2 months 19 → 31 % (2019-24)
  and 27 → 51 % (2025-26); ≤ 3 months 46 → 51 % and 51 → 83 %. But accounts that never pay rise 12 → 20 % in 2019-24, so it fails our bar. Limited
  to balances ≥ +$500 above start, "never pays" stays at 13 %, but the 2019-24 gain shrinks to +2 points (2025-26 still 51 → 78 %). It fails
  the bar in every form. It is worth a founder decision only after Lucid confirms that 18:00-07:30 positions are allowed, and after a
  forward paper record. Its 2025-26 strength is the overnight market drift (beta) of a bull year.
- **ES versions of the legs on days with no NQ trade:** worse (≤ 3 mo 33 % / 41 % vs 46 %). Closed.

## 17-18. Honest payout odds for the plan (the number to quote)
- Real cost (+0.5 pt a trade) changes nothing: 46 % → 46 %.
- Edge shrinkage changes everything. Our setups typically keep a third to a half of their measured edge out of sample.
  - At 50 % kept: paid within 3 months on 26 % of starts (2019-24) / 34 % (2025-26); never paid in 12 months 27 % / 39 %.
  - At 34 % kept: 19 % / 29 % within 3 months; never paid 32 % / 68 %.
- A zero-edge control gives 5 % and −$200 per start, so the simulator itself is not flattering us.
- **Honest expectation for the Lucid Flex 50K plan: ≈ 20-35 % chance of a first payout within 3 months, ≈ 1 in 3 budgets never paid.**
  The 46-51 % figure is the in-sample ceiling.

## 19. Firm rules checked on the official help centres
- **Tradeify Growth (help.tradeify.co "Essential Trading Rules Overview" + "Rules: Daily Loss Limit", read 2026-11-03):** the trailing
  drawdown is **END-OF-DAY** in both the Growth evaluation and Growth funded ("recalculates only at market close"; touching it intraday
  still fails). The **daily loss limit is a PAUSE, not a fail** ("Hitting the DLL does NOT fail your account — you can resume trading the
  next session"; it resets at 18:00 ET; 25K $600, 50K $1,250). Flat by 16:45 ET; market hours 18:00 → 17:00. Growth evaluation has
  no consistency rule, funded 35 %, 5 profitable days per payout, > 50 % of trades and profit held > 10 s.
  ⚠️ `src/paper/payout_sim.hpp` has growth_25k / growth_50k with `intraday_trail = true` — WRONG per the official page. Sims that used it
  (Growth rows of payout_sim, and the overnight-long Growth "intraday" rows tonight) are too pessimistic. The overnight-long result tonight:
  EOD + DLL-pause is the real Growth case (≤ 3 mo 4-23 % depending on size; still a FAIL).
  The two founder questions for Tradeify are now answered: DLL = pause, trailing = end of day.
- **Lucid (support.lucidtrading.com "Allowed trading times"):** flat by 16:45 ET Mon-Fri (auto-closed, not a fail), trading resumes 18:00
  Sun-Thu. The page does NOT explicitly say a position opened after 18:00 may be held into the next morning. It looks allowed
  (same session, flat before 16:45), but a support ticket must confirm it before any overnight leg.

## 20. The founder's 25K multi plan under Tradeify Growth's OFFICIAL rules
End-of-day trailing (as Tradeify states) is what makes the 4-MNQ evaluation possible at all: under intraday trailing it never passes.
With the official rules: paid ≤ 3 months 41 % (2019-24) / 53 % (2025-26), median ~2 months when paid. **But ~47 % of $300 budgets get no payout
within 12 months.** Shrinking every leg's edge to 34-50 % gives 28-32 % / 32-47 % within 3 months and 53-68 % never paid. A zero-edge book gets
21 % / 32 %, so the edge is worth only ~10-20 points of payout odds; the rest is the lottery shape of a prop account.

## 21. Head-to-head: firm × strategy book (the decision this night supports)
Same volatility-sized trades, honest haircuts (edge kept 100 / 50 / 34 %); ≤ 3 months paid / budgets never paid in 12 months:
- **Lucid Flex 50K with the 25K multi book** (eval: 10:00 pair, cascade, weak-day at 4 MNQ; funded: gap retest 0.75R at 2): 48 → 37 → 35 %
  within 3 months, never paid 23 → 29 → 38 % (2019-24); 2025-26 50 → 41 → 41 %, never 12 → 18 → 29 %; EV stays +$300 to +$900 a start. **Most robust.**
- Lucid Flex 50K with the 5-leg book: fastest as measured (62 %), but degrades to 38-43 % / never 41-46 % under the haircuts.
- **Tradeify Growth 25K with the multi book (today's dry run): weakest.** 40 → 28 → 26 % within 3 months, and 48 → 60 → 60 % of budgets never paid
  (2025-26 up to 71 %). The $1,000 trail plus the $26,500 minimum balance cost it.
→ If an account is bought, the evidence says Lucid Flex 50K running the multi executor's book, not the Growth 25K.


## 22-23. Robustness of the head-to-head + sizing
Every-session starts, equal budgets: Lucid Flex 50K × multi book loses 17-29 % of budgets vs Growth 25K's 41-51 %; Growth is faster in 2025-26.
On Lucid, eval 3 / funded 2 MNQ is the best size (≤ 3 mo 39 % / 53 %, never paid 16 % / 18 % at edge kept 50 %); funded 1 MNQ almost never makes the
$150 qualifying days.


## 24. Lucid multi book + funded night long — no
On top of eval 3 / funded 2 the night long adds ~0-2 points of 3-month odds and raises never-paid (16 → 22 %, 18 → 47 % at half edge). Dropped.
The base cell stands: Lucid Flex 50K × multi book, eval 3 / funded 2 — 47 % / 59 % paid within 3 months as measured, 39 % / 53 % at half edge,
never paid 9-18 %.

## 25. What the recommended setup needs in config (read-only check, nothing edited)
config/lucid50_multi_config.json exists, but it is the Lucid **PRO** 50K plan: eval 8 / 8 / 8 MNQ, funded gap retest 6, DLL −1,200, trail 2,000,
qty_max 16, account fields SET_AT_PURCHASE. For the recommended **Lucid FLEX 50K** plan, a copy would change only:
`multi_qty_eval_path_dir / opening_drive / hold` 8 → **3**, `multi_qty_funded_gap_or_retest` 6 → **2**, the label/strategy name, and the
_comment (Flex rules: $3,000 target, 50 % eval consistency with the add-on, funded 5 days ≥ $150, 50 % of profit min $500 cap $2,000). The
executor does not enforce the eval consistency rule, so in the eval a single +$1,500 day would need a manual pause. Lucid Flex limits funded
size to 20 micros until +$1,000, which 2 MNQ (vol-scaled, cap 16) respects. No change was made.


## 27. Lucid PRO 50K (the existing config, 8/6) vs Lucid FLEX 50K (3/2), multi book
- PRO 8/6: paid ≤ 2 months 38-53 %, highest EV (+$1,000-1,950 a start), but **47-60 % of budgets never paid**. A lottery ticket with big payouts.
- FLEX 3/2: ≤ 3 months 39-59 %, only **3-18 % never paid**, EV +$440-1,440, first payout a bit slower and smaller. The steady option.
- Pro at smaller sizes is worse on every measure.

## 28. Web round 3 (morning, founder awake) — all FAIL
Three new online ideas (preregistered/2026-11-03_web_ideas_3.md): VIX-sized band fade (Seeck 2026), quarter-hour effect (Kim-Hansen 2026),
value-area filter breakout short side (2026 MBO study). 0 of 26 reads pass. One real finding: on NQ the minute after a quarter mark
REVERTS (≈ 0.7 pt gross, ~4 SE vs off-mark minutes) — too small to trade, and NOT an entry-timing lever: the readiness "1 bar late" runs show waiting a bar costs 0.4-3.8 pts/trade on 8 of 9 plan legs — keep entries on time.

## 29. Web round 4 — CFTC positioning as a weekly bias — FAIL
Crowded leveraged-fund or asset-manager positions in E-mini Nasdaq futures (CFTC weekly report, extremes vs 3 years) do not predict the
next week beyond NQ's normal drift: 0 of 8 reads, best excess t +0.6 (preregistered/2026-11-03_cot_positioning.md).

## 30. More from the payouts — accounts in parallel is the lever (founder: "improve the performance of the payouts")
On Lucid Flex 50K × multi book (3/2): taking 25 % instead of the 50 % max, size ladders, eval 4 and funded 3 all fail to beat the base.
The money multiplies with the number of accounts (Lucid: up to 5 funded per household, copying your own accounts allowed): at half the
measured edge, 5 accounts started a week apart ≈ +$3.6k a year mean on ≈ $1.8k of fees (one account +$0.7k), payout within 3 months 50 %,
1 in 8 portfolios lose money. Stagger the starts; same-day copies are one bet. How many is a budget decision.

## 31. Bigger Lucid Flex accounts (100K / 150K) — no
Per account slot, the 50K earns the most: at half edge +$703 (2019-24) / +$415 (2025-26) vs about $0 / +$350 for the 100K and below zero /
+$340 for the 150K, and the bigger tiers never pay 26-52 % of the time. Their drawdown grows slower than their target. Five Flex 50K slots it is.

## 32. SMB Capital VWAP-pullback scalp (founder's video) — FAIL
Stretch ≥ 1 ATR from the open and ≥ 0.75 ATR from VWAP, pull back into VWAP, buy the resume: 6-11 setups a year on NQ, 42-49 % winners at 1R
(video claims 65 %), no read positive in 2011-18. The edge in the video is stock selection (in-play names) plus reading the tape by eye. NQ-tuned settings (108 cells, walk-forward) do not rescue it: the best cell even in hindsight earns +0.45 pts/trade.

## 33. What are we missing? — four-lane audit (research/audit_2026-11-03_what_we_miss.md)
NQ intraday direction is saturated; the tests are sound but strict; the binding limit is the prop drawdown, not the search. Fix first: the
daily-loss-limit bug in the Python account sims (numbers above corrected), NQ Sep-2015 gap, two zero-buy-volume days, expiry-week contract.
Biggest new doors: books judged as books (R11), the account objective searched directly, 13 years of order-flow data (buy NQ/ES trades).

## 34. PF ≥ 2.5 with low drawdown? — not found; PF ≈ 2.1 / DD < $1k per micro is the ceiling
No scored setup has walk-forward PF ≥ 2.5 on ≥ 100 trades. Filtering the 10:00 momentum/gap family on VIX-fall / gap-agree days with
walk-forward selection gives PF 2.13, 18 trades a year, 64 % winners, max drawdown $972 at 1 MNQ (2016-26); hindsight best PF 2.39.
Also done this morning on the founder's "do all": DLL line patched in 13 Python sims (24 lines); payout_sim.hpp fixed (Growth end-of-day,
Lucid $500 minimum on the payout, 90/10 on cash only; test_payout_sim 35/35 in build-exp — `make hermes` after 16:05 ET);
docs/readiness_standard_v3_proposal.md; Databento trades price estimate (≈ $70-350 for NQ+ES 2010-23, quote needed).

## Deep-book take/skip on the passing signals — FAIL 0/24 (queue item 5)
Eight order-book features at the minute before entry (L5/L10 imbalance with the trade, microprice, resilience and slope asymmetry,
depth z, cancel ratio, aggressor flow) as a walk-forward take/skip filter on gap_or_retest, so_cascade and the 10:00 pair
(2023-03 → 2026-03, OOS 2024Q2 → 2026Q1, 400 permutations): no feature reaches p < 0.05 in any family; the nearest (L10 imbalance,
+0.27 R p 0.065 on gap_or_retest) reverses on the 10:00 pair. No feature raises the 10:00 pair's PF (1.78 → best 1.72).
Data: the mbo parquet's cancel/fleeting/VPIN/flow columns are all zero (only book snapshots exist); timestamps are real UTC and
match edge_lab bars once converted to ET (row L = book at the end of minute L). preregistered/2026-11-03_deepbook_takeskip.md.

## Probability map — FAIL
Per-day conditions → which setups win → take only the best: the state helps skip weak setups (beats random 98 %) but cannot choose among
the good ones (top-3 version no better than chance). The simplest selector (trade the one best setup by past PF) gives PF 2.03 on 17 trades a
year with $840 drawdown per micro, but lost in 2025-26 (preregistered/2026-11-03_probability_map.md).

## Funded payout legs — no better leg than the current one
Every research-ready setup and pairs of the top 20, 1-3 MNQ, through a fresh Lucid Flex 50K funded account (choice 2016-20, judge 2022-24).
The best on 2016-20 (vwd_pdm_gap + fr_vwd, 3 MNQ) beats the current gap retest 0.75R at 2 MNQ only at full edge; at half edge +$218 a year
[−200, +667] and more accounts lost before the first payout (46 vs 35 %). Keep the current leg. Side note: the current leg at 1 MNQ paid the
same at half edge with half the breaches — worth its own test (preregistered/2026-11-03_funded_payout_legs.md).

## Late-flow family — FAIL as one hypothesis
29 ideas / 138 variants in the family. The three forced-flow members pooled (14:00 LETF continuation, vol-control short, LETF 15:45):
+$14.6 per MNQ per trade, t 2.75 under the family bar 2.92, positive in every era and the holdout, but a one-year 95th-pct drawdown of
$2,422 at ONE micro — it cannot live in a $2,000 trail. The whole family pooled is t 1.5. Closed (preregistered/2026-11-03_late_flow_family.md).

## Book search on the account objective — FAIL, book M stays
Greedy books from the 149 research-ready setups, scored directly on P(first payout ≤ 3 months) at Lucid Flex 50K, chosen 2016-21, judged 2022-25
at half edge with quarter-block intervals. Nothing beats book M (32.6 % / 29.5 % never paid). The searched eval legs are inside the noise; the
fully searched book is +7 points only by the lottery shape (same gain at zero edge) and never-paid +24. Funded cascade_reentry +
cascade_gap_agree is +9 points faster [+2, +17] but +14 points more budgets never paid [+3, +26] and −$286 EV a start: rejected
(preregistered/2026-11-03_book_search.md).

## Barrier sizing (distance to target / floor) on book M — FAIL, keep 3 MNQ flat
126 rules (size up near the target, down near the floor) and a DP table re-fit to book M: on 2022-25 none is faster than fixed 3 MNQ; the best
rule loses 2 points and adds 14 points of never-paid [+5, +25], the DP loses 5 points and adds 19. The earlier prop_dp "same speed, half the
ruin" result does not transfer to book M (preregistered/2026-11-03_barrier_sizing.md).

## v3 re-score — the proposal moves 7 of 862 setups (approximation, no reruns)
A Python port of readiness.cpp reproduces the v2 scorecard exactly (0 mismatches), then applies the v3 changes computable from existing
files (#1 decay, #3 R2 bound, #4 R9 family, #5 R6 NQ-only, #8 R5 latency ×1). RESEARCH-READY 149 → 146. Down (decay): cascade_gap_agree,
_g05, _pr and two rg_flag5_trend variants — all holdouts ≈ 0 or negative. Up (R2 bound): gor_gap_hw, hw_gap_or_retest_rr075_s1.
gap_or_retest does NOT drop (holdout +0.023 ± 0.104 R vs wf +0.147), and the weak-day long, monday_long, m3_volctl_close stay out —
the R9 FAIL floor of t 2.5 is unchanged, so #4 only swaps PASS/WARN labels (33 down, 13 up). Not computed: #2 holdout leak, #6 book R11
(the only change that could make anything BUILD/LIVE-ready), #7. Details research/programs/out/v3_rescore.md.

## Conditioned time-of-day — nothing passes
Entry × exit grid (30 min) inside each pre-open state: gap sign × prior VIX change × weak prior close (gap only for entries from 09:30,
VIX × weak for overnight entries), long and short, 8,910 cells, 1.36 pts cost at today's size. 0 cells over the Bonferroni bar t 4.39;
0 of 1,470 RTH cells over their own bar 3.98. The best cell (VIX up · weak prior close, long 18:30 → 16:30, t 4.02, 2025-26 +81 pts on 55)
is the weakness × VIX long we already have plus the overnight drift. Best-per-state picks made on 2011-19 are positive in 2025-26 in 3 of
11 states — noise. Closed. research/programs/out/tod_conditioned.md.

## Context everywhere — FAIL
The take/skip model works only where it already passed (the gap retest). On the cascade and the funded leg it does not; filtering the legs
on the account helps one period and hurts the other; the bigger picture (20-session trend, where the open sits in last week's range) changes
nothing for the opening trades (preregistered/2026-11-03_context_takeskip.md).

## Auction market theory (composite volume profile + VWAP) — FAIL
Fading failed probes of multi-day value loses; going with acceptance outside value is ≈ 0; the composite 80 % rule picks the right direction
(beats random 99-100 %) but the move is smaller than the cost (PF ≤ 1.08) (preregistered/2026-11-03_auction_theory.md).

## Level probability map (VWAP + volume profile incl. overnight POC/VA, by time and context) — FAIL
~100k level touches: bounce 50.0 %; the best of 300 level × time × side × context cells reach 55-59 % on a few hundred touches, which is the
spread chance produces; none earned its keep in past years, so the walk-forward never traded (preregistered/2026-11-03_level_probability_map.md).

## Higher-timeframe context for levels, and 1R — FAIL
With the daily trend, the 60-minute trend or both, level touches bounce 49-51 % of the time — the same as against the trend. At 1R with a
stop just beyond the level, winners are 45-50 %, below break-even before cost (preregistered/2026-11-03_htf_level_bounce.md).

## Daily and 4-hour timeframes — FAIL
12 classic daily-bar rules (one trade a day) and 7 four-hour rules (2-3 a day, prop-legal and overnight) all have PF below 1 at real cost;
the walk-forward choice ends at PF 0.97-1.00 (preregistered/2026-11-03_daily_and_4h.md).

## Open interest — FAIL (weekly)
Weekly NQ open interest × price change (new longs / short covering …), E-mini and NQ+MNQ consolidated, adds nothing to the opening trades
and no weekly bias (preregistered/2026-11-03_open_interest.md). Daily OI would need Databento `statistics` (cheap, not owned).

## VWAP ± 2-3 SD bounce / fade with volume-profile filters, NQ + ES — FAIL
All 72 tuned cells lose after cost on both markets; before cost a band touch is a coin flip. The only consistent hint — fading a 3 SD touch
that lines up with the prior day's POC / VAH / VAL — is positive before cost on both markets and in 2025-26, but too small for its cost
(preregistered/2026-11-03_vwap_sd_vp.md).

## 3 trades a day — worse on the account
A time-slotted book (morning + 11:30 + afternoon) gets 3 trades on only 6 % of days, its extra trades are weaker and partly the same bet,
and on Lucid Flex it raises never-paid from 32 % to 54-69 % at half edge (preregistered/2026-11-03_three_a_day.md).

## Level exits
VWAP ± 1/2 SD and prior-day / overnight POC, VAH, VAL, high, low used only as exit places on the five working opening legs (entries kept,
5,536 trades, original exits reproduced 100 %). 6 variants: level target, capped level target, stop beyond the nearest level behind,
trail to each level passed, and two combos; real cost at today size; control = same rule at randomly shifted levels. **FAIL: 0 of 30
cells pass, account step skipped.** Level targets win more often (+4-12 points) and halve the cascade's 1-MNQ drawdown ($14.9k → $8.7k)
but give up 2.8-8 pts a trade (rr075 ≈ 0) — they cut the winners. The level stop is ≈ 0 (best: cascade +1.0 pt, t 0.9, no better than a
random level). Trailing to levels loses 7-16 pts a trade (PF 0.7-1.0). Keep the R exits (preregistered/2026-11-03_level_exits.md,
research/programs/out/level_exits.txt).

## Cost reduction
Two levers, the bars unchanged (preregistered/2026-11-03_cost_reduction.md). NQ minis instead of 10+ micros cut commission ~0.7 pt per
MNQ-equivalent (NQ fee ASSUMED $3.50-5, not yet measured): the scorecard gains 6 research-ready setups, all sitting right on a gate
(hw_gap_or_retest_rr075_s1 t 3.08, gor_or5, cascade_t0955 …) and none fits even a 150K account at 10 micros (95 % yearly drawdown
$26-45k); VWAP 3 SD at PD levels and the composite 80 % rule still FAIL (PF 0.98 / 1.17). Limit entries 1-2 ticks better fill 82-97 %
of the time today but miss the trades that run (+21 to +68 pts each) and lose 1.5-7.6 pts per signal on every plan leg — keep market
entries. The stop-exit slip is the cost lever left.

## Crypto open interest + funding — FAIL (research only; live stays NQ only)
Binance BTC/ETH perps, 5-min OI + 8-h funding, 2021-12 → 2026-10 (price cache ends 2026-10-15; ETH price from ETHLOG.csv).
- OI prereg (5 reads × 2 coins): **0 pass, none on both coins.** BTC price × OI quadrant beats random direction 99 % but +0.095 % gross per
  4 h < 0.12 % taker; on ETH the same rule is +0.016 % (random 69 %), and two of BTC's three good quadrants reverse.
- Funding prereg (4 reads × 2 coins): **0 pass.** Funding-extreme fade worked only in 2022-23 (+0.65 % per 24 h trade), negative 2024-26.
  A "not already crowded" funding filter lifts ETH's quadrant to +0.111 % gross — still −0.009 % net at taker cost.
- Maker realism (limit must trade through within 5/15 min): fills 91-98 %, missed signals are the big movers (+0.2-0.5 % gross) but rare;
  BTC nets **+0.048 % per signal at 0.04 % maker, t 1.4, ≈ 0 in 2025-26**; ETH −0.028 %. Not tradeable.
- Files: out/crypto_oi_both.txt, out/crypto_funding.txt; data/oi/binance/{BTC,ETH}USDT_funding.csv (new download).

## Higher PF / lower drawdown for the prop portfolio — PHG is the candidate
Eval book = the high-PF 10:00 pair (VIX fell or gap agrees) or the gap retest; funded unchanged. Eval PF 1.10 → 1.34, eval drawdown a
third of the current book's (2011-24); in 2019-24 never-paid 32 → 21 % and 5-account median +$1.0k → +$3.5k — but 2025-26 is worse
than the current book (the weak-day long carried 2025-26) and it is slower. Not adopted by the bar; a dry-run/paper twin next to book M
is the honest next step (preregistered/2026-11-03_pf_dd_books.md).

## Paper-fleet history mine (1m + 5m) — nothing new; and a bar-replay warning
None of the fleet's strategies holds up across its 2010-21 1m/5m replays and the 2024-26 tick replay. Separately: the 1-minute BAR replay
(`nq_bars`) makes tight-target ORB variants look like PF 2.6 / t 9; the same strategies are PF 0.4 on tick data and losing on forward
paper. Results under `nq_bars` cannot be trusted for intrabar targets/stops (preregistered/2026-11-03_fleet_history_mine.md).

## Multiple timeframes (5m, 15m, 30m, 60m; with and without higher-timeframe agreement) — FAIL
Every generic bar rule on every timeframe has PF below 1 after cost; agreeing with the higher timeframe changes nothing
(preregistered/2026-11-03_multi_timeframe.md). With the daily / 4h results, timeframe is not the missing ingredient.

## Structural premia — real, but own-account only
Holding NQ (volatility-targeted) earned ~18 % a year with a 23 % worst drawdown 2011-26 — mostly overnight, which prop rules forbid; the
intraday half alone is weak. Option implied volatility exceeded realised by ~3.3 points 83 % of the time, with a Feb-2020-style crash
tail (preregistered/2026-11-03_structural_premia.md). Hindsight warning: the sample is a Nasdaq bull market.

## Own-account drift through 2000-02 and 2008 — one rule holds
On the Nasdaq-100 since 1986, holding it volatility-targeted with a 200-day trend filter returned ~9.5 %/yr, Sharpe 0.69, worst drawdown
30 % (the index itself fell 82 % in 2000-02) — but it spent 10 years under water after 2000 (preregistered/2026-11-03_drift_long_history.md).

## Metals lane — FAIL (research only; live stays NQ only)
The five pre-registered gold/silver ideas from 2026-11-02 (80 variants: path at the COMEX open on gold and silver, London AM/PM fix
reaction, overnight-range break, NY fading the overnight move, gold-silver divergence) were run exactly as written on HistData 1-minute
bars, MGC $3.50 / SIL $11.50 per round trip. Every walk-forward 2010-24 loses (−$784 to −$7,443 per micro, PF 0.40-0.96, at most 5 of 15
years positive), no control is clean, and only 5 of 80 variants are positive even in-sample (London AM-fix fade, +0.02R a trade). The
holdout was never opened. Gross edges are ≈ 0, so cheaper fills would not rescue it. The 18:00 reopen bar is unreliable in this data
(missing a third of days, 2.35x normal range) — irrelevant to the verdict. Details: preregistered/2026-11-02_metals_common_method.md.

## The hybrid — prop payouts feeding an own-account core
5 discounted Lucid accounts a year, payouts compounding in a volatility-targeted NQ core: any single year is a coin flip (4 of 10 paid
nothing), but every 5-year window ended ahead of its fees — median own-account balance ~$31k on ~$4.4k of fees, worst +$3.8k (half edge;
preregistered/2026-11-03_hybrid.md). On the own account, the core alone beats core + opening legs on risk.

## The ORB in the books — no
The gap-side 15-minute ORB passed research, but on the account it only adds trades to the gap retest's bet: every book with it pays
less often (preregistered/2026-11-03_orb_in_books.md). The either-way ORB (the old live strategy) never passed. The 5-minute ORB (gap side, or as a cascade filter) is no better.

## Making the payout faster — nothing beats the plan
Instant-funded Lucid Direct, Lucid Pro, bigger sizes and bigger funded books were all slower or far riskier on the corrected simulator.
When the first attempt works, it is ~1 month to pass + ~1 month to the first payout; the typical 3 months comes from re-tries
(preregistered/2026-11-03_speed_levers.md).

## Fastest first cash — a pass-bonus product (if its terms check out)
Phidias Express-to-Live 25K pays ~$800 cash when you pass; on our rules sheet 2 MNQ passes within a month 62-71 % of the time, and a
portfolio of 3 Lucid Flex + 2 Phidias gets first cash within 2 months 79-83 % of the time. It is the product's shape (a coin-flip
strategy does nearly as well). ⚠ Corrected: the bonus needs a second target hit, and automated bots are likely banned — not usable (preregistered/2026-11-03_fast_cash.md).

## More speed ideas — two that help a little
A small extra funded trade (1 MNQ, on days the gap retest does not fire) fills the $150 days sooner and pays more, at the cost of more
blown accounts. Mixing account types (plan + extra-leg + MES + a different-book Tradeify account) spreads timing: within 3 months
62 % vs 43 % in 2019-24, the same in 2025-26. Part of both gains is mechanical (more trading days), not edge (preregistered/2026-11-03_fast_ideas2.md).
