# Go-live plan — ABK book on prop accounts (written 2026-11-10)

> **CORRECTED late 2026-11-10:** the expected figures in the table below are superseded — see docs/research_overview_2026-11-10.md §8
> (corrected sim: both accounts ≈ 40-50 % of months, +$9-13k/yr, first payout 6-10 months out, ~15 evaluations a year; Lucid caps an
> account at 5 payouts then moves it live). The gates and steps below still apply.

Founder 2026-11-10: "start forward test. next month we go live."
Research basis: research/README.md rows "ABK LAUNCH PREP", "launch_real_limits" and the 2026-11-10 flag tests (every change to the
arm F rule lost: skip filters, exits, trails, time stops, hours cut, levels, liquidity). The rule stays exactly as configured.

## The accounts
| account | legs (MNQ) | dry units | expected (2020-26 sim, real rules) |
|---|---|---|---|
| **Lucid Pro 50K** (primary; founder 2026-11-24, was Flex — units keep the lucidflex name) | flags 3 · weak-day 1 · cascade 3 | `nq-executor-local@lucidflex_abk_{flags,weak,cascade}` | ~62 % of months paid, +$15-18k/yr, ~2-3 blown evals/yr |
| ETF EOD 50K (optional) | flags 2 · weak-day 1 · cascade 2 | `nq-executor-local@etfeod_abk_{flags,weak,cascade}` | ~28 % of months, +$3.5-6.5k/yr; **bots need ETF's written approval** |
Together ~62-71 % of months paid, +$21-22k/yr. A single bad day (worst sim day −$3.2k Lucid / −$2.7k ETF) can blow a $2,000 account — expected and priced in.

## Forward test (2026-11-10 → 2026-12-09, ~20 NY sessions)
- Daily report: `scripts/abk_forward_report.sh` → `data/abk_forward/report.md` (+ Telegram on a turn to RED), benchmark from
  `research/programs/abk_forward_benchmark.py`. Timer `deploy/abk-forward-report.timer` (weekdays 16:35 ET) — install:
  `cp deploy/abk-forward-report.{service,timer} ~/.config/systemd/user/ && systemctl --user daemon-reload && systemctl --user enable --now abk-forward-report.timer`
- What it can prove: that the bots trade what the research calculated (units ran, trades fire on the rule's days, fills
  realistic, account rules not broken by execution). What it can NOT prove: the edge — 20 sessions span −$6.0k … +$13.6k (Lucid,
  middle 90 %). Do not cancel the launch on a losing month inside that band, and do not size up on a winning one.

## Gates before the first live order (all required)
1. **Ran:** ≥ 20 sessions, all six units active every session, no feed-stale / halt lines in their logs (execution_watch, report).
2. **Report not RED:** no account blown by execution, record not below the benchmark band (z > −2.5).
3. **Parity:** each flags-leg dry trade matches the /flags replay of the same rule that day (entry minute ± 1, side, stop, target).
4. **Shared account guard — TO BUILD:** today each leg tracks its own losses; the three legs together can exceed the account's
   $2,000 trail / ETF's $1,100 daily limit. Needed: one account-wide P&L (closed + open, all legs) that halts new entries and
   flattens before the account limit. Build in build-exp, test, install outside RTH.
5. **Per-firm order credentials:** the configs still carry `order_env_prefix: RITHMIC_TRADEIFY`. The founder creates the Lucid
   (and ETF) Rithmic logins and puts them in the env file himself; then each config gets its own prefix + `account_id`, checked
   with `nq_executor --check-config` and the order probe (`scripts/order_probe.sh`, outside 09:25-10:35 ET).
6. **Contract roll:** NQ/MNQ roll Z6 → H7 on **2026-12-10** (Thursday 8 days before expiry; also a CPI morning). All six configs
   move `trade_contract` MNQZ6 → MNQH7 before that session; pre-rth-check confirms.
