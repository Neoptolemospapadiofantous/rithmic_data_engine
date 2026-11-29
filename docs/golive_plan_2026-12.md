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
