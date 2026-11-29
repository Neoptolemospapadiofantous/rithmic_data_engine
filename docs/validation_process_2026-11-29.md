# Validation process — Lucid Pro 50K plan (2026-11-29)

How the plan in `docs/golive_plan_2026-12.md` ("Final plan and validation — 2026-11-29") was validated, and how to repeat it.
Every number below was read from a saved output file or from a command run on 2026-11-29 (Sunday, 10:00 ET) while writing this page.
Where a number in the plan could not be traced to a file, it is listed under "Could not verify".

## The plan being validated

| Stage | Trades | Size |
|---|---|---|
| Evaluation, Lucid Pro 50K, one at a time, ~$50 each | 1-minute NY flags, gap side, 09:30-11:30, ≤ 2 a day, skip megacap-earnings and CPI days (`config/abk_flags_config.json`) | 2 NQ a flag ($40 a point) |
| Funded | flags · cascade · weak-day long · gap retest | 1 MNQ each |
| Funded | 10:00 momentum hold | 2 MNQ |

Headline: first payout within 6 months 83 % of starts (2021-23 starts 72 %, 2024-25 96 %), median 3.7 months, $50 evaluations, $300 budget, 1 tick slip.

## Rules of the process

1. **A test is written down before it runs.** The pre-registration is `research/preregistered/<date>_<name>.md`. It states the data, the cells and the pass bar.
2. **A test runs once.** `scripts/research_run.sh <date>_<name>` refuses when the output file exists. The verdict is the program's own last `VERDICT` line. Nobody else judges it.
3. **`FORCE=1` repeats a run.** Use it only to check that a result reproduces, never to re-roll one. A repeat must give the same output file.
4. **The runner refuses on weekdays 09:00–16:30 ET** (the box runs the live path). Shorter on a CME early close, off on a CME holiday.
5. Each run (also a `FORCE=1` repeat) appends one line to `data/research_runs/runs.jsonl`.
6. Do not rebuild `build/`. Research binaries live in `build-exp/`.
7. Disk is 95 % full. Do not write large scratch files. Pipe replay output into `cmp` or `wc` instead of saving it.

## Data locations

| What | Path |
|---|---|
| Second drive, Databento pull | `/media/theone/381C48C51C48803C/databento_20261110/` |
| Hole-filled bar cache (NQ.csv, ES.csv, fomc.txt, …) | `…/databento_20261110/edge_lab_filled/cache/` |
| Frozen walk-forward trade lists (cascade, weak-day, gap retest) | `…/databento_20261110/edge_lab_filled/out_filled/reports/{so_cascade__full,weak_day_long__full,gap_or_retest__full}.wf_trades.csv` |
| Frozen 10:00 hold list | `research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv` |
| Frozen flag list (3,178 trades, 2010-07-02 → 2026-11-05) | `research/programs/out/flags_abkcfg_trades_filled.csv` |
| Refreshed lists (to the last session; not used by the registered tests) | `…/databento_20261110/edge_lab_live/` + `MANIFEST.txt` |
| NQ MBO, monthly files from 2023-03 (read-only) | `/home/theone/Desktop/bot/data/raw/mbo/<yyyy-mm>.dbn.zst` |
| VIX closes | `data/regime/VIX_History.csv`, `VIX3M_History.csv` |
| Skip days | `research/programs/inputs_earnings/megacap_earnings_edgar.txt`, `config/skip_days/cpi.txt` |

The second drive must be mounted. If it is not, steps 2, 4 and 5 fail with a file-not-found error.

`prop_pipeline.lists()` reads the frozen lists. `lists(live=True)` reads the refreshed ones. Use the frozen lists to reproduce a registered result.

## Step 1 — Account rules

**Checks:** the Lucid Pro 50K rules are proved in Lean (`research/lean/prop_rules/PropRules.lean`). The Lean machine is then compared, event by event, with the Python chain, `src/paper/payout_sim.hpp` and `prop_pipeline.events()`. Three deliberately wrong variants must each be caught.

```bash
export PATH="$HOME/.elan/bin:$PATH"
research/lean/prop_rules/check.sh
```

About 15 seconds. It compiles `build-exp/lean_cpp_oracle` (not under `build/`).

**Expected (run 2026-11-29):**