7. **ETF only:** written approval from ETF support for this automated system (trader policies §(ac)). Without it, ETF stays dry
   or is traded by hand.

## Launch
- **Earliest: Monday 2026-12-14** (after the roll and the Dec 10 CPI). Lucid Pro 50K first (founder 2026-11-24, was Flex); ETF only with gate 7.
- Founder buys the evaluation (≈ $80). Flip `dry_run` → false on the three Lucid legs only after gates 1-6, then
  `--check-config` and restart the three units outside RTH. First live day: watch execution_watch + the report.
- Rules on the account: no manual trades on the bot's account, no change to sizes or rules during the evaluation, stand aside on
  CPI / mega-cap earnings mornings (the bots already do).

## Status audit — 2026-11-27 (founder: "audit and finalize … what else can we finalize the plan")
Forward test day 12 of ≥ 20. Read from `data/abk_forward/report.md`, the unit list, the configs and the source.

| Gate | Status | What is left |
|---|---|---|
| 1 Ran ≥ 20 sessions, all units active | 12 sessions; six units active | 8 more sessions (2026-12-09). One stale-feed skip on 11-25 (cause not found; `[FEED-LAG]` line logs it since 11-26) |
| 2 Report not RED | AMBER both accounts. Lucid Pro 3/1/3 −$1,817 (z −0.72), ETF 2/1/2 −$3,399 (z −1.30); each simulated account blown 2× | Inside the benchmark band. By leg on Lucid sizes: flags +$3,440 (10 trades), weak-day −$2,470 (3), cascade −$2,788 (7) |
| 3 Flag parity with the replay | 10 of 11 flag signals matched; 1 missed on the stale feed; 11-26 was a calendar halt | `flags_daily.sh` now reports a CME holiday / early close as CALENDAR HALT, not a mismatch (false RED 11-26, same would repeat 11-27 and 12-24) |
| 4 Shared account guard | NOT BUILT | Blocker for three legs on one account — see below |
| 5 Order credentials | NOT DONE | Lucid Rithmic login in the env file (founder); configs still `RITHMIC_TRADEIFY` / `RTG25785042011` / `starting_balance 150000` / no `drawdown_floor_lock` |
| 6 Roll MNQZ6 → MNQH7 | NOT DONE (due before the 2026-12-10 session) | every dry config (33 units); do it after the 12-09 close |
| 7 ETF written approval | NOT DONE | founder; ETF stays dry without it |

**Blocker the plan as written does not solve.** "Flip `dry_run` on the three Lucid legs" cannot work: the executor takes an
account-wide instance lock (`acct:<account_id>`, orb_db.hpp) and reconciles the broker's NET position, so three executors on one
account refuse to start / fight each other. The legs executor (docs/multileg_executor_design.md) was designed, judged not justified
on 2026-11-10 and not built. For 2026-12-14 the realistic choices are:
- **A. Flags only on the Lucid account** (one executor, no shared guard needed). The flags leg is the one that carries the forward
  record. 2021-26 replay under the Lucid Pro rules proved in `research/lean/prop_rules` (2026-11-26): at 3 MNQ median 11.7 months to a
  first payout, 12 % within 6 months; at 10 MNQ 7.1 months, 39 % within 6 months, median 5 evaluations bought first. The 40 % best-day
  rule is what holds the payout back, not the evaluation.
- **B. One leg per account** (three Lucid evaluations; no netting, no guard) — three fees, three clocks.
- **C. Build the legs executor first** — 3-4 weeks + 2 weeks shadow → not before late January 2027.
- **D. Own account** (the 2026-11-10 FINAL recommendation; no payout rules, drawdown is real money).

**Also open (not gates):** live stop-slippage probe at 1 MNQ (needs gate 5); `prop-scorecard.timer` is not installed (last scorecard
2026-11-05 — the forward report is the one running); Lucid moves an account to live review after payout 5; database table move to
the second drive (sudo, weekend); main disk 94 %; `flags_sess_asia` still on the pre-11-26 binary; nothing committed since 2026-11-24.