```
Build completed successfully (9 jobs).
LEAN vs REF: 0 differing events out of 9770, over 32 inputs
LEAN vs CPP: 0 differing events out of 9772, over 32 inputs
LEAN vs LIB (prop_pipeline.py): 0 differing events out of 9770, over 32 inputs
events by kind (Lean): {'evalPass': 766, 'breach': 737, 'evalFail': 5811, 'payout': 2456}
RESULT: OK
lean_check: PASS — proofs hold, 4 implementations agree (Lean, the Python chain, payout_sim.hpp, prop_pipeline.py), 3 of 3 wrong variants caught
```

**A failure means:**

| Output | Meaning |
|---|---|
| `lean_check: SKIP` | Lean is not installed (`~/.elan`). Nothing was checked. Not a pass. |
| build error, or `FAIL — a proof is skipped (sorry)` | A rule is no longer proved. |
| differing events > 0 | One implementation disagrees with the proved rules. Every account number is suspect until fixed. |
| `wrong variant '<m>' was not caught` | The comparison is blind. A clean "0 differing" would mean nothing. |

Not covered by the proof: the daily loss limit, fees, the budget and the horizon. Those are added in `run_pipeline()` on top of the proved chain.

## Step 2 — Shared pipeline self-check

**Checks:** `prop_pipeline.py` reads the frozen lists and reproduces two published figures (12 months, list fee $103.20, no budget, all payouts).

```bash
python3 research/programs/prop_pipeline.py
```

**Expected (run 2026-11-29, under 1 second):**

```
all four at 1 MNQ each: 895 starts · first cash ≤6 mo 61% · median 4.7 mo · evaluations 3.2 · 12-month net $+3,775 · below zero 2%
the plan: 10:00 trade at 2 MNQ: 895 starts · first cash ≤6 mo 66% · median 4.6 mo · evaluations 2.7 · 12-month net $+4,120 · below zero 0%
```

**A failure means:** a different number = a trade list or the account code changed. File not found = the second drive is not mounted or a list was moved.

## Step 3 — Reproducibility of the four key tests

**Checks:** the four tests behind the plan give the same output file when run again.

```bash
FORCE=1 scripts/research_run.sh 2026-11-27_pass_big_fund_small
FORCE=1 scripts/research_run.sh 2026-11-29_lucid_add_legs
FORCE=1 scripts/research_run.sh 2026-11-29_lucid_eval_pass
FORCE=1 scripts/research_run.sh 2026-11-29_lucid_eval_5m_flags
git status --short research/programs/out | grep '\.txt$'
```

**Expected verdict lines:**

| Test | Output | Verdict line |
|---|---|---|
| `2026-11-27_pass_big_fund_small` | `out/pass_big_fund_small.txt` | `VERDICT: PASS — 1 of 4 funded books pass all five checks (B all four 1/1/1/1)` |
| `2026-11-29_lucid_add_legs` | `out/lucid_add_legs.txt` | `VERDICT: FAIL — 0 of 3 added books beat the 2026-11-27 funded book on Lucid Pro 50K` |
| `2026-11-29_lucid_eval_pass` | `out/lucid_eval_pass.txt` | `VERDICT: PASS (E3 + hold $600 + gap $600) — 1 of 5 evaluation books pass Lucid Pro 50K more often than 2 NQ flags alone` |
| `2026-11-29_lucid_eval_5m_flags` | `out/lucid_eval_5m_flags.txt` | `VERDICT: FAIL — 0 of 3 5-minute evaluation alternatives beat 1-minute flags at 2 NQ on Lucid Pro 50K` |

**Expected `git status`:** none of the four `.txt` files listed. On 2026-11-29 the only lines were `M research/programs/out/forward_trade_tags.txt` (unrelated, changed before) and `?? research/programs/out/gap_retest_filters_revalidate.txt` (new, not yet committed).

Side files: `lucid_add_legs` runs edge_lab into `out/lucid_add_legs/`. `results.csv` and the `*.json` files there can change by a timestamp or an appended row. Restore them:

```bash
git checkout -- research/programs/out/lucid_add_legs
```

`lucid_eval_5m_flags` also prints `1-minute list rebuilt = the stored list: yes (exact)`. If it prints anything else, do step 4.