## The plan — 2026-11-27 (supersedes the leg sizes in "The accounts" above; gates, dates and the blocker are unchanged)
Founder 2026-11-27, after the day's tests (the record is the research/README.md rows dated 2026-11-27).

| Stage | What trades | Size |
|---|---|---|
| Evaluation — Lucid Pro 50K, one account at a time | NY flags only, the deployed rule (config/abk_flags_config.json), ≤ 2 a day | **2 NQ a flag** (20 MNQ) |
| Funded | flags · cascade · weak-day long | **1 MNQ each** |
| Funded | 10:00 momentum hold | **2 MNQ** — founder's decision 2026-11-27 ("add double size to the plan") |
| Funded | gap retest | **1 MNQ** — founder's decision 2026-11-29 ("add the gap retest to the plan") |
| After the first payout | a second account on the same plan | same |

- **Tested:** evaluation at 2 NQ + funded all four at 1 MNQ each PASSED `2026-11-27_pass_big_fund_small` (1 of 4 books): first cash within 6
  months 61 % at $50 an evaluation / 42 % at the $103.20 list price with a $300 cap; with no cap 61 %, median 4.7 months, 3.2 evaluations a year.
- **The 10:00 trade at 2 MNQ is NOT a tested pass.** It missed its registered bar twice by a small margin (`es_hold_in_funded_book` E2;
  `hold_double_size`: 89 % vs 89 % within 6 months on unseen starts, 85 % vs 89 % at 2 ticks) while bringing the first payout forward by about
  half a month (median 3.1 vs 3.7 and 4.6 vs 4.7 months), saving about half an evaluation and adding about $300 a year. Adopted as a judgement
  call. Triple size is not better.
- **The gap retest at 1 MNQ in the funded book is NOT a tested pass either** (`2026-11-29_lucid_add_legs`, FAIL by the letter). Added to the
  plan's sizes (10:00 at 2 MNQ) it was paid within 6 months in 83 % of starts (S1, $50) vs 62 % for the four-leg book, 72 % vs 36 % for
  starts 2021-23, median 3.6 vs 4.5 months, +0.2 evaluations — but the registered bar (beat the four-leg book by ≥ 5 points in BOTH eras)
  failed on 2024-25 starts (96 % vs 92 %: little room left; the plain 1 MNQ book with it was 87 % vs 92 %). Adopted as a judgement call on
  2026-11-29. Swapping cascade + weak-day for it (2026-11-27) stays rejected — it is an addition, not a swap. The S4 short with a stop was
  also tested as a sixth leg (82 % / 70 % / 95 %) and is NOT in the plan (its 2025-26 trades were in its discovery sample). At the $103.20
  list price the $300 budget buys 2 evaluations and about half of all starts are never paid in every book: buy evaluations on discount.
- **Decided against (all tested 2026-11-27):** a trail on the NY flags; 4 NQ in the evaluation; passing overnight (untested — replay and dry
  record disagree); two accounts from the start; LucidDaily; swapping cascade + weak-day for the gap retest; any regime / trend / higher-
  timeframe filter (about 250 reads, none passed).
- **Stage switch — BUILT 2026-11-27** (`scripts/stage_switch.sh`, `config/lucidpro_{eval,funded}_flags_config.json`, both dry; the watch timer
  `deploy/stage-switch-watch.timer` is written, not installed; nothing started). **Still not possible by bot on one account:** the five
  funded legs (four + the gap retest since 2026-11-29) (the blocker in the status audit above) — the funded stage runs the flag leg only. The dry books are NOT changed by this section: `m10so_t1` + `m10so_hold` already trade
  1 + 1 MNQ of the 10:00 signal as the scale-out; the tested double is 2 MNQ of the HOLD version.

## Final plan and validation — 2026-11-29 (evening; the 2026-11-27 section above stays the record of how it was reached)

| Stage | Trades | Size | Status |
|---|---|---|---|
| Evaluation, Lucid Pro 50K, one at a time, bought on discount (~$50) | 1-minute NY flags, gap side, 09:30-11:30, ≤ 2 a day, skip megacap-earnings and CPI days, **skip a flag whose stop is > 30 pts** | 2 NQ a flag | tested pass (27 Nov); the wide-stop skip adopted by the founder 2026-11-29 (`2026-11-29_lucid_eval_size`, PASS) |
| Funded | flags · cascade · weak-day long (VIX ≥ 20) · gap retest (09:50-14:00) | 1 MNQ each | flags / cascade / weak tested pass; gap retest = founder decision 29 Nov |
| Funded | 10:00 momentum hold | 2 MNQ | founder decision 27 Nov |

**Numbers (replay, 2021-11 → 2025-11 starts, 1 tick slip, $50 evaluations, $300 budget):** an evaluation passes 43 % of the time, median
3 sessions (2.3 evaluations per pass, ≈ $117); first payout within 6 months 83 % (2021-23 starts 72 %, 2024-25 96 %), median 3.7 months,
99 % within 12. At the $103.20 list price about half of all starts are never paid.

**Validated 2026-11-29:** Lean proofs + 4 implementations agree (9,770 events); the four key tests re-run byte-identical; the plan book
reproduced with the proof-checked `prop_pipeline.run_pipeline` (83 / 72 / 96 %); flag fills measured on the MBO trades (entry +0.23 /
stop +0.19 ticks at 2 contracts vs the model's 1 + 1); the 1-minute flag list rebuilt = the stored list exactly.

**Filters — none missing.** In the plan: gap side, 09:30-11:30, earnings + CPI skip (flags); VIX ≥ 20 (weak-day long); gap ≥ 0.10 ATR
(gap retest). Tested 2026-11-28/29 and NOT added: VIX and dealer gamma (0 of 26 reads), six gap-retest refinements (0 of 6 — earlier
last entry HURTS the account), 5-minute flags, deep-book take/skip, trails / break-even / closer targets. More trades beat better
trades on this account (the 40 % best-day rule).

**Known gaps and risks (not blockers for the evaluation):**
1. **The weak-day long has no stop.** At 1 MNQ its worst day since 2021-11 was −$2,146; the replay caps a day at the $1,200 daily limit,
   so that limit is its stop. By hand: enter it with a hard stop that keeps the day inside $1,200. There is no weak-day pad on /flags.
2. The funded replay adds all five legs' results; by hand that is up to 3-4 open orders on one MNQ position in the first hour.
3. Not tested passes: the 10:00 hold at 2 MNQ, the gap retest leg (both founder decisions). 2021-23 starts are much weaker than 2024-25.
4. The bot cannot run five legs on one account (funded stage config = flags only); the dry `lucid_config.json` gap retest uses a
   different rule (last entry 11:25 + take/skip model) from the tested list.
5. Roll MNQ / NQ Z6 → H7 before 2026-12-10. Events: NFP 12-04, FOMC 12-09, CPI 12-10 (no flags that morning). The megacap-earnings
   skip list ends 2026-11-17: add the January 2027 dates before that season.
6. Forward record is short (15 flags since 11-06, +1.93 R a trade). Forward watches: gap retest after VIX rose ≥ 3 %, flags × overnight
   delta (≥ 60 flags), combined book × VIX top third.

### Independent audit of this section — 2026-11-29 (read-only reviewer; its two main claims re-checked by a second script)
No bug in the account simulation; the plan-book headline reproduces (83 / 72 / 96 %). The corrections are to how the numbers read:
1. **"An evaluation passes 43 %" is a 2021-25 average.** By start year at 2 NQ: 2021 52 %, 2022 49 %, 2023 33 %, 2024 49 %, 2025 38 %,
   2026 32 % (1 NQ: 59 / 45 / 30 / 57 / 32 / 36 %). Flag stops have grown: mean 13.1 pts in 2024, 18.6 in 2025, 26.0 in 2026 (≈ $1,040 at
   2 NQ); 30 % of 2026 flags have a stop larger than the $1,200 daily limit at 2 NQ (2024: 2 %). The replay credits such a winner in full
   although the account could be stopped by the daily limit first — pessimistic bound for 2025-26 starts ≈ 21-22 %. At today's stop sizes
   2 NQ is no longer clearly better than 1 NQ. `lucidpro_eval_flags_config.json` (`daily_loss_flatten` −1100) would cut those trades early.
2. **83 % is the best of ≥ 40 variants scored on the same 2021-25 starts**, and a figure for up to six evaluations with all five legs
   taken. The only registered pass is "all four at 1 MNQ": 61 % (its era check cleared 35.8 % vs a 35 % bar).
3. **The 931 starts are ≈ 8-12 independent windows.** By start half-year the plan book paid 33 % (2023 H2) to 100 %; a fair range for
   "83 %" is roughly 50-97 %.
4. **The weak-day long's worst open loss was −1,509 pts (2026-06-09) = −$3,018 at 1 MNQ** — more than the whole drawdown (it closed
   −$1,411). It needs a hard stop from the first funded day.