**A failure means:** a changed `.txt` = the program, a trade list or a random seed is not fixed. Read the diff. Do not commit the new output until the cause is known.

**Record:** `data/research_runs/runs.jsonl` shows the four repeats at 2026-11-29 14:59:46Z – 15:00:25Z with the verdicts above. They were not run again while writing this page.

Key numbers in the saved outputs (S1 = 1 tick slip, $50 fee, $300 budget, stop at the first payout):

| Book (evaluation = flags at 2 NQ) | File | Paid ≤ 6 mo main / 2021-23 / 2024-25 | Paid ≤ 12 mo | Median months | Evaluations |
|---|---|---|---|---|---|
| B all four 1/1/1/1 | `pass_big_fund_small.txt` (895 starts) | 61 % / 35 % / 92 % | 94 % | 4.6 | 2.4 |
| same, $103.20 fee | same | 42 % | 60 % (40 % not paid) | 4.4 | 1.7 |
| B0 the same book | `lucid_add_legs.txt` (945 starts) | 62 % / 36 % / 92 % | 95 % | 4.5 | 2.46 |
| B1 B0 + gap 1 | same | 78 % / 71 % / 87 % | 97 % | 3.7 | 2.69 |
| B2 B0 + gap 1 + S4 1 | same | 82 % / 70 % / 95 % | 99 % | 3.5 | 2.63 |
| **B3 the plan (hold 2 + gap 1)** | same | **83 % / 72 % / 96 %** | 99 % | 3.6 | 2.62 |
| B3, $103.20 fee | same | 48 % | 55 % (45 % not paid) | 3.0 | 1.72 |
| B3, 2 ticks slip (S2), $50 | same | 82 % | 99 % | 3.6 | 2.76 |

Evaluation pass rate (`lucid_eval_pass.txt`, 924 starts): flags at 2 NQ pass 43 % (2021-23 42 %, 2024-25 44 %, unseen 2020-21 43 %), median 3 sessions, 75th percentile 5, 2.33 evaluations per pass, $117 per pass at $50 and $241 at $103.20. 33 % of failures end on a daily-limit day.

5-minute flags (`lucid_eval_5m_flags.txt`): 1m at 2 NQ 83 % / 72 % / 96 %, median 3.7, 2.62 evaluations. 5m at 2 NQ 62 % / 46 % / 79 %, 3.32 evaluations. 5m at 1 NQ 38 %. 1m+5m 83 % / 72 % / 97 %.

## Step 4 — Trade-list integrity (flags)

**Checks:** the current flag code, on the frozen bar cache, rebuilds the stored flag list exactly.

```bash
C=/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache
env -u GAP_FILL build-exp/wick_flag_replay_gapfill config/abk_flags_config.json "$C" 20100701 20261105 2>/dev/null \
  | cmp - research/programs/out/flags_abkcfg_trades_filled.csv && echo IDENTICAL
env -u GAP_FILL build-exp/wick_flag_replay_gapfill config/abk_flags_config.json "$C" 20100701 20261105 2>/dev/null | wc -l
```

**Expected (run 2026-11-29, about 4 seconds):** `IDENTICAL` and `3178`.

Notes:

- `GAP_FILL` must be unset. With `GAP_FILL=1` the binary changes how trailing-stop exits fill and the list is a different one.
- **Use `build-exp/wick_flag_replay_gapfill` (built 28 Nov).** The older `build-exp/wick_flag_replay` (built 5 Nov) is stale. The same command with it gives 1,220 trades (checked 2026-11-29).

**A failure means:** `cmp` reports a difference = the flag rule, the config or the bar cache changed since the list was stored. Every account number that uses flags (all of them) must then be re-run on a list that matches the code.

Not checked by this step: the four edge_lab walk-forward lists (hold, cascade, weak-day, gap retest). They are read as stored. Their end dates and trade counts are printed at the top of `lucid_add_legs.txt` (hold 468, cascade 2,429, weak 839, gap 1,436 trades).

## Step 5 — Independent cross-check of the headline

**Checks:** the registered tests execute `pass_big_fund_small.py`'s own account code. This step runs the plan book through the other implementation, the proof-checked `prop_pipeline.run_pipeline`, and must give the same answer.

```python
# run from the repo root:  python3 this_file.py
import sys; sys.path.insert(0, 'research/programs')
from prop_pipeline import lists, flag_days, book_days, run_pipeline, summarize
L = lists()                                    # frozen lists (end 2026-11-05)
legs = ('flags', 'hold', 'cascade', 'weak', 'gapretest')
sess = sorted(d for d in set().union(*[set(L[k].date) for k in legs]) if 20200101 <= d <= 20261105)
idx = {d: i for i, d in enumerate(sess)}
main = [d for d in sess if 20211126 <= d <= 20251105]
ev = flag_days(L, 1)                           # evaluation input, 1 tick slip
book = book_days(L, {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1, 'gapretest': 1}, 1)   # MNQ per leg
def run(starts):
    return summarize([run_pipeline(s, sess, idx, ev, 40.0, book, fee=50.0, budget=300.0, months=12, stop_at_first=True) for s in starts])
for lab, st in (('main', main), ('2021-23', [d for d in main if d <= 20231231]), ('2024-25', [d for d in main if d >= 20240101])):
    s = run(st)
    print(f'{lab}: {s["n"]} starts · paid <=6 mo {100*s["p6"]:.1f}% · never (12 mo) {100*s["never"]:.1f}% · median {s["med"]:.2f} mo · evaluations {s["evals"]:.2f}')
```

`40.0` = 2 NQ in dollars a point. Sessions = every date on which any of the five lists traded.

**Got (run 2026-11-29):**

```
main: 931 starts · paid <=6 mo 83.1% · never (12 mo) 0.8% · median 3.65 mo · evaluations 2.62
2021-23: 503 starts · paid <=6 mo 72.2% · never (12 mo) 0.2% · median 4.24 mo · evaluations 2.62
2024-25: 428 starts · paid <=6 mo 96.0% · never (12 mo) 1.4% · median 2.99 mo · evaluations 2.62
```

This matches the plan: 83 % / 72 % / 96 %, median 3.7 months (3.65), 99 % within 12 months (99.2 %).

The start count differs between programs because each one builds its session list from the lists it loads: 895 (`pass_big_fund_small`, four lists), 931 (this snippet, five lists), 945 (`lucid_add_legs`, plus the S4 dates). The percentages agree to the point. The median reads 3.6 in `lucid_add_legs.txt` and 3.7 in `gap_retest_filters_revalidate.txt` and `lucid_eval_5m_flags.txt`.

**A failure means:** a gap of more than about 1 point = the two account implementations disagree, or one of them reads a different list. Run step 1, then compare `lists()` with the paths in `pass_big_fund_small.py`.

## Step 6 — Fill assumption (do not re-run casually)

**Checks:** every account run charges 1 tick on each entry and 1 more on a stop exit. Is that honest for flags at 2 contracts? The program replays the NQ MBO trade stream (2023-03 → 2026-03) and fills each stored flag on the first 2 contracts traded at or through the level.

- Pre-registration: `research/preregistered/2026-11-29_flag_stop_slippage.md`
- Programs: `research/programs/flag_stop_slippage.{cpp,py}` (binary `build-exp/flag_stop_slippage`)
- Output: `research/programs/out/flag_stop_slippage.txt` + `.csv` (one row per flag)

```bash
FORCE=1 scripts/research_run.sh 2026-11-29_flag_stop_slippage     # ~30 minutes: reads 37 months of MBO files
```

It was not re-run for this page. Saved numbers:

| Measure | Entry | Stop exit |
|---|---|---|
| n | 604 | 519 |
| mean slip, ticks against us | +0.23 | +0.19 |
| median | 0.00 | 0.00 |
| p90 | 1.00 | 0.60 |
| p99 | 2.99 | 2.00 |
| share > 2 ticks | 1.8 % | 1.0 % |
| max | 9.00 | 6.50 |

| Year | Entry (n) | Stop (n) |
|---|---|---|
| 2023 | +0.07 (175) | +0.05 (155) |
| 2024 | +0.13 (212) | +0.15 (178) |
| 2025 | +0.48 (191) | +0.38 (165) |
| 2026 | +0.29 (26) | +0.12 (21) |

616 flags in the window: 602 ok, 11 in a month with no MBO file, 2 stop not found, 1 entry not found. Mean stop distance 14.7 points. 86 % of flags exit at the stop.