5. The flag list is a fixed-config replay chosen in 2026-11 with all history visible (not walk-forward); flag profit is all in the tail
   (117 trades ≥ 75 pts carry the whole net since 2021-11); the MBO fill check covers entry and stop fills, not that listed winners were
   not stopped first. The Lean proof covers the day-level chain, not the trade-level evaluation or the daily limit.
6. Not confirmed with Lucid: the $50 price, that the daily limit pauses rather than breaches, the +$100 lock during the evaluation.
Runbook: `docs/validation_process_2026-11-29.md`.

**Adopted 2026-11-29 (founder: "yes adopt it and add it to the pad"):** in the evaluation a flag whose stop is more than 30 points from the
entry is NOT taken — at 2 NQ it would lose more than the $1,200 daily limit on one trade. `2026-11-29_lucid_eval_size`: pass rate on
2025-01 → 2026-09 starts 39 % / 34 % (modelled / pessimistic) vs 36 % / 24 % for every flag at 2 NQ; 1 NQ on every flag is not better
(34 / 31 %, slower). The skipped flag still counts as one of the day's two. On /flags: the account setting "fixed MNQ a flag" (20 in the
"pass big" preset) sizes every flag at 2 NQ — before this the preset sized by dollar risk ($1,150, up to 40 MNQ), which was not the tested
rule — and the flag pad shows **SKIP · STOP TOO WIDE** when stop × size exceeds the daily limit. NOT changed: the bot's dry
`lucidpro_eval_flags_config.json` (it has no such skip; its `daily_loss_flatten` −1100 would cut those trades instead).

### Readiness audit — 2026-11-29 night (pads vs the research lists, bot execution path)
Pad parity over 2024-01-02 → 2026-11-05 (697 sessions; the page's own functions transpiled and run on the research bars):
- **1-minute flags pad = the tested trade.** The page's config and both Lucid stage configs carry the same flag keys as the tested
  `abk_flags_config.json`; replayed trades identical (571 / 571 prices). Only size differs. The 30-point skip exists on the page only.
- **10:00 pad ≠ the plan's 10:00 leg.** Same signal and entry (114 / 114), but the pad trades the SCALE-OUT (half off at +1 R, runner's
  stop to entry) while the funded replay used the HOLD list (whole position, stop 0.15 or 0.25 ATR walk-forward, no partial, flat
  15:55). On the common days the pad made 2,152 pts (67 % winning days) vs the list's 3,858 (38 %): about 56 % of the points.
- **Gap retest pad: entries exact (319 / 319), stop not.** Pad = 0.25 ATR always; the list used 0.35 ATR in all of 2024 and most of 2025
  (0.25 in 2026). Outcome the same on 94.7 % of days. The pad also (a) says "RETEST · CHOPPY · SKIP" on a path gate the list does not
  have — it fired on 109 of the 319 list days — and (b) has no roll-window skip (52 extra days, ≈ flat).