`VERDICT: HONEST — measured mean slip entry +0.23 / stop +0.19 ticks vs the model's 1 + 1 at 2 contracts`

**Limits:** this is a zero-latency floor (our order is assumed to fill on the first prints through the level). Slip is rising by year. The ledger row records live exchange-stop exits (2026-11-03, 34 exits, ORB) at mean +1.4 ticks. `lucid_add_legs.txt` shows the plan book at 2 ticks (S2): 82 % paid ≤ 6 months.

**A failure would mean:** `UNDERSTATED` = the account runs must be repeated with the measured slip (the pre-registration says so).

## Step 7 — Filters

**Checks:** is a filter missing from the plan? Two tests on 2026-11-29, one on 2026-11-28.

```bash
FORCE=1 scripts/research_run.sh 2026-11-29_gap_retest_filters_revalidate
FORCE=1 scripts/research_run.sh 2026-11-29_vix_gamma_new_passes
```

**Gap-retest filters** (`out/gap_retest_filters_revalidate.txt`; 1,436 trades, mean R +0.123; unfiltered book 83 % / 72 % / 96 %, median 3.7, 2.62 evaluations):

| Filter | Book paid ≤ 6 mo main / 21-23 / 24-25 | Verdict |
|---|---|---|
| A1 entry before 11:00 | 73 % / 58 % / 90 % | FAIL |
| A2 entry before 11:30 | 78 % / 71 % / 87 % | FAIL |
| B skip VIX rose ≥ 3 % | 83 % / 70 % / 98 % | FAIL (P1 p 0.952) |
| C VIX fell ≥ 3 %, size 2× | 83 % / 74 % / 94 % | FAIL (P1 p 0.774) |
| D skip FOMC days | 82 % / 71 % / 96 % | FAIL (15 / 19 removed trades) |
| E rebound gap only | 78 % / 67 % / 92 % | FAIL (Holm p 0.09) |

`VERDICT: FAIL — 0 of 6 earlier gap-retest filters hold on the current list and the Lucid funded book`

**VIX and dealer gamma** (`out/vix_gamma_new_passes.txt`; 7 reads × the combined book and the S4 short):

`VERDICT: FAIL — 0 of 14 VIX / gamma reads are candidates on the combined book and the S4 short`

Together with `out/dealer_gamma_trades.txt` (2026-11-28, `VERDICT: FAIL — 0 of 12 reads are candidates …`) that is the plan's "0 of 26 reads".

**A different result would mean:** a `PASS` names a candidate filter. It enters the plan only on the founder's word. A changed FAIL table on a repeat = see step 3.

**Warning:** `research/preregistered/2026-11-29_gap_retest_filters_revalidate.md`, its program and its output are untracked in git on 2026-11-29. Commit them, or step 3's `git status` check cannot protect that output.

## Claim → evidence → verdict

Claims from "Final plan and validation — 2026-11-29". `out/` = `research/programs/out/`.