- **Cascade pad: one fixed variant the walk-forward list never used** (k1 0.25, k2 0.30, stop 0.25, 2 R; the list mostly k1 0.20,
  k2 0.35 and a 3 R target on 63 % of rows). Same side 98 %, same entry minute 85 %, same win / loss 92.5 % on common days.
- **Weak-day pad:** fixed rule vs a walk-forward list (documented on the pad).
Bot path: both stage configs pass `--check-config`; stage-switch selftest 15 / 15; binary current. Fixed: `.env.lucidpro_eval_flags` and
`.env.lucidpro_funded_flags` were missing (the units would have opened their own Rithmic data session against the collector). Open: no
connect-only login check exists (only `order_probe.sh`, which places and cancels one far limit order); Lucid's order route untested; the
engine cannot apply the 30-point skip; the funded bot config trades flags only; the stage-switch watch timer is not installed.

**Closed the same night (`2026-11-29_lucid_pad_book`, PASS):** the funded book on the pads' own fixed rules pays within 6 months
82 / 73 / 93 % (main / 2021-23 / 2024-25) against 83 / 72 / 96 % on the walk-forward lists, with 24 instead of 41 days below −$600 and
2.30 instead of 2.64 evaluations. The 10:00 pad KEEPS the scale-out (the hold: 79 / 65 / 95 %). The gap-retest pad's path gate is now
information only. So the funded figures describe what the pads tell a hand trader to do.

**Adopted 2026-11-29 night (founder: "lets do it") — the evaluation's pass exit.** With every evaluation flag a second limit order sits at
the price where balance + open result reaches +$3,000 (remaining $ ÷ $40 + 0.5 pt; +75.5 pts on a fresh account); when it fills the
evaluation is passed and trading stops. `2026-11-29_lucid_eval_pass_exit` (PASS; minute replay = the flag list on 1,034 of 1,034 flags):
pass rate 54 % vs 41 % on 2021-11 → 2025-11 starts, 53 % vs 39 % on 2025-01 → 2026-09, better in every start year, 1.87 vs 2.47
evaluations per pass. A trail on top adds nothing (30-pt trail slower; 1 R trail unstable) — NOT adopted. On /flags the flag pad shows
"PASS EXIT limit" when it is nearer than the flag's own target (evaluation stage with the fixed size only). The bot's dry evaluation
config has no pass exit. Funded stage unchanged.

## Status and the 1-minute flag rule — 2026-12-10 (founder: "finalize what is the current plan, do we need to update the plan for the 1m flags")

**The evaluation, as it runs now** (`config/lucidpro_eval_flags_config.json`; this replaces the evaluation row of the 2026-11-29 table):

| Item | 2026-11-29 table | Live config today | Changed |
|---|---|---|---|
| Size | 2 NQ a flag | 1 NQ | 2026-12-09, founder ("1 is calmer") |
| Window | 09:30-11:30 | 09:30-11:00 (`wf_to` 90) | — |
| Wide-stop skip | stop > 30 pts | stop > 40 pts | 2026-12-01, founder |
| Day filter | megacap earnings, CPI | + opening gap under the session's limit, + Fed days, + expiry week | 2026-12-06, founder |
| Target | $3,000 | $3,200 pass exit, 1.5-pt pad | — |
| Day limit, flags a day | — | −$1,100, 2 | unchanged |

State: closed +$2,803.98 over 4 trading days, $396.02 to the target, $2,703.98 of room. The bot is off on purpose and starts Friday
2026-12-11 08:45 ET (`start-eval-bot.timer`, which also rolls NQZ6 → NQH7). 14-18 December is expiry week: the rule takes no flags, so
after Friday the next session it can trade is Monday 21 December.