| Claim | Evidence | Verdict |
|---|---|---|
| Evaluation = flags at 2 NQ, "tested pass (27 Nov)" | `out/pass_big_fund_small.txt` | Confirmed: PASS, 1 of 4 books (B). The window had been seen in an unregistered run the same day (stated in the pre-registration) |
| Flags gap side, 09:30-11:30, ≤ 2 a day, earnings + CPI skip | `config/abk_flags_config.json`: `wf_gap true`, `wf_from 0`, `wf_to 120`, `max_daily_trades 2`, `wf_skip_news` | Confirmed |
| An evaluation passes 43 % | `out/lucid_eval_pass.txt` row E0 | Confirmed |
| Median 3 sessions to pass | same | Confirmed (75th percentile 5) |
| 2.3 evaluations per pass, ≈ $117 | same: 2.33, $117 | Confirmed |
| First payout ≤ 6 months 83 % (72 % / 96 %) | `out/lucid_add_legs.txt` B3 S1 $50; `out/gap_retest_filters_revalidate.txt` line 3; step 5 | Confirmed, three ways |
| Median 3.7 months | `gap_retest_filters_revalidate.txt` 3.7; `lucid_eval_5m_flags.txt` 3.7; `lucid_add_legs.txt` 3.6; step 5 3.65 | Confirmed (3.6–3.7) |
| 99 % within 12 months | `lucid_add_legs.txt` B3 S1: 99 %; step 5: 99.2 % | Confirmed |
| At $103.20 about half of all starts are never paid | `lucid_add_legs.txt` B3: not paid 42 % (S0), 45 % (S1), 52 % (S2) | Confirmed |
| Lean proofs + 4 implementations agree (9,770 events) | step 1, run 2026-11-29 | Confirmed (0 differences; the C++ comparison counts 9,772) |
| Four key tests re-run byte-identical | `data/research_runs/runs.jsonl` (14:59–15:00Z); `git status` shows no changed `.txt` | Supported by the record. Not repeated for this page |
| Plan book reproduced with `prop_pipeline.run_pipeline` (83 / 72 / 96) | step 5, run 2026-11-29 | Confirmed: 83.1 / 72.2 / 96.0 |
| Flag fills: entry +0.23 / stop +0.19 ticks at 2 contracts vs 1 + 1 | `out/flag_stop_slippage.txt` | Confirmed (zero-latency floor) |
| 1-minute flag list rebuilt = the stored list | step 4, run 2026-11-29; `out/lucid_eval_5m_flags.txt` line 2 | Confirmed: byte-identical, 3,178 trades |
| VIX and dealer gamma: 0 of 26 reads | `out/dealer_gamma_trades.txt` (0 of 12) + `out/vix_gamma_new_passes.txt` (0 of 14) | Confirmed |
| Six gap-retest refinements: 0 of 6; earlier last entry hurts the account | `out/gap_retest_filters_revalidate.txt` | Confirmed (book 73 % and 78 % vs 83 %) |
| 5-minute flags not added | `out/lucid_eval_5m_flags.txt` | Confirmed: FAIL 0 of 3 |
| Gap ≥ 0.10 ATR on the gap retest | `research/ideas/gap_or_retest.json`: `abs(gap) >= 0.1` | Confirmed |
| Weak-day worst day since 2021-11 at 1 MNQ: −$2,146 | computed 2026-11-29 from `book_days(lists(), {'weak': 1}, 1)`: −$2,146.00 on 2025-11-20 | Confirmed by computation. No saved output file prints it |
| Funded replay caps a day at the $1,200 daily limit | `prop_pipeline.py` `run_pipeline`: `u = max(u, -plan['dll'])` | Confirmed in code |
| Funded stage config = flags only | `config/lucidpro_funded_flags_config.json`: `mode wick_flag`, qty 1 | Confirmed |
| Dry `lucid_config.json` gap retest: last entry 11:25 + take/skip model | `config/lucid_config.json`: `gr_last_entry 1125`, `ts_model …gap_or_retest_takeskip.txt` | Confirmed |
| NFP 12-04, FOMC 12-09, CPI 12-10; roll Z6 → H7 on 2026-12-10 | Postgres `calendar` and `contracts` (read 2026-11-29); `config/skip_days/cpi.txt` | Confirmed |
| Megacap-earnings skip list ends 2026-11-17 | last line of `megacap_earnings_edgar.txt`: `2026-11-17 16:20,NVDA` | Confirmed |
| 15 flags since 11-06, +1.93 R a trade | computed 2026-11-29 from `edge_lab_live/flags_abkcfg_trades.csv`: 15 flags 11-06 → 11-26, +1.935 R gross (+1.915 R at 1 tick slip) | Confirmed as a gross figure. No saved output file prints it |
| 10:00 hold at 2 MNQ and gap retest leg are not tested passes | `out/hold_double_size.txt` (FAIL), `out/lucid_add_legs.txt` (FAIL) | Confirmed |

## Could not verify