**Decision: no change to the evaluation rule before this evaluation ends.** Nothing measured on 2026-12-10 argues for one.

**What 2026-12-10 measured on the rule** (estimates by filtering the stored replay list, 1 NQ, 0.79 pt a trade; a true replay of the live
config with controls and ES is queued for after the close):
- Live rule 2011-07 → 2026-12: 1,022 trades, +5,190 pts, PF 1.65, 16 % winners, +0.47 R; 4 losing years of 16 (2011, 2012, 2019, 2023);
  largest drawdown about $8,400 at 1 NQ (about $840 at 1 MNQ).
- Scored on the readiness standard (base list, no day filter): R2, R4, R5, R8, R9 pass; R3, R6, R7 not run for today's settings; R11 fails.
  The settings were chosen 2026-11-08 on this history, so only trades since 2026-11-10 are clean (22, +634 pts).
- The day filter: skipping expiry week carries it (R +0.26 / +0.56 / +0.82 in 2011-18 / 2019-24 / 2025-26 against +0.17 / +0.43 / +0.72
  unfiltered). The small-gap part alone does not help in 2011-18 (+0.06).
- Leads, not findings (28 single filters and 378 pairs read, no pre-registration): gap 0.15-0.40 ATR; gap in yesterday's direction;
  VIX 15-20 with the gap in yesterday's direction (+0.76 / +0.70 / +0.79 R on 174 / 184 / 92 trades).
- Controls of 2026-11-04 were on the earlier settings (1-minute chart alone: direction 96 %, time 79 %, day 97 %; ES failed).

**To decide after this evaluation, not before:**
1. Keep or replace the small-gap part of the day filter (after the true replay and a pre-registered test of the mid-size-gap lead).
2. The funded flag leg (1 MNQ): same rule and filter as the evaluation, or the unfiltered rule the 2026-11-27 pass was tested on.
3. The museum's "working" label for the wick flag: it has no readiness level.

**Run the same day (in the session on the founder's word, live bot off; research/preregistered/2026-12-10_*):**
- True replay of the live rule 2011-07 → 2026-12: 1,003 flags, +5,073 pts, PF 1.64, +0.46 R; controls direction / later time / other
  day 100 % / 100 % / 100 %; ES fails (−$6.07 a trade, direction 52 %). Readiness: R3 passes, R6 (ES) fails → still not ready.
- `flag_day_leads`: FAIL 0 of 7 (credit wider and the 10:00-signal day strong in 2020-26 only: forward watch).
- `funded_flag_tilts`: FAIL 0 of 6. Doubling the funded flag leg on credit-wider / 10:00-signal / below-50-day days does not beat doubling
  the same number of random flags. **Decision 2 answered: the funded flag leg stays the unfiltered rule at 1 MNQ** — with the
  evaluation's day filter the book is paid within 6 months in 80 % of starts against 83 %, 12-month net $4,721 against $5,263.

**Status 2026-12-13 (Sunday, before expiry week):**
- Friday 12-11: two flags, both stopped (−$450.76, −$585.76). Evaluation +$1,767.46 closed over 5 days, $1,432.54 to the target, room $1,667.46.
- The collector lost its connection 30+ times that session ("stream truncated", then DNS "Host not found" 11:53–12:20 ET): 15 holes of 30 s or
  more in `ticks`, the longest 28 minutes. The second flag's stop filled at the exchange inside a 2-minute hole, so `bars_1m` does not show
  the dip and the replay books that trade as +66 pts. Friday's bars and every list refreshed from them are wrong for that session.
- 14–18 December is expiry week: the live rule takes no flags. Next possible live flag: Monday 21 December.
- Open before 21 December: the connection drops; the config still trades NQZ6 (last day 18 December) — it must be NQH7; root disk 98 %, swap full.
- Re-validation on data to 12-11: no level changed (five research-ready, 15-minute ORB and 5-minute flag not ready, live flag rule passes
  its controls and fails ES).