| Claim in the plan section | Why |
|---|---|
| "Tested 2026-11-28/29 and NOT added: … deep-book take/skip" | It was not tested on those dates. The ledger row says the 2026-11-29 deep-book test was WITHDRAWN before any run; the earlier test (2026-11-03) was FAIL 0 of 24. There is no 2026-11-28/29 output file |
| "… trails / break-even / closer targets" not added | No single output covers this. Related files: `out/gor_trail_drawdown_honest.txt` (T1 FAIL · T2 PASS candidate), `out/sess_flags_honest_fill.txt` (FAIL 7 of 7, session flags), `out/static_exits_our_setups.txt` (2026-11-27). The plan does not name which one it means |
| Weak-day long "VIX ≥ 20" | The list used is the walk-forward list of `research/ideas/weak_day_long.json`, where the VIX floor is a parameter (0 / 15 / 20 / 25) picked month by month. No output file states that the traded list is VIX ≥ 20 only |
| Gap retest "09:50-14:00" | The idea file scans 5-minute bars 09:35 → 14:00. 09:50 as the first possible entry is not printed in an output (`gap_retest_filters_revalidate.txt` buckets entries from 09:30) |
| Evaluations "bought on discount (~$50)" | An assumption about the price, not a result. At $103.20 see the table in step 3 |
| "More trades beat better trades on this account (the 40 % best-day rule)" | A reading of several results, not a number in one file |

## Known gaps and risks (from the plan section)

1. **The weak-day long has no stop.** Worst 1-MNQ day since 2021-11: −$2,146 (2025-11-20). The replay caps a day at −$1,200, so the replay assumes a stop the trade does not have. By hand: enter with a hard stop that keeps the day inside $1,200.
2. The funded replay adds the five legs' closed results. By hand that is up to 3-4 open orders on one MNQ position in the first hour. Open loss inside the day is not modelled.
3. Not tested passes: the 10:00 hold at 2 MNQ and the gap retest leg. Both are founder decisions. 2021-23 starts are much weaker than 2024-25 (72 % vs 96 %).
4. The bot cannot run five legs on one account. The funded stage config trades flags only. The dry `lucid_config.json` gap retest uses a different rule from the tested list.
5. Roll MNQ / NQ Z6 → H7 before 2026-12-10. NFP 12-04, FOMC 12-09, CPI 12-10 (no flags that morning). The earnings skip list ends 2026-11-17: add the January 2027 dates.
6. The forward record is short: 15 flags since 11-06.

Found while writing this page:

7. `lucid_eval_pass` PASSED a different evaluation book (E3: flags + hold $600 + gap $600, 48 % vs 43 %). The plan keeps flags only. The test did not model the three trades open at once; failures on a daily-limit day rise from 33 % to 47 %.
8. Fill slip on the flags is rising: entry +0.07 ticks in 2023, +0.48 in 2025.
9. The gap-retest filter test (pre-registration, program, output) is not committed.
10. The stale binary `build-exp/wick_flag_replay` gives 1,220 trades instead of 3,178. A program that calls it by mistake would run on a different flag list.

## Full repeat, in order

```bash
export PATH="$HOME/.elan/bin:$PATH"
research/lean/prop_rules/check.sh                                  # 1  expect lean_check: PASS
python3 research/programs/prop_pipeline.py                         # 2  expect 61% / 4.7 and 66% / 4.6
FORCE=1 scripts/research_run.sh 2026-11-27_pass_big_fund_small     # 3
FORCE=1 scripts/research_run.sh 2026-11-29_lucid_add_legs
FORCE=1 scripts/research_run.sh 2026-11-29_lucid_eval_pass
FORCE=1 scripts/research_run.sh 2026-11-29_lucid_eval_5m_flags
git checkout -- research/programs/out/lucid_add_legs               #    side files only
git status --short research/programs/out | grep '\.txt$'           #    expect none of the four
C=/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache
env -u GAP_FILL build-exp/wick_flag_replay_gapfill config/abk_flags_config.json "$C" 20100701 20261105 2>/dev/null \
  | cmp - research/programs/out/flags_abkcfg_trades_filled.csv && echo IDENTICAL      # 4
# 5: the snippet in step 5  → expect 83.1 / 72.2 / 96.0, median 3.65
# 6: read out/flag_stop_slippage.txt (a repeat takes ~30 minutes)
FORCE=1 scripts/research_run.sh 2026-11-29_gap_retest_filters_revalidate              # 7  expect FAIL 0 of 6
FORCE=1 scripts/research_run.sh 2026-11-29_vix_gamma_new_passes                       #    expect FAIL 0 of 14
```

Run it outside weekday 09:00–16:30 ET. Steps 1, 2, 4 and 5 take under a minute together.
