# Changelog

All notable changes to rithmic_engine are documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Dates are in ISO-8601 order (newest first).

---

## 2026-12-16 — Evaluation bot set to 2 NQ, start armed for Monday 12-21 (founder: "scale up to pass within a month", "proceed with setting it up")

- `config/lucidpro_eval_flags_config.json`: `qty` / `qty_max` 1 → 2 (backup `.bak-20261216T1820*`, note `_size_note_20261216`). Nothing else changed: this is the
  two-contract state the bot ran 12-06 → 12-13 (stop limit 40 pts, ≤ 2 flags a day, last flag 11:00, pass exit 3200, day flatten −1100, all four skip lists, gap filter).
- `start-eval-bot.timer` (installed copy and `deploy/`): one-shot moved to **Mon 2026-12-21 08:45 ET**; it runs `scripts/start_eval_bot.sh` (roll check, `--check-config`,
  fresh ticks, start, then stop again unless broker / contract NQH7 / flat are confirmed within 45 s). `scripts/start_eval_bot.sh --check` passed on 12-16.
- Why: per attempt the size does not change the odds (about 1 in 3 within 21 sessions from this account's $715 of room; 42–47 % fresh), but 2 NQ resolves in a median
  3–4 sessions, so a second attempt fits in the month: with a fresh evaluation after each failure, ≥ 1 pass within 21 sessions in 84 % of starts 2025-26 (79 % on 2023-24),
  2.0–2.4 evaluations (simulation on the refreshed flag list, reproduced by a second analyst; not a pre-registered test). Stop rule on record: three fresh failures.
- Not done: buying evaluations (the founder's), the 2027 FOMC dates in `config/skip_days/fomc.txt` (first meeting late January — verify on the Fed page before adding),
  the red 09:00 pre-open check (two stray crypto paper engines; its room-vs-stop line). The 12-14 same-day overrides (2 NQ, skip 27, expiry skip off, 4 trades, −1546)
  were reverted on 12-15 and are not part of this state.
- Undo before Monday: `systemctl --user disable --now start-eval-bot.timer`; qty / qty_max back to 1.

## 2026-11-30 — Evaluation day 1 on Tradeify Growth 50K; pass pad 1.5 pts; order probe accepts the trend engine's flat line; five evaluation tests
- **Live.** `nq-executor-local@lucidpro_eval_flags` traded its first session: two flags, −$723.40 and −$441.90 (second closed by the day limit after +56.8 pts open); balance $48,834.70, $834.70 of room. The unit was found stopped at 06:40 ET by the dashboard's stop button (`POST /api/cpp/kill`) and restarted 10:23 ET on the founder's word; the warm-up found no flag before the restart.
- **Config.** `config/lucidpro_eval_flags_config.json` `wf_pass_pad_pts` 0.5 → 1.5: commission on 20 MNQ is $36.40 (0.91 pt), so a first-flag pass with 0.5 closed near +$2,983.60, under the $3,000 target.
- **Order probe.** `scripts/order_probe.sh` treats the trend engine's `pos_state=0 engine_in_pos=0` as flat (it only knew ORB's `pos=FLAT` and refused). Probe on RTG50140288217 passed 06:22 ET (limit accepted in 295 ms, cancelled, nothing filled).
- **Research (research/README.md, all pre-registered).** Levers on the pass rate: FAIL 0 of 7. Groups A, B, C of the 50-idea list: 2 of 58 clear the bar (small-gap days, skip expiry week) — within the 1-3 expected by luck, forward watch only. Stop distance / size / re-entry / second break: FAIL 0 of 7. Trailing stop: FAIL 0 of 5 (today's second flag would have made about +$1,500 with a 0.5 R trail; over 2021-26 the same trail passes 14 / 33 % against 52 / 48 %). Attempts in sequence: within 2 = 81 / 78 %, within 3 = 93 / 91 %.
- **Known gap.** The target is held inside the executor (market exit when the price trades), not as a resting exchange order; the stop is at the exchange. The day limit (−$1,100) and the 30-pt stop limit are fixed numbers and do not shrink with the room left.

## 2026-11-28 — Scorecard reads rotated logs; the 61-tick stop is the trail rule; the replay filled the 0.5 R trail too well (founder: "go through the reds", "go")
- **Scorecard.** `scripts/prop_scorecard.sh` reads the log parts `scripts/log_rotate.sh` moved to the second drive together with the live
  log (`LOG_ARCHIVE`, default `rithmic_archive/logs`) when the day is older than the live log. Without it every day older than 3 days
  scored "did not run in RTH". Re-scored 2026-11-06 → 11-27: 12 red book-days (135 false ones gone).
- **Trade 381 (flags_sess_last, 2026-11-20), "stop exit 61 ticks past the stop".** Not the market and not the feed (1,009,240 RTH ticks,
  no gap). The stop was 25283.25 for the whole trade; at the 15:16 bar close the 0.5 R trail moved it to 25254.75 while the price was
  25270, and the executor exited at the market, 25270.00. That is what a live account would get. The scorecard measures the exit
  against the stop AFTER the move, so a trail exit at the bar close reads as slippage: on a `wf_trail_r` book that line is not a fill problem.
- **Replay.** `research/programs/wick_flag_replay.cpp` booked that exit at the stop price. New research option `GAP_FILL=1` (unset =
  byte-identical output, checked on the 3-month lists): a stop already passed at a bar's first print fills at that print. Arm F NY flags,
  0.5 R trail, 5 years: +1,469 pts → +28 pts; deployed 2 × pole rule and previous-bar trail unchanged. Numbers
  `research/programs/out/trail_gap_fill_check.txt`, ledger row in `research/README.md`. Binary `build-exp/wick_flag_replay_gapfill`;
  `wick_flag_replay_gate` (the list refresh) is not rebuilt. Every earlier `TRAIL_R` / `wf_trail_r` replay result is overstated; none re-run.
- **Session flag books re-run (founder: "re-run the session flags with the honest fill").** `research/programs/sess_flags_honest_fill.py`
  (pre-registered, one run): FAIL 7 of 7 — NQ 2020-26 goes from +0.03…+0.37 R a flag to −0.06…+0.12 R (best t 1.4, NY 08:30), 2010-19 and ES
  negative everywhere.
- **Founder: "do both".** The seven dry units `nq-executor-local@flags_sess_{asia,china,london,pre,0830,midday,last}` are stopped and
  disabled (all flat; configs and their `live_trades` rows kept; restart = `systemctl --user enable --now nq-executor-local@flags_sess_<w>`).
  The /flags "Other sessions" panel (bot `ui/routers/wickflags.py` SESSION_WINDOWS, `frontend/src/components/flags/SessionFlags.tsx`,
  uncommitted there) shows the honest figures, every window as FAILED with a notice, and sends no alerts; `dashboard-api-local` restarted.
- **Dealer gamma on the four plan trades (founder: "test the dealer gamma").** `research/programs/dealer_gamma_trades.py` (pre-registered,
  one run): FAIL 0 of 12. Short-gamma days are wider (about 1.1 vs 1.0 of the average range) but the trades are not separated; flags in short
  gamma are better in all three periods without reaching the bar (forward watch). Quarterly options only — weeklies are not in the download.
- **Combined wide-day score on the flags (founder: "test the combined wide-day score on flags").** `research/programs/flags_wide_day_score.py`
  (pre-registered, one run): FAIL — top third +0.40 / +0.33 R better in 2010-19 / 2020-26 (p 0.073 / 0.160) but 0.16 R worse in the last
  2 years; skipping the bottom third cuts R a year 22-40 % with no drawdown gain. Flags stay unfiltered.
- **Trail-fill audit (founder: "do 1 and 2").** edge_lab and the executor fill an over-run moved stop at the bar's open already; the other
  Python trail re-sims were all FAIL (an honest fill only lowers them). The one PASS, gap retest 0.5 R trail + path gate, re-run with the
  honest fill (`research/programs/gor_trail_drawdown_honest.py`): still a candidate, ≈ 1 % lower.
- **Funded book drawdown** (`research/programs/funded_book_drawdown.py`, pre-registered, one run): FAIL 0 of 4 — a stop on the weak-day long
  or dropping legs loses fewer funded accounts but pays later and less; the plan's funded book stays. Flags + hold only = zero funded losses
  at about half the cash (the option if keeping a funded account becomes the goal).
- **Forward record of gamma and the VIX family (founder: "do the forward recording for gamma and vix").** New
  `research/programs/regime_forward.py` (`record` / `report`) + user timer `regime-forward` (Tue-Sat 01:00 ET, after the list refresh;
  `deploy/regime-forward.{service,timer}`, installed and enabled). Writes `data/regime_forward/regime.csv` (one row per session from 2026-11-06:
  VIX / VIX9D / VIX3M at the prior close, the four VIX flags, dealer gamma NET and the short-gamma flag), `net_history.csv` (NET per session
  since 2010, the rolling cut-off's history; matches dealer_gamma_trades' yearly medians) and `report.md` (forward trades of the four lists,
  regime on vs off — a count until the judgement). Frozen definitions and the judgement date (first report after 2027-05-28 with ≥ 60 flags
  per gamma group) in `research/preregistered/2026-11-28_regime_forward.md`. **Gamma needs a daily options file:** the download ends
  2026-11-09, so gamma is known for 3 of the 15 forward sessions; a daily NQ.OPT statistics pull is not set up (paid, founder's call).
  Also found: the refreshed cache has no bars for 2026-11-12 (that session is absent from every refreshed list).
- **Live gamma from QQQ + NDX options (founder: "do the cboe one" → "try the nasdaq one").** Cboe's option-chain files now sit behind a
  Cloudflare bot check (HTTP 403 "Attention Required") — not used, not worked around; the VIX files on the same site still download. New
  `research/programs/nasdaq_gamma.py` + user timer `nasdaq-gamma` (Mon-Fri 08:40 ET, `deploy/nasdaq-gamma.{service,timer}`, installed):
  QQQ and NDX chains from Nasdaq.com's public option-chain API (no key; every expiry to +60 days incl. weeklies and same-day; ≈ 4 MB a day,
  kept zstd-compressed ≈ 220 KB in `/media/theone/381C48C51C48803C/regime_forward/nasdaq_chains/`) → dollar gamma per 1 % move and NET by
  ≤ 7 / ≤ 35 days / all → `data/regime_forward/nasdaq_gamma.csv`; `regime_forward.py report` shows it as reading N (short = 35-day dollar
  gamma < 0). Rule and judgement: amendment 1 of `research/preregistered/2026-11-28_regime_forward.md`. First snapshot (as of 2026-11-27):
  −$1.65 bn per 1 %, short gamma.
- **One board: every surviving strategy next to what runs live** (founder: 'put all together along side what we run live'; bot new `frontend/src/components/StrategyBoard.tsx` + two lines in `app/lab/page.tsx`, uncommitted): at the top of the Research page, nine rows (1-minute flags, gap retest, cascade, 10:00 momentum, weak-day long, 5-minute flag, break-down-hold, gap breakout, ES cascade) with what research found, their place in the plan, and a live-read badge per bot: LIVE — real orders / dry run / not running. The research figures are a dated summary (2026-11-29) of `data/readiness/scorecard.md` and the ledger, typed into the component — they do not update by themselves. Status comes from the existing `/api/cpp/trade-config` and `/api/cpp/executor-status`.
- **Executor: `trailing_eod` — the drawdown guard follows end-of-day balances on end-of-day accounts** (found in the readiness check before the first live session; `src/execution/orb_config.hpp`, `notification_router.hpp` `hwm_mark_allowed`, `executor_main.cpp`, `tests/execution/test_incident_replay.cpp`). The broker high-water mark was raised by every balance and, tick by tick, by OPEN profit (built for an intraday-trailing account). On Tradeify Growth (end-of-day trailing, confirmed by support 2026-11-29) a flag that ran +60 pts at 20 MNQ and then stopped out would have put the mark at ~52,400, the level at 50,100 and HALTED the bot at a 49,000 balance, while the firm's real level was still 48,000 — and the mark is persisted, so it would have stayed halted. With `trailing_eod: true` the mark moves only on a balance seen while flat outside 09:30–16:00 ET and open profit never moves it; default false = unchanged. Both stage configs carry `trailing_eod: true`. New test (10/10 in test_incident_replay; it was first written but not registered in main — caught and fixed before the restart). `make hermes` 23 PASS / 1 FAIL (golden_replay, unchanged since 2026-11-24). `build/` rebuilt; the live bot was restarted on it at 15:04 ET with the market closed: account RTG50140288217, balance 50,000, flat, mark 50,000.
- **STOP ALL button on /flags** (founder: 'add a full cancel of all active trades button'; bot new `frontend/src/components/flags/StopAllButton.tsx` + one line in `app/flags/page.tsx`, uncommitted): a red button in the page header shows how many LIVE bots are running; after a confirm it sends each one the dashboard's existing stop (`POST /api/cpp/kill` → `systemctl --user stop`, i.e. SIGTERM: the executor closes its position at the market, cancels its working orders, drains and exits) and the bot stays stopped. Dry-run bots are not touched. No backend change, no restart. Verified: it lists `lucidpro_eval_flags · 20 MNQZ6`; the confirm dialog opens and cancels; the stop itself was NOT pressed (it would stop the live bot).
- **Evaluation with the 10:00 trade added: FAIL by the letter, near miss** (`research/preregistered/2026-11-29_eval_flags_plus_m10.md`): 56 % vs 53 % on both start sets, just under the 3-point bar; no rule changed, the live bot stays flags only.
- **Dashboard navigation compacted: 17 tabs → 6 + a grouped More menu** (founder: 'we have many tabs … compact our application … make sure we don't fuck up tomorrow's plan'; bot `frontend/src/components/NavBar.tsx` only, uncommitted — the file also carries another session's uncommitted Wave link). Main tabs: Trade (/flags), Bot & account (/live), Overview (/), Research (/lab), Reports, System (/ops). More: Markets (Chart, Volume) · Research (Paper strategies, Flag research desk) · Other desks (Market maker) · Not in the current plan (Day plan, ORB desk, VWAP wave, Manual signals, Hedges, Models, Compare). No page removed, every URL works, no page file touched. The deeper clean-up (page content, the /live board, names) is deliberately left until after the evaluation's first sessions.
- **LIVE: the evaluation bot on Tradeify Growth 50K, account RTG50140288217** (founder 2026-11-29: 'yes to the test order and the switch to live'). `config/lucidpro_eval_flags_config.json` `dry_run: false` since 14:35 ET; `stage_switch.sh start-eval --yes --auto-stop`; broker confirms balance $50,000.00, flat, room $2,000. INCIDENT ON THE FIRST START: the executor logged in on the OLD 25K account (RTG25785042011) because `.env` `RITHMIC_TRADEIFY_ACCOUNT` overrides the config's `account_id`; the drawdown guard halted entries at once (balance 24,308 vs seed 50,000), no order was sent, the unit was stopped after ~50 s. Fix: `RITHMIC_TRADEIFY_ACCOUNT=RTG50140288217` in `.env.lucidpro_eval_flags` and `.env.lucidpro_funded_flags` (gitignored, loaded after `.env`). `stage_switch.sh set-login` does NOT cover this override — check the log line `ORDER_PLANT connected … (account=…)` after every start. Also: drop-ins `~/.config/systemd/user/{execution-watch,pre-rth-check,execution-audit}.service.d/eval-instance.conf` point the three safety timers at `lucidpro_eval_flags`; `stage-switch-watch.timer` installed and enabled; the no-fill order test is scheduled for the 18:00 ET reopen (log `data/logs/order_probe_eval_20261129.log`). The funded config stays dry.
- **Telegram shows only the bot and its safety alerts** (founder: 'make sure only this shows on the telegram bot'; ecosystem `bin/grid-notify` + `~/.config/ecosystem/telegram-allow.list`, logged in SHARED.md §5): allowed senders are `stage_switch.sh`, `live_trade_alerts.sh`, `execution_watch.sh`, `pre_rth_check.sh`, `execution_audit.sh`, `collector_watchdog.sh` and executor messages for `lucidpro_*`. Everything else (plan alerts, paper signals, scorecards, market making, the desk, backups, other projects) is held back and recorded in `~/.config/ecosystem/logs/telegram-muted.log`. Undo: delete the allow file. The three safety timers still check the stopped `tradeify` instance — to be pointed at the evaluation instance when it goes live.
- **Growth 25K at 1 NQ vs 50K at 2 NQ: FAIL, the 50K stays** (`research/preregistered/2026-11-29_growth_25k_vs_50k.md`): same evaluation in points, but the funded 25K loses twice as many accounts and pays less; on equal money net +$484-525 vs +$737.
- **Tradeify Growth 50K vs Lucid Pro 50K: PASS, as good** (`research/preregistered/2026-11-29_growth_vs_lucid.md`): same evaluation rules, so the same pass rate; Growth's first payout comes later (paid ≤ 6 months 51 % vs 60 % at $100, median 4.0 vs 3.3 months) but paid within 12 months is equal (71 vs 72 %). Net cash depends on Growth's first-payout cap (assumed $1,500). No rule changed.
- **Engine: wide-stop skip and pass exit for wick_flag** (founder: 'yes build the skip and the pass exit'; `src/execution/trend_strategy.hpp`, `orb_db.hpp`, `executor_main.cpp`, `tests/execution/test_trend_strategy.cpp`, `scripts/stage_switch.sh`, `config/lucidpro_eval_flags_config.json`): `wf_max_stop_pts` (0 = off) does not take a flag whose stop is further than that from the entry; the skipped flag still uses one of the day's `max_daily_trades`. `wf_pass_usd` (0 = off) makes each flag's target the nearer of its own and entry ± (remaining $ ÷ ($/pt × contracts) + `wf_pass_pad_pts` 0.5), rounded away from the entry to a tick; no new flags once the target is reached. Closed profit comes from `OrbDB::get_label_pnl_since(cycle_start_epoch)` (this label's own rows, so a dry run counts its simulated trades), seeded at start and after the warm-up; `stage_switch.sh start-eval` now writes `cycle_start_epoch`. The evaluation config carries 30 / 3000; the funded config is unchanged. 7 new tests; `make hermes` 23 PASS / 1 FAIL — golden_replay, the same 9,224 vs 9,225 failure logged on 2026-11-24, not from this change. `build/` is rebuilt; running dry books keep the old binary until restarted. Both stage configs stay `dry_run: true`.
- **Final overview before the first trading day** (`docs/final_validation_2026-11-29.md`): re-ran the Lean rule check, the stage-switch self-test, both config checks and the 21 pad checks (all pass); a rule-by-rule overfit table; the forward dry flags record (13 sessions, 10 flags) shows 8 of 10 flags with a stop over 30 points — most flags are skipped in the current market. Calendar roll label fixed in `scripts/sql/contracts_calendar.sql` (named the expiring contract; now 'NQ roll NQZ6 → NQH7') — NOT yet applied to the database; CLAUDE.md corrected.
- **Second flag after the first one's result: FAIL 0 of 3** (`research/preregistered/2026-11-29_lucid_eval_second_flag.md`): skipping the second flag after a loss lowers the evaluation pass rate (54 → 49 % MAIN, 53 → 51 % RECENT); after a win there is almost never a second flag. Keep up to 2 flags a day. No rule changed.
- **Box break on the Lucid account: FAIL 0 of 3** (founder: 'remember the box theory for ranges?' → 'yes test it on the lucid account'; `research/preregistered/2026-11-29_lucid_box_volume.md`, `research/programs/lucid_box_volume.py`): the volume-confirmed small-box break added at 2 MNQ to the plan's funded book moves paid ≤ 6 months by −2 … +3 points (needs +5) and makes the worst day worse (−$1,202 → −$1,469). The M box is a 2020-24 result (2025-26 −3.8 pts a contract). Not added; no rule changed.
- **/flags by phase** (founder: 'optimize the page for each phase of the eval and also the funded side … due diligence at the top and then below the chart where we will be taking the trade'; bot, uncommitted: new `components/flags/PhaseStrip.tsx`, `app/flags/page.tsx`, `GoBoard.tsx`): the evaluation shows ONE pad (flags) and lists the four funded-stage trades as a quiet line; the funded stage shows all five. A phase strip under the pads gives the stage's rules, the account against them (to the pass / profit, room, today, flags today), the most urgent pad, and a due-diligence row (settings saved, size fixed at 2 NQ, daily limit and the wide-stop skip, the PASS EXIT distance, live data; funded: payout conditions). The ticket and the chart now sit directly under it; the plan guide and the 3D section moved below. A hint appears when the chart is not on 1-minute. The page still places no orders.
- **/flags chart shows the plan's levels** (founder: 'do we need to add anything to the chart based on our plan?'; bot `app/flags/page.tsx`, uncommitted): on a live flag the PASS EXIT limit (yellow) when it is nearer than the flag's target, and a 'SKIP — stop too wide' line on its stop; in the FUNDED stage only: the gap retest's opening-range level and its entry / stop / target, the cascade's entry / stop / target, the weak-day long's entry and hard stop. Lines are keyed to prices (redrawn only when a level changes).
- **Evaluation exit at the pass** (founder: 'shouldnt a trail be good'): `research/preregistered/2026-11-29_lucid_eval_pass_exit.md` + `research/programs/lucid_eval_pass_exit.py` → `out/lucid_eval_pass_exit.txt`. Closing the flag with a limit order at the price where the account reaches +$3,000 lifts the pass rate from 41 % to 54 % (2025-26 starts 39 → 53 %), every start year better; a trail on top adds nothing. Minute replay reproduces the flag list 100 %. ADOPTED the same night (founder: "lets do it"): `docs/golive_plan_2026-12.md`; bot (uncommitted) — the flag pad shows the PASS EXIT limit price from the account panel's remaining distance to the target (`GoBoard.tsx`, `app/flags/page.tsx`), plan text and the 3D flag scene say so.
- **/flags "How it works" in 3D** (founder: 'optimize and update with 3D animations of how things work'; bot repo, uncommitted: new `frontend/src/components/flags/How3D.tsx`, wired in `app/flags/page.tsx` + section nav): six animated three.js scenes with step-by-step captions — the 1-minute flag, 10:00 momentum (scale-out), gap retest, cascade, weak-day long, and the account from evaluation to funded (trailing level, lock at $50,100, buffer, payout). Made-up price paths that show each rule; no market data. Loaded lazily (client-only dynamic import), rendered only while on screen and the tab is visible, static for reduced-motion users. Needs the `three` dependency already used by the /mm page.
- **Pads vs plan, closed** (founder: 'do A and B'): A — the gap-retest pad's 45-minute path reading is information only (always GO on a valid retest; the untested trail hint removed) — bot `GoBoard.tsx`, uncommitted. B — `research/preregistered/2026-11-29_lucid_pad_book.md` + `research/programs/lucid_pad_book.py` → `out/lucid_pad_book.txt`: the funded book on the pads' fixed rules pays within 6 months 82 / 73 / 93 % vs the plan's 83 / 72 / 96 %, with 24 instead of 41 days below −$600; the 10:00 pad keeps the scale-out (the hold: 79 / 65 / 95 %).
- **Readiness audit** (founder: 'make sure we are ready … each strategy correctly configured'): `docs/golive_plan_2026-12.md` "Readiness audit — 2026-11-29 night". Flags pad = the tested trade; the 10:00 pad is the scale-out, NOT the hold the funded replay used (≈ 56 % of the points); gap-retest pad has an untested CHOPPY · SKIP gate and a fixed 0.25 stop; cascade pad is one fixed variant. Created `.env.lucidpro_eval_flags` / `.env.lucidpro_funded_flags` (RITHMIC_MD_PROVIDER=pg; gitignored) so the stage units read the collector's feed.
- **Cascade × gap retest overlap** (founder: 'seem to be very correlated'): `research/preregistered/2026-11-29_cascade_gap_overlap.md` + `research/programs/cascade_gap_overlap.py` → `out/cascade_gap_overlap.txt`. They overlap on 72 % of gap-retest days (correlation +0.60 there), but FAIL 0 of 4: taking one trade instead of two drops paid-within-6-months from 83 % to 66-75 %. The plan keeps both.
- **/flags weak-day long pad** (founder 2026-11-29: 'add the weak-day pad to /flags'; bot repo, uncommitted: `GoBoard.tsx` `weakPad`, `app/flags/page.tsx`): the dry bot's fixed rule (yesterday's close in the bottom 30 % of its range AND prior VIX close ≥ 20 → buy the 09:30 open, flat 15:55), 1 MNQ, read from the day-plan card's own numbers. It always gives a hard stop = 80 % of the day's remaining loss room (480 pts / $960 with the full $1,200) — the founder's rule, NOT part of the tested trade and untested. Checked on 2026-11-03: open 28,266.50 → 15:55 28,309.75, +43.25 pts = the research list's trade.
- **Evaluation rule: skip a flag whose stop is over 30 pts** (founder 2026-11-29: 'yes adopt it and add it to the pad'): `docs/golive_plan_2026-12.md`. bot repo (uncommitted): account setting `flag_qty` = fixed MNQ a flag (`ui/routers/wickflags.py`, `AccountPanel.tsx`; 20 in the 'pass big' preset — the preset used to size by $1,150 of risk up to 40 MNQ, not the tested fixed 2 NQ), and the flag pad shows SKIP · STOP TOO WIDE when stop × size exceeds the daily limit (`GoBoard.tsx`, `app/flags/page.tsx`). Dashboard backend restarted on Sunday. The dry bot config is unchanged.
- **Lucid evaluation size** (founder: 'test 1 NQ vs 2 NQ'): `research/preregistered/2026-11-29_lucid_eval_size.md` + `research/programs/lucid_eval_size.py` → `out/lucid_eval_size.txt`. 1 NQ is not better (34 / 31 % vs 36 / 24 % modelled / pessimistic on 2025-26 starts, and slower). PASS for '2 NQ, skip a flag whose stop is over 30 pts' (39 / 34 %). Also: independent audit corrections appended to `docs/golive_plan_2026-12.md`; runbook `docs/validation_process_2026-11-29.md`.
- **Plan wrap-up and validation** (founder: 'wrap up the full plan … validate all results'): `docs/golive_plan_2026-12.md` "Final plan and validation — 2026-11-29". Gap-retest filters re-validated (`research/preregistered/2026-11-29_gap_retest_filters_revalidate.md` → `out/gap_retest_filters_revalidate.txt`): FAIL 0 of 6, cutting late retests hurts the account. Lean check PASS; four key tests re-run byte-identical; the plan book reproduced with `prop_pipeline.run_pipeline` (83 / 72 / 96 %). Risk recorded: the weak-day long has no stop (worst 1-MNQ day −$2,146).
- **Lucid evaluation pass rate** (founder: 'we want to pass the evals'): `research/preregistered/2026-11-29_lucid_eval_pass.md` + `research/programs/lucid_eval_pass.py` → `out/lucid_eval_pass.txt`. PASS by the letter for flags + 10:00 hold + gap retest at $600 risk each: 48 % vs 43 % of evaluations pass (2.08 vs 2.33 per pass), same 3-session median; simultaneous open risk not modelled. No plan change without the founder.
- **Flag fills from the MBO trades** (founder: 'what else can we do with mbo data' → 'yes'): `research/preregistered/2026-11-29_flag_stop_slippage.md` + `research/programs/flag_stop_slippage.{cpp,py}` → `out/flag_stop_slippage.txt`. HONEST: 2-contract entry +0.23 / stop +0.19 ticks mean vs the model's 1 + 1 (zero-latency floor; live stops slipped 1.4). Also pre-registered: `2026-11-29_flag_overnight_delta_forward.md`, judged at ≥ 60 flags since 2026-11-06.
- **VVG day classifier (arXiv 2605.11423) on NQ** (founder: 'yes test 1 and 3'): `research/preregistered/2026-11-29_vvg_classifier.md` + `research/programs/vvg_classifier.py` → `out/vvg_classifier.txt`. FAIL 0 of 3 (close fade, 14:00 fade, morning continuation); the paper's 77.6 % peak-reversal rate is ~the base rate (64 % vs 59 % on other days). The late-day flow pool was already FAIL on 2026-11-03, not re-run.
- **Lucid evaluation on 5-minute flags?** (founder: 'test the 5m'): `research/preregistered/2026-11-29_lucid_eval_5m_flags.md` + `research/programs/lucid_eval_5m_flags.py` → `out/lucid_eval_5m_flags.txt`. FAIL 0 of 3: 5m at 2 NQ pays within 6 months 62 % vs 83 % for 1m (fewer flags, half the edge, stops ≈ $1,350 at 2 NQ); 1m+5m no better. The evaluation stays on 1-minute flags.
- **Plan: the gap retest joins the Lucid Pro funded book at 1 MNQ** (founder 2026-11-29: 'add the gap retest to the plan'): `docs/golive_plan_2026-12.md` table + note (a judgement call, not a tested pass — `2026-11-29_lucid_add_legs` FAIL by the letter); the /flags account panel's plan text says the same (`bot/frontend/src/components/flags/AccountPanel.tsx`, uncommitted). Evaluation unchanged (NY flags, 2 NQ). No config or executor changed: the bot still cannot run five funded legs on one account.
- **Lucid Pro: gap retest / S4 added to the funded book** (founder: 'run the lucid test'): `research/preregistered/2026-11-29_lucid_add_legs.md` + `research/programs/lucid_add_legs.py` → `out/lucid_add_legs.txt`. FAIL by the letter (2024-25 ceiling: baseline already 92 %), but paid ≤ 6 months 62 % → 78-83 % and 2021-23 starts 36 % → 70-72 %; founder decision.
- **bot /flags timeline**: on Saturday / Sunday (ET) the morning strip says "no session today — next open Monday 09:30 ET" instead of counting down to an open that is not coming (`bot/frontend/src/components/flags/GoBoard.tsx`, uncommitted).
- **VIX and dealer gamma on the new passes** (founder: 'also test vix and gamma'): `research/preregistered/2026-11-29_vix_gamma_new_passes.md` + `research/programs/vix_gamma_new_passes.py` → `out/vix_gamma_new_passes.txt`. FAIL 0 of 14 reads; no filter. Forward watch: combined book in the VIX top third.
- **S4 day short with an ATR stop** (founder: 'lets do it', option 2): `research/preregistered/2026-11-29_s4_short_stop.md`, `research/ideas/s4_short_stop.json`, `research/programs/s4_short_stop.py` → `out/s4_short_stop.txt`. edge_lab PASS 2010-24 (0.5 ATR stop, +10.8 pts/trade WF, PF 1.41) but 6/14 years positive; ~$703 risk per MNQ at today's ATR. The deep-book take/skip re-test was withdrawn before running (already FAIL 0/24 on 2026-11-03).
- **Combined book: gap retest + 10:00, first signal owns the day** (founder: 'lets do it'): `research/preregistered/2026-11-29_combined_highwr.md` + `research/programs/combined_highwr.py` → `out/combined_highwr.txt`. PASS 5 of 9 cells (134 days a year, beats a random side; gap-owned days beat theirs alone); FIT 2010-19 thin, Lucid Pro still ~never pays. Research only.
- **Gap retest at 80 %+ WR** (founder: daily coverage, option 2): `research/preregistered/2026-11-29_gap_retest_highwr.md` + `research/programs/gap_retest_highwr.py` → `out/gap_retest_highwr.txt`. FAIL 0 of 9: beats a random side but wins 76-78 % at the positive cells (80 % only where the mean is ≤ 0). With the 10:00 trade: 134 days a year, 77.5 % combined. No rule changed. Ledger row in research/README.md.
- **One trade a day at 80 %+ WR** (founder): `research/preregistered/2026-11-28_m10_atr_highwr.md` + `research/programs/m10_atr_highwr.py`:
- **10:00 card on /flags shows the high-win-rate form** (bot `ui/routers/wickflags.py` `_m10_hw`, `M10Card.tsx` `HighWin`): same side, target +0.10 ATR / stop −0.30 ATR, research fills; today's result + the last 30 sessions (6 trades, 5 won). Recorded beside the plan, not its trade.
  the 10:00 momentum side with target 0.10-0.20 ATR / stop 0.30-0.60 ATR — PASS by the letter, 4 of 9 cells (81-87 % win, beats a random
  side on the same days), but only ~37 trades a year and too small to pay a Lucid Pro account on its own. Ledger row in research/README.md.
- **Morning regime card on /flags** (founder: "show it on the flags page"): `regime_forward.py report` also writes
  `data/regime_forward/report.json`; bot `ui/routers/wickflags.py` `GET /api/wickflags/regime` (read-only files; a weekend shows the next
  session) → `frontend/src/components/flags/RegimeCard.tsx`, section "Regime" after Expected range: QQQ + NDX dealer gamma, the VIX
  readings, and the forward flags split on / off each reading with progress toward 60 a side. Labelled "recorded, not a filter"; it changes
  no flag. dashboard-api-local restarted (Saturday).
- Nothing in `src/`, no config, no running unit changed.

## 2026-11-27 — Feed gaps traced to stalled tick inserts; stall watcher; scorecard follows the calendar and scores every book (founder: "check the feed gaps", "do 2 and 3")
- **Finding.** The scorecard's "tick gaps / feed-stale / log coverage" warnings of 11-26 and 11-27 are the hours AFTER the 13:00 / 13:15 ET
  early close — no fault. Real stalls: 2026-11-13 12:22 ET (36 s) and 2026-11-18 15:42 / 15:46 ET (41 / 61 s), plus the known 11-25 09:49
  (17.7 s). At the same second the Postgres log has the collector's own `INSERT INTO ticks` cancelled by its statement timeout; the executors
  read ticks from that table, saw nothing, then got the backlog in one batch (1,135 rows). No tick was lost (no hole in `ticks`). About 80
  such cancelled tick / quote inserts since 11-06, most right after the close. Box: swap 100 % used, main disk 94 %, I/O pressure visible
  with the market closed. Lock wait vs disk wait was NOT established from the log.
- **`scripts/pg_stall_watch.sh`** + `deploy/pg-stall-watch.service` (INSTALLED, running): one look at `pg_stat_activity` every 5 s; when a tick
  / quote insert has run ≥ 3 s it records its wait event, the sessions blocking it and their statements, other slow statements, ungranted
  locks and the box (I/O pressure, memory, swap, load) to `data/logs/pg_stall_watch.jsonl`; `--report` groups them. Read-only, cancels
  nothing. Checked with a 9-second stand-in statement.
- **`scripts/prop_scorecard.sh`**: (1) the session END comes from the CME calendar (`sess_end`: early close → close + 0, holiday → no session),
  so coverage, feed gaps and stale lines are counted inside the real session; (2) a book whose limits match no prop plan is scored on its
  OWN limits instead of dying on an empty plan row — 13 of 33 books ("scorecard error: awk … exit !( <= 0)") had never been scored.
  Re-scored 11-25 → 11-27: 0 errors, no feed warning on the two early closes; full backfill 11-06 → 11-27 re-run.
- Not committed (the day's commits were made before this).

## 2026-11-27 — Stack: shared account simulator, calendar-aware research runner, trade-list refresh, stop-slippage report, scorecard timer, commits (founder: "do all of them")
- **`research/programs/prop_pipeline.py`** — ONE implementation of the Lucid Pro 50K account for research programs (lists, flag days,
  funded book, `run_pipeline`, `summarize`, `events`). It reproduces today's published figures exactly (61 % / 4.7 months / +$3,775 and
  66 % / 4.6 / +$4,120) and its `events()` is now the fourth implementation in `research/lean/prop_rules/check.sh` (0 differences).
- **`scripts/research_run.sh`** follows the CME calendar: no guard on a holiday, the guard ends 30 minutes after an early close; anything
  unreadable keeps the full 09:00–16:30 ET window. Verified end to end on today's early close with a throwaway registration (removed).
- **`scripts/trade_lists_refresh.sh`** + `deploy/trade-lists-refresh.{service,timer}` (INSTALLED, Tue–Sat 00:20 ET): frozen Databento cache +
  the collector's bars_1m → `…/databento_20261110/edge_lab_live/` on the second drive; edge_lab `--trades` on the six specs and the flag
  replay; ~26 s. Lists are identical to the frozen ones up to 2026-11-05 and now run to 2026-11-26. The frozen lists are never touched;
  `prop_pipeline.lists(live=True)` reads the refreshed ones.
- **`scripts/stop_slippage_report.sh`** → `data/stop_slippage/report.md`: every dry stop exit and stop-order entry against the collector's
  NQ ticks. First 30 days, 130 stop exits: the first trade through the stop is on average **1.5 ticks** past it (median 1, 9 in 10 ≤ 4);
  the worst trade within 100 ms 4.5 ticks, within 250 ms 6.0, within 1 s 10.4. Entries 1.7 / 4.4 / 5.6 / 8.8. The research's "1 tick" is
  the floor, "2 ticks" the realistic case; a client-side (trailed) stop is much worse than a resting one.
- **`prop-scorecard.timer` INSTALLED** (weekdays 16:25 ET; it had never been installed — last card 2026-11-05) and backfilled quietly
  2026-11-06 → 2026-11-27.
- **Disk:** the Lean toolchain (3.1 GB) moved to the second drive (`~/.elan` → `/media/…/tools/elan`, symlink; check still PASS). Main disk
  94 %, 55 GB free. NOT done (needs sudo): `sudo scripts/pg_move_cold_tables.sh` (≈ 73 GB to the second drive; CME is closed until Sunday
  18:00 ET). Nothing was deleted.
- **Git:** seven commits on `feat/paper-fleet-audit-wave` (research, Lean, notes, product code, configs, scripts + deploy, docs) — the
  uncommitted work of 2026-11-03 → 2026-11-27. Left out: `build-fair/ build-flow/ build-ftd/ .vscode/ sim_days.json` and ten research
  output files over 4 MB. Not pushed. `~/Desktop/bot` (the dashboard) not committed.

## 2026-11-27 — Stage switch: evaluation (2 NQ) → funded (1 MNQ) for the flag book (founder: "build the stage switch")
- `config/lucidpro_eval_flags_config.json` (20 MNQ a flag) and `config/lucidpro_funded_flags_config.json` (1 MNQ): the deployed arm F rule
  unchanged, Lucid Pro 50K limits (max loss $2,000 trailing, `drawdown_floor_lock` 50,100, stop + flatten at −$1,100 inside the $1,200 daily
  limit), `dry_run: true`, on the Tradeify login like every dry book. Both pass `nq_executor --config X --check-config`.
- `scripts/stage_switch.sh` — `status · watch · start-eval · to-funded --account ID · set-login --prefix P --account ID · stop · selftest`.
  Keeps the stage in `data/stage/lucidpro_flags.json`, reads the stage's closed result from `live_trades`, trails the max-loss level on
  end-of-day results (locks at +$100), and on PASS / FAIL / BREACH stops the unit (when `auto_stop`, the default while dry) and sends one
  Telegram line; `PAYOUT_READY` when the funded result is above the buffer with the 40 % rule met. It never changes `dry_run` or a rule,
  refuses to START a unit on weekdays 09:25–16:05 ET, waits for an open position before stopping a passed evaluation, and a refused start
  leaves the stage file untouched. `selftest`: 15 cases pass; simulated start → pass → to-funded flow and the real database read checked.
- `deploy/stage-switch-watch.{service,timer}` (every minute 09:30–16:10 ET on weekdays) — written, NOT installed.
- Nothing started: no unit, no stage file. Not built: the other three funded legs on the same account (the plan's blocker).

## 2026-11-27 — Plan: the funded 10:00 trade at 2 MNQ (founder's decision); the plan written into the go-live document
- `docs/golive_plan_2026-12.md`: new section "The plan — 2026-11-27" — evaluation = NY flags at 2 NQ, one Lucid Pro 50K at a time; funded =
  flags, cascade, weak-day long at 1 MNQ each and the 10:00 hold at 2 MNQ; second account after the first payout; what was decided against.
  It states that the 2 MNQ on the 10:00 trade is a judgement call (missed its registered bar twice by a small margin), not a tested pass.
- Dashboard `~/Desktop/bot/frontend/src/components/flags/AccountPanel.tsx` (front end only): the funded plan line and the funded preset
  now say 10:00 trade 2 MNQ (about $300 of risk). Type-check clean.
- No executor config or dry book changed (m10so_t1 + m10so_hold already trade 1 + 1 MNQ of the 10:00 signal as the scale-out).

## 2026-11-27 — Research: the 10:00 trade at double size, on unseen starts — NOT CONFIRMED by a hair
`research/preregistered/2026-11-27_hold_double_size.md` / `programs/hold_double_size.py` → `out/hold_double_size.txt`. On 428 starts
2020-01 → 2021-11: first cash within 6 months 89 % vs 89 % (0.4 points short; 85 % vs 89 % at 2 ticks), median 3.1 vs 3.7 months,
net +$5,235 vs +$4,922, evaluations 3.2 vs 3.9. Triple is no better than double. Ledger row in research/README.md. No config changed.

## 2026-11-27 — Research: the 10:00 trade on the side of an unfilled gap — not confirmed on RTY; it is the known gap-side agreement
`research/preregistered/2026-11-27_hold_unfilled_gap.md` / `programs/hold_unfilled_gap.py` → `out/hold_unfilled_gap.txt`. RTY kept − rest
−0.34 R (p 0.19); on NQ / ES a gap on the trade's side is almost never filled by 10:00, so the read is with-vs-against the gap; skipping
against-the-gap trades slows the plan. Forward tag registered from 2026-11-30. Ledger row in research/README.md. No config changed.

## 2026-11-27 — Research: is the morning "straight" at the entry (seven at-entry measures, NQ + ES twins) — FAIL 0 of 14
`research/preregistered/2026-11-27_straight_at_entry_battery.md` / `programs/straight_at_entry_battery.py` →
`out/straight_at_entry_battery.txt`. Five measures roughly double the odds of a trend day in both periods, none lifts the trades'
result in 2010-19; best lead: the 10:00 trade on the side of an unfilled gap (+0.38 / +0.57 / +0.65 R). Ledger row in research/README.md.

## 2026-11-27 — Research: is there a regime at all (the trades' own clustering, two slow market states) — FAIL 0 of 20
`research/preregistered/2026-11-27_own_regime_clustering.md` / `programs/own_regime_clustering.py` → `out/own_regime_clustering.txt`.
Monthly results of every list and of the book have no serial correlation (−0.13 … +0.03); the own-record filter and the 20-session
trend / volatility states separate nothing. Ledger row in research/README.md. No config changed.

## 2026-11-27 — Research: ES 10:00 hold in the funded book / NQ 10:00 at double weight — FAIL 0 of 3 (mild improvements below the bar)
`research/preregistered/2026-11-27_es_hold_in_funded_book.md` / `programs/es_hold_in_funded_book.py` → `out/es_hold_in_funded_book.txt`.
Ledger row in research/README.md. No config changed.

## 2026-11-27 — Research: the 10:00 hold with the 60-minute trend on ES — not confirmed; ES 10:00 hold trade list built
`research/programs/inputs_hold/hold_es.json` → `out/hold_es_edge_lab/` (edge_lab PASS on ES: 386 trades, PF 1.73) and
`research/preregistered/2026-11-27_hold_h1_bias_es_confirm.md` / `programs/hold_h1_bias_es_confirm.py` → `out/hold_h1_bias_es_confirm.txt`:
with the 60-minute trend +0.17 / +0.34 / +0.28 R, p 0.16 — same sign as NQ, not significant. Correction in the regime-battery ledger
row: dealer gamma had already been tested on the NQ option data on 2026-11-11 (0 of 5). No config changed.

## 2026-11-27 — Research: variance risk premium, turbulence / absorption, statistical jump model — FAIL 0 of 43
`research/preregistered/2026-11-27_regime_battery_vrp_turbulence_jump.md` (+ amendment 1) /
`programs/regime_battery_vrp_turbulence_jump.py` → `out/regime_battery_vrp_turbulence_jump.txt`. Three regime reads from published work on
the five trade lists: none is a candidate; the variance premium flips sign between periods on the flags, turbulence only repeats the
post-2020 "bigger days pay more". Run directly after the 13:15 ET early close (runner guard not used; collector 0 dropped batches).
Ledger row in research/README.md. No config changed.

## 2026-11-27 — Research: higher-timeframe bias confirmation — FAIL 0 of 35
`research/preregistered/2026-11-27_htf_bias_confirmation.md` / `programs/htf_bias_confirmation.py` → `out/htf_bias_confirmation.txt`:
daily (20 / 50 / 200), weekly, 4-hour and 60-minute bias at 09:30 as a confirmation on flags, 10:00 hold, cascade, gap retest and the
weak-day long. Nothing passes; the 10:00 hold leans with the 60-minute and 50-day bias since 2020 (forward watch). Run directly at
13:0x ET (runner guard not used; collector 0 dropped batches). Ledger row in research/README.md. No config changed.

## 2026-11-27 — Research: gap retest swap (FAIL 0 of 2) and the two-state HMM regime filter (FAIL 0 of 9)
- `research/preregistered/2026-11-27_gap_retest_swap.md` / `programs/gap_retest_swap.py` → `out/gap_retest_swap.txt`: swapping cascade +
  weak-day long for the gap retest halves the 2020-26 drawdown but is no better per drawdown in the unseen 2011-19 period and is slower
  for 2024-25 starts.
- `research/preregistered/2026-11-27_hmm_regime_filter.md` (+ amendment 1) / `programs/hmm_regime_filter.py` → `out/hmm_regime_filter.txt`:
  the LSEG article's regime neither filters nor sides our trades; its own rule loses to buy and hold on NQ.
- Both were run directly at 12:56 ET on the founder's word ("run everything now"; CME early close 13:15 ET) — `research_run.sh` refuses
  weekdays 09:00-16:30 ET and was not used; `data/research_runs/runs.jsonl` carries the verdicts with that note. Collector: 0 dropped batches.
  The two one-shot timers set up for 16:32 / 16:34 ET were stopped. Ledger rows in research/README.md. No config changed.

## 2026-11-27 — Research: one-day pass (LucidPro) vs daily payouts (LucidDaily) for the fastest first payout — FAIL 0 of 6
`research/preregistered/2026-11-27_fastest_first_payout.md`, `research/programs/fastest_first_payout.py` → `out/fastest_first_payout.txt`
(+ `research/programs/inputs_calendar/fomc_days.txt` from the calendar table). The daily-payout plan is slower in every comparison: its
40 % rule sits in the evaluation, which the flags pass slowly. Ledger row in research/README.md. No config changed.

## 2026-11-27 — Research: two evaluations a day with no money limit — PASS 2 of 2 (upper bound)
`research/preregistered/2026-11-27_two_accounts_daily_budget.md`, `research/programs/two_accounts_daily_budget.py` →
`out/two_accounts_daily_budget.txt`. Buying a new Lucid Pro evaluation whenever a flag has no account to trade on (≤ 2 a day) nets a mean
+$12.4-12.7k over 12 months at list price (median +$4.6-5.2k, ~20 % of starts below zero), using 42-57 evaluations a year — the flags
cannot absorb $6,000 a month. Ledger row in research/README.md. No config changed.

## 2026-11-27 — Research: two evaluation accounts a day (four readings) — FAIL 0 of 6
`research/preregistered/2026-11-27_two_accounts_a_day.md`, `research/programs/two_accounts_a_day.py` → `out/two_accounts_a_day.txt`
(+ `out/sess_trail_5y/`: the five overnight windows' 0.5 R-trail trade lists 2021-11-26 → 2026-11-25). A second evaluation account
does not bring the first payout sooner in any reading; it earns 1.5-1.8× over 12 months for ~2× the evaluations and more losing starts.
Ledger row in research/README.md. Nothing changed in configs or on the dashboard.

## 2026-11-27 — Research: pass big, fund small (Lucid Pro 50K) — PASS 1 of 4; /flags account panel shows the plan
- `research/preregistered/2026-11-27_pass_big_fund_small.md`, `research/programs/pass_big_fund_small.py` → `out/pass_big_fund_small.txt`
  (run once through `scripts/research_run.sh`; ledger row in research/README.md). Evaluation on the NY flags at 2 NQ, funded on a small
  book, $300 budget, 1 tick of slippage: only "all four at 1 MNQ each" passes all five checks (61 % paid within 6 months at $50 an
  evaluation, 42 % at list price); the big-evaluation split beats an evaluation at funded size by 36-40 points in three of four books.
- Dashboard (`~/Desktop/bot/frontend/src/components/flags/AccountPanel.tsx`, front end only): a "Plan — pass big, fund small" line under
  the account tiles (text follows the account's stage) and two new size presets in the settings ("evaluation · pass big (2 NQ flags)",
  "funded · small (1 MNQ each)"). Existing presets and the saved account are unchanged. Type-check clean; read back from the live page.
- No executor config, rule or dry book changed.

## 2026-11-27 — flags_daily: a CME holiday / early close is a calendar halt, not a mismatch; go-live plan status audit
- `scripts/flags_daily.sh`: when the executor's own log shows `HALTED:CME holiday / early close` for the day, the arm is reported as
  `CALENDAR HALT … replay flags not taken: N (not a mismatch)` and no alert is raised. Why: on 2026-11-26 (Thanksgiving, 13:00 ET
  close) the three flag books halted entries by design, the replay (no calendar) took a 10:18 long, and the forward report turned RED
  on "flag entries differ from the replay". Re-run for 11-26: exit 0; `abk_forward_report.sh` → both accounts AMBER.
- `docs/golive_plan_2026-12.md`: "Status audit — 2026-11-27" — gate by gate, and the blocker that three executors cannot trade one
  account (account-wide instance lock + net reconciler) with the four ways forward. No rule or config changed.

## 2026-11-26 — Lean 4: the prop-account rules proved, and every simulator compared against them (founder: "how can we add lean programming to test all of our math" → "sure")
`research/lean/prop_rules/` (new; Lean 4.36 in `~/.elan`, 3.1 GB, installed today). Research checker only — never in the trading path.
- `PropRules.lean`: Lucid Pro 50K as one state machine in integer cents (evaluation → funded → payout / breach → new evaluation),
  numbers as read from Lucid's help centre 2026-11-19 and pasted by the founder today. PROVED for any list of days: the breach line
  never moves down, never passes start + $100 and a live account is always above it; an account closes exactly when the day ends at
  or below the line; every approved payout is ≥ $500, ≤ its cap, leaves the buffer untouched, meets the cycle minimum and the 40 %
  rule, resets the cycle and cannot itself breach; earned = balance + paid + balances left in closed stages, to the cent.
- `Main.lean` (`.lake/build/bin/oracle`) runs those rules over a day list; `cpp_oracle.cpp` chains `src/paper/payout_sim.hpp`
  (plan `lucid_pro_50k`) the same way; `compare.py` diffs Lean vs the Python chain behind today's Lucid numbers vs the C++ simulator
  on the two real 5-year day lists (`fixtures/`) + 30 seeded random / exact-edge lists (640k days, 9,770 events): 0 differences.
  Three deliberately wrong variants (41 % rule, wrong cap, breach line off by 1 cent) are each caught.
- Finding: `payout_sim.hpp` does not model the cycle's $500 minimum profit (its own comment) — over those inputs that changes 2 events.
- Run: `research/lean/prop_rules/check.sh` (~10 s; skips cleanly without Lean). Not wired into `make hermes`.
- Limits: rule logic only. It does not check the trade lists fed in, intraday breaches on open loss, Lucid's live-review pool after
  payout 5, or whether Lucid applies a rule the way it is written here.

## 2026-11-26 — Executor: one `[FEED-LAG]` line a minute (founder: "check the flags mismatch", "add the feed delay logging")
Why: 2026-11-25 09:49 ET the three dry flag books skipped the replay's first flag — `Signal SKIPPED — feed 17.7s behind (max 5.0s)` —
and took the next one a minute later (25,130.25 instead of 25,160.25; both lost). The stale-feed guard worked as designed;
`flags-daily.service` ends "failed" on any executor-vs-replay mismatch, which is what it showed. Cause of the delay not found in
the logs: the collector wrote every second (no gap, no dropped batch); a Postgres checkpoint 5 × the usual size ended at 09:49:13;
main disk 93 % full, swap full. First feed-delay skip in 11 flag signals of this book (2026-10-01 09:48 had one of 28 s).
- `src/execution/notification_router.hpp`: `notif::FeedLagMinute` (worst and latest tick delay since the last `take()`).
- `src/execution/executor_main.cpp` (pg feed only): every processed tick's delay vs the wall clock is tracked; at each minute
  change one line `[FEED-LAG] ET=HH:MM previous minute: worst X s, latest Y s over N ticks (entries skipped above Z s)`, with
  `— OVER THE LIMIT` when the worst exceeded `feed_max_lag_s`. No trading logic changed. The first one or two lines after a start
  show the warm-up catch-up (≈ 135 s) — expected.
- `tests/execution/test_orb_strategy.cpp`: `feed_lag_minute_tracks_worst_and_latest` (25/25).
- Built in `build-exp/` first, then `build/nq_executor` at 18:15 ET (after hours); `--check-config` OK. Dry books restarted on the
  new binary (all were `dry_run: true` and flat), four at a time; `flags_sess_asia` left on the old binary because its window was
  open — it gets the line at its next restart. Normal delay reads 0.1–0.5 s.
- Also on the ledger: backlog item 53, the 2-bar reversal after a big level — FAIL (`research/README.md`, 2026-11-26).

## 2026-11-26 — Research round: levels, time of day, the cloud macro plan, credit stress (founder: "I wanna test flags or pullbacks on levels" … "document everything")
Summary with every number: `docs/research_2026-11-26.md`. Ledger rows: `research/README.md` (seven new rows dated 2026-11-25 / 26).
No trading rule, config or running unit changed. Nothing in `build/` was rebuilt.
- Eight pre-registered runs through `scripts/research_run.sh` (pre-registrations in `research/preregistered/2026-11-25_*` and
  `2026-11-26_*`, programs in `research/programs/`, outputs in `research/programs/out/`): `flag_on_level` (0 of 11),
  `flag_on_level_all` (0 of 44), `flag_turn_after_fail` (FAIL), `cloud_plan_new_parts` (0 of 38), `macro_regimes_revalidate`
  (1 of 59: cascade after credit widened — not robust), `leads_confirm_es` (0 of 3), `credit_sizing` (0 of 4).
- `research/programs/wick_flag_replay.cpp`: research-only option `GATE_FILE=csv` (date, minute, side) — a signal is taken only on a
  listed day, after that minute, on that side; everything else is released as not executed. Unset = unchanged (ungated output
  byte-identical to `out/flags_abkcfg_trades_filled.csv`). Built as `build-exp/wick_flag_replay_gate`; `data/flags_forward/wick_flag_replay`
  is rebuilt by `scripts/flags_daily.sh` on its next run because the source is newer (same behaviour without the variable).
- Data: eight public FRED series downloaded to `data/regime/fred_20261126/` (DFII10, WALCL, WTREGEN, RRPONTSYD, BAA10Y, DGS10, DGS2,
  DTWEXBGS; plus BAMLH0A0HYM2, which FRED now serves for 3 years only). `fredgraph.csv` needs `&cosd=2009-01-01` from this box —
  the full-history request times out.
- Descriptive, not pre-registered: the deployed flag rule replayed one entry window at a time (edge 09:30–11:00, ≈ 0 from 11:30,
  negative after 13:30) — in the `flag_turn_after_fail` ledger row.
- Page: `research/programs/out/macro_trades_3d/` (`index.html` + `trades.json`, 6,914 trades × 7 macro readings) published as a
  private artifact, https://claude.ai/artifact/VcmAbS1DevS1sutf8mjwqw.
- Backlog: item 53 in `research/backlog_2026-11-22.md` (2-bar reversal after a BIG level; open, not pre-registered).

## 2026-11-25 — Main disk full: room made without deleting data, nightly disk-tidy

Founder: "make sure all of our data we optimize and make room on our pc" — "can we reduce their size?" — "test it and do it".
The main disk was at 100 % (1.8 GB free): the 02:40 Postgres dump and the 08:00 desk cycle both failed with "No space left".
After the work below it has 65 GB free.

- **Local dumps**: `scripts/local_backup.sh` keeps 1 dump on the main disk (was 3) and 7 on the second drive (was 14, `DEST_KEEP`);
  dumps are now ~11 GB each. The failed dump was re-run by hand and succeeded.
- **`scripts/log_rotate.sh`** (new): for each `data/logs/*.log` above 100 MB the part older than 3 days is compressed to
  `rithmic_archive/logs/` on the second drive, verified by sha256, then cut off the front of the live file in place
  (`fallocate --collapse-range`). Writers use append mode and are not restarted. Tested on a scratch log with a live
  appender (original bytes intact, no appended line lost); the first real run moved 10.2 GB from 26 logs.
- **`scripts/mbo_offload.sh`** (new): closed Bitstamp MBO day files move to `rithmic_archive/mbo/bitstamp/` on the second
  drive after a sha256 match; a symlink stays at the old path (88 days, 35 GB moved). Read them with `zstd -dc < file` — the
  zstd CLI refuses a symlink given as an argument.
- **Found, not fixed:** 58 of the 88 Bitstamp day files fail `zstd -t`. Each collector restart leaves a cut frame followed
  by a new one, so a plain `zstd -dc` stops at the first cut (ethusd 2026-11-14: 61 MB of ~8 GB). Every frame still decodes
  from its own magic number (`28 b5 2f fd`) up to the cut, so only the unflushed tail at each restart is missing. The files
  were like this before the move (sha256 equal). A reader of this archive must decode frame by frame.
- **`deploy/disk-tidy.{service,timer}`** (installed, 04:10 local nightly): runs both scripts, log `data/logs/disk_tidy.log`.
- **`scripts/pg_move_cold_tables.sh`** (new, NOT run — needs sudo): moves `mm_paper_quotes` (46 GB) and `paper_signals`
  (23 GB) with their indexes to a tablespace on the second drive; probe table first, 15 s lock timeout with retries,
  `--check`, `--back`. After it runs, those two tables depend on the second drive being mounted.
- Also: 48 logs untouched since 11-10 compressed to `rithmic_archive/logs_20261125/`; the uv download cache (11 GB) cleared;
  the dashboard front end runs as the transient user unit `dashboard-frontend-dev` (3 GB cap; does not survive a reboot).
- Database is 270 GB on the main disk: `ticks` 131 GB (35 GB heap + 96 GB indexes), `bbo` 51 GB. Not changed.

---

## 2026-11-24 — StarNet desk: standing search for a new filter or an uncorrelated strategy, and a daily review

Founder: "at starnet to keep doing tests until something is found" — "new filter" — "or uncorrelated strategy" — "and a daily review".
- `~/starnet-work/memory/DESK.md`: section "2026-11-24 FOUNDER DIRECTIVE" — the two targets, what FOUND means, this week's closed doors.
- `scripts/starnet/desk_cycle.sh`: each cycle publishes `research_data/FOUNDER_BOOK_DAILY.csv` (the working trades' daily $ per 1 MNQ
  through 2024-12-31 only — the holdout stays sealed; from `research/programs/out/founder_book_daily_insample.csv`) and every desk idea's
  `<id>.monthly.csv`, so the crew can measure overlap with the founder's book (closes the "no agent can measure overlap" gap in the briefs).
- StarNet job `REVIEW: daily search review for the founder (23:10)` (agent SABLE, Opus, id 567f4c22-…): writes `desk/<stamp>-REVIEW.md` every day.
- `scripts/starnet/desk_watch.sh check`: sends the review's "Today in short" block to Telegram once per file; alerts after 26 h without one.
Not changed: adapter caps (40 calls/h, 300/day, shared with the MM and Crispfolk jobs — the desk ran at 271/300 on 2026-11-24).

## 2026-11-24 — Gap retest dry twin: 45-minute path gate + 0.5 R trail (`leg_gap_or_retest_trail`)

Founder: "yes add the dry twin" after research/preregistered/2026-11-24_gor_trail_drawdown.md (T2 PASS, candidate).
- `src/execution/trend_strategy.hpp`: `gr_path_n` / `gr_path_min` (skip the retest, day spent, when the signed efficiency of the last
  N one-minute closes before the entry is ≤ the cut; < 10 closes = kept) and `gr_trail_r` (once the trade is k × R in favour the stop
  trails k × R behind the best price, ratcheted at each completed 1-minute bar after the signal bar; the target stays). Defaults off —
  every existing gap_or_retest config is unchanged.
- `src/execution/executor_main.cpp`: an armed gap-retest trail goes through `check_external_stop`; the bracket's target is checked
  beside it (that path has no target leg).
- `tests/execution/test_trend_strategy.cpp`: gate skip, gate pass, trail arming at +0.5 R, ratchet, never loosens, cleared on close.
- `config/leg_gap_or_retest_trail_config.json`: DRY RUN, 1 MNQ, the plain leg plus `gr_path_n 45`, `gr_path_min 0.14`, `gr_trail_r 0.5`.
  The plain `leg_gap_or_retest` keeps running beside it.
Known difference from the backtest: the backtest fills a trailed exit at the stop less 2 ticks even when the next bar opens beyond it.

## 2026-11-24 — Prop plan switched to Lucid Pro 50K in the scorecard and the forward report (founder: "ok so we choose lucid pro", "switch the dry books and report to lucid pro rules")
- `src/paper/payout_sim.hpp`: new plan `lucid_pro_50k` (eval $3,000 in one day, no consistency; $2,000 end-of-day trail locking at $50,100;
  $1,200 daily loss limit of the "DLL On" version, modelled soft — ASSUMED; payouts above a $2,100 buffer, caps $2,000 then $2,500, ≥ $500,
  best day ≤ 40 % of the cycle, 90/10). Not modelled: the cycle's own $500 minimum profit. `test_payout_sim` 41/41 (built in `build-exp/`).
- `scripts/prop_scorecard.sh`: every `lucid*` book is now scored against `lucid_pro_50k` (was `lucid_flex_50k`; `PROP_PLAN_<book>` overrides).
- `scripts/abk_forward_report.sh`: the Lucid account is reported as Lucid Pro 50K with the $1,200 daily limit counted on every day and a
  progress line (evaluation → funded → payouts under the Pro rules, closed P&L). The key `lucidflex` (units, DB labels, benchmark) is kept.
- `config/lucidflex_abk_*_config.json`: a `_note_plan` only — the loss limit is the same on Pro, no trading parameter changed, no restart.
  `docs/golive_plan_2026-12.md` names Lucid Pro. `build/` not rebuilt (the scorecard reads the header text; no executor uses the plan table).

## 2026-11-22 — Pre-registered test runner + backlog queue on the desk cycle; Markov day-type and backlog tests (founder: "build it", "do both, run all the open tests too")
- `scripts/research_run.sh <pre-registration name> [args]`: runs one pre-registered research program once (refuses weekdays 09:00–16:30 ET and a
  test that already has an output), records the program's own VERDICT line in `data/research_runs/runs.jsonl`.
- `scripts/starnet/desk_backlog.sh`, called by `desk_cycle.sh` every 4 h: runs what is listed in `research/backlog_queue.txt`, writes new verdicts to
  `~/starnet-work/desk/<stamp>-BACKLOG.md`, publishes `research_data/BACKLOG.md` (newest `research/backlog_*.md`) and `RESEARCH_RUNS.jsonl` to the crew.
  The crew cannot queue tests (read-only clone); a founder session does, with a pre-registration.
- StarNet STEER prompt: reads BACKLOG.md and the newest `*-BACKLOG.md`, and ends with a `## Founder queue` section (tests edge_lab cannot express).
  Job backup `~/.local/share/rithmic-desk/backups/cron-jobs-pre-backlog-20261122.json`.
- Research run today (all in research/README.md, mapping of the 52-item backlog in `research/backlog_2026-11-22.md`): day-type Markov chain FAIL as a
  predictor; backlog batch 1 and 2 ALL FAIL; raw order book at the 20+ box break 0 of 4 (`research/programs/box_break_mbo.cpp`, built outside `build/`).
- No engine code, config or live path changed.

## 2026-11-20 — StarNet NQ edge desk switched back on (founder: "go for this")
- StarNet jobs RESEARCHER, REGIMES, FLOWLAB, FLOWS, SKEPTIC, STEER, BRIEF and CURATOR re-enabled (off since 2026-10-26, "replaced by the MM desk"); `rithmic-research-sync.timer`
  enabled again (cycle every 4 h). MM-STEER / MM-BRIEF and the Crispfolk jobs untouched; adapter caps unchanged (40 calls/h, 300/day, shared).
  Job list before the change: `~/.local/share/rithmic-desk/backups/cron-jobs-pre-nq-resume-20261120.json`.
- `scripts/starnet/desk_cycle.sh` copies `research/README.md` to the clone's `research_data/FOUNDER_LEDGER.md` every cycle (the ledger is uncommitted, so the
  read-only clone could not see it); three lines appended to `~/starnet-work/memory/DESK.md` (read the ledger, what is traded by hand, the $5 cost bar).
- Off again: disable the eight jobs in StarNet → routines and `systemctl --user disable --now rithmic-research-sync.timer`.
- First cycle wrote NOTHING (36 calls): RESEARCHER and REGIMES lost their tools mid-run — the 2026-10-23 failure again. Cause found: claude-bridge denied 12 named
  CLI tools but CLI 2.1.329 registers 20 more (SendMessage, Cron*, RemoteTrigger, ToolSearch, …); the model switched to native calls and could not return to the
  harness tools (one run messaged another Claude session). Fix in `~/claude-bridge/claude_service.py`: `--tools ""` (CLI init event lists 0 tools); bridge
  restarted, `/complete` verified; logged in SHARED.md §5. Backup `~/.local/share/rithmic-desk/backups/claude_service.py.pre-20261120`. Uncommitted there.
- Second cause, found on the re-test (17 turns, 14 tool calls, still no file): `~/claude-bridge/openai_adapter.py` parsed tool calls with strict JSON, so a call
  whose `cmd` held raw newlines (a heredoc script) came back as prose and ended the run. Now `strict=False`; adapter restarted. Backup beside the other one.

## 2026-11-20 — Cascade pad on /flags; order book at the box break 0 of 6 (founder: "go for all")

- **Dashboard (bot repo, frontend only, no backend change):** `frontend/src/components/flags/GoBoard.tsx` gains `cascadeLive()` +
  `cascadePad()` and `frontend/src/app/flags/page.tsx` shows a third pad, "Strong-open cascade": the so_cascade_2r rule read from the
  page's own bars — 09:50 more than 0.25 × ATR14 from the 09:30 open, else 10:30 / 11:00 / 11:30 at 0.30 × ATR14; stop 0.25 × ATR14,
  target 2 R, flat 15:55, one trade; ATR14 = the 10:00 pad's 14-session mean range; size from the account's risk (1 MNQ minimum, the
  pad says when 1 MNQ risks more). States PRE-FLIGHT / NOT YET / LOOKING GOOD / GET READY / GO (3 minutes) / IN TRADE / WON-STOPPED-
  CLOSED / NO TRADE TODAY; chart chip + timeline pin; the account guard applies. Checked: tsc + eslint clean; the pad's signal, entry
  and exit equal an independent calculation on 119 of 120 recent sessions (the other differs by one tick of rounding); seen on the
  live page for 2026-11-20 (short 10:30, target 11:36). Display only — nothing places an order. No weak-day pad: the founder removed
  that leg from the /flags plan on 2026-11-19. The gap-retest account simulation was already run on 2026-11-19 (book_add_trades.py).
- **Research:** `research/programs/small_box_book.py` (pre-registered `research/preregistered/2026-11-20_small_box_book.md`) — top-of-book
  imbalance and aggressor share at the box break, 2023-03 → 2026-03: 0 of 6 reads pass.

## 2026-11-20 — Volume as an exit on the working legs: 0 of 27 (founder: "more tests with volume")

Research only. `research/programs/volume_exits.py` (pre-registered in `research/preregistered/2026-11-20_volume_exits.md`): take
profit on a volume spike with the trade, get out on a spike against it, get out when volume dries up — on nine edge_lab legs, exact
early exits, random-timing twins. None passes; taking profit on a spike is worse than a random early exit on every leg.

## 2026-11-20 — Volume going with the setup's direction on the working legs: 0 of 18 (founder: "volume patterns if it alligns with the set up")

Research only. `research/programs/volume_with_setup.py` (pre-registered in `research/preregistered/2026-11-20_volume_with_setup.md`):
share of the last 20 minutes' volume in minutes that closed the trade's way, on nine edge_lab legs. Volume is already with the trade
on 70-87 % of entries; neither "with" as a take rule nor "against" as a skip rule passes on any leg.

## 2026-11-20 — Quiet-then-loud volume pattern on every working strategy: 0 of 11 (founder: "test this for all working strategies with the volume")

Research only. `research/programs/volume_pattern_working.py` (pre-registered in `research/preregistered/2026-11-20_volume_pattern_working.md`)
reads the box-break volume pattern, clock-adjusted, on the existing trade lists of arm F flags, the 10:00 momentum trade, the cascades,
strong open, gap or retest, gap breakout, ORB best-of, the 5m flag and the two ES legs. The pattern lands on 1-4 entries a year per
strategy and is not better where it does; quiet-only and loud-only flip sign between periods. It stays a box-break read.

## 2026-11-20 — Small-box break: volume, validation, the box as a flag (founder: "or volume" → "validate those again … how its formed with the flag")

Research only, no engine or config change. `research/programs/small_box_volume.py` and `small_box_validate.py` (pre-registered in
`research/preregistered/2026-11-20_small_box_volume.md` and `2026-11-20_small_box_validate.md`; outputs in `research/programs/out/`).
- Volume at the break taken with the day: 3 of 6 cells passed; validation (clock placebo, excess-vs-clock dry-up, time-matched twin,
  ES at $5) keeps two — box volume dries up, then the break bar is ≥ 1.5 × the box mean: NQ 3-5-minute box +0.062 / +0.190 / +0.047 R,
  1-minute box +0.022 / +0.176 / +0.073 R; ES confirms on 2020-26. Margin over a random entry on the same day +0.03 … +0.05 R; long side only.
- The larger-box dry-up alone fails on ES. A loud break bar alone is not better.
- Box as a flag: 0 of 6 pass. A pole with the break is positive but rare and not above the twin; a pole against the break loses on NQ and ES.

## 2026-11-20 — Small boxes on 1-5 minute charts: three more tests, 0 of 8 pass (founder: "more tests")
- Research only, no engine change. `research/preregistered/2026-11-20_small_boxes.md` (written before the run), `research/programs/small_boxes.py` →
  `out/small_boxes.txt`; one row in `research/README.md`. Box break with the day's context is positive (M +0.05 / +0.11 / +0.10 R) but below a random minute
  with the same context (+0.12); failed breaks lose; stacked boxes are no better than unstacked breaks.

## 2026-11-20 — "Deep fair value play" (Daily Cammy video): tested, 0 of 8 pass
- Research only, no engine change. `research/preregistered/2026-11-20_deep_fair_value.md` (written before the run),
  `research/programs/deep_fair_value.py` → `out/deep_fair_value.txt`, transcript `research/programs/inputs_cammy/uTtyOlBMPfs.txt`; one row in `research/README.md`.
  Acceptance beyond the value area then a return to the edge / POC, traded with the shift: net R ≤ 0 in 2010-19 in every cell, no cell reaches t 2 on 2020-26,
  and the acceptance condition does not beat a plain level touch.
- Round 2, with context (gap side / straight path / VWAP side / all three; RTH): 1 of 16 pass — prior-profile edge with all three reads, +0.16 / +0.35 / +0.09 R,
  13-19 trades a year. The market-entry twin on the same reads is positive everywhere (+0.10 / +0.16 R, ~86 a year): the context carries it, not the level.
- Round 3, overlap with the 10:00 momentum trade: not a new trade. Without a 10:00 signal the prior-profile twin loses (−0.08 / −0.09 / −0.28 R) and the
  developing-profile twin fades to zero (+0.20 / +0.08 / +0.01 R, t 1.2).

## 2026-11-19 — Flags with a fast EMA: tested, not adopted (founder: "test flags alongside a fast ema")
- Research only, no engine change. `research/preregistered/2026-11-19_flag_fast_ema.md` (written before the run),
  `research/programs/flag_fast_ema.py` → `out/flag_fast_ema.txt`; one row in `research/README.md`.
- 5 filters (side of EMA 9, slope, EMA 9 vs 20, stretched, touch) and 3 exits (close across EMA 9 / EMA 20 / EMA 9 after +1 R)
  on the 3,068 arm F trades 2010-26: 0 of 8 pass. EMA exits double the win rate and remove the edge.
- Same day, 10:00 momentum entered on a pullback or scaled in (EMA 9 / 20, VWAP, VWAP ± 1 SD; `2026-11-19_m10_pullback_entry.md`,
  `m10_pullback_entry.py`): 0 of 12 pass — the market entry at 10:00 stays.
- Same day, the stop-placement follow-up at equal dollar risk (`2026-11-19_m10_stop_placement.md`, `m10_stop_placement.py`): 0 of 11 pass.
- Same day, VWAP ± SD bands per session (`2026-11-19_vwap_sd_sessions.md`, `vwap_sd_sessions.py`): 0 of 16 session cells pass; one lead (NY-open band walk since 2020);
  the bands do not filter flags or the 10:00 trade.
- Same day, parameter grids for a faster trigger (`2026-11-19_param_grid_faster_trigger.md`, `m10_grid.py` 720 cells, `flag_param_grid.py` 432 cells): both FAIL the
  walk-forward bar; today's flag rule stays; lead = 10:00 momentum with efficiency ratio ≥ 0.20 (~85 trades/yr, same or higher yearly R). No engine or page change.
- Same day, volume patterns (`volume_patterns_hand.py`, 0 of 12 pass) and round 2 (`hand_round2.py`, 0 of 8 pass): the 0.20 straightness lead is closed (marginal days
  earn ~0 since 2020); one minute of delay on the 10:00 entry costs ~0.1 R; no calendar or volume skip. No engine or page change.
- Same day, session seasonality (`session_seasonality.py`): session range is seasonal by weekday (all three sessions) and Asia by month; type mix and direction are not.
  Leads on the hand trades: Friday flags stronger, opex-week flags weak since 2020. No engine or page change.
- Same day, macro conditions on the two hand trades (`macro_hand.py`): 1 of 44 passes (flags when VIX closed above 3-month VIX, about +1.1 R vs +0.3 R); the VIX-fall
  day effect holds only since 2020; daily-trend filters do not help arm F. No engine or page change.
- Same day, the 'wick off the EMA / VWAP band' idea on the 10:00 trade (`m10_wick_grade.py`, `m10_wick_reentry.py`, `m10_wick_reentry_twin.py`): the A+ combination fails;
  later wick-off entries on signal days earn about +0.2 R but no more than a same-minute entry without the wick. No rule adopted.
- Same day, prop-account simulation of the two hand trades (`hand_prop_sim.py`, Lucid Pro 50K rules as recorded 2026-10-23, one eval a week): positive in every size cell and
  under a pessimistic open-loss bound; first payout median 80-110 sessions; 1 start in 4 unpaid after 12 months. Rules and account limits to re-verify before buying.
- Same day, trailing stops on the 10:00 trade (`m10_runner_trail.py`): 0 of 8 beat the entry-stop runner; flags trails were already closed. No change to the pad.
- Same day, dashboard only (bot repo, uncommitted): /flags gains "The plan" section (regime gauge, numbered confluences, buy + sell drawings, look-alikes, size hints),
  a macro note on the flags pad (`_macro` in ui/routers/wickflags.py), and the 10:00 pad / card / chart now use the day-scaled scale-out (1 R = 0.15 × the 14-session
  mean range, half off at +1 R, runner stop at entry, flat 15:54; micros for about $600 of risk) instead of the fixed 30 / 15.25 bracket. Server rule checked against
  hand_round2.py on shared days (0.49 / 0.50 / 4.94 R). Backend restart after the close loads it.
- Same day, prop plans without a best-day rule (`hand_prop_firms.py`): steadier than Lucid Pro only if a funded account may keep paying beyond 5 payouts —
  true for no Lucid plan (verified); unverified for Tradeify Select Flex / Elite Trader Funding.
- Same day, the 10:00 trade with a 20-40 pt stop and re-entries (`m10_tight_reentry.py`): 1 of 15 passes by a hair (40 pts, no re-entry); on prop accounts every tight-stop
  version earns less and pays in fewer months. The pad keeps the 0.15 ATR stop.
- Same day, day management grid on the flags (`day_martingale_grid.py`, 48 cells) and a search for the fastest first payout (168 settings on Lucid Pro): doubling is leverage,
  not edge; exit-at-breakeven is the worst lever; no sizing brings the first payout under ~5 months median or above 30 % within 3 months.
- Same day, faster-payout search: LucidDaily (no best-day rule, news restriction) and every sizing / management idea leave the first payout at 100-180 sessions;
  adding cascade + weak-day long to the book shortens it to ~106 sessions and cuts unpaid-after-a-year from 26 % to 9 %.
- Same day, validation pass before manual trading (README row 'VALIDATION OF THE HAND SETUP'): rules consistent across programs, server = research; found and fixed:
  the 10:00 pad would have fired on holidays / early closes (server `_calendar` now returns `short`; 10:00 stands aside, flags warn). Unseen hole data: flags +0.23 R (n 109).
- Same day, dashboard (bot repo, uncommitted) + `docs/hand_prop_plan_2026-11-19.md`: /flags gets **The account** panel (rules in `data/flags_forward/account.json`,
  every saved version in `account_log.jsonl`, state computed from the journal rows under the account's name; API `GET/POST /api/flags/account`): balance, max-loss level,
  daily limit, target, days left, the dollar risk the next flag / 10:00 trade may carry, one-click logging and closing of trades; both pads go red when the account says stop;
  the 10:00 trade's size follows the account's risk; a late-entry state on the 10:00 pad (10:03 after a wick off EMA 9 / 20); the plan section gains the seven-step
  mechanism and the account / prop plan. Lucid Pro rules re-read on support.lucidtrading.com the same day.
- Dashboard (bot repo, uncommitted): /flags chart draws EMA 9 / 20 and VWAP ± 1 / 2 SD on every session as a read only.

## 2026-11-18 — Forward reports follow the books that run; macro plan follow-up (founder: "ok lets continue")
- `scripts/flags_daily.sh`: arms list gains `abk_flags`, `lucidflex_abk_flags`, `etfeod_abk_flags` (the old `lucid50flex_flags*`
  arms stopped; the old band is not applied to the new books). `D0` (replay start date) is now set before the arm loop — with
  every arm skipped it was empty and the 1 NQ plan recorded 0 trades from 2026-11-06 to 11-17; those days were re-run
  (data/flags_forward/plan_1nq.csv).
- `abk-forward-report.timer` installed (user unit, weekdays 16:35 ET). First run: both launch accounts RED (blown once on closed P&L).
- `research/programs/forward_trade_tags.py`: two watch labels per day and trade (5-session rise > 3 %; above the 200-session
  average with prior VIX ≥ 20); run each evening from `scripts/abk_forward_report.sh`.
- Docs: `docs/macro_plan_2026-11-18.md` section 10 (status of each open item, cause of the bars_1m holes), research/README.md row.
- Research: `research/programs/lock_then_blown.py` (pre-registered) — a fresh launch account is blown within 6 sessions 31-53 % (Lucid) /
  11-36 % (ETF) of the time; "reduced book after the lock" FAILS on both; nothing changed in the launch configuration.
- `scripts/abk_forward_report.sh`: new verdict rule — RED only when the bots diverge from the research (a leg not active, the flag
  leg's entries / fills differ from the replay in today's flags_daily report, or the record is under the benchmark band); a blow-up
  on closed P&L is AMBER. Timer moved to 16:45 ET so it runs after flags-daily (16:40).
- `research/programs/flag_book_log.py` (pre-registered): the order book in the minute before every forward flag →
  data/flags_forward/book_log.csv, printed nightly by `scripts/flags_daily.sh`; one judgement at 100 flags.
- No executor, config or strategy code changed.

## [Unreleased] — 2026-11-11 session stories
- research: `session_stories.py` (a story for every NQ session 2010-26) and `ride40.py` (40-pt ride from 10:00), descriptions only.
- research: session-story tests T1-T4 (extreme-in hold, analog days, level order, one-sided morning) — 0/4 pass; ledger 1,101.
- research: `day_type_when_known.py` — how early each day type is known (description); ledger 1,102.
- research: distance-from-the-open tests A/B/C — A (10:00 momentum hold, ATR stop) MIXED: break-even cells pass as candidates; B, C fail; ledger 1,105.
- research: `session_categories.py` — day types per Asia / London / NY and night → NY transitions (description); ledger 1,106.
- research: false-discovery audit (fd_audit.py), 10:00 hold checks (hold_checks.py + edge_lab spec inputs_hold/hold_m1_1000.json — PASS), online day-type models (web_daytype.py); ledger 1,114.
- research: `book_clean.py` — book C (audit KEEP set) vs the 12-leg book (info); ledger 1,115.
- research: manage the 10:00 hold — edge_lab thesis exits FAIL, trail = same money steadier (fails by 0.14 pts), partial FAIL, add-at-+1R PASS by the letter (candidate); ledger 1,119.
- research: `hold_gates.py` — volatility, order-flow and weekday/event gates on the hold and book C: none pass; ledger 1,123.
- research: all-features meta on the hold (FAIL), Silver Bullet 2/day (FAIL), one-50K sizing and aggressive-eval payout sims (info); ledger 1,127.
- research: `more_tests_1112.py` + edge_lab hold_rty / hold_gc — vol-managed sizing small PASS, breadth / RTY / caps FAIL, gold not testable; ledger 1,132.
- research: `oi_depth_tests.py` — futures open interest and opening top-of-book depth: all fail; ledger 1,136.
- research: `bigger_picture.py` — year / quarter / month / week / day overview (description); ledger 1,137.
- dry legs: `leg_gap_or_retest` (NQ), `leg_es_gap_or_retest`, `leg_es_cascade` (MES on ES ticks) — 1 contract, latest walk-forward picks, `gr_skip_rollwin` on; gap retest entries match research 132/132 days 2025-26; units started 2026-11-11 18:37 ET. Book C now fully in dry run (+ abk_cascade = so_cascade, leg_cascade_noon, leg_gap_breakout, m10so_t1/hold).
- research CORRECTION: audit + book C re-run on hole-filled reports — cascades fall to WATCH; ledger 1,139.
- research: `reach_tests.py` (reach odds: R1 FAIL, R2 adaptive target candidate, R3 FAIL) and `asia_estimates.py` (Asia description); ledger 1,143.
- executor: `be_r` (break-even at be_r × the per-trade stop distance) is now live in OrderManager — no longer refused by --check-config; tests `be_r_moves_stop_at_r_multiple_of_trade_stop`, `be_r_zero_keeps_trail_be_trigger` (95/95). build/ rebuilt 2026-11-11 ~19:10 ET after the close; hermes-fast PASS.
- config: m10so_t1 → `tp_r 1.0` (first target 1R = 0.15 ATR), m10so_hold → `be_r 1.0` (edge_lab scaleout_atr PASS); both restarted.
- dashboard (bot/frontend): /flags/research gets a live "Reach odds" card (`components/flags/ReachOdds.tsx`: calibrated NY + Asia tables, prices at each distance, Asia range from the last 22 sessions) and FlagFindings carries the 2026-11-12 findings (scale-out, gap retest, reach odds, Asia, the new failures). tsc + eslint clean; checked in Chrome.
- dashboard: the reach-odds targets are drawn on the big chart of /flags/research (green above, red below, labelled distance · odds, odds ≥ 10 % only; "reach targets" toggle, on by default; price lines, so the chart scale is unchanged). `useReach` shared by the card and the chart. tsc + eslint clean; checked in Chrome (Asia, 19:16 ET). Fix the same night: "Object is disposed" on switching timeframe / session — the line cleanup ran after chart.remove() and repainted a disposed canvas; it now skips a removed chart (checked in Chrome: 3m → 1m → New York → 5m → Asia, 0 console errors).
- dashboard: /flags/research "Today's playbook — New York" (`components/flags/Playbook.tsx`): live cards for the gap retest, gap breakout, 10:00 momentum scale-out (with its three checks) and cascade (watch) + a pointer to arm F — window, what to look for, WAITING / WATCHING / SIGNAL / NOT TODAY / DONE, entry / stop / target from the research rules, walk-forward odds per setup (edge_lab, out_filled + scaleout_atr) and the reach odds of the target and stop from the signal minute; gap side, ATR, roll window, earnings / CPI banners (/api/wickflags), a next-event countdown; overnight sessions show "no tested entries". 2026-11-11 checked against the dry executors: gap retest and gap breakout LONG 10:45 @28,429.25 (executors 28,429.75), cascade LONG 11:00 @28,549.50 (same), 10:00 scale-out not today (efficiency 0.10). tsc + eslint clean, 0 console errors.
- dashboard: /flags/research overnight planner for Asia / Globex / London (`components/flags/Overnight.tsx`) in place of the NY playbook: expected Asia range (research HAR-style model, fit 2010-19, coefficients 0.259 / 0.079 / 0.354 / 0.325, intercept −0.303, 80 % band ×0.57-1.91 from 2020-26 errors) vs the range so far; closing side vs the 18:00 open with its known odds and the high / low "already in" odds by the hour (asia_estimates tables); Asia high / low and whether London has taken them, London / NY odds, the coin-flip first break, and the gap NY would open with at the current price. `useAsiaAvg` now also returns the last 22 Asia ranges. Checked in Chrome on Asia, Globex and London, 0 console errors.
- dashboard: /flags/research opens in a clean TRADE VIEW ("NQ trade desk", remembered per browser): session / date / live status, the NY playbook or the overnight planner, ONE chart with the playbook's entry / stop / target lines (`signalLines`, merged when two setups share a price) and the reach-odds lines, the reach-odds card, and "alert me on signals" (beep + desktop notification, Telegram if ticked, once per setup per day, not for signals already there on load). Flags, book, marks, features, findings and the small charts moved behind "Research tools →" (back with "← Trade view"). Playbook split into `usePlaybookPlan` + panel. tsc + eslint clean; Chrome: Asia, New York (2026-11-11 review: retest + breakout + cascade lines on the chart), both views, 0 console errors.
- config: `m10so_t1` + `m10so_hold` (DRY RUN, 1 MNQ each) — the 10:00 momentum scale-out: trend `path_dir`, `pd_source mom`, `pd_min_eff 0` (= m10_validate.side()), stop 0.15 ATR; t1 takes `tp_points 15.25`, hold moves its stop to entry at +15.25 (`trail_be_trigger`, `trail_be_offset 0`) and holds to 15:55. Entries match the research rule on 80/82 days 2025-26 (the 2 misses are holiday sessions). Units `nq-executor-local@m10so_{t1,hold}` started 2026-11-11 17:19 ET.

## 2026-11-11 — The 7 missing legs of the 12-leg mix, built as dry runs (founder: "build the 7 missing legs")
- `src/execution/trend_strategy.hpp`: three new trend modes on tf_min 1 (own 5-minute bars on the 09:30 grid):
  `gap_breakout` (gb_*; a 5-minute close beyond every earlier RTH high/low on the gap side, research/ideas/gap_breakout.json),
  `bdh` (bdh_*; a 1-minute close beyond the 15-minute opening range on the gap side, stop at the range's far side, bdh_opt.json),
  `mom_pullback` (mpb_*; 30-minute 1m efficiency + price beyond VWAP and the open, a 5-minute dip to VWAP that closes back beyond,
  mom_scan_3_pb.json; VWAP = the research's typical price × volume of the RTH bars). 9 unit tests in tests/execution/test_trend_strategy.cpp.
- Configs (all `dry_run: true`, 1 MNQ, own labels): config/leg_{strong_open,cascade_noon,gap_breakout,bdh,flag5,mom_pullback,fear300}_config.json
  (+ .env.leg_* = the Postgres feed like the other dry legs). strong_open / cascade_noon use opening_drive, flag5 the existing flag5 mode,
  fear300 the hold mode with a $300 target (15.25 pts) and 45.75-pt stop. Settings = each spec's latest walk-forward pick (refresh monthly).
- Parity (research/programs/out/legs_parity_2026-11-11.txt, 2023-25 on the hole-filled cache): entries match the research on the same
  day, side and minute ±1 for 99-100 % of trades on all six edge_lab legs; fear300 46/48 days (the 2 differences sit at holidays).
- `research/programs/multi_replay.cpp`: each synthetic print now carries a quarter of the bar's volume (was size 1, which made every VWAP
  in the replay an UNWEIGHTED average — the cause of the first 88 % mom_pullback parity; scripts/multi_parity.sh uses this tool).
- build/ is rebuilt and the 7 units started by a job that waits for 16:10 ET (no RTH rebuilds); it aborts if any test or check fails.

## 2026-11-11 — More tests: RTY third market, tiny 1:1 flag scalps, high-win-rate forms (founder: "more tests")
- RTY check (preregistered/2026-11-11_rty_third_market.md): 0/9 book setups confirm on RTY 2018-26, 7 keep the sign.
  Scratch cache only (data/edge_lab/cache untouched); edge_lab caches are ET wall-clock epochs — a UTC cache silently shifts every
  session by 4-5 h (my first run; discarded).
- 1m all-flags 1:1 scalp, 1-5 pt brackets (preregistered/2026-11-11_flag_scalp_tiny_1to1.md): NQ NY/Asia/London on MBO ticks and ES
  on 1m-bar bounds — 0/30, the break carries ≈ 0 pts before cost. New research/programs/flag_scalp_score.py, flag_scalp_barsim.py.
- High win rate (preregistered/2026-11-11_high_winrate.md): +5 target with stops 5-40 on flag breaks 0/18 (win % = coin geometry,
  negative at ideal fills); small-target / wide-stop forms of 5 setups → one candidate, the 10:00 momentum scalp at 3× stop
  (83 % WR, t 2.16). New research/programs/high_winrate_A_score.py, inputs_high_winrate_B/.
- All flags on the 10:00 momentum-scalp side, 10:00-11:00, scalp exits + daily win/loss stops (preregistered/2026-11-11_allflags_momentum_scalp.md,
  new research/programs/allflags_mscalp.py): 0/36, the flags add nothing over random same-side entries. 10:00 scalp holdout (2025-26) looked
  at on the founder's request: 2025 strong, 2026 flat/negative (docs/m10_scalp_2025_26.md).
- 10:00 momentum, 1 NQ, take $300-400 then stop (preregistered/2026-11-11_m10_daily_target.md, research/programs/m10_daily_target.py):
  entry at 10:00 PASSES 8/8 in 2020-26 (77-87 % winning days at 30-60 pt stops), flag entry 0/8; 2026 flat — forward test first.
- Validation battery of that plan (preregistered/2026-11-11_m10_validate.md, research/programs/m10_validate.py): $300 / 30-pt VALIDATED
  (ticks 0.98 of bars, walk-forward t 3.6, 13/17 years +); fails neighbours (10:05 entry ≈ 0) and other markets; 45-pt stop not validated.
- Human-randomness simulation of the plan (preregistered/2026-11-11_m10_human_noise.md, research/programs/m10_human_noise.py): all habits
  together +$610/yr (26 % of versions lose), contained +$1,629/yr; stop by feel harmless, late / worse entry and early exits cost most.
- Every-day book with daily $ stops (preregistered/2026-11-11_daily_book_win_days.md, research/programs/daily_book_win_days.py): 0/20 —
  ~80 % of sessions traded but only 45-52 % green days; worst day −$21k at 1 NQ.
- 11 macro day setups with a green-day bracket (preregistered/2026-11-11_macro_win_days.md, research/ideas/mac_*.json): 0/11.
- Monthly direction → one trade a day ± stop-and-reverse (preregistered/2026-11-11_monthly_direction_daily.md,
  research/programs/monthly_direction_daily.py): 0/24; down-month shorts lose.
- 12 macro day holds on 1 MNQ (preregistered/2026-11-11_macro_day_holds.md, research/ideas/mhold_*.json): 0/12.
- "$100-500 and done" book (preregistered/2026-11-11_daily_target_book.md, research/programs/daily_target_book.py): 10:00 good, weak-day ×
  VIX candidate, gap ORB / retest nothing with $ targets, book $500/3× candidate.
- Path to $300 a day (preregistered/2026-11-11_path_to_300.md, research/programs/path_to_300.py): 12 legs in parallel, ~3-4 NQ total =
  $300/day 2020-24 (DD $23-25k), $68-222/day 2025-26.
- Eval + first payout in a month (preregistered/2026-11-11_payout_in_a_month.md, research/programs/payout_in_a_month.py): best 1-9 %
  within 20 sessions, 22-45 % within 40, across 6 firms' rules.
- Leg improvements (preregistered/2026-11-11_leg_improvements.md, research/programs/leg_improvements.py): strategy on/off FAIL, no-gap
  filter helps both cascades (candidate), opening print 0/8, no hour cut.
- Web ideas round 4 (preregistered/2026-11-11_web_ideas_4.md, research/programs/web_ideas_4.py): 0 passes.
- Open candidates (preregistered/2026-11-11_candidates_test.md): wider fear-day trigger FAIL (keep the rule), no-gap cascade filter FAIL.
- Account size sim (preregistered/2026-11-11_account_size_sim.md, research/programs/account_size_sim.py): 150K ≈ 2× the cash of 50K per
  account; $300/day ≈ 5.5 × 150K or 12 × 50K.
- Logged: research/README.md rows, docs/all_tests_2026-11-11.md (20 rows, counts 1,095).
- Dashboard (bot repo, not committed): /flags gains a **10:00 momentum card** (founder: "add the 10:00 card on the flags page") —
  `ui/routers/wickflags.py` `_m10_day` / `_m10_history` (the validated rule, same code path as research/programs/m10_validate.py: 32/32
  recent days identical side and $), `frontend/src/components/flags/M10Card.tsx` (live read 09:30-09:59, SIGNAL / NO TRADE at 10:00 with the
  bracket, in-trade / target / stop, last 30 sessions as the forward record, guardrails) + a beep / Telegram alert on the signal and the
  result; section nav "10:00". Fail-open (any error → the card is hidden). `dashboard-api-local` restarted 08:46 ET to load it.
- Dashboard (bot repo, not committed), founder "make everything live and dynamic": /flags now uses the tick stream (WS /ws/market, as
  /flags/research): the in-progress 1-minute candle is merged into the chart (UTC → New-York wall clock shift), a ● LIVE · price · tick-age
  pill in the header, data refresh 30 → 15 s, a 1-second clock while live, and on the 10:00 card a countdown to 10:00, the live price at
  the signal and live P&L in the trade. Fail-open: no stream → the polled bars as before. Checked in the browser 10:47 ET: price and last
  tick moving, chart canvas updating, no console errors. Nothing on paper or live changed.

## 2026-11-11 — NQ options open-interest test run: 0/5 (founder: "test all")
- `research/programs/nq_options_extract.py` wrote 198 months of day-option rows to the second drive (`databento_20261110/opt_daily/`);
  `research/programs/nq_options_oi.py` ran the pre-registered cells → `research/programs/out/nq_options_oi.txt`. Walls, dealer gamma
  (volatility, first-hour, last-half-hour) and put positioning all FAIL; G3 passes in FIT alone (t 3.05) and fails out of sample.
- Fix: P2 description used `s.skew` (pandas' method, not the column) and crashed — now `s["skew"]`. No rule changed.
- Data limit found: from 2016 the NQ.OPT parent has only quarterly expiries, so 2017-26 has option data on 37 % of sessions.
- Logged: research/README.md row, pre-registration result note, docs/all_tests_2026-11-11.md.

## 2026-11-11 — Expected-range forecast on /flags (founder: "can we add this on the flags page. 9day vix")
- `scripts/vix_fetch.sh` now also keeps `data/regime/VIX9D_History.csv` (Cboe 9-day VIX; seeded by hand today).
- Dashboard (bot repo, not committed): `ui/routers/wickflags.py` `_range_forecast` adds `context.range_fc` to `/api/wickflags` —
  log(RTH range / open) on the last 1 / 5 / 22 sessions' ranges + log VIX9D (prior close), refit on every session before the day
  (reads `session_stats`, cached 30 min per day, fail-open: no file / no data → the panel is hidden); `frontend/src/components/flags/RangeForecast.tsx`
  shows the forecast, its 50 % and 80 % bands, and today's range so far against them. `dashboard-api-local` restarted 00:40 EET.
- /flags and /flags/research layout pass (founder: "optimize both ui … user friendly … magic touch to flow of the sequences"; bot repo, not
  committed): `components/flags/FlowRail.tsx` (the day as a six-step rail: ticks, the current step pulsing and filling, a countdown to
  the next event, stand-aside and review modes), `SectionNav.tsx` (sticky jump bar), a "today at a glance" row in the verdict card, colour
  chip legends, long explanations folded into details; research page: grouped toolbar, legend chips, side column sticky with its own
  scroll and jump chips (removes the empty area under the charts). Display only — no rule, alert or data path changed.
- /flags second pass (founder: "update http://localhost:3000/flags", after the discretionary / Globex-Asia discussion): new
  `components/flags/HandRules.tsx` ("Trading it by hand": side → enter on the break early → stop → bracket hands off → stop for the day,
  filled with the day's gap and ORB 15 prices, the tested-and-lost list, and why); `SessionFlags.tsx` gains each window's dry-book forward
  record (trades / 40, net, $/trade vs tested) from `/api/wickflags/sessions` `windows[].forward` (bot `_sess_forward`, live_trades
  `flags_sess_*_dry`), three plain confirmation checks per window (2020-26 years, 2010-19, ES) and a fold-out of what the research says
  about the overnight sessions (no tested side; fixed-target flags lose; only NY 08:30 confirmed on 2010-19 and ES; the 18:00 weakness
  hold is the overnight trade with evidence). Display only. `dashboard-api-local` restarted 18:56 ET.
- Research: `research/preregistered/2026-11-11_implied_vol_forecast.md` (+ addendum), `programs/implied_vol_forecast.py`,
  `programs/range_forecast_check.py`. Judge 2019-26: mean absolute error 74.6 pts vs 83.5 for ATR14 (t 5.2); bands hold 51 % / 81 %.
  A range forecast only — not direction, not a sizing rule.

## 2026-11-10 — Executor safety fixes ahead of the multi-leg book (founder: "add a new one and fix all"; design docs/multileg_executor_design.md)
Source only, built and tested in build-exp (all execution suites green: order_manager 93/93, lifecycle, incident_replay,
trade_end_invariant, risk_manager, executor_guards, trend, orb, mtf, paper/bracket brokers, parity). `build/` is NOT rebuilt —
the running executors keep the old binary until a rebuild outside RTH + restart.
- **Instance lock keyed on the broker account** (`OrbDB::set_lock_account`, `lock_scope`): the "account-wide" lock was keyed on
  the account LABEL, so two labels on one Rithmic account (tradeify + tradeify_handoff; every lucidflex/etfeod/abk config) were not
  mutually excluded and their reconcilers could unwind each other. Live executors now lock `acct:<account_id>`; dry runs still
  take no lock.
- **Fresh start defers snapshot cancels** until the tid=451 position snapshot (was: only a reconnect with a carried position).
  A crash with an open trade no longer restarts by cancelling its protective stop before the position is known.
- **`net_qty_consistent` accepts a partially filled stop/exit** (held − filled-so-far … held) instead of reading it as a mismatch
  that the reconciler unwinds after the grace period.
- **Stray-fill unwinds send the filled quantity** (`unwind_qty_for`: the increment of the cumulative fill, capped at the book's
  largest size; a repeated notification sends nothing) instead of `cfg_.qty`. Covers the EOD-cancel race, stale-stop and
  cancelled-stop unwinds. Tests `net_consistent_with_partial_stop_fill`, `stale_stop_unwind_uses_filled_qty`.
- Still open (documented, not changed): every lucidflex/etfeod/abk dry config points at the Tradeify account RTG25785042011 with
  Tradeify's order prefix — per-firm credentials + account ids are required before any of them goes live.

---

## 2026-11-09 — Flag rule in every session window with a 0.5 R trail: engine keys, executor path, 7 dry books (founder: "build the dry run books after the close")
- `TrendStrategy` wick_flag: `wf_sess_start` (HHMM ET, may be an evening time, the session may run past midnight) + `wf_sess_len`
  (minutes) make the flag rule's own session — open, high-low, VWAP and `wf_from`/`wf_to` count from it. Defaults 930 / 390 = the NY
  session; arm F's 2010-26 replay is byte-identical. `wf_trail_r` > 0: no target, the stop ratchets at every completed 1-minute bar to
  the best high/low since the entry − k × the initial risk (never loosens); read through `wf_trail_stop()`.
- `nq_executor`: a trend book with `wf_trail_r` routes its stop through `OrderManager::check_external_stop` (the mtf_scalper path); no
  trail value (e.g. a restart with a position open) → the normal bracket. The MD-silence and pg-feed watchdogs' active window now wraps
  midnight (an 18:00 → 00:24 book was never "active" before).
- `research/programs/wick_flag_replay.cpp`: `SESS_START`/`SESS_LEN` (relabel a window to 09:30, the prior NY close kept), `TRAIL_R`/
  `TRAIL_ARM`/`TRAIL_NOTGT`, and a config's `wf_trail_r` runs the same trail. The midday / last-hour book configs replay trade-for-trade
  equal to the research runs.
- 7 DRY-RUN books `config/flags_sess_{asia,china,london,pre,0830,midday,last}_config.json` (1 NQ, $5 a round turn, both sides, ≤ 2 a
  window, labels `flags_sess_*_dry`), started after the close by the one-shot `flags-sess-deploy.timer` (16:10 ET) →
  `scripts/flags_sess_deploy.sh` (refuses in RTH / with NO_DEPLOY; rebuilds build/, runs the test list, check-config, starts the units,
  restarts the dashboard backend, grid-notify). Research: preregistered/2026-11-09_flag_sessions*.md (positive 2020-26 at $5; 2010-19
  and ES confirm only 08:30). Tests: 9 new checks in test_trend_strategy (session start, the 09:30 default ignoring 03:00 bars, trail
  arithmetic, never loosens, cleared on close).
- Dashboard (bot repo): `/api/wickflags/sessions` + the /flags "Other sessions" panel (replay of each window + the dry book's own fills).

## 2026-11-09 — CPI mornings skipped on the plan's dry arms; arm F target 2.0 × pole (founder: "fix and test and make more research")
- `TrendStrategy::wf_skip_news` takes a comma-separated list of files (each read on its own; an unreadable one is logged and skipped, the
  rest still apply; change detection per file). New `config/skip_days/cpi.txt` (203 BLS CPI release mornings 2010 → 2027-01-13, next
  2026-11-10 08:30 ET). arm F (`lucid50flex_flags_wide`) and both ORB arms now read `…megacap_earnings_edgar.txt,config/skip_days/cpi.txt`
  — the flag plan said "skip CPI" but the arm only skipped earnings. Replay: CPI-day flags 140 → 0, 2020-26 +$16.8k → +$17.6k/yr on 1 NQ,
  DD $12.8k → $11.2k. Tests +3 (second file applies, first file missing, no release → trades).
- wick_flag entries log the move since the open in ATR (STRONG ≥ 0.26 / mid / weak) — information for the forward record, no rule.
- arm F `wf_tgt_k` 1.25 → 2.0 (research/preregistered/2026-11-09_flag_quality_round2.md: walk-forward picked 2.0 every year 2016-26,
  more $ in all three periods, same drawdown). Changed before the arm's first trade. The dashboard /flags page (bot repo) still replays 1.25.
- Restarted dry units: lucid50flex_flags_wide, lucid50flex_orb15, lucid50flex_orb5 (build/ rebuilt Sunday 18:36 ET, outside RTH).

## 2026-11-09 — ORB 15 leg B built as tested + dry arm (founder: "orb we try daily" → the three tests → "yes sure" to the build)
- `TrendStrategy` range_break: `rb_touch` (enter on the first tick 1 tick past the completed range — the research's stop order; armed the
  moment the last range minute closes, so 09:45 entries happen in the 09:45 minute), `rb_stop_mid` (stop 1 tick past the range midpoint
  as an absolute price via the wick_flag absolute bracket; ≤ 1-tick risk = no trade), `rb_gap_first` (a first break against the gap or
  on a zero gap ends the day); `wf_skip_news` now also applies to range_break. Close-entry configs unchanged (lucid_orb15gap tests pass).
- `config/lucid50flex_orb15_config.json` + `.env.lucid50flex_orb15`, dry unit `nq-executor-local@lucid50flex_orb15` (1 MNQ, one a day,
  09:30-09:44 range = `rb_from 930, rb_to 945` — rb_to is EXCLUSIVE in range_break, entries to 11:30, flat 15:55, earnings skip), and the
  5-minute sibling `config/lucid50flex_orb5_config.json` / `nq-executor-local@lucid50flex_orb5` (`rb_to 935`; founder "add both").
  Started 2026-11-08 17:36 / 17:42 ET, restarted 17:50 ET after the arming fix (the first build armed on the bar AT rb_to, so the last
  range minute was left out). The "first trade owns the day" lock with arm F is NOT built — the dry arms run independently.
  NOTE: the older `config/lucid_orb15gap_config.json` (close entry, not running) has `rb_to 944` = a 09:30-09:43 range despite its comment.
- Parity (after the fix): research/programs/multi_replay.cpp on the edge_lab cache with every 0.25 step of each bar's path. ORB 15:
  same trade, minute, direction and stop on 1,671 of 1,672 shared days; R/trade +0.194 / +0.209 / +0.066 vs research +0.203 / +0.223 /
  +0.067 (2010-19 / 2020-26 / 2025-26). ORB 5: same trades on all 1,609 shared days; R +0.166 / +0.183 / +0.027 vs research +0.117 /
  +0.114 / −0.059 — the gap is the same-bar break-and-stop case (research counts it a loss, the o→h→l→c path does not); quote the research.
- test_trend_strategy +8 checks (touch entry in the 09:45 minute, midpoint stop, first break against the gap, zero gap, short side, 11:30 cut).
- Research: preregistered/2026-11-09_orb_daily_tests.md (T1 split-size ORB FAIL, T2 no tiny-gap skip, T3 so_cascade fills idle days),
  2026-11-09_cammy_wide_stop.md (0 of 12), programs/orb_daily_tests.py, cammy_wide.py; research/README.md rows.

## 2026-11-08 — research: volume-profile levels and the Cammy Capital method (no live change)
- PD value-area failed auction, engulfing at key areas / VWAP bands, PD POC magnet, level-to-level pullbacks (plain, narrow HVN, wide HVN),
  Cammy Capital's stacked-profile method and its 576-cell walk-forward grid: every cell fails after cost. Programs pd_va_failed_auction.py,
  engulf_key_area.py, pd_poc.py, level_to_level.py, cammy_vp.py, cammy_grid.py; pre-registrations 2026-11-08_*; rows in research/README.md.

## 2026-11-08 — the flag plan: docs/flags_plan_2026-11-08.md (founder: "full overview the full plan")
- Supersedes the flag parts of plan_2026-11-05.md: leg A = arm F (wide 1m gap-side flags, ≤ 2 a day, skip earnings + CPI), leg B = ORB 15
  on the gap side (stop at the range midpoint, hold to 15:55 — research orb_new.py, +0.20 / +0.22 R, 15 of 17 years), ONE account with the
  first trade of the day owning it (orb_then_flags.py: +$23k/yr on 1 NQ 2020-26), the momentum-since-open read. Not built: an ORB-15
  engine mode + dry arm, the cross-instance account lock, the end-of-day drawdown guard. The dashboard /flags page (bot repo) shows the
  plan as a live rail + ticket (ORB leg, CPI skip from the Postgres `calendar` table — CPI dates end 2026-10-14, refresh it) and a
  shared "what the research says" panel, also on /flags/research.

## 2026-11-08 — arm F: the WIDE 1m gap-side flag (founder: "everything that is at least 0.25 R we keep")
- `config/lucid50flex_flags_wide_config.json` + `.env.lucid50flex_flags_wide` + dry user unit `nq-executor-local@lucid50flex_flags_wide`:
  arm E's rules (gap side, 1.25 × pole, earnings skip, $130 risk, green stop, ≤ 5) on the 1m chart only, 09:30-11:30 ET, with
  `wf_straight 0`, `wf_pole_x 3`, `wf_wick 0.3`, `wf_pull_lo/hi 0.05/0.70`, `wf_flag_range 1.0` — the most flags (224/yr, half of all
  days) that keep ≥ +0.25 R a flag in 2010-19 and 2020-26 (research/README.md, WIDE row). Dry only.
- The dashboard /flags page (bot repo) now replays arm F as the strategy; arm E stays as the strict comparison.

## 2026-11-08 — tick-bar flag ladder: MBO grid + forward paper test (founder: "test flags on the tick level" → "grid the tick" → "full ticks to 5m")
- `src/paper/tick_flag_engine.hpp`: tick-bar / time-bar flag engine (pole / 2-bar pullback / session-trend filter / stop entry,
  running flag-low stop, measured-move or R target, flat 15:55 / 09:25), shared by the MBO grid and the paper tool — the grid's
  output is byte-identical before and after the extraction.
- `build/tick_flag_paper` (CMake target, `src/paper/tick_flag_paper.cpp`): runs every ladder cell (300–8000 prints, ×1.25 for the
  collector's finer prints, plus 1/2/3/5-min bars) on the collector's Postgres NQ ticks. `--replay FROM TO` or `--live` (warm-up
  from the session's 18:00, then a 1 s poll with a 2 s settle); trades → `data/tick_flags/trades.csv` (deduped, so restarts never
  double-write), `status.json` each poll. Paper only — no Rithmic session, no orders. User unit `deploy/tick-flag-paper-local.service`
  installed and running. Report: `research/programs/tick_flag_forward.py [live|replay]`.
- Research (no live change): `research/programs/flag1m_tick.cpp`, `flag_tick.cpp`, `flag_tick_grid.cpp` (+ score/control scripts),
  pre-regs `research/preregistered/2026-11-08_flag_1m_tick.md`, `2026-11-08_flag_tick_grid.md`; `flag_1m_select.cpp` gains an
  optional `FLAG1M_EXPORT` trade export (stdout unchanged). Results in research/README.md.

## 2026-11-05 — mm_paper --live-replica: paper accounts with the live account's rules (founder: "as much as real life")
- `hl::Params::live_exits` / `exit_min_rest_ms` (the live engine's quote(): a closing side ignores the gates and pulls, is
  sized to the position, moves only when behind its target and rested); `hl::VolumeQuota::free_only` + `rearm_every_ms`
  (live quota_free_gap_s + deadman_rearm_s); `Simulator::apply_funding`, `Result::funding`.
- `mmpaper::Config` quota_free_only / quota_free_gap_ms / deadman_rearm_ms / funding / total_stop_usd; `Portfolio::funding`
  (Lighter market_stats: each hourly settlement once, to the position held), total stop (sticky, survives the day roll).
- `mm_paper --live-replica [--quota-free-gap-ms 16000] [--deadman-rearm-ms 100000]`, `--taker-fee-bps`, `--total-stop`;
  subscribes `market_stats/`; status gains live_replica / market_stats_msgs / funding_total_usd / total_stopped /
  volume_quota.deadman_rearms; `mm_paper_daily` gains `funding` and `fees` (ADD COLUMN IF NOT EXISTS, default 0).
- `scripts/mm_replica.sh` + `deploy/mm-replica@.service` (installed: 4 variants × TIA ZRO SPX BCH GRAM = 20 accounts);
  `scripts/mm_replica_report.sh` (nightly from mm_gates.sh → data/mm_gates/replica/). Rule and numbers:
  docs/market_making_plan.md §8 2026-11-05. paper_p44_join0 / wide15 stopped and disabled.
- Tests: test_hl_mm 63/63 (+4: live exits through the gates, exit moves only behind + rested, free-only quota with
  re-arms, funding to cash), test_lighter 38/38 (+2: funding once per settlement, total stop survives the day);
  test_mm_live 80/80, test_mm_lab 34/34, test_venues 14/14, test_funding_lab 7/7 unchanged.



## 2026-11-08 — research: trail the previous candle, three new versions (founder: "check trail of previous candle on the flags")
- research: order-flow early exit after the flag's fill (2026-11-08_flag_flow_exit.md; mbo_flag_flowexit.cpp + flag_flow_exit_score.py →
  out/flag_flow_exit/; MBO 2023-03 → 2026-03, 301 trades): flow < 0.45, top-of-book imbalance < −0.2, losing-at-W, each at 30 / 60 s —
  0 of 6 pass; every early exit loses (weak-looking starts still earn when held); the book rule never triggers.
- 2026-11-08_flag_trail_variants.md, flag_trail_variants.py; wick_flag_replay.cpp TRAIL_FROM=entry / TRAIL_BAR=1m / TGT_TRAIL=1 (default and
  old `trail` outputs byte-identical): trail from entry, previous 1-minute bar, measured move then trail — all FAIL; the split stays the best exit.

## 2026-11-07 — Plan 1 NQ: gap-side flags at one NQ, six exits compared forward (founder: "1 NQ trail or be or scale grids")
- research: flag battery 12, the details (2026-11-07_flag_battery12.md, flag_battery12.py; wick_flag_replay.cpp STOP_BUF / ADD_TIGHT /
  TGT_THRU, old outputs byte-identical): stop buffer, break speed, constant-risk pyramid, 10-minute chart — all FAIL; target needs 1 tick
  through → no change (fill realism holds). plan 1 NQ: ladder + add-on added to the nightly comparison.
- research: today's gap-side wick flags on BTC / ETH (2026-11-07_crypto_wick_flags.md, crypto_wick_flags.py; bars_1m 2020-26 through the
  strategy's own code, "gap" = the overnight move to 09:30 ET): FAIL — BTC negative even at zero fee, ETH +0.11 R not significant;
  stops are 0.14-0.21 % of price so cost decides; weekends lose.
- research (2026-11-07_flag_ladder_addon.md; wick_flag_replay.cpp LADDER= and ADD=/ADD_AT=, default + split outputs byte-identical,
  LADDER=1,1.5 = split exactly): target ladders FAIL (quarters 1/1.25/1.5/2 +0.04 / +0.03 R vs split, p 0.020 > 0.017); add-on after
  +0.5 R PASSES at trade level (+0.19 / +0.15 R per session) but FAILS on the accounts, also at equal starting risk ($65 + $65).
- docs/plan_1nq_2026-11-07.md. config/lucid50flex_flags_1nq_config.json (+ .env, pg feed): arm D at 1 NQ, DRY, unit started 2026-11-07.
- scripts/flags_daily.sh: arm added to ARMS (parity line); new "1 NQ plan" section replays the day at 1 NQ with measured move, break-even
  1 R, trail, split 1 × / 1.5 ×, scale-out 0.5 R + BE trail, 3-level grid → data/flags_forward/plan_1nq.csv (backfilled 11-05 / 11-06).
- Decision rule pre-registered in the plan: no change before 40 forward flags; backtest already favours only the split.

## 2026-11-06 — research: the full MBO book at the gap-side wick-flag break — nothing separates winners from losers
- research: shorts handled differently by size (2026-11-06_short_handling.md, short_handling.py): FAIL — flags' smaller shorts do not
  help the lineup; the cascade's shorts were its better side in 2023-26 (+$42 vs −$1 per trade); longs-only cuts blow-outs only by
  trading less and halves payouts.
- research: grid entries on every strategy (2026-11-06_grid_everything.md, grid_everything.py; limits 0.25 / 0.5 R better, fill by
  MAE): FAIL on cascade, the 10:00 pair and gap-or-retest; weak-day long not testable (no stop).
- research: grid entry on the gap-side flags (2026-11-06_flag_grid.md, flag_grid.py — 1/3 break + 1/3 wick-candle-middle limit + 1/3
  flag-middle limit, and two 2-leg versions): FAIL — better in 2019-22, worse in 2023-26; no account gain.
- executor: `drawdown_floor_lock` (OrbConfig; 0 = off, unchanged): the prop firm's trailing floor stops at this balance —
  notif::broker_floor / broker_drawdown_room / broker_drawdown_breached and RiskManager::drawdown_hit use min(peak − cap, lock).
  Without it a funded account past its buffer (Lucid: floor locked at $50,100) was halted by the executor right after a payout
  (balance drops, the high-water mark stays). Tests: test_risk_manager (3), test_incident_replay (1).
- config/lucidpro50_funded_cascade_config.json + .env.lucidpro50_funded_cascade (pg feed): Lucid Pro 50K funded, cascade 1 MNQ,
  starting balance 52,100, cap 2,000 locked at 50,100, daily loss limit −1,000 / flatten −1,100, broker room guard on — DRY RUN, started
  2026-11-06 07:05 ET (label lucidpro50_funded_cascade_dry; unit started, not enabled). Chosen from research/programs/funded_after_buffer.py.
- research: funded accounts past the buffer (research/programs/funded_after_buffer.py → out/funded_after_buffer.txt, descriptive; start
  $52,100, floor locked $50,100; Select Daily + Lucid Pro rules, Lucid's from 10-23 notes, unverified). Lowest blow-out with steady
  payouts: Select Daily — flags $65 (blown 0-6 %, ≥ 1 payout 69-94 %, median $118-282 / month) and cascade 1 MNQ (10-30 %, 90-97 %,
  $220-357); Lucid Pro — cascade 1 MNQ (7-16 %, 59-90 %, $150-245). 2+ MNQ and Book M blow 40-100 %. An extra daily stop of our own
  ($300 / $500) does not lower blow-outs (it locks in losses on days that recover).
- research: funded-only daily payouts (research/programs/funded_daily_payout.py → out/funded_daily_payout.txt, descriptive; Tradeify
  Select Daily 50K as in payout_sim.hpp, audited FA.day): no strategy reaches daily payouts — the $2,100 buffer takes a median 35-120
  sessions and 40-100 % of 6-month windows breach at 2-4 MNQ / $130; at 1 MNQ / $65 accounts survive but rarely build the buffer.
- research: scale-out (2026-11-06_flag_scaleout.md, flag_scaleout.py; wick_flag_replay.cpp SPLIT_FIRST=x and SPLIT_REST=betrail, old
  outputs byte-identical): half off at 0.25 / 0.5 R, rest at break-even or trailed — win rate 50-69 % but R per trade ≈ 0; FAIL at every
  size ($130 / $195 / $260).
- research: size by the recent win rate (2026-11-06_flag_size_winrate.md, flag_size_winrate.py): FAIL both ways. After a hot spell
  (last 20 flags' win rate ≥ its median) flags earn more per trade in both eras (+0.46 / +0.39 vs +0.30 / +0.17 R), but $260-when-hot
  misses p (0.061) and does worse on the Lucid account than a flat size.
- research: veto of clearly negative cells + earnings skip (2026-11-06_flag_combo_veto.md): FAIL — vetoed trades kept earning
  (+0.34 to +1.20 R). High win rate (2026-11-06_flag_high_winrate.md, EXIT_TGT=r0.25 / r0.5 over every chart, both sides): 64-73 % wins but
  −0.08 to −0.18 R per trade after cost; the edge is the rare +7 R winner.
- research: 1-2 flags a day with size (2026-11-06_flag_daily2_size.md, flag_daily2_size.py — flat $260, top-cell tilts $260 / $390,
  by-side sizing): FAIL; every gain on a lone account also appears at zero edge (more tries, not edge); in the lineup all are worse.
- research: 1-2 flags a day (2026-11-06_flag_daily2.md, flag_daily2.py; pool = every chart own instance, both sides, 09:45-15:00 →
  out/flag_daily2/): FAIL on the account rule. Only gap-side flags keep their edge since 2023; ≥ 1 a day needs the against-gap flags
  (≈ 0 R). Gap side widened (D3: 0.67 a day, 38 % of days) has the best R per session in both eras (descriptive).
- research: A+ flags only at 1 NQ (2026-11-06_flag_aplus_1nq.md, flag_aplus_1nq.py): FAIL on the account — too few trades alone (never
  paid 100 %), in the lineup 10-13 % vs 6 % for every flag at $130 risk. The matrix's best cells are better per trade in both eras
  (+0.63 / +0.84 vs +0.38 / +0.14 R, descriptive).
- research: the 162-cell matrix filter on the Lucid Flex 50K account (2026-11-06_flag_matrix_account.md, flag_matrix_account.py,
  NQ1=1 for 1 NQ): FAIL at $130 risk sizing (never-paid 75 → 94 % alone, 6 → 12 % in the lineup) and at 1 NQ (better in 2019-24 only);
  1 NQ is worse than risk-sized for the flags.
- research: bigger grading matrix (2026-11-06_flag_matrix.md, flag_matrix.py): 162-cell condition matrix, ridge on 20 features, ridge
  on 20 + pairwise — all FAIL on R per session vs every flag.
- research: per-chart A-E flag grades (2026-11-06_flag_chart_grades.md, flag_chart_grades.py — ridge on the 12 entry features per chart
  group, expanding window, quintile grades, discard D-E): FAIL — no better than taking every flag; grades not ordered out of sample.
- research: online case studies checked against what is already tested; battery 11 (2026-11-06_flag_battery11.md, flag_battery11.py)
  ran the two published filters never applied to the gap-side flags — Arévalo et al. 2017 dual EMA (15m EMA50 + daily EMA10) and the
  Zarattini-Aziz-Barbon noise area: both FAIL.
- research: flag data audit (research/programs/out/data_audit/README.md, data_audit_*.py). Bars clean; cache = Postgres bars_1m exactly
  since 2026-09-19. Problem: the session after each quarterly roll carries the contract spread in its gap (since 2023-12 +100-600 pts);
  negligible on the backtest (≤ 0.02 R/trade). Live risks noted (bare "NQ" subscription at the 12-10 → 12-18 roll; holiday sessions).
  Batteries 9 (6 context filters), 10 (equity-curve gates) and the ES options-expiry replication: all FAIL.
- research: flag batteries 7 + 8 (research/preregistered/2026-11-06_flag_battery{7,8}.md; flag_battery{7,8}.py → out/). TrendStrategy
  wick_flag knobs wf_trig_ticks (default 1) and wf_confirm (default false) + 3 tests; wick_flag_replay.cpp EXIT_AT=HHMM (default output
  byte-identical). Battery 7: long/short and every chart kept, minimum stop / trigger 3 ticks / close confirmation / 12:00 exit all FAIL.
  Battery 8 (target chosen by ATR regime, forecast session size, continuation so far, session time): all FAIL — each beats k = 1 but
  none beats a single k = 2 target. MBO order book at the flag break (2026-11-06_mbo_flag_break.md): nothing passes.
- `research/programs/mbo_flag_break.cpp` (own MBO book with fill-vs-cancel accounting over `src/history/dbn.hpp`; build with g++ to a
  scratch dir, not in CMake) + `mbo_flag_break_score.py`; prereg `research/preregistered/2026-11-06_mbo_flag_break.md`; output
  `research/programs/out/mbo_flag_break/`. Read-only.
- 301 arm-D trades 2023-03 → 2026-03 (discovery 159 / confirmation 142). Ten book/flow features at the first print through the
  trigger (resting size, pull in 30 s, aggressor share 10/60 s, depth imbalance 5/10 ticks, iceberg proxy, speed): **none FDR-
  significant in discovery, nothing passes**; signs flip between periods on 7 of 10. ICEBERG nominal p 0.017 in discovery, 0.26 in
  confirmation.
- Every break looks alike: the trigger level is pulled (≈ 9 → 4 lots in 30 s), aggression is up, the far side is heavier — on
  target and stop trades the same. CANCEL_SHARE is degenerate by construction (nothing trades at the trigger before the break).

## 2026-11-06 — research: mega-cap earnings nights — the after-hours reaction neither continues nor reverses (FAIL)

- research/programs/earnings_night.py (2026-11-06_earnings_night.md): 319 NQ earnings nights (EDGAR 16:00-16:59 filings); the
  16:00-17:00 move is 4× a normal night's but neither the 18:00 → 09:29 overnight nor the next session follows or fades it reliably
  (p 0.87 / 0.13 vs control nights; 15-company list and ES the same).

## 2026-11-06 — research: flag battery 6 — size tilt, concurrent charts at half size, flags + hold in one account — none adopted

- research/programs/flag_battery6.py (2026-11-06_flag_battery6.md): on the Lucid model none lowers P(never) in both periods (alone or in
  M · M · C · F). DSR of the gap-side rule at the updated search count (~480): 0.853 — still not significant. Forward: one session.

## 2026-11-06 — research: flag battery 5 — remaining-range target cap, 09:35 start, VWAP launch, VIX bands, 5-day trend — none

- wick_flag_replay.cpp TGT_CAP=<atr csv> (default output unchanged). research/programs/flag_battery5.py (2026-11-06_flag_battery5.md):
  capping the target at the day's remaining ATR loses R; starting at 09:35 +0.01 R/session (p 0.29); pole from VWAP and 5-day trend
  agreement fail; no VIX band to drop.

## 2026-11-06 — research: flag battery 4 — second chance FAIL; every chart as its own bot = more size, same risk-adjusted

- wick_flag_replay.cpp SECOND=1 (default output unchanged). research/programs/flag_battery4.py (2026-11-06_flag_battery4.md): re-entering
  after a stop adds nothing per session (p 0.47). Running each chart as its own instance (flags held concurrently) nearly doubles R per
  session (+0.29 vs +0.15, p 0.002) but with 1.8× the daily sd, 2.4× the worst day and 1.6× the drawdown — mean/sd 0.082 vs 0.079.

## 2026-11-06 — research: published flag guidance (Bulkowski / practitioner rules) — all six FAIL on the gap-side wick flags

- research/programs/flag_web_ideas.py (2026-11-06_flag_web_ideas.md): flag volume below pole, falling-then-rising volume, shallow
  pullback ≤ 34 %, short flag, shallow pre-pole rise, pole RVOL ≥ 1.5× — none passes. Falling-then-rising volume is positive in all
  three eras but rare (~10 % of flags) and p 0.095 — kept as a forward-watch idea for a size tilt.

## 2026-11-06 — research: flag battery 3 — attempt cap, window thirds, weekday, pole speed, nested flag, gap fill, yesterday — none

- research/programs/flag_battery3.py (2026-11-06_flag_battery3.md): capping attempts loses R; every third of the 09:45-11:00 window and
  every weekday is positive in all eras (nothing to drop); fast pole, nested 1-2 m confirmation, gap not half filled and small yesterday
  all FAIL (dropped trades net positive). Not testable here: other markets (no data), a 10:00 release calendar (only 08:30 releases).

## 2026-11-06 — research: flag battery 2 — eight filters and two exits, all FAIL; the split exit re-confirmed

- research/programs/flag_battery2.py (2026-11-06_flag_battery2.md) + wick_flag_replay.cpp SPLIT_REST (be / trail; default unchanged):
  ES confirms, NQ leads ES, two chart groups, pole volume, avoid 09:58-10:02, not extended, first 15 min agree, yesterday agrees — none
  holds in both 2019-22 and 2023-26 at p ≤ 0.005, and every one drops net-positive trades. Trail / break-even on the split's second
  half: worse / no gain. Plain split vs measured move +0.12 / +0.10 R (2019-22 / 2023-26).

## 2026-11-06 — wick_flag `wf_entry` (break / wickmid / flagmid) + research: pullback entries do not beat the break

- TrendStrategy `wf_entry` (default "break", unchanged): "wickmid" = a limit at the wick candle's middle, "flagmid" = a limit at the
  middle between the pole extreme and the flag's extreme (stop past that extreme); limits cancelled if the break trades first; the target
  stays at the break's price. 4 tests (test_trend_strategy ALL PASSED); the break replay equals the old base byte for byte.
- research/programs/flag_pullback_score.py (2026-11-06_flag_pullback_entry.md): wickmid better per session in 2019-22 only (2023-26
  −0.02 R, ES worse, real cost p 0.20) → FAIL; flagmid worse → FAIL. The break stays.

## 2026-11-06 — research: session-size forecast as a gate / sizer — FAIL (the forecast itself works)

- research/programs/range_forecast_gate.py (2026-11-06_range_forecast_gate.md): OLS forecast of the RTH range from pre-session data,
  out-of-sample R² 0.18 (09:30) / 0.13 (16:00). Trading only forecast-big days helps none of FLAGS / PAIR / CASCADE / GOR / WEAK / HOLD in
  2019-26 (flags are WORSE on them); risk-equalised sizing by the forecast helps 2019-24, hurts 2025-26, and zero edge gains as much.

## 2026-11-06 — research: Globex weakness hold — stops, a 09:30 exit, deflated Sharpe

- research/programs/hold_stop_exit.py (2026-11-06_hold_stop_exit_dsr.md): stops at 0.5 / 1.0 / 1.5 × ATR cut the edge (to 40-87 % of
  the base $) and only trim the worst losses (p99 −1,214 → −444 … −1,073 $/MNQ); a 09:30 exit keeps 19-41 % of the $. The 1.5 × ATR stop
  passes the pre-registered rule marginally (86-87 % of the $, Lucid P(never) 7 vs 8 %); no variant lets the hold carry more size.
  DSR: survives up to ~4,200 searches (V_null) / ~520 (V_emp lower bound) — sturdier than the flags, not proven against the full fleet.
  weakness_hold.py gained an import guard (output unchanged).

## 2026-11-06 — research: volume-profile behaviour scan per session — 31 replicated patterns, all SIZE; the 80 % rule is ~42 %

- research/programs/vp_behaviour_scan.py (2026-11-06_vp_behaviour_scan.md): VP1-VP10 (open vs prior VAH / VAL / POC, value-area width,
  POC migration, VA overlap, close location in value, developing POC, time in value) × 5 sessions × direction / size / trend, FDR on
  2010-18, replication 2019-22 + 2023-26: 31 size patterns replicate (wide value, far from POC, below value, POC moving down → bigger
  sessions), 0 direction, 0 trend. Behaviour: outside opens get back into value 59-68 %, then reach the far edge only ~42 % of the time;
  prior POC touched 41-46 % from outside, 75-81 % from inside. ES alike.

## 2026-11-06 — research: session pattern scan — 42 replicated patterns, all about SIZE; none about direction or trend

- research/programs/session_patterns.py (2026-11-06_session_patterns.md): 13 pre-session features × 5 sessions × direction / size /
  trend, FDR on 2010-18, replication in 2019-22 and 2023-26. Session range is forecastable (previous range / volume, VIX rising, after
  down moves, Monday Asia bigger, Mon/Fri close smaller); session direction and trend vs chop are not (0 replicated).

## 2026-11-06 — research: the Globex weakness hold re-validated (PASS) and fitted to Lucid

- research/programs/weakness_hold.py (2026-11-06_weakness_hold_globex.md): weak close + VIX fear gate → long at the 18:00 reopen → exit
  15:55: NQ +$50 / MNQ, PF 1.55, 16/17 years, t 4.2, +$78 vs random 18:00 longs (p < 0.001); ES weakly confirms. Caveats: found on this
  data in 2026-10, most edge 2019-26, forward paper since 10-12 mostly negative (small n, the 11-05 crash). On Lucid it is legal-looking
  (flat by 4:45 PM; confirm with support); alone it cannot carry an account; as the 4th account (M · M · C · H) ≈ the plan, slightly
  better in 2025-26.

## 2026-11-06 — research: mean reversion round 2 + two published Globex ideas — all FAIL

- research/programs/mr_round2.py (2026-11-06_mr_round2.md): weak-day long with VWAP entries (reclaim / dip / reclaim + stop) all worse
  than the 09:30 open; the weak-day long alone cannot carry a Lucid Flex 50K at any size (1 MNQ too slow, 3+ MNQ breaches); the
  02:00-03:00 European-open drift loses after cost in every era on NQ and ES; the overnight-midpoint "first side" rule = random entry.
  research/programs/globex_mr.py gained an import guard (output unchanged).

## 2026-11-06 — research: overnight (Globex) mean reversion — all six FAIL on 16 years at real cost

- research/programs/globex_mr.py (2026-11-06_globex_mean_reversion.md): VWAP ±2 SD fade, opening-range fade, prior-session extreme fade in
  Asia and London, NQ + ES 2010-26, 200 random other-day twins per trade. Fade direction beats random by +0.02-0.19 R but the overnight
  move is too small for NQ's cost: every cell ≤ 0 after cost in 2019-26; ES negative everywhere. Night grid's Tokyo bounces = noise.
- Tooling the same day: research/programs/inputs_20261106/nq_atr_edge_lab.csv (edge_lab ATR through 2026-11-05, identical on the 3,800
  old days); flags_daily.sh "$ at live cost" per dry arm and the 09:30-09:44 range ratio per day (forward watch); prop_scorecard.sh no
  longer calls a configured entry gate's skip an execution miss (arm C turned RED on 11-05 for working as designed).
- Lucid checkout table (research/programs/lucid_checkout_table.py): the 50 % add-on with the DLL on is the best checkout; 1 account is
  the most payout probability per dollar, 4 accounts cut P(never) ~30 % → ~10 %; at zero edge 54-78 % of that probability remains.
- make hermes PASS 24/24.

## 2026-11-06 — research: prior value area + VWAP as a filter on our books' trades — FAIL for all five

- research/programs/vp_vwap_filter.py (2026-11-06_vp_vwap_filter.md): "entry beyond prior value on the trade's side AND on the trade's
  side of VWAP" does not improve PAIR, CASCADE, WEAK, GOR or FLAGS. The books already trade on the VWAP side (FLAGS / GOR 100 %, CASCADE
  ~99 %) and the gap-side rule already puts FLAGS / GOR beyond prior value ~85 % of the time — the filter is mostly already inside them.

## 2026-11-06 — research: exact volume profiles from MBO trades confirm the approximate study

- research/programs/vp_exact_check.py: 38 months of Databento MBO trades (2023-03 → 2026-03, `dbn_tool ticks` + gawk, 743 sessions)
  vs the 1-minute-bar approximation: VAL / VAH within 4 ticks (median), POC within 11 ticks but wrong peak on ~1 day in 10; every
  verdict of 2026-11-06_volume_profile_session.md is the same on exact profiles.

## 2026-11-06 — research: how the volume profile moves the session (NQ + ES 2010-26)

- research/programs/vp_session.py (2026-11-06_volume_profile_session.md): prior POC is a weak magnet since 2019 (touched +3-5 points more
  than a mirror level); opens above value don't follow through, opens below drift up (sessions lean back to value, small); the morning
  POC migration and profile shape do NOT predict the afternoon (both FAIL, |t| ≤ 1.3 on NQ and ES).

## 2026-11-06 — research: advanced session tests — nothing stable; the "2023 reversals" are noise; NY open unchanged since 2011

- research/programs/session_advanced.py (2026-11-06_session_study_advanced.md): no half-hour slot with a stable drift (FDR, 3 eras); no
  session state predicts the next; overnight highs / lows are taken slightly LESS often than random levels; no stable VIX or weekday
  effect on the NY open; change-points for the 2023+ reversals p 0.49-0.57 (not real); NY open efficiency / trend share / range ~flat
  2011-26. Wide opening → flags is the only condition positive in every rolling year (still unproven, forward watch).

## 2026-11-06 — research: per-session study — the session atlas; no strategy depends on the London session

- research/programs/session_study.py (2026-11-06_session_study.md): NY open = 0.67 × ATR and ~30 % of volume; sessions trend 37-43 % of
  the time; 15-min returns uncorrelated; one session does not predict the next (46-53 %), except a trending NY open → midday 53-56 %.
  "London trended in the trade's direction" helps none of PAIR / CASCADE / WEAK / GOR / FLAGS (all FAIL); cascade and flags gained from
  it 2010-22 and lose from it 2023-26. No change to any book.

## 2026-11-05 — research: premium / discount on session ranges (30 ideas, nothing adopted)
- Founder: "is there a way to find premium zones on the session?" → "test all". The dashboard already shows premium /
  discount on /orb?tab=smc (last 5-minute swing range); that range was tested 2026-10-18 and failed. Pre-registered
  research/preregistered/2026-11-05_session_premium_discount.md: six SESSION ranges (prior day, overnight, Asia 18–02,
  London 02–08, opening range 15 min, RTH so far) × (gate on so_cascade, gate on gap_or_retest, each with complement) +
  a standalone "pullback into the cheap half, gap direction" entry per range. 30 ideas, family bar 99.83 %, 1000 seeds.
- Result: no gated idea or standalone entry passes; every PASS is a complement (= the base edge). The standalone entry
  loses at real cost in 5 of 6 ranges. Near miss: `cascade_pz_asia` (cascade only below / above the Asia midpoint)
  +10.10 pts/trade on 330 vs base +4.27, controls 99.6 % vs 99.83 %, 2010–18 flat — holdout 2025+ not opened.
- Holdout (founder: "lets do it"; research/preregistered/2026-11-05_cascade_pz_asia_holdout.md, frozen variant, judged
  once on 2025-01 → 2026-11): 43 trades, −3.68 pts/trade vs the unfiltered cascade +11.54 on 234 the same days → FAIL, closed.

## 2026-11-05 — scripts/flags_daily.sh: 20+ min → 2 s, gated signals counted, take_profit counted as a target hit

- The per-arm log loop forked sed + date for EVERY line of the day (~10^5 TRAIL-CHECK lines per arm on a live day) — the first real
  evening run (2026-11-05) was still going after 20 minutes. awk now passes only the two line kinds the loop reads (wick_flag signals,
  imbalance_inv skips); the "not running" test is a separate early-exit awk. Runtime 1.5-2.5 s.
- A replay entry matched by an executor signal that the book gate then skipped counts as book-gated (the executor logs the signal
  before the gate) — arm C's report read "book-gated 0" with an unexplained fill mismatch.
- Target-hit KPI counts exit_reason take_profit (the dry books' name for the target) — every arm showed 0 % after a target day.
- First forward day (2026-11-05): arms A, B, D, E identical to the replay (09:51 1 m short, target, +6.1 R; E +7.7 R at 1.25×); C gated
  09:51 and 10:01 (imbalance), took 10:04 to target (+4.3 R); Book M +$1,366.

## 2026-11-05 — research: three "what makes a flag day" drivers all fail (after the 11-05 sell-off)

- research/programs/flag_day_drivers.py (2026-11-05_flag_day_drivers.md): T1 NQ gapping beyond ES (tech-led gap) — no effect, reverses in
  2023-26; T2 results of 15 more NQ members (inputs_earnings/nq_large15_earnings_edgar.txt, new) — sign flips between periods; T3 wide
  09:30-09:44 range → size up — strong 2010-22 (+0.5 R/trade) but +0.08 in 2023-26, p 0.28. Nothing adopted.

## 2026-11-05 — /flags midday group; choosing the flag chart by the morning's volatility fails

- Dashboard: the /flags scan runs to 13:00 ET; flags from 11:00 are listed as "midday · paper test" (purple, never TAKE) — the
  forward test wf_gap_1300 (11:00-13:00 gap-side flags +0.23 R, borderline). E.g. 2026-11-04 12:24 3 m long.
- research/programs/flag_tf_by_vol.py (2026-11-05_flag_tf_by_volatility.md): picking 1-2 m vs 3-5 m per day from the 09:30-09:44
  range or volume vs 20 sessions — FAIL both (rule +0.115 vs all charts +0.141 R/session 2019-26, p 0.32 / 0.33). Keep all charts.
  Descriptive: wide-opening days are the best flag days on every chart (+0.23 vs +0.10 / +0.01 R/session).

## 2026-11-05 — bracket drill (full trade path, 1 MNQ), two drill safety fixes, lineup combinations, Lucid readiness audit

- `nq_executor --drill bracket` + scripts/bracket_drill.sh [base] [--dry]: once the broker confirms FLAT and the warm-up is over,
  ONE market BUY through the order manager like a wick_flag entry (stop / target as prices, 8 pts each side) → fill → resting exchange
  stop → target watched per tick (market exit on the touch) or a timed flatten after 10 min → PASS when flat AND broker net 0. Refuses
  09:25-10:35 ET, CME closed, NO_DEPLOY, or any live executor running; never restarts anything; drill config under data/drills/. Dry
  rehearsals PASS (stop exit; one filled 0.75 pt through the stop). The LIVE run on the linked account needs the founder's go.
- FIX scripts/order_probe.sh: restored (started) the live unit even when it had been STOPPED — on `tradeify` that would have started
  live ORB trading. Now restarts only a unit that was running.
- FIX executor drills price off the live market only (`!warming_up`): the pg warm-up replays days of old ticks; the probe's limit
  100 pts under a replayed price could sit ABOVE the market and fill. Found by the bracket rehearsal (entered on a 4-day-old tick).
- research/programs/lineup_combos.py (2026-11-05_lineup_combos.md): 11 lineups × earnings skip on the Lucid model — reference
  M·M·C·F stays; without a flags slot M·M·C·W / M·M·C·C are as good; Book M ×4 worse; earnings skip on every leg worse (momentum legs
  do better on earnings mornings, fade/retest legs worse — descriptive only).
- Validation (2 agents): the Lucid simulator reproduces exactly and matches Lucid's published Flex rules; the 50 % consistency add-on
  roughly doubles 3-month payout odds (buy it); the fee may be ~$90-105, not $45 (cuts net, not odds). Pipeline NOT live-ready for
  Lucid: configs still carry the Tradeify prefix/account, no Lucid credentials, no funded / cascade configs, MNQZ6 roll, intraday vs
  end-of-day drawdown guard, monitoring timers not installed — list in docs/plan_2026-11-05.md §7.

## 2026-11-05 — research: a 3-account "sprint" on the gap-side flags does not reach a payout

- research/programs/flag_sprint.py (2026-11-05_flag_sprint.md): Lucid Flex 50K (audited lucid50 model), $300 budget as 3 same-day /
  3 staggered / 1×6 accounts, 7 exits (measured move, 1.25×, split, trail, 1.5 R, 2 R, break-even) × 1-2 MNQ / 1-2 NQ, flags in both
  phases. Nothing passes; at 50 % edge no cell reaches 5 % paid ≤ 3 months (full edge ≤ 3 % except one noise cell). Small size never
  hits the $3,000 target, NQ size breaches on normal streaks. out/flag_exit_series/ = the 7 exit replays (from the PBO set).

## 2026-11-05 — the flag forward test is actually running: 6 dry executors started, evening check installed, arm E

- Found: none of the Lucid dry books ran (lucid50flex_multi = Book M, flag arms A-D) and flags-daily.timer was not installed — the
  plan's launch steps (docs/plan_2026-11-05.md §launch) had never been done, so no forward clock had started. Founder: "fix all".
- `.env.<name>` (= .env.prop25k_multi: RITHMIC_MD_PROVIDER=pg only, no credentials) + `systemctl --user enable --now
  nq-executor-local@{lucid50flex_multi,lucid50flex_flags,_flags_risk,_flags_book,_flags_gap,_flags_gapx}` — all dry_run, labels *_dry.
- NEW config/lucid50flex_flags_gapx_config.json = arm E: arm D + wf_skip_news (earnings mornings) + wf_tgt_k 1.25 — the best
  automatable version of the rule (the split exit needs partial targets, not built). Tag WICK_FLAG_GAPX_LUCID50F.
- flags-daily.timer installed (weekdays 16:40 ET); scripts/flags_daily.sh covers arm E and paper wf_gap_noearn. Test run on 2026-11-04 OK.
- Dashboard /flags: target columns 1× / 1.25× / 1.5× (split = half at 1× + half at 1.5×), the three lines on the chart, the exit rule
  under the table, arm E in the dry panel; onboarding step 5 states the split exit and "stop or target, flat 15:55".

## 2026-11-05 — research: gap-side flags lose on mega-cap earnings mornings

- research/programs/inputs_earnings/megacap_earnings_edgar.csv: every 8-K item 2.02 (results) of AAPL, MSFT, AMZN, META, GOOGL, TSLA,
  NVDA from SEC EDGAR, 2010-26, mapped to the NQ session it reaches (after 16:00 ET → next session).
- research/programs/flag_earnings.py (2026-11-05_flag_earnings_gaps.md): gap-side flags on earnings sessions −0.27 R (150 trades)
  vs +0.36 R on other sessions, diff −0.63 R in both halves, permutation p 0.018 → EARNINGS WORSE. A label-mapping bug (ATR-file day
  gaps) was found while building the knob; corrected labels (the engine's own rule) give −0.60 R, p 0.023 — same verdict.
- TrendStrategy `wf_skip_news` (wick_flag): no flag on a session reached by a release in a file of ET times (prior full session's 16:00
  → this session's 09:30); re-read at each session start when the file changed; missing file = off. 8 tests. Arm D replay with it =
  arm D minus the earnings sessions, trade for trade 2010-26; knob off = unchanged.
- scripts/earnings_refresh.sh + deploy/earnings-refresh.{service,timer} (installed, weekdays 16:45 + 08:45 ET): SEC EDGAR → the
  release file (merge, atomic, old file kept on any failure).
- config/paper_fleet.json: `wf_gap_noearn` (wf_gap + wf_skip_news). Not in any dry arm. Paper engine restarted (6,710).
- Dashboard: /api/wickflags context carries `earnings` (releases since the prior close); /flags shows an "Earnings morning" warning.

## 2026-11-05 — research: the gap-side flag edge does not survive the search that found it (Deflated Sharpe)

- research/programs/flag_dsr.py (2026-11-05_flag_deflated_sharpe.md): DSR of the gap-side rule, monthly net R 2010-26. Verdict FAIL:
  the edge stays significant only if ≤ ~96 searches produced it (~250 did), and with any measured spread across the trials it fails
  outright. The +0.3 R/flag is not a trustworthy backtest figure. Forward data decides (wf_gap, arm D, the journal), read against 0 R.
  Nothing in the bot changes.

## 2026-11-05 — wick_flag `wf_tgt_k` (target = k × pole) + six gap-rule paper variants

- TrendStrategy `wf_tgt_k` (default 1.0 = the measured move): target = trigger ± k × pole, tp_r = k × pole ÷ R; the live absolute
  bracket carries it. Test added. Strategy at k 1.25 = replay EXIT_TGT 1.25 byte-for-byte over 2010-26; default output unchanged.
  research/programs/wick_flag_replay.cpp: EXIT_TGT only overrides the strategy's target when set.
- config/paper_fleet.json: wf_gap_t125, wf_gap_book, wf_gap_2to5, wf_gap_firstpb, wf_gap_be1r, wf_gap_oneday (vs wf_gap; pre-registered in
  2026-11-04_wick_flag_variants.md). Paper engine restarted (6,709); golden day re-frozen for the new ids.

## 2026-11-05 — wick_flag live bracket = the research's prices; news-day filter rejected

- OrderManager `set_entry_abs_bracket(stop, target)` + `Position::tp_abs`: for TrendStrategy mode wick_flag (`absolute_bracket()`)
  executor_main hands over the stop 1 tick past the wick and the trigger ± pole target as PRICES; the fill no longer shifts them
  (it did by the entry slippage). Falls back to the distance bracket when the fill is already beyond the stop; consumed once.
  tests/execution/test_order_manager.cpp: 3 new (worse fill keeps both prices, fallback, consumed once) — 91/91; make hermes PASS.
- research: skipping CPI / NFP / PPI / FOMC days does not help the gap-side flags (2026-11-05_flag_news_days.md) — news days stay in.

## 2026-11-05 — launch validation fixes (6-agent validation, docs/plan_2026-11-05.md §6)

- TrendStrategy::seed_day_pnl — wick_flag's stop-once-green survives a mid-session restart; executor_main seeds today's realised
  P&L (DB) after the fresh-start reset and after the pg warm-up. Test added; make hermes PASS 24/24.
- config/lucid50flex_multi_config.json `max_daily_trades` 3 → 1: the audited Book M takes only the first signal of the day.
- scripts/flags_daily.sh: bars 6 days back (wf_gap needs the prior session — arm D replayed nothing before), running-but-not-enabled
  arms counted, fills matched by side and minute. scripts/multi_parity.sh: Postgres-down → "fills unavailable", refusal lookup skips
  the warm-up replay.
- Dashboard: journal per account with the Lucid $2,000 end-of-day drawdown room, commission, date/time validation; `\d+m` regex;
  replay build lock.

## 2026-11-05 — flags signal = the gap-side wick flag; dashboard /flags rebuilt on the engine's own rule

- config/paper_fleet.json: `sig_wick_flag_gap` (publish_signals — entry / exit Telegram alerts + the Signals page) = dry arm D's rule.
  `sig_flag_take_4m/5m` keep running with publish_signals off (replaced as the flags signal). Paper engine restarted.
- Dashboard (~/Desktop/bot): new `/api/wickflags?day=` (ui/routers/wickflags.py) replays the day's bars_1m through
  research/programs/wick_flag_replay.cpp — the gap, context, every flag with entry / stop / target / result, arm D's trades and the
  dry arms' fills; a clean `/flags` page reads only that (the old research desk moved unchanged to `/flags/research`). Signals page
  groups: the flags row is now sig_wick_flag_gap.
- research/programs/wick_flag_replay.cpp: EXIT_STOP / EXIT_TGT / EXIT_TIME options (R-lever study, default output unchanged).

## 2026-11-04 — wick_flag `wf_gap` (flags on the morning gap's side) + arm D + flag measurements

- TrendStrategy `wick_flag` gains `wf_gap` (take a flag only on the side of the 09:30 gap vs the prior full RTH close; no prior
  session → no flag) — the one market confluence that passed (research/preregistered/2026-11-04_flag_confluence_context.md). Tests:
  gap up takes the bull flag, gap down skips it, no prior session takes nothing. Default off; NQ 2010-26 replay unchanged.
- `TrendStrategy::wf_last_feat()` — 13 measurements of the flag behind the latest entry (research only; nothing in the trading path
  reads it). research/programs/wick_flag_replay.cpp prints them with FEAT=1, and gained `trail` and `fixed PTS ATR_CSV [flip]` exits.
- config/lucid50flex_flags_gap_config.json (dry arm D = arm B + wf_gap); paper variant `wf_gap`; scripts/flags_daily.sh covers both.
- Golden day re-frozen: +1 trade (wf_2to5, 10:10 ET) — the new wick-flag paper variants registered at the 16:16 restart.

## 2026-11-04 — audit_daemon: P&L checks skip dry-run books

- `pnl_sanity` and `slippage_sanity` summed every live_trades row of the day, including the `_dry` labels (nine dry books → −$2,530,
  FAIL with no account trading). Both now exclude `account_label LIKE '%\_dry'`; the message says so. make hermes PASS 24/24.

## 2026-11-04 — wick-flag: first-pullback option, paper variants, evening check

- TrendStrategy `wick_flag` gains `wf_first_pb` (take only the first flag of the leg on its chart; a flag is keyed by its pole-top
  bar, so a re-registered unfilled flag still counts as the first). Default off — NQ 2010-26 engine trades byte-identical
  (wick_flag_parity). Tests: second flag of a leg trades without it, is skipped with it, the first still trades.
- config/paper_fleet.json: wf_base, wf_book, wf_2to5, wf_first_pb, wf_one_day, wf_be1r (research/preregistered/
  2026-11-04_wick_flag_variants.md). The paper engine picks them up at its next restart.
- research/programs/wick_flag_replay.cpp (a wick_flag config over a bar cache, as the dry executor trades it) +
  wick_flag_band.py (2019-24 bootstrap band → data/flags_forward/band.csv); scripts/flags_daily.sh + deploy/flags-daily.{service,timer}
  (weekdays 16:40 ET: parity of every dry arm vs the replay, KPIs, band; Telegram only on a mismatch / below the band).

## 2026-11-04 — wick-flag forward arm C (book fade) + VIX fetched after CBOE publishes

- `config/lucid50flex_flags_book_config.json` (label lucid50flex_flags_book, tag WICK_FLAG_BOOK_LUCID50F, dry run): arm A + the
  fleet's book-fade gate `imbalance_max 0.45`; needs the pg feed. Rules in research/preregistered/2026-11-04_wick_flag_forward.md
  (amendment). `--check-config OK` (build-exp, RITHMIC_MD_PROVIDER=pg).
- crontab: `scripts/vix_fetch.sh` also at 05:30 Tue-Sat + 15:30 Mon-Fri Cyprus (22:30 / 08:30 ET). The 00:30 / 02:30 Cyprus runs were
  before CBOE's ~21:10 ET publish, so every session read the VIX close from two sessions back (found by the final audit,
  docs/final_audit_2026-11-04.md; 2026-11-03 the dry book skipped a weak-day long the research takes).

## 2026-11-04 — TrendStrategy mode `wick_flag` (the 1-5 min wick-break flags, dry run) + trend gets per-trade P&L live

- **New trend mode `wick_flag`** (founder: "we will run the flags" → manual + bot; docs/flags_playbook.md): mirrors
  research/programs/flag_wickentry.cpp (entry W2, exit measured move) on every chart in `wf_tfs` (default 1,2,3,4,5 min), both sides, in
  the session direction on a straight path; stop order 1 tick past the wick candle for 2 chart bars (cancelled if the wick gives way
  first), stop 1 tick past the wick, target = entry ± the pole — an absolute price for paper (`take_target_px`) and an R multiple for
  live (`take_tp_r`, applied by the OrderManager from the fill). `wf_from`/`wf_to` (minutes after 09:30, default 15/90 = 09:45-11:00),
  ≤ 5 flags per chart a day, one position at a time, `wf_green_stop` (no new flag once the day's closed trades are net positive).
  Tests: 6 checks in tests/execution/test_trend_strategy.cpp. Parity: research/programs/wick_flag_parity.cpp reproduces 96-99 % of the
  research trades at the same price; it showed the research generator dropped same-minute trigger+stop flags (losers) — the honest
  figure is about +$35 per flag-day at 3 MNQ, t 3.0 (research/preregistered/2026-11-04_flags_green_stop.md).
- **executor_main.cpp: the trend engine now receives each closed trade's P&L** (`notify_trade_filled(dir, reason, pnl_usd)`, as mtf
  already did) — needed by `wf_green_stop`. Side effect: `mom_stop_after_loss` (mom_dir) now also works in the executor (it already did
  on paper); no live/dry config sets it.
- **`wf_risk_usd`** (wick_flag): size each flag to a $ risk at its own stop (contracts = round(risk ÷ (stop × point_value)), 1 … qty_max,
  via `last_units()`); 0 = config qty. Test added.
- **Two dry-run configs, side by side** (founder: "both, run them side by side"; research/preregistered/2026-11-04_wick_flag_forward.md):
  `config/lucid50flex_flags_config.json` (label `lucid50flex_flags`, tag `WICK_FLAG_LUCID50F`, fixed 3 MNQ) and
  `config/lucid50flex_flags_risk_config.json` (label `lucid50flex_flags_risk`, tag `WICK_FLAG_RISK_LUCID50F`, $130 risk, 1-10 MNQ);
  both daily_loss_limit −300, 5 trades, `--check-config OK` (build-exp). Each needs its `.env.<label>` from the founder and `build/`
  rebuilt after the close. The controls FAILED on 2025-26 (research/preregistered/2026-11-04_wick_flag_controls.md) — forward test only.

## 2026-11-05 — live TIA stopped; quotes priced at the mid were the loss; join/penny/wide paper test

Live TIA after the exit fix: 6 round trips, all maker on both sides, 0 won, −6.6 bps per fill (pilot total −$0.60,
16 fills, −26 bps per fill incl. the two taker exits of 11-04). Stopped and disabled on Tokyo 09:40 UTC while flat.
Cause found: half width 5 Hyperliquid ticks on a ~21-tick book (TIA) put our order ALONE 5 ticks off the mid, so a
counterparty got the mid and we were filled before a move. Paper shows the same shape: across 20 copies over 7 days,
spread captured 0.2–2 bps per fill against 10 s markouts of −1 to +1.4 bps; net per fill around 0 except where
inventory moves dominate. Live was ~7 bps per fill worse than paper's best copies — larger than any edge paper shows.

- `hl::Params::max_improve_ticks` (−1 = off; 0 = join the best, 1 = one tick better) caps how far a quote may beat
  the best bid/ask. `mm_paper --max-improve-ticks N`, live config key `engine.strategy.max_improve_ticks` (unused).
  Test `max_improve_caps_how_far_a_quote_beats_the_best_price`.
- Paper copies of `paper_prem44inv3` (57 markets, the control): `paper_p44_join0`, `paper_p44_join1`,
  `paper_p44_wide15` (half width 15), units `deploy/mm-paper-p44-*-local.service`, started 2026-11-05 09:54 UTC.
  Judge after ≥ 3 days on capture_bps − markout vs the control (mm_paper_daily).
- Live engine journals `{"ev":"markout","h_s":1|10|60,"bps"}` for each fill and shows `markout_bps` in status, so the
  next live run compares with paper fill for fill.

## 2026-11-04 (evening) — mm_live: an exit re-prices only when it falls behind and has rested 10 s

Live TIA went short 31.4 at 0.44623 (20:16 UTC) while the price rose. The closing bid was cancelled for "requote" on
every 3-tick move after 20 ms – 4 s, then sat out the 16 s quota slot, so it was off the book most of the time. The
2-hour max hold closed the position with a taker buy at 0.45622 (22:16). Now a closing order is never pulled when it is
ahead of its target, and is re-priced only when it is behind by more than the band AND has rested
`max(kExitMinRestMs 10 s, quota_free_gap_ms)`. Test `exit_rests_until_it_falls_behind_and_has_rested` (fails without
the rule). 80/80 locally, deployed to Tokyo and restarted 23:05 UTC while flat.

## 2026-11-04 — mm_live: the engine cancelled its own orders; exits now rest; startup waits for its rate window (founder: "do all")

**Why live TIA did not fill.** The slot test (entry below) showed TIA at 0 fills on every paper copy with the 1-tick pause, so the
live pause went to 5 ticks (≈ 1.1 bps at 0.46) at 15:35 UTC; the first live fill came at 16:17 (bought 30.2 @ 0.46425). Then
the closing sell never rested: the journal shows it placed and cancelled **1 ms after its ack** at every 16 s quota slot while
TIA fell, and the founder closed the position by hand at about −$0.16 (the engine then halted `unowned`, correctly). Across the
day, 141 of 332 live orders were cancelled within 500 ms (mean rest 1.2 s). Cause: Lighter's public book shows OUR order —
with one create per 16 s, one side lands alone inside the spread and moves the mid by half the spread — and the quoter's jump
pause / spread / imbalance gates read that as a market move and pulled it. The paper engine never sees its own orders, which
is why paper filled and live did not.

Changes (`src/dex/live/engine.hpp`, `src/dex/hl_mm.hpp`, `mm_live_config.hpp`, `mm_paper_main.cpp`):
- `without_own_orders`: the quoter is fed the public book minus every live order of ours (pending ones too — the book shows
  them before the ack). Never takes more than a level holds; falls back to the raw book if a side would empty.
- A side that CLOSES the position ignores the protective gates (pause, spread, imbalance, Binance pull); it still follows
  its target (requote band) and the risk checks. The opening side keeps every gate.
- Status: `entry_px`, `mid`, `best_bid`/`best_ask`, `bid_block`/`ask_block` (why each side is not quoting) and `cancel_why`
  counts; every quote cancel journals `cancel_why` with the reason and rest time.
- Startup REST reads refused by our own persisted rate window wait up to 70 s for a slot instead of exiting.
- `pause_move_bps` (engine.strategy, 0–100; `mm_paper --pause-move-bps`): the jump pause in bps of the mid, overriding ticks.
  Live still runs `pause_move_ticks: 5`.
Tests: `own_order_in_the_public_book_does_not_trigger_the_jump_pause` (fails without the strip), `closing_quote_rests_through_
the_protective_gates`, `start_waits_for_a_full_rate_window_instead_of_refusing` (fails without the wait),
`pause_in_bps_overrides_ticks` (test_hl_mm); test_mm_live 79/79, test_hl_mm 58/58. Paper twin of live TIA: unit
`mm-paper-livetia-local` (label `paper_livetia`, pause 5 ticks) — compare with live day by day. Tokyo pre-deploy backup:
`/home/ubuntu/deploy_bak/20261104/pre.tgz`.

## 2026-11-04 — mm: slot test, why live TIA does not fill (founder: "test all")

Live TIA (Tokyo, since 11-03 20:17 UTC) made 0 fills in 9 h: its counters show 22,600 quote waits for the free 16 s
order slot, 1,756 throttled places and 2,404 Binance pulls, so an order almost never rests. The paper copy that ranks
TIA first (`paper_prem44inv3`) places every 2 s, which live cannot. Replay cannot answer it (one day of TIA archived,
mm_lab has no Binance pull), so four live-feed paper copies, identical to the live setting with ONE knob changed, on
TIA, GRAM, SPX, ZRO, TRX, HBAR (`deploy/mm-paper-{slot16,slot16p8,slot16np,slot2}-local.service`, installed):
`paper_slot16` live replica (16 s slot, pull 4 bps) · `paper_slot16p8` pull 8 bps · `paper_slot16np` no pull ·
`paper_slot2` 2 s slot (= paid credits), pull 4 bps. Maker fee 0 on all four, so `slot2` does not price credits.
Judge after ~3 days on fills and net per fill; slot16 should match live's ~0 fills, or the paper model is wrong.

## 2026-11-04 — Three scorecard fixes: pg feed blind start, stale VIX, no-stop holds vs the account (founder: "do all")

Code + configs only; nothing restarted, `build/` not rebuilt (built and tested in `build-exp/`). Takes effect after the founder
rebuilds `build/` outside RTH and restarts the dry books (steps below).

- **Fix 1 — a pg-feed executor never runs blind.** New `src/execution/pg_feed_health.hpp` (DB-free): `wait_for_connection`
  retries the FIRST Postgres connection with backoff 5 → 10 → 20 → 40 → 60 s (was a fixed 5 s loop added 11-02), logs each try as
  `[PG-FEED] STALE: waiting for PostgreSQL (attempt n, Ns): <error>`, sends ONE grid-notify after 2 min, and still exits 3 after
  15 min so systemd (Restart=always, no start limit) starts a fresh process. `FeedHealth` replaces the stale watchdog's
  fresh → silent rule: a feed that NEVER delivered a tick since start (the 10-26 → 10-30 case: "no DB connection" logged once, no
  STALE line, no alert for five days) now goes STALE on the same `tick_timeout_s` inside the session window — `[PG-FEED] STALE:
  no tick received since start` / `no Postgres connection` / `no tick`, halt + grid-notify once per outage, unhalt on "ticks
  flowing". `deploy/nq-executor-local@.service`: `After=postgresql.service` is a no-op in a USER unit (the user manager cannot
  see system units), so an `ExecStartPre` now waits up to 10 min for `pg_isready` (fail-open) with `TimeoutStartSec=660`.
  `scripts/execution_watch.sh --dry-books`: every enabled-or-active dry book in weekday RTH — unit, log age, the pg feed's last
  state since the start, the feed symbol's tick age — one grid-notify per book per transition (`data/.execution_watch_dry_<book>.state`);
  `WATCH_TEST=1` prints without alerting. Wired as a `-` ExecStart in `deploy/execution-watch.service` (before the live check).
- **Fix 2 — VIX is re-read when the file changes.** The executor re-reads `data/regime/VIX_History.csv` once a minute when its
  mtime changed (was: only at the 18:00 ET roll), logs `VIX regime for <day>: level X (close of <date>)` and flags `STALE` when
  that close is older than the last completed session (weekday, CME-calendar holidays skipped); 15 min before `session_open` a
  still-stale file logs a WARN and sends ONE grid-notify for the whole box (marker `data/logs/.vix_stale_alert_<date>`). Stale is
  flagged, not refused — research and replay always have the prior close, refusing would diverge the other way. `VixDay` now
  carries `date`; the paper runner (which already reloaded every poll) logs the same date + STALE flag. **ROOT CAUSE found:** CBOE
  publishes a close at ~21:10 ET (11-02's file: Last-Modified 02:10 GMT 11-03), and `vix_fetch.sh` runs only at 17:30 + 19:30 ET
  (00:30 / 02:30 Cyprus), so EVERY session since the VIX gates went live read a close TWO sessions old (Monday: Thursday's) —
  not only 11-03. The reload alone cannot fix that: the file must be fetched after 21:10 ET. **Proposed cron (not installed):**
  `30 5 * * 2-6` (22:30 ET Mon–Fri) and `30 15 * * 1-5` (08:30 ET, pre-open backstop) with the same command as the existing
  line (`cd $HOME/Desktop/rithmic_engine && scripts/vix_fetch.sh >> data/logs/vix_fetch.log 2>&1`; box clock Cyprus = ET+7).
- **Fix 3 — the day cap counts the open leg in every engine, dry or live.** `daily_loss_flatten` / `daily_profit_cap` were checked
  only on the broker's tid=451 day P&L — a dry run opens no PNL plant, so they never fired (tradeify_vwap's ±$600 cap included),
  and the RiskManager open-leg path is fed only by the paper brokers. New `src/execution/day_guard.hpp`; every tick
  `process_tick` checks realised today (RiskManager, seeded from the DB on restart) + the open position at the print, all engines
  and modes (hold, multi, gap_or_retest, path_dir, vwap_level, presence — one OrderManager position), and the first of the two
  numbers to trip halts + flattens (shared `trip_day_cap`, once a day, logged `own (realised + open)` or `broker`). The hold
  strategies keep NO stop (research: stops lower their edge) — the flatten is the account guard. A restart after a trip re-trips on
  the first tick (realised day already past the edge). Startup logs `risk: daily_loss_limit=… daily_loss_flatten=… daily_profit_cap=…`.
  `daily_loss_flatten` set (plan = `scripts/prop_scorecard.sh`'s mapping, rules `src/paper/payout_sim.hpp`; edge = the plan's DLL
  minus a margin so a gap through stays inside it; every plan's trailing drawdown is larger):

  | book | plan | plan DLL / trailing | daily_loss_flatten |
  |---|---|---|---|
  | prop25k_flag5, prop25k_monday, prop25k_multi | growth_25k | $600 / $1,000 | −$500 |
  | tradeify_combo, tradeify_combo_es, tradeify_pd25k, tradeify_pd25k_gor | select_daily_25k | $500 / $1,000 | −$400 |
  | tradeify_gor | select_daily_50k | $1,000 / $2,000 | −$800 |
  | tradeify_vwap | growth_50k | $1,250 / $2,000 | −$600 (unchanged — the book's own ±150-pt rule) |
  | lucid50flex_multi | lucid_flex_50k | $1,200 (optional DLL, config) / $2,000 | −$1,000 |

  All `dry_run: true`; `build-exp/nq_executor --config … --check-config` OK for all ten. Caveats: at 1 MNQ the −$400 edge is a
  −200-pt open loss on the no-stop holds (11-02 would have flattened at −$400 instead of −$1,094 closed); the paper twins carry no
  flatten, so a flatten day shows as a twin mismatch in the scorecard; the flatten is a fixed day edge, not the account's remaining
  trailing room (the broker room guard still gates entries live).
- **Tests:** new `tests/execution/test_executor_guards.cpp` (target `test_executor_guards`, added to `scripts/hermes.sh`): failed
  first connects then success (backoff 5+10+20 s, three log lines, no alert), long outage (one alert, gives up at 900 s), shutdown,
  never-started / no-DB / silent → resume → silent again, VIX prev-session (weekend, holiday), 11-03 stale file → reload on mtime
  change → current, open-leg $ and the day-cap edges. 12/12; test_trend_strategy, test_risk_manager 49/49, test_order_manager
  88/88, test_lifecycle 4/4, test_paper_broker 55/0/1 skipped, test_bracket_broker, test_parity_paper_vs_live, test_incident_replay,
  test_trade_end_invariant all pass in `build-exp/`. `make hermes-fast` NOT run — it builds `build/`.
- **Apply (founder, outside 09:25–16:05 ET):** `cmake --build build -j$(nproc) --target nq_executor paper_engine test_executor_guards`;
  `cp deploy/nq-executor-local@.service deploy/execution-watch.service ~/.config/systemd/user/ && systemctl --user daemon-reload`;
  `systemctl --user restart nq-executor-local@{prop25k_flag5,prop25k_monday,prop25k_multi,tradeify_combo,tradeify_combo_es,tradeify_gor,tradeify_pd25k,tradeify_pd25k_gor,tradeify_vwap}`
  (and `lucid50flex_multi` when started); the paper engines pick up the VIX log line at their next restart (no behaviour change);
  add the two `vix_fetch.sh` cron lines above.

## 2026-11-04 — Daily dry-run scorecard per prop book (plan F3)

- **What** (founder-approved plan item F3, `docs/plan_2026-11-03.md`): `scripts/prop_scorecard.sh [date] [--quiet] [--books a,b]`
  / `--backfill FROM [TO]` scores every enabled-or-active `nq-executor-local@<name>` whose config is `dry_run: true` (rows
  `<name>_dry`) on: ran (RTH log coverage, started dry, feed stale / halts / skipped signals, a start without a DB connection,
  tick gaps > 30 s), signals vs the paper twin (`paper_source`, or `<paper_source>_pres` for presence configs; `multi` books via
  `scripts/multi_parity.sh`) with each missed twin trade classed from the book's own log (execution / rule / not running), fills
  SIGNED in ticks (never the unsigned `entry_slippage_ticks`; dry entry vs the paper engine's entry = the realism number), P&L,
  the target account's rules read from `src/paper/payout_sim.hpp` (account simulated AS EXECUTED from the book's start: EOD
  trailing floor at each trade's MAE, plan DLL, eval consistency; the plan is inferred from trailing cap + DLL, lucid* = Lucid Flex
  50K, `PROP_PLAN_<book>` overrides), and forward sessions vs 20 → GREEN / AMBER / RED. Output `data/prop_scorecard/<date>.json`
  + `report.md` (newest first); one grid-notify line only when a book turns RED (fail-open; quiet in backfill).
  Timer `deploy/prop-scorecard.{service,timer}` (weekdays 16:25 ET) — written, NOT installed.
- **`scripts/multi_parity.sh`**: signals logged during a restart's warm-up replay are no longer counted as executor entries (11-02
  showed five 03:16-05:15 SHORTs as mismatches); `MULTI_PARITY_QUIET=1` suppresses its Telegram line.
- **Backfill 2026-10-13 → 11-03 found:** (1) after the 10-26 and 10-28 reboots `tradeify_combo`, `tradeify_combo_es` and
  `tradeify_gor` started before Postgres ("[PG-FEED] WARN no DB connection — cannot read ticks"), never read a tick and wrote
  nothing in RTH 10-26 → 10-30 — no STALE line, no alert; (2) 10-15 combo + combo_es 09:30 holds and 10-19 gor's 10:20 entry were
  skipped for feed lag (5.5 s / 11.7 s) and never taken; (3) 11-02 Monday long (prop25k_monday, tradeify_combo) had no stop: worst
  −$1,240.82 per MNQ, past a 25K account's whole $1,000 trailing drawdown — the executors' −$600 limit only halts new entries;
  (4) 11-03 prop25k_multi skipped the weak-day long the replay took: the executor read VIX 19.42 (10-30 close) because it reloads
  VIX at 18:00 ET and the 11-02 close (21.15) reached `data/regime` only on 11-03; (5) dry fills are 2-7 ticks better than the
  paper twin's entries, and pd25k's presence trades enter and exit in the same second; (6) combo3 / es_combo3 / flag5 have no
  paper twin.

## 2026-11-04 — Gap-side ORB30 through the readiness standard (research only)

- **Question** (founder: "30-minute range +6.9 points is fine as a daily one", then "on that we can scale up a little bit"): is the
  gap-side ORB30 (09:30-10:00 range, gap's side only, first 1-min close beyond by 12:00, stop other side, 1R) ready to trade daily?
  Pre-registered `research/preregistered/2026-11-04_gap_side_orb30.md`; ideas `research/ideas/gso30{,_hold,_against}.json`;
  `research/programs/gap_side_orb30_readiness.sh` (readiness.sh restricted to these ids → `data/readiness/gso30/`) and
  `research/programs/gap_side_orb30.py` → `research/programs/out/gap_side_orb30.txt`; report `research/gap_side_orb30_2026-11-04.md`.
- **Verdict: NOT READY.** Fails R2 / R4 / R9 (t 2.0), sealed 2025-26 holdout flat (PF 0.97-1.03); hold-to-close variant fails R9
  only. It is the gap retest's bet (80 % same days, 100 % same side) and lowers book M's payouts when added. Prop: only 1 MNQ keeps
  Flex 50K blow-ups at the funded leg's level (31 vs 32 %); stop = range, $261 median / $1,101 max per MNQ. No config written; the
  engine lacks a live range stop (`rb_stop_range` is paper-only). Nothing live, no executor, no build/ touched.

## 2026-11-04 — Lighter MM: request capacity curve (plan G1, research only)

- **Question** (founder-approved plan item G1): how much is request capacity worth to the Lighter market maker? Pre-registered
  `research/preregistered/2026-11-04_mm_request_capacity.md`; mm_lab (pinned registry, 4 looks, k 40–43), in-sample 26–29 Oct,
  10 coins, $14, `rate_limit.accounts` 1 / 2 / 5 / 10 at 60 req/min; width 8 = ideas, frozen = the cards' same-size baselines.
- **Curve (w8 net bps / P&L):** 1 acct +0.40 / +$1.24 · 2 +0.46 / +$1.45 · **5 +5.18 / +$15.15** · 10 +4.69 / +$13.28.
  Frozen: −1.94 · +0.99 · +1.93 · +1.27. Gain comes from markout (−0.88 → −0.56 bps at 10 s), not from more fills.
  1 and 10 accounts reproduce cb1103 and the 11-03 per-market screen exactly.
- **Verdict (own rule):** 5 accounts PASS (paired 4-h block t 2.86 ≥ 2.64); 2 FAIL (t 0.03); 10 FAIL narrowly (t 2.56). Flattens at 5.
  All four mm_lab cards FAIL the registry bar (t needed ~4.2) — in-sample candidate only, no holdout opened.
- **Practical:** Standard tier, main + 4 sub-accounts — once Lighter confirms the 60/min limit is per account (not per L1/IP).
  Premium cannot be judged by mm_lab (no fee/quota fields); arithmetic: the strategy needs 16–20× the credits one L1 earns,
  and the quota is shared across sub-accounts, so Premium adds no capacity. Report: `research/mm_request_capacity_2026-11-04.md`.

## 2026-11-04 — Funded account on trend days only: FAIL — trend days trade less, they do not earn more (research only)

- **Question** (founder: "if we have a funded account, only trade it on days where we are trending, and trade it with strategies that
  would generate us the most"). Pre-registered in `research/preregistered/2026-11-04_funded_trend_days.md`.
- **Programs** `research/programs/funded_trend_days.cpp` (built in `build-ftd/`, not `build/`: day state, the walk-forward trend-day
  model ported from vol_trend_model, trend-day entries → `research/programs/out/ftd/`) and `research/programs/funded_trend_days.py` →
  `research/programs/out/funded_trend_days.txt`: 9 trend filters known at decision time × 11 strategies / books × 1-3 MNQ through a fresh
  Lucid Flex 50K funded account (DLL flatten fixed), walk-forward 2017-24, random-filter controls, quarter-block CIs, holdout 2025.
- **Result: FAIL** (walk-forward track blows up 42 % of accounts before a first payout vs 34 % for the current gap retest 2 MNQ). For the
  gap retest, cascade, 10:00 pair, weak-day long and book M every trend filter is at or below a random filter that skips the same share
  of days. The walk-forward picked the flag-mid bull flag at 3 MNQ (+$382 [+140, +635] a year at half edge, but +$258 of that at zero
  edge, full-history-designed limit-entry rule, weak 2022-25) — a readiness candidate, not an account change. Report:
  `research/funded_trend_days_2026-11-04.md`; ledger row in `research/README.md`.
- Nothing live, no config, unit, executor or `build/` touched.

## 2026-11-04 — ORB with a model that predicts the break: FAIL, 0 of 30 (research only)

- **Question** (founder: "test orb with a model that predicts the break"): NQ ORB 5/15/30 where a model predicts (a) which side
  breaks first and (b) whether the break follows through (+1R before −1R) before the trade is taken. Pre-registered in
  `research/preregistered/2026-11-04_orb_break_model.md` (one disclosed amendment: ATR14 aligned to edge_lab's 14-RTH-range
  definition after the first run; that run, also 0 of 30, is kept as `out/orb_break_model_trueatr.txt`).
- **Program** `research/programs/orb_break_model.py` → `research/programs/out/orb_break_model.txt` (Python, numpy/sklearn,
  depth-2 boosted trees with `edge_lab meta`'s settings + logistic baseline, walk-forward by year 2013-24, readiness-v2 cost at
  today's size, controls: plain ORB, random direction, 20 shuffled-label refits, random skip at the same rate).
- **Result: 0 of 30 cells pass; the sealed 2025-26 holdout was not opened.** The break side is predictable (AUC 0.78-0.84) only
  through where price sits in the range at the decision time, and taking that side loses like plain ORB. Follow-through is not
  predictable (AUC 0.51-0.54). The best cells (+3 … +5 pts/trade, t ≤ 1.3) earn less than the model-free gap-side ORB — the
  known opening-move family. Report: `research/orb_break_model_2026-11-04.md`; ledger row in `research/README.md`.
- Nothing built, no config, unit, executor or `build/` touched.

## 2026-11-04 — 10:00 latency cost recheck: live fills cannot test it (research only)

- **Question** (founder-approved audit item): is the readiness model's 10:00 cost (0.91 + 0.45 + 0.010 × ATR ≈ **4.43 pts per MNQ**
  at ATR 307, `research/programs/readiness.cpp:56-60`) too high against the ≈ 1.3 pts measured all-in?
- **Answer: the live sample is empty.** The only real label (`tradeify`) has 40 usable fills, **0 of them at 09:55-10:05 ET**. Signed
  costs at other times: entries −0.25 pt vs trigger (95 % CI −0.81 … +0.24, n 40), stop exits +0.82 (CI +0.38 … +1.41, n 38) →
  all-in ≈ 0.7-1.5 pts, slightly below the model's non-10:00 cost (1.97 / 2.47). Those entries do not carry the 10:00 opening
  rush, so they say nothing about the 10:00 term; its source (37 months MBO, 197 signals: +2.0-2.8 pts at 250 ms, +3.6-3.9 at
  1 s) and our live arrival time (0.34-0.60 s after the minute) are consistent with it. Own-tick check on the 4 real pair signal
  days in our feed: +0.9 pt at 250 ms, +1.9 at 500 ms (n 4, inconclusive).
- No re-score, no pre-registration, no readiness verdict changed. Report: `research/cost_1000_recheck_2026-11-04.md`.

---

## 2026-11-03 — Market-making market screen (venue × class × market): no screening rule holds (research only)

- **Question** (founder: "multiple exchanges, multiple finance instruments"): which venue, instrument class and
  market makes our market maker money, and which market features predict it. Pre-registered in
  `research/preregistered/2026-11-03_mm_market_screen.md`; report `research/mm_market_screen_2026-11-03.md`.
- **Runs**: `build-exp/mm_lab` (read-only), in-sample only, scratch registries, frozen and width-8 at $14 on every
  market with in-sample data. Lighter 24 markets (one account each); Extended 32, Aster 37, Paradex 23 (23 h each);
  hyperliquid_hist 27 (12 month-firsts). Outputs `data/mm_lab/runs/screen1103_*`. Feature reader and analysis are in
  `research/programs/mm_screen_*`, data in `research/programs/out/mm_screen_2026-11-03/`.
- **Results**: 0 of 56 market cards pass (best t 2.17 vs 3.6 needed). No class cell passes. Memes are + on Lighter
  and − on Aster and Hyperliquid; majors ≈ 0 everywhere. No feature (spread in ticks or bps, trades/min, $ volume,
  volatility, tick size, depth) keeps its sign across venues. Four Lighter-chosen "quote only if spread/volume …"
  rules all flip on Extended or Aster. Hyperliquid frozen is positive on 4 of 12 days. Paradex −946 bps is a
  shell-archive artefact, not a result.
- **Gap in the data**: every Lighter stock, FX, commodity and index perp (and BTC/ETH/SOL) started recording on or
  after 30 Oct, inside Lighter's sealed holdout. The instrument-class question cannot be answered in-sample. A
  per-market split for those markets is the founder's call.
- **The one lever that moved P&L**: request budget. On the same 10 Lighter coins, window and size, one account per
  market gives frozen +$7.05 / +1.27 bps (w8 +$13.28 / +4.69). One shared account gives −$10.66 / −1.94
  (w8 +$1.24 / +0.40). This is in-sample, not a PASS. Next step: a pre-registered mm_lab idea with
  `rate_limit.accounts` 2/5/10.

## 2026-11-03 — Lighter fill-toxicity model: FAIL (research only, `build-exp/mm_toxicity`)

- **Question** (founder "start all three", idea 1): can the state known while a quote rests predict which maker fills will have a
  negative 10 s markout, well enough that pulling them beats the frozen baseline after losing the good fills too?
  Pre-registered in `research/preregistered/2026-11-03_mm_fill_toxicity.md` before any row was produced.
- **New tool** `src/dex/mm_toxicity_main.cpp` (built by hand, no CMake target:
  `c++ -O3 -std=gnu++20 -Isrc -DMM_LAB_REPO=\"$PWD\" src/dex/mm_toxicity_main.cpp -o build-exp/mm_toxicity -lzstd -lz -lpthread`).
  `dump` = mm_lab's frozen baseline with standard execution (NoCross, 145/445 ms, shared rate limit). It writes one row per
  resting fill: the causal frame at fill time − 445 ms (side-signed), our own inventory and seconds since our previous fill, and
  the 1 / 10 / 60 s markouts. It refuses to read past the frozen boundary.
  `model` = meta.hpp GBM + ridge. Splits are walk-forward by day and unseen coins; the pull rule is "prediction < 0".
  Controls are random pull at the same rate (200 seeds) and shuffled labels (20 seeds).
- **Data**: Lighter in-sample 26–29 Oct, $14, 4,263 fills over 10 coins (ZRO TIA ENA HBAR SUI DOGE have no in-sample days).
  Mean mk10 −0.77 bps. Files: `data/mm_tox/` (CSV + `report_1103.json`).
- **Result**:
  - Walk-forward: AUC 0.59, gain +$3.45 vs random p95 +$3.01, but shuffled-label max +$3.57 → FAIL.
  - Unseen coins: AUC 0.56, gain +$3.29 < random p95 +$3.53 → FAIL.
  - **Every prediction decile has a negative markout**, including the best one. The model only says "trade less" (it pulls 70–76 %),
    and a model trained on noise says the same thing.
  - Gain is spread over many features, so there is no 1–3-feature rule. No `mm_lab run` was made (none was due on an offline FAIL),
    so no alpha was spent.
  - This agrees with mm_rl (10-28) and mm_fairlab: the adverse selection is everywhere, not in a predictable state.

---

## 2026-11-03 — mm_live audit fixes: guardian alerts a flat-dead main, Lighter liquidations parsed once, live code into git

- **Guardian (`scripts/mm_guardian.sh`)**: a main engine that died FLAT was silent everywhere (`mm_live_watch.sh` only checks
  local instances and is skipped under `NO_DEPLOY_MM`; the guardian logged "nothing to do"). It now alerts once
  "🔴 mm_live <name> DOWN … flat" when the Tokyo unit is ENABLED (meant to run) and once "✅ back up" — a unit disabled on
  purpose (AVAX, BNB parked) stays quiet; unreadable unit state counts as enabled. Dry-run checked on tia/bnb/avax; the
  down and back-up paths exercised against a missing status file and a stubbed notifier.
- **`lighter::parse_trades` (`src/dex/lighter_feed.hpp`)**: Lighter lists every liquidation in BOTH `trades` (type
  "liquidation") and `liquidation_trades` with the same `trade_id` (verified on the 29 Oct archive), so mm_lab, mm_sim,
  mm_paper and the recorder replay counted each liquidation twice (0.1–0.5 % of volume). One print per `trade_id` now;
  test `a_liquidation_listed_in_both_lists_is_one_print` (36/36). Live mm_live only uses it for trade timestamps — no
  behaviour change there. The paper engines (`build/mm_paper`) pick it up at their next rebuild + restart (not done).
- **Live code in git**: the engine as deployed on Tokyo (`src/dex/live/engine.hpp`, `mm_live_config.hpp`,
  `tests/dex/test_mm_live.cpp` — checksums identical to Tokyo), `config/mm_live_{tia,bnb,avax}_tokyo.json` (BNB taken
  from Tokyo: the local copy lacked the 11-02 quota settings `min_place_gap_ms 10000`, `deadman_rearm_s 100`),
  `config/mm_live_tia_tokyo_guardian.json`, `deploy/mm-guardian-tia.{service,timer}` (were only installed, not in
  `deploy/`). Tokyo itself still runs an uncommitted tree on 498ebe4 — pull this commit there at the next restart.

## 2026-11-03 — mm_flowlab: Lighter counterparty toxicity + liquidations (research, all FAIL as features)

* New research tool `src/dex/mm_flowlab_main.cpp` (CMake `mm_flowlab`; in-sample 26–29 Oct only — refuses days at/after the
  frozen lighter boundary). Pre-registered in `research/preregistered/2026-11-03_mm_counterparty_liquidations.md`; report
  `research/mm_flowlab_2026-11-03.md`, output `data/mm_flowlab/run_2026-11-03.md`.
* **Toxicity is concentrated and persistent, but not actionable:** per coin the top 10 takers carry 69–98 % of makers' losses;
  yesterday's top-10 list stays toxic (listed fills m10 −1.11 bps vs +3.96 for the rest, beats random-list and shuffled-label
  controls on 3/3 walk-forward days — secondary N=10 PASS; the primary N=50 list FAILs). The causal proxy "a listed taker traded in
  [t−2 s, t−445 ms]" marks the market's BEST fills (+5…+10 bps) — pulling on it loses (A4 FAIL). No cross-coin bot overlap beyond chance.
* **Liquidations:** rare (26 bursts ≥ $500 in 4 days on 10 coins); no continuation (60 s −27 bps, t −1.7, leans revert);
  run-over-side maker fills after a burst earned +42.7 bps → widening would have lost (B2/B3 FAIL). No mm_lab feature proposed.
* Side finding (not changed): `lighter_feed.hpp` `parse_trades()` counts every liquidation twice (it is in both `trades[]` and
  `liquidation_trades[]`, 166/166) — mm_lab/mm_sim/mm_paper replay those prints double.
* Coins ZRO TIA ENA HBAR SUI DOGE BTC ETH SOL have no in-sample Lighter day (archives start 30 Oct = holdout).

---

## 2026-11-03 — mm research: fair-price refit on 4 in-sample days (walk-forward) — FAILS the pre-registered rule, no mm_lab idea

* **`mm_fairlab walk`** (new mode, `src/dex/mm_fairlab_main.cpp`): multi-day walk-forward on mm_lab's OWN causal frame
  (`compute_frame` + mm_lab's loaders, Binance history + 135 ms else the live archive), 250 ms grid, unavailable features = 0, ridge
  from per coin-day sufficient statistics (folds and subsets free). Refuses any day at or after lighter's frozen holdout boundary
  and excluded days. `--fit D,… --fit-out F` writes pooled coefficients. Pre-registered:
  `research/preregistered/2026-11-03_mm_fair_refit.md`; output `data/mm_fairlab/2026-11-03_walk.{md,json,log}`,
  `data/mm_fairlab/2026-11-03_fit_26_27.json`.
* **Result** (Lighter, 10 coins, 26–29 Oct only): 10 s out-of-sample R² pool_all 0.38 / 0.25 / 0.37 % (folds 26→27, 26–27→28,
  26–28→29), but only 5/10 coins positive on 28 Oct for every candidate (rule ≥ 55 %) → **no model carried, mm_lab not run, no
  alpha spent**. R² is ~5× below the one-day run's 1.5 %; more data helped one fold (0.25 vs 0.03 previous-day-only) and not the
  other (0.373 vs 0.377). Only the Binance moves (`bn_lead_bps@500/1000`) are positive on every fold and every coin.
* **mm_lab fair type `linear`** (`src/dex/mm_lab.hpp`, documented in the idea-JSON section): fair = mid × (1 + (intercept +
  Σ βᵢ xᵢ)/1e4) over causal FEATURES (windowed as `name@W`; state features and funding refused; unavailable term = 0; 1–20 terms,
  |β| ≤ 100, |intercept| ≤ 50 bps; neighbours = each non-zero β × 0.75 / × 1.25). Test
  `linear_fair_parses_refuses_varies_and_reproduces_the_anchor` (β = −1 on `bn_basis_bps` reproduces `bn_anchor` k 1 exactly);
  `test_mm_lab` 34/34. Built before the walk result; currently unused.

## 2026-11-03 — mm: live moved to TIA, daily what-to-trade list, AI/chip paper test, fair-price ideas judged (all FAIL)

* **Live = TIA** (Tokyo `mm-live@tia_tokyo`, `config/mm_live_tia_tokyo.json`: $14 quotes, 1 quote, 10x, stops −0.5/−2.5/−5;
  account $29.89 after a $20 deposit from Base). BNB first refused twice: the probe's smallest valid order ($13.93) exceeded the
  $12 cap (cap → $15) and BNB's leverage was not set in the app; BNB is then a busy market that lost on both paper copies.
  New generic `~/switch_to.sh <name>` on Tokyo (stops every mm-live@*, checks flat, 75 s, probe, starts live only on probe
  PASS). Config `min_quote` must equal Lighter's (TIA/OP are "10", not "10.50") or the engine refuses ("market metadata
  differs"). A fresh market has no leverage entry until it is set in the app — the engine halts until then.
  Guardian `mm-guardian-tia.timer` (home box). **Arming:** home `ARM_MAINNET` dated 10-26 has expired → every guardian's
  config is refused (they cannot flatten); Tokyo's (10-30) expires after 11-06 — re-arm is the founder's.
* **Daily list** `scripts/mm_trade_list.sh` (rule in its header: 7 complete days on paper_tokstd100 / prem44inv3 / bn / ai8,
  net > 0 + ≥ 60 % positive days + ≥ 3 days + ≥ 20 fills on every copy, not one of the 8 busiest) → `data/mm_gates/trade_list/`,
  run from `mm_gates.sh` (00:10 UTC) with one Telegram line. First list: TIA, ARB, TRX, FIL, GRAM (≈ 3 days of data).
* **Paper `paper_ai8`** (`deploy/mm-paper-ai8-local.service`): the live setting without the Binance pull on NVDA, AMD,
  SKHYNIXUSD, SNDK, MU, SOXL, ANTHROPIC, PLTR (all already in the recorder). Judge after ~1 week.
* **Fair-price ideas** (`research/mm_ideas/2026-11-03_fair_price.json`, mm_lab in-sample, Lighter, $14, 10 coins / 40
  coin-days, Standard latency judge): Binance anchor k 0.5 −1.36 bps (Δ +0.58 vs base −1.94), equal mid/Binance blend
  identical (it IS anchor k 0.5 — redundant), trade-flow 1-tick shift −0.38 (Δ +1.57, best), 2-tick widen on 1-min vol
  > 20 bps −1.57 (Δ +0.37). All FAIL (net ≤ 0, t far below needed, every neighbour fails). Depth-weighted price untestable
  (no feature). Registry +4.

## 2026-11-03 — TrendStrategy: an early-close session is no longer "yesterday" (E1); payout_sim Lucid/Growth rule fixes

- **E1 (found 2026-11-02 in the take/skip feature parity):** at the 18:00 ET rollover the engine rolled ANY regular session in as
  the prior day, including CME early closes (13:00/13:15 ET around holidays). edge_lab's prior day is the last FULL session
  (`Day::ok`, ≥ 350 RTH bars), so on ~9 sessions a year the gap, prior-day high/low/close/IBS/range, the gap side of `path_dir`
  and `gap_or_retest`, the hold filters and the take/skip features all used the early-close session. Now (`session` = `rth`) a
  session that never traded at or after 15:30 ET is skipped — the previous full session stays "yesterday" and a
  `[TREND] early-close RTH session` line is logged. `globex` / `window` anchors unchanged.
- Tests: `test_trend_strategy` gains two (gap measured from the full session after a 13:00 close; control with a full middle day);
  nine synthetic fixtures that ended "yesterday" in the morning now close it at 15:59 (`close_rth()`), same prices.
- Proof over 2011-07 → 2026-03 (`lucid50flex_multi` config, research/programs/multi_replay.cpp with every session fed and entries
  halted on early closes, as the executor does): trades differing from the research day list fell from 33 → 12 lines (eval) and
  55 → 12 (funded). The remaining 12 are the 2015-09/10 NQ data hole (stale ATR) and one 2011 session with missing bars that still
  reached the close — no early closes.
- `src/paper/payout_sim.hpp`: Tradeify Growth trails END-of-day (was intraday); Lucid's $500 minimum applies to the payout itself, the
  90/10 split to the cash paid (`cash_split`), not to the balance; Topstep profit share 50 % + 90 % split. `test_payout_sim` +4 checks.
- Funded take/skip model NOT added to `mode multi` (research/preregistered/2026-11-03_funded_takeskip.md: it does not help the 0.75 R leg).

## 2026-11-02 — mm_live: Premium quota lives on the free slot; guardian alerts on "up but not quoting"

**2026-11-03 verified live** (run 23, 11:39 UTC, quota 0): every paid tx (startup cancel-all, dead-man arm, creates) answered `didn't use volume quota`, ≥16 s apart, no 429, sticky halt cleared. Restart gotcha: the shutdown cancel-all 429s and persists a 60 s backoff (`state/rate_window.json`), so the first start refuses with "orderBookDetails unavailable (rate budget)" and systemd's 30 s retry gets through; `~ubuntu/premium_restart.sh` now waits for a fresh status file instead of printing the previous run's.

**2026-11-03 BNB switch refused, fixed:** `switch_to_bnb.sh` (run at 14:46 UTC, collateral still $4.14) 429'd — AVAX's shutdown cancel-all used the free slot 6 s before the probe's startup cancel-all — and the probe would have failed anyway: it sent dead-man arm, create and re-arm back to back. Probe mode now waits for the free slot before its create (yielding to a due re-arm) and before the re-arm (polling REST only after the wait); test `probe_honours_the_quota_free_gap` (fails on the old probe). `~ubuntu/switch_to_bnb.sh` waits 75 s before the probe and 20 s before the live start (backup `.bak-20261103`). Tokyo rebuilt, 76/76 (soak skipped).

- **What happened (run 20, Tokyo AVAX):** the Premium volume quota ran from ~1,000 to 0 by 01:32 UTC 2026-11-01 (each
  create and each dead-man re-arm costs a credit; 1 fill/day earned ~5 back). Lighter then answered 429, the
  `rate_limit_burst` sticky halt fired, and the engine sat up-but-idle for ~33 h. The guardian kept logging "main up".
- `engine.quota_free_gap_s` (0 = off; 15..60 and ≤ deadman_rearm_s/2): every quota-priced tx (create, modify,
  cancel-all incl. the dead-man re-arm) is spaced at least this far apart, one at a time, and creates give the re-arm
  the slot when it falls due — so quoting runs on Lighter's free one-tx-per-15-s. Cancels and the position-stop flatten
  are never held. Status: `quota_held`, `quota_free_gap_ms`. Tests `quota_free_gap_spaces_every_paid_tx_and_keeps_the_deadman`
  (fails with the gap off) and `quota_free_gap_config_is_bounded`; test_mm_live 75/75 home, 74/74 Tokyo (soak skipped there).
- Tokyo `config/mm_live_{avax,bnb,bnb_probe}_tokyo.json` set `quota_free_gap_s: 16` (backups `*.pre-quotagap-20261102`);
  binary rebuilt on Tokyo. Takes effect on the next restart (`/home/ubuntu/premium_restart.sh`), which also clears the halt.
- `scripts/mm_guardian.sh`: while the main is up, reads its status; `quoting=false` for `GUARD_IDLE_MAX` s (1800)
  → one Telegram alert naming `quoting_block`, one "quoting again" when it clears. Never acts on it.
- deploy/mm-guardian-avax.service: header comment said bnb/BNB (copy slip) — fixed and reinstalled.

## 2026-11-02 (night, 7) — mass web search: six lanes, 46 ideas, nothing ready

Founder: "launch many agents to do an internet mass search to find ideas for us to test". Six agents, one lane each
(academic, practitioner, flows, microstructure, cross-market, quant blogs + exits), each pre-registered its rules in
`research/preregistered/2026-11-02_mass_<lane>.md` before running and wrote specs `research/ideas/m1_…m6_*.json` (cut at
2024-12); `build-exp/edge_lab` at 2 threads + readiness v2 only, nothing tuned after a verdict. 46 ideas, ~180 variants:
**no new idea is RESEARCH-READY** (one ledger row per lane in `research/README.md`). Closest: `m3_volctl_close` (short late
in the session after a ≥ 1 ATR day — the vol-control rebalance flow) passes R1-R8 incl. the sealed holdout and fails R9 only
(t 1.6); a forward-record candidate, not a trade. Exits on the funded gap retest: those that raise R slow the first payout
(1.6 → 2.8-5.4 months) under the 5-day / 35 % rule — the 0.75R target stays. Pipeline notes found on the way: (1) the first
session after each quarterly expiry carries a roll gap (+0.34 ATR on average, 16.9 ATR on 2026-09-22) that `!rollwin` does not
exclude; (2) the edge_lab cache ends 2026-10-16, a week short of R8's holdout end; (3) cache epochs are ET wall clock — do not
convert time zones when computing features outside edge_lab; (4) per-trade block prints exist only in the raw MBO files.

## 2026-11-02 (night, 6) — web ideas round 2: eight new intraday ideas, none ready

Founder: "more ideas" after round 1. `research/preregistered/2026-11-02_web_ideas_2.md` (written before the run) lists 14
candidates from a second web search; the ones already in the ledger are named and not re-run. Tested: six edge_lab specs
`research/ideas/w2_*.json` (cut at 2024-12) — gap fade by yesterday's sign × Monday (Yu-Rentzler-Wolf), month-end pension
rebalance into the close, Dalton open-rejection-reverse, overnight-inventory correction to the night midpoint, VWAP stretch fade
on low relative volume, 5-minute squeeze breakout — and two scratch families needing outside dates: Treasury coupon-auction
days (Treasury FiscalData auction calendar, 13:00 ET) and the session after a holiday. 38 variants, `build-exp/edge_lab` only,
scored with readiness v2 (`research/programs/readiness.cpp` as fixed in night, 5). **All NOT READY** (ledger row in
research/README.md; best walk-forward +0.03 R PF 1.04, t 0.6). No passer, so the 25K model was not re-run. Two specs are positive
in the sealed 2025-26 holdout only (gap fade +0.26 R t 2.0, inventory +0.30 R) — recorded, not adopted. No code, config or service
changed.

---

## 2026-11-02 (night, 5) — readiness v2 fix: gross points read as written

`research/programs/readiness.cpp` rebuilt each edge_lab trade's gross as net + 1.5 while edge_lab charges 1.0 pt per NQ trade, so
every trade carried +0.5 pt of phantom profit (found by the web-ideas research agent). It now reads `gross_pts`. Re-scored:
142 of 848 NQ ideas RESEARCH-READY (was 166); the book list 9 → 7 (cascade_noon and mom_scan_3_pb drop); the funded gap retest
0.75R misses R2 by a hair (0.0799 R vs 0.08). The 25K account sims used gross_pts directly and are unchanged.

---

## 2026-11-02 (night, 4) — monitoring for the multi bot: daily parity, multi-aware audit and readiness

- `scripts/multi_parity.sh <account> [date]` + `research/programs/multi_replay.cpp`: replays the session from a private bars_1m
  export (never the research cache) through the account's config and phase and compares entries with the executor's
  `[TREND multi]` lines (mode, side, minute ±1); grid-notify on a mismatch; "not compared" when the executor was not running.
  Units `deploy/multi-parity@.{service,timer}` (16:20 ET weekdays) — NOT installed (founder installs; command in
  docs/pd25k_go_live.md).
- `scripts/execution_audit.sh`: accounts other than tradeify write `<account>-<date>.json` (a test run on prop25k_multi had
  overwritten tradeify's 2026-10-30.json — regenerated from the same logs); multi checks qty within 1 … qty_max.
- `scripts/pre_rth_check.sh`: multi summary shows phase, per-mode sizes, the volatility reference and the cap.
- docs/pd25k_go_live.md: monitoring table, go-live enables, the 2026-12-10 roll to MNQH7.

---

## 2026-11-02 (night, 3) — multi: volatility sizing (`multi_atr_ref`)

Founder: "build the volatility sizing". A context-filter audit found every 25K sim scaled history to today's ATR, i.e. constant $
risk per trade, while `multi` traded fixed contracts.

- `TrendConfig::multi_atr_ref` (> 0): a mode's `multi_qty_*` size holds at that day ATR and is scaled by ref / the day's ATR,
  rounded to the nearest contract, at least 1 (`multi_units()`); the order manager still caps at `qty_max`. 0 = fixed contracts.
  The executor logs the setting at startup; `multi_error()` refuses a negative ref.
- Configs (dry): `prop25k_multi` and `lucid50_multi` set `multi_atr_ref` 307 (the sims' reference), `qty_max` 10 / 16.
- Tests: 6 new in `tests/execution/test_trend_strategy.cpp` (rounding, the floor of 1, size-0 modes, parse, refusal, the size sent
  on a real entry). `make hermes` 23/23.
- Replay on real prices 2020-26 (engine trades, today's measured costs, the 25K rules): fixed contracts → median first payout
  2.3 months, 62 % ≤ 3 months, $1,396/yr; volatility sizing → **2.0 months, 74 %, $2,105/yr** (uncapped 1.9). The 1.6-month figure
  quoted earlier assumed fractional, perfectly constant risk. 2025-26 sizes: eval 2-7 contracts (median 4), funded 1-3 (median 2).

---

## 2026-11-02 (night, 2) — multi: the funded phase trades the gap retest at 0.75R

Founder: "getting paid asap is a priority" → "yes build it". Running all 166 readiness-v2 research-ready ideas through the 25K
account test found one faster funded strategy: the gap retest with a 0.75R target (spec hw_gap_or_retest_rr075_s1, stop fixed at
0.35 ATR) — median first payout 1.6 months vs 2.1 for the funded pair, 83 % paid within 3 months vs 64 %, faster in every
start-year group (2022-23: 1.8 vs 3.8 months).

- `src/execution/trend_strategy.hpp`: `gap_or_retest` is an allowed mode inside `multi`; multi builds its 5-minute bars from the
  1-minute stream on the clock grid (`multi_agg5`, a bucket with a missing minute is dropped); new `gr_skip_rollwin` (default off —
  existing gap_or_retest configs unchanged) = the research spec's `!rollwin`; multi refuses gap_or_retest with conv_size / ts_model.
- `config/prop25k_multi_config.json` (dry run): funded = gap retest 2 MNQ, 0.75R, `lf_stop_atr` 0.35; eval unchanged (pair 4 +
  cascade 4 + weak-day 4).
- Tests: 6 new in `tests/execution/test_trend_strategy.cpp` (parse, refusal, funded entry from 1-minute bars at the 09:45 bar's
  close with 2 contracts / 0.35 ATR / 0.75R, eval size 0, roll-window skip on and off).
- Parity: the engine replayed 2011-26 in the funded phase takes the research trade on 1,604 of 1,605 days (same side and minute);
  13 extra engine trades sit on days after research data holes (Sept 2015, Sept-Oct 2026). `make hermes` 23/23.

---

## 2026-11-02 (night) — readiness standard v2: the tests were rejecting real strategies

Founder: "launch many agents to see what in the sequence we are doing wrong" → "fix the tests and re-score everything".
Six independent audits (gate power with planted edges, data, fills/costs from 37 months of MBO + live fills, the account
simulator, search-space blind spots, every rejected strategy). Fixed:

- **Costs at today's terms** (`research/programs/readiness.cpp`, `docs/readiness_standard.md` v2): every trade is its gross
  move in ATR units minus TODAY's measured cost — MNQ 0.91 commission + 0.45 + k × ATR (k 0.010 for 10:00-minute entries, 0.002
  otherwise) + 0.5 on a stop exit. v1 charged a flat 1.5 pts in each era's points, ~8× today's cost in 2011-15 once scaled.
  R5 now doubles the model (v1's 3.5 pts came from a retracted unsigned slippage figure).
- **R8 holdout** fails only on evidence of a loss (t < −1); v1's "net > 0" passed ~45 % of zero-edge rules.
- **edge_lab controls** (`src/research/edge_lab.hpp`): the random-time draw starts at the real entry (earlier bars on a day picked
  by a later check were look-ahead) and the random-day pool excludes the rule's own signal days. Test in
  `tests/research/test_edge_lab.cpp` (fails on the old code).
- **Payout sim** (`src/paper/payout_sim.hpp`): the daily loss limit flattens before the floor is tested (an MAE deeper than the
  DLL used to fail accounts the DLL would have stopped); tests updated.
- `scripts/readiness.sh --all` scores every NQ idea → `data/readiness/all/`. v1 scorecard kept as `data/readiness/scorecard_v1.*`.

Result on the 19 scored setups: research-ready 1 → 9 (so_cascade, cascade_noon, strong_open, gap_or_retest, gap_breakout,
bdh_opt, flag5_trend, mom_scan_3_pb, es_cascade; scalp_m1_1000 still fails — the 10:00 latency cost is real). Most specs were
designed with 2025-26 visible: research-ready means build and paper-test, not trade.

---

## 2026-11-02 (evening) — trend mode `multi`: one executor runs the 10:00 pair + weak-day long + cascade on one account

Founder: "this looks promising" (evaluation = pair 4 + weak-day 2 + cascade 2 MNQ, funded = pair 2) → "build and validate
everything. every sequence of the end to end pipeline". Research: research/README.md 2026-11-02 rows ("Making the first payout
faster", its fixed-setting CORRECTION, and the end-to-end validation row).

- `TrendConfig` mode `multi`: `modes` (comma list, priority order; allowed path_dir, opening_drive, hold — all 1-minute),
  `multi_phase` eval | funded, per mode `multi_qty_eval_<m>` / `multi_qty_funded_<m>` (0 = off in that phase), `multi_tp_r_<m>`
  (0 = no target, absent = config tp_r) and `multi_stop_<m>` (fallback stop when the mode sends none — required for hold).
  Every listed mode runs on each 1-minute bar; ONE position at a time (the shared in_position gate), earliest entry wins.
  `multi_error()` refuses a bad setup in the executor and the paper runner; the executor also refuses qty_max below the
  largest size and logs `multi phase=… sizes: …`. `pos_mode()` = the mode that opened the position (the hold-exit checks
  follow it). 9 tests.
- Per-trade R target: `TrendStrategy::take_tp_r()` → `OrderManager::set_entry_tp_r()` (live) and `PaperBroker::set_tp_r()` /
  `set_entry_units()` (paper; only called for multi, so every other paper strategy keeps its size). 3 tests. A position recovered
  after a restart falls back to the config's tp_r (the configs set 1 = the pair's).
- BUG found by the end-to-end replay and fixed before anything ran: a mode that computes a stop but cannot enter (the cascade at
  09:50 while the weak-day hold is in position) left `stop_dist_` set, and the NEXT day's hold entry took that 29-pt stop
  instead of its no-stop. `multi` clears the per-trade stop before each mode runs (flat only). Regression test proven to fail
  without the fix.
- Validation (scratch harnesses, results in research/README.md): mode parity vs edge_lab 2011-26 — weak-day 363/369 days,
  cascade 2,410/2,419 (stop equal 1,728/1,728), pair 356/358 (stop equal 356/356); differences = threshold ties and the day after a
  holiday short session. End-to-end replay of `config/prop25k_multi_config.json` 2020-26 through the account sim: median first
  payout 3.0 months, ≤3 months 50 %, ≤6 months 77 %, net $1,982/yr vs the research trade lists' 3.0 / 51 % / 80 % / $1,814.
  Paper engine replay of the same setup over the collector's sessions 2026-09-22 … 10-30: sizes / stops / 3R targets carried,
  11 of 14 trades identical to the replay driver (the 3 are cascade threshold cases on the collector's first weeks, whose
  session_stats ATR rests on < 14 sessions).
- `config/prop25k_multi_config.json` (dry run, unit `nq-executor-local@prop25k_multi`, label `prop25k_multi_dry`): eval phase,
  hold_entry_hhmm 929 (= the research's 09:30 open), broker_room_guard false, existing Tradeify login only because a dry run opens
  no Rithmic session. Set `multi_phase` to `funded` once the evaluation passes.

## 2026-11-02 — new 25K prep: `broker_room_guard` switch, trend mode `flag5`, three dry runs

Founder: "i want to buy an account and set this up" → "test all" → "add monday long and flag5 as dry runs". Research behind it:
research/README.md 2026-11-02 rows, research/programs/payout_levers_25k.cpp (+ out/payout_levers_25k.txt).

- `OrbConfig::broker_room_guard` (default true): false skips the broker-room entry gate (an entry whose full stop the room to the
  prop floor cannot absorb) — for a cheap $59 / $60-reset evaluation a failure costs a reset while a refused trade costs the edge
  (sim $1,819/yr vs $1,402 with the guard). The broker drawdown halt at the floor is unchanged; the startup risk line logs the state.
  1 test. Found while preparing it: the path_dir configs carried `sl_points` 1000, which the guard sizes from — every live entry would
  have been refused; the new configs use 100 (fallback only; path_dir sends its own 0.25-ATR stop).
- Trend mode `flag5` (`f5_m`, `f5_flag_ratio`, `f5_min_eff`, `f5_from`, `f5_to`) = edge_lab `flag5_trend`: the 5-minute flag WITH the
  day, stop the far side of the flag + 1 tick, target tp_r, no trade in the roll window. 4 tests; parity vs edge_lab on 2023-24
  (scratch replay of the 1m cache through TrendStrategy): 108/108 days same first trade and direction, 107 same minute.
- Configs (all `dry_run`): `prop25k` (the 10:00 pair 1R, eval 4 MNQ → funded 2, presence off, guard off; login/account are
  placeholders — not started), `prop25k_monday` (monday_long, hold 09:30 → 15:55, 1 MNQ, no stop) and `prop25k_flag5` (flag5, 2 MNQ,
  1.5R, ≤ 2 a day) — the last two run as `nq-executor-local@` units on the existing Tradeify login (a dry run opens no Rithmic session).
  Going live with more than the pair needs ONE combined executor (account lock).
- Golden replay re-frozen for the 2026-11-01 paper-fleet additions (+1 trade, `pd_both_1000__tp1_pres`).

## 2026-11-02 — take/skip feature log + two parity findings (research, no behaviour change)

- `trend_strategy.hpp` `take_skip_ok`: one extra LOG line per model evaluation with the 17 feature values in the model's order
  (`[TREND gap_or_retest] take/skip features dir=… px=… move=… gap=… …`) so live / paper / replay inputs can be diffed against
  edge_lab's `features.csv`. Built and tested in build-exp (`test_trend_strategy` ALL PASSED); `build/` untouched.
- FOUND (research/preregistered/2026-11-02_chain_gaps.md E1): after a market holiday the engine's prior-day features (`gap`,
  `room_pd`, `pibs`, `prng`, and `pret` the day after) are computed from the holiday's early-close session; the research skips sessions
  with < 350 RTH bars. 2 of 17 take/skip decisions flipped in the 2026-01 → 03 replay. Not fixed yet — the prev-day bookkeeping should
  skip early-close sessions.
- FOUND (E2): `config/prop25k_multi_config.json`'s gap retest (0.25-ATR stop, no `ts_model` — `multi` refuses it) earns +5.9 pts/trade
  against the researched leg's +15.2 on the same 614 days; the DP sizing table solved on the research book does not transfer to it.

## 2026-11-01 — gap retest: last-entry 11:30 + the take/skip model live; `sess_cont` (eu_close_cont); flag VWAP-slope gate

Founder: "do all" (apply the retest timing, build the passed-but-unbuilt pieces, keep testing). Research behind each piece is in
research/README.md (2026-11-01 rows) and research/preregistered/2026-11-01_*.md.

- `TrendConfig::gr_last_entry` (ET HHMM of the last 5-minute bar START that may take a gap retest; default 1355 = the old scan).
  `gor_early` (retests completed before 11:00) PASSES at +8.5 pts/trade vs `gor_late` +3.9 FAIL at controls, so the three gap-retest
  configs (`lucid_config`, `tradeify_gor_config`, `tradeify_pd25k_gor_config`) carry `gr_last_entry: 1125`. 4 tests.
- `src/execution/take_skip.hpp` — `TakeSkipModel`: the research take/skip GBM (src/research/meta.hpp) evaluated live from a text model
  file. `edge_lab meta SPEC --features <names> --export FILE` restricts the model to the named features and writes the fit on every
  trade; the live-computable set (move gap on_rng on_pos on_break vwap room_pd pullback rng_sofar pret pibs prng vix vixc1 vixpct flow
  dow) still passes all five meta gates on the gap retest (+16.1 vs +10.5 pts/trade on 788 of 1,131 signals, random skip 99.9 %,
  shuffled labels 100 %, 3/3 eras, prop fee $4,797 vs $2,565). `TrendConfig::ts_model` names the file; `gap_or_retest` computes the
  same features at the retest bar (`take_skip_feature`) and skips the day when the prediction is ≤ 0; a file that fails to load is
  logged and ignored. Model: `config/models/gap_or_retest_takeskip.txt` (150 trees, 1,352 trades 2011-26), on in the three configs.
  `prev2_close_` and `cum_vol_` added for the `pret` / `flow` features. 5 tests.
- Trend mode `sess_cont` (`sc_at` 1130, `sc_min_atr` 0.3, `sc_stop_atr` 0.3): at the 1-minute bar closing at sc_at go with the move
  since the 09:30 open when ≥ sc_min_atr × day ATR, stop sc_stop_atr × ATR, no target, flat at eod_flatten; one decision a day; the
  conviction / VIX sizing applies. A bar from before today's open is ignored (yesterday's 15:59 bar closes on today's first tick and
  would otherwise consume the decision — found by the unit test). edge_lab `eu_close_cont` PASS +5.2 pts/trade 2010-24, 2025-26 +23
  on 140; VIX-fall split +11.5 vs VIX-rise −1.5; 36 % day overlap with the gap retest, P&L corr +0.17, positive on the other days in
  every era. 5 tests.
- `TrendConfig::ft_vwap_slope_sd`: a flag is armed only when the RTH VWAP rose over the last 30 minutes by ≥ k × its standard
  deviation (edge_lab `fr_vwd`, the one flag confluence that held in 2025-26: +9.3 → +29.3 pts/trade). 2 tests.
- Paper twins (config/paper_fleet.json, previous copy config/archived/paper_fleet.pre-batch1101-20261101.json): `gap_or_retest__early`,
  `gap_or_retest__ts`, `gap_or_retest__live` (early + model + conviction/VIX sizing, qty_max 4), `eu_close_cont`, `eu_close_cont__vix`,
  `sig_flag_5m__vwd` (5m flag, no TAKE gate, pole ≥ 0.4 ATR, slope 0.2 SD). `paper-engine-local` restarted; the dry gap-retest
  executors restarted with the new settings (`--check-config` OK on all three).
- Research this session, none adopted: online round 2 (Mesfin arXiv 2605.04004 GMM controls, Zarattini ORB-5, pre-FOMC drift,
  value-area breakout / 80 % rule), batches 3-4 (initial-balance break = the gap trade entered later, big-gap tails, session-move
  time grid, release-day gap retest, Turnaround Tuesday, overnight-VWAP reference, opex afternoons, IB width), the AI Pathways 4h
  CHoCH video, the SharpeEdge portfolio video (method only). `make hermes-fast` 21/21.


## 2026-11-01 — path_dir `pd_source: "both"` + the Tradeify Select Daily 25K dry run

Founder: "want to take live 25k daily payouts". The payout sim's best series (research/programs/out/payout_hw, the 10:00 path ×
direction pair at 1R) takes the gap AND the momentum side — both fire at the same 10:00 close in the same direction on 95 of their
358 days since 2020, i.e. double size on those days. One executor per account, so:

- `TrendStrategy` path_dir: `pd_source: "both"` = one entry when either side qualifies (each side must also have price on its side
  of the open; a disagreement is logged and skipped — it cannot happen with these rules); `pd_unit_qty` > 0 sizes the entry
  `pd_unit_qty × agreeing sides` through `last_units()` (the executor caps with `qty_max`; 0 = config qty, unchanged). Single
  sources never set units. 7 new checks in `tests/execution/test_trend_strategy.cpp`.
- `config/tradeify_pd25k_config.json` (DRY RUN, label `tradeify_pd25k_dry`, unit `nq-executor-local@tradeify_pd25k`): 2 MNQ per
  side (2 or 4 MNQ), stop 0.25 ATR, 1R, one trade a day at 10:00, flat 15:55, $1,000 trail / −$500 daily. Account id and env are
  the EXISTING Tradeify login — replace with the new 25K account before going live.
- Paper: `pd_mom_1000__tp1`, `pd_gap_1000__tp1`, `pd_both_1000__tp1` (1R twins; paper sizes 1 contract). Backup
  `config/archived/paper_fleet.pre-tp1-20261101.json`.
- Presence trade (`pd_presence_qty` / `pd_presence_pts`, founder: "at least one trade a day"): no path_dir trade at 10:00 →
  1 MNQ in the direction of the move since 09:30, stop/target 10 pts; on in tradeify_pd25k (−4 pts/trade, ≈ −$8/day; 25K sim
  eval pass 73 % vs 87 %). 3 more checks in test_trend_strategy.
- `config/tradeify_pd25k_gor_config.json` (DRY RUN, label `tradeify_pd25k_gor_dry`): gap retest at 1 MNQ on the same 25K plan
  (sim: pass 80 %, $712/month, funded blown 60 %; at 2 MNQ it fails). Going live with two executors on one account needs a
  combined instance — the account-wide lock refuses a second live executor.
- Paper twins for the cost test: `__lim1` (1-tick limit entry, paper only) of the pair, the 10:00 scalp (`scalp_m1_1000`, new),
  gap retest and the cascade, plus 1R gap retest / cascade. Backup `config/archived/paper_fleet.pre-lim1-20261101.json`.
- 0.5R paper twins (founder: "find more high win rate trades" → "sure test"): `pd_mom_1000__tp05` (readiness pdm_mom_05r
  RESEARCH-READY, win 80 %) and `m1_10am_all__tp05` (m1_10am_all_05r, win 80 %). The VWAP-band variant (if_mom_vband_05r) has no
  paper mode yet → added the same day: path_dir `pd_vband_sd` (entry needs the close > k × the session VWAP SD beyond VWAP on the
  trade side; 0 = off, 2 checks in test_trend_strategy) and paper twin `if_mom_vband__tp05` (pd_vband_sd 1, 0.5R). Backup `config/archived/paper_fleet.pre-tp05-20261101.json`. On the 25K the 0.5R versions fail less but pay
  slower (research/README.md 2026-11-01).
- Go-live prep for the 25K (founder: "prepare the 25K to go live"): path_dir `pd_skip_rollwin` (default ON — no gap side from 3 days
  before to 6 days after the quarterly roll Thursday, the research `!rollwin`; NQ rolls to Z6 on 2026-12-10 → Dec 7-16 off;
  `TrendStrategy::roll_window_at` + 2 checks), templated safety timers `deploy/{pre-rth-check,execution-watch,execution-audit}@.{service,timer}`
  (installed, not enabled), checklist `docs/pd25k_go_live.md`. Paper engine and both 25K dry runs restarted on the new binary.
- Research the same day (research/README.md ledger 2026-10-31 / 11-01): EMA9×VWAP, half-hour periodicity, bond-yield shock — FAIL;
  1R re-specs of 21 setups — only the 10:00 family survives; daily fill trades lose −6 pts/trade and hurt every prop plan.

## 2026-10-31 — mm: Lighter volume quota modelled; Premium and Extended paper twins started

**Why.** Founder: "go" on the plan after the live AVAX re-evaluation (152 fills: +0.3 bps at the fill, −1.6 bps 10 s later,
−3.6 at 5 min; 68 % of maker fills arrived while our cancel was in flight) and the Lighter fee page (docs.lighter.xyz/
trading/trading-fees, read 2026-10-31): Standard 0/0 with a **300 ms** cancel/modify delay, Plus 0.5 bps + 300 ms, Premium
0.4 bps maker / 2.8 taker with **no** cancel or post-only delay but a **volume quota** (docs.lighter.xyz/developers/
reference/volume-quota): 1,000 starting credits, +1 per $2 traded, create / modify / cancel-all 1 credit, a single cancel
free, one free sendTx every 15 s. The simulator's Standard delay was already right (cancel 445 ms = 145 network + 300).

**Built.** `hl::VolumeQuota` + `Simulator::set_volume_quota` (src/dex/hl_mm.hpp; unset = unlimited, every existing run
unchanged): out of credit a create is not sent (new reason `no_quota`), a modify becomes a free cancel, fills and flattens
earn credit, a flatten is never refused. `mm_paper --volume-quota N` (one quota per account, shared by every market;
status.json `volume_quota {credit, paid_txs, free_txs, refused_txs}`). 4 tests (test_hl_mm 50/50).
`paper_prem100` now runs on the quota instead of Standard's 60/min limit and is installed with `paper_ext_stack`
(Extended, the stack without the HL guard, $11).

**First finding (minutes in).** paper_prem100 (44 markets, micro fair, $100) spent the whole 1,000-credit start in ~90 s
(1,050 paid, 489 refused after ~2 min) and is now quota-starved: on Premium the order-create rate, not the fee, is the
binding constraint at this market count — fewer markets / fewer requotes are needed before Premium can be judged.
The Tokyo guardian stays off: no guardian API key on this box, and its config's no_deploy_file (NO_DEPLOY_MM) now exists.

## 2026-10-31 — mm: Lighter first (Tokyo-Standard paper copy), Premium's volume quota found binding

**Why.** Founder: make the Lighter edge work first, then move to a maker-protecting venue like Bullet. The only edge on the
table is speed: Lighter holds takers (Standard 300 ms, Premium 140–160 ms) longer than makers' cancels (Standard 200 ms,
Premium 0 ms), but from home our cancels take 614 ms, so 81/94 live fills hit while our cancel was in flight.

**Built.** `mm-paper-tokstd100-local` (label `paper_tokstd100`): the stack + modify at $100 on Lighter STANDARD as it would run
from the Tokyo box — 210/210 ms place/cancel (venue 200 + ~10 network), maker 0, `--rate-limit 300` (60/min × main + 4
sub-accounts), the 44 screened markets. Lower bound: market data still arrives at home. `mm-paper-prem400-local` started; its
unit carried Standard's `--rate-limit 60`, now `--volume-quota 1000` like `paper_prem100`. Both in `scripts/mm_twins.sh`.

**Found within minutes of start: Premium's volume quota makes the Premium twins as configured unworkable.** Creates and
modifies cost 1 credit each (cancels free), a new account has 1,000, earns 1 per $2 filled, gets one free tx per 15 s
(~5,760/day), and the quota is SHARED by all sub-accounts of one L1 address (docs.lighter.xyz/developers/reference/volume-quota).
`paper_prem100` spent its 1,000 in ~9 min and then had 28,527 transactions refused; `paper_prem400` spent 758 in 1.5 min.
The stack asks for thousands of quote changes per minute across 44 markets; a sustainable Premium budget is ~4/min free plus
filled-$ / 2. The +5 bps "Premium" finding (mm_lab, 10-30) assumed unlimited messages and does not hold as built. Premium
needs a low-message variant (few markets, cancel-heavy — cancels are free — re-place rarely) before it can be judged.

**Then the Tokyo LIVE journal (mm_live AVAX, Standard, since 2026-10-30 22:44 UTC):** 24 of 32 fills (75 %) were cancel races
(home: 81/94, 86 %), median 256 ms from our cancel send to the fill. Moving 240 ms closer changed little: the binding wall is
Standard's own 200 ms cancel delay. **Low-message Premium built for paper:** `hl::Params::min_place_gap_ms` (after a new order
on a side, the next waits this long; cancels are never held; new reason `throttled`; 0 = unchanged, tests
`min_place_gap_*`), `mm_paper --min-place-gap-ms MS --requote-ticks T`. Units `mm-paper-premlow60-local` /
`mm-paper-premlow20-local` (labels `paper_premlow60` / `paper_premlow20`): AVAX, DOGE, SUI at $100, Premium 15/15 ms, 0.4 bps,
no modify, 3-tick requote band, Binance pull 500 ms / 4 bps / 1 s + HL guard + jump pause, volume quota 1,000.
New per-market status counter `race_fills` (`hl::Result::race_fills`: a fill of an order whose cancel/modify was already
sent — the paper twin of the live journal's `cancel_race`), so every paper copy reports the share the live engine measured.

**Live on Premium (2026-10-31 ~11:17 UTC).** `mm_live` gains `engine.strategy.min_place_gap_ms` (0..3,600,000; a quote create
on a side waits this long after the last; cancels never held; status `place_throttled`, `min_place_gap_ms`, `last_send_msg` =
Lighter's volume-quota report; tests `min_place_gap_*`, 71/71 here and on Tokyo). Tokyo sequence: KILL → flat after 1 IOC
(1.31 AVAX), founder switched the account to PREMIUM in the app (Portfolio → the STANDARD badge → Premium Account; the dialog
pre-selects Plus), `config/mm_live_avax_tokyo.json` += `min_place_gap_ms` 30000 and `requote_ticks` 3 (backup
`.pre-premium-20261031`), `~/premium_restart.sh` (stop → verify exited → clear KILL + halt_kill → start). First sends report
"995 volume quota remained" — quota confirmed live. Judge on: share of fills that are cancel races (Standard: 24/32 = 75 %),
credits/day vs the free 5,760, net $ per fill after 0.4 bps.
**First 15 min on Premium (run 18): cancels land in 38 ms (median; Standard 334 ms), creates ack in 42 ms — but the 30 s gap
starved the quotes.** Each create was cancelled within ~1 s by the existing 1-tick jump pause / Binance pull, then the side
stayed empty for 30 s. The gap was sized from the 44-market paper twins; on ONE market Standard placed ~95 creates/h
(1,072 in 11.3 h ≈ 2,300/day), inside the free quota without any gap. The real drain was the dead-man re-arm: a scheduled
cancel-all every 20 s ≈ 4,300 credits/day. New `engine.deadman_rearm_s` (5..window/3, default 20; test
`deadman_rearm_config_is_bounded`, 72/72). Tokyo config: `min_place_gap_ms` 2000, `deadman_rearm_s` 60 (≈ 3,700 credits/day
expected, free ≈ 5,760). **Daily record:** `scripts/mm_live_report.sh` (journal over ssh → per run per day: fills, races,
race share, cancel/ack ms, quota spent/left, collateral change → `data/mm_live_report/{rows.jsonl,report.md}`),
`deploy/mm-live-report.{service,timer}` (00:20 UTC).

**"Do all" (founder: $50 today, scale after 2 weeks of everything implemented).**
* **BNB on Premium, ready to start** (BNB = best paper market: 380 fills / 3 days, 10 s markout −0.16 bps; AVAX is BLOCKED by
  the nightly ranking, mk10 −2.30). Tokyo `config/mm_live_bnb_tokyo.json` (+ `_probe`): market 25, $11 quotes, max 1 quote of
  inventory, daily stop −$2.50 / total −$5 (5 % / 10 % of $50), leverage 20 (BNB's default IMF 5 % — no app change needed),
  `max_collateral_usd` 60, own state dir `state_bnb`, status `status_bnb.json`, label `lighter_bnb`; Premium settings as AVAX.
  `~ubuntu/switch_to_bnb.sh` (founder runs after the deposit): stop + disable AVAX, verify exited and flat on the exchange,
  probe `--init-risk`, `enable --now mm-live@bnb_tokyo`.
* **Guardian was never running** (mm-guardian.timer inactive, no guardian key). New on the HOME box with key 5 (free since
  the home engine is NO_DEPLOY): `config/mm_live_bnb_tokyo.json` (copy of Tokyo's main config) +
  `config/mm_live_bnb_tokyo_guardian.json` (own state dir, no_deploy elsewhere), `deploy/mm-guardian-bnb.{service,timer}`
  (GUARD_MAIN_SSH=ubuntu@13.231.28.5); `--check-config` OK, dry run OK. Install is the founder's.
* **Regime gate in the shared simulator** (`hl::Params::max_trades_per_min`, `min_spread_bps`; reason `busy`): one code path
  for backtest, paper and live. The live engine now feeds Lighter's public trade stream into the quoter's tape clock
  (`Simulator::note_trade`; a no-op while the gate is off). Live config keys `engine.strategy.max_trades_per_min` (0..10,000)
  and `min_spread_bps` (0..100), OFF in live configs until paper decides. `mm_paper --max-trades-per-min --min-spread-bps`.
  Tests: `busy_tape_gate_*`, `min_spread_bps_gate_*`, `regime_gate_config_*` (hl_mm 55/55, mm_live 73/73, here and Tokyo).
* **Premium market ranking:** `mm-paper-prem44-local` (label `paper_prem44`: the live setting on Premium latency on 57
  markets — the 44 screened + 13 paper_opt markets the screen lacked, BNB among them) and its regime-gate twin
  `mm-paper-prem44rg-local` (≤ 20 trades/min, ≥ 2 bps). `mm_gates.sh` ranks paper_prem44 nightly into
  `data/mm_gates/premium/markets.{json,md}`. Both in `mm_twins.sh`.
* `mm-paper-prem100/400-local` STOPPED and disabled: out of quota within minutes, they measured nothing; the box's Lighter
  subscriptions also appear capped per IP (a fresh 57-market copy received no data until they were stopped).
* Report: `scripts/mm_live_report.sh` groups by journal label + run (run ids restart per state dir).
* **Exchange research** (subagent, official docs + venue APIs, 2026-10-31): GRVT is the next venue to record (maker
  −0.01 bp, 25/50 ms speed bump on non-post-only orders, all five test coins at $1.4–5.9M/day, Cyprus allowed, EIP-712,
  20 open orders at tier 1). Bullet has the cleanest rule (maker cancels/post-only before takers, 0/0 fees) but of our coins
  lists only DOGE ($152k/day). RISEx (cancel 0 / maker 10 / taker 100–200 ms) is invite-gated. Hibachi/Reya/Velocity/Orderly:
  too little volume. Hyperliquid: 1.5 bp maker.
* **Epoch 3 of the lab judge (Lighter):** `data/mm_lab/holdout_boundaries.json` lighter boundary 26 Oct 23:00 → **30 Oct
  00:00 UTC** (in-sample 26–29 Oct, 96 coin-days; sealed from 30 Oct). Old values kept under `epoch2`; reason in the file.
* **Full one-knob screen** (scratch registry, `--scenario`, Premium 15/15 ms, $100, live setting as base; lab charges 0 maker
  — subtract 0.4 bps): live setting −2.14 bps; Standard-from-Tokyo −6.41 (Premium +4.3 bps better, 10 s markout −0.16 vs
  −1.41); **max 3 quotes of inventory +2.14** (15/24 units, 12/22 coins); max 2 −0.72; min spread 4 −0.72; frozen pause
  2/2000 −0.82; Binance 2 bps −2.04; widths 4/6/8 −2.6/−4.6/−4.2; $11/$50 −3.0/−3.5; no pull −2.7; 6 bps −3.7; busy-tape
  −3.3; spread ≥ 2 bps −4.1; lean −2.7; frozen setting (baseline) +0.70. Combinations on the frozen setting: no pull +0.73,
  + pull −0.32, + requote 3 +0.21, + inv 2 −0.49, + pull 2 bps +0.20; neighbours fail 11–26 of 16–28 each.
  **Reading: speed is the only robust lever and it lifts the strategy to about break-even; no setting is robustly
  profitable on 26–29 Oct.** Trend/VWAP (5 min −4.0 bps), 1-min flow (−7.2), lean, wider quotes and the regime gate all lower it.
* Paper A/B: `mm-paper-prem44rg-local` STOPPED (the regime gate lost 3.3 bps in the screen); `mm-paper-prem44inv3-local`
  (label `paper_prem44inv3`, the live setting with `--max-inv 3`) vs `paper_prem44`, pre-registered in its unit file:
  adopt if net $ is higher on ≥ 7 of 10 complete days AND in total.
* Live Tokyo AVAX restarted (run 20) with `min_place_gap_ms` 10000 and `deadman_rearm_s` 100: run 19 drained the volume
  quota 927 → 241 in 10 h (686 paid sends of 2,736) at 2 s / 60 s.
* **Position stop in the simulator** (`hl::Params::pos_stop_bps`, `pos_max_hold_ms`, `pos_cooldown_ms`; `Result::pos_stops`;
  lab params of the same names; `mm_paper --pos-stop-bps --pos-max-hold-ms --pos-cooldown-ms`; tests `position_stop_*`,
  `position_max_hold_*`, hl_mm 57/57). **Screen (26–29 Oct, Premium, $100, live + max 3 quotes = +2.14 bps): every stop
  loses** — stop 20/50/100 bps −2.0/−3.5/−2.5, max hold 10/30 min −5.1/−2.4, stop+hold −3.7, live max-1 + stop −5.3 — and
  none lowers the worst 6-h block (−14 → −15…−20): a stopped position is sold at the low and pays 4.5 bps taker, and most
  losing positions come back. **The big losses sit in a few thin markets**: CRV −$19 (36 fills, −113 bps), AVAX −$18,
  ONDO −$14, UNI −$11, BERA −$10, PYTH −$9.5; the busy markets win: BNB +$22 (729 fills), TRUMP +$25, WIF +$15, AZTEC +$12,
  CC/FIL/ASTER/GMX +$6–7. Next test = market choice by liquidity, walk-forward (pick on early days, judge on later).
* **Walk-forward market choice** (23 one-market lab runs of the candidate, per-6-h P&L; choose on 26–27 Oct, score 28–29):
  all markets −$23.31 on the test days; "made money on 26–27" −$10.01 (14 mkts); top 8 by 26–27 P&L +$15.21; top 8 by
  Lighter trade count −$51.73 (train +$9.68); the 15 QUIETER markets +$28.41 (train +$37.66). Day-by-day "yesterday's
  winners" flips sign (+$16.9, +$3.8, −$78.8). Past P&L does not persist (AZTEC/ETHFI/CC top on 26–27, all negative on
  28–29; BNB/ASTER/DOT the reverse). The only pattern positive in both halves is AVOIDING the busiest Lighter markets
  (consistent with the 10-25 regime study: a busy tape loses) — 4 days, 23 markets, could be chance. Pre-registered forward
  check on the existing paper copies (no new unit): each day, rank markets by the previous day's Lighter trade count; the
  rule "skip the 8 busiest" is adopted only if, over 10 complete days of paper_prem44inv3, the kept markets' net $ beats all
  markets' net $ on ≥ 7 days.
* **Set up (founder: "just set it up"):** `scripts/mm_busy_rule.sh` (the forward check above, trade counts from the recorder
  archive cached in `data/mm_gates/busy/activity.tsv`; first look on paper_opt's 4 older days: kept better on 3 of 4,
  −$5.40 vs −$7.55) runs nightly from `mm_gates.sh` for paper_prem44inv3 (`data/mm_gates/busy/`) and paper_prem44
  (`busy_inv1/`). Installed: `mm-live-report.timer` (00:20 UTC), `mm-guardian-avax.timer` + `mm-guardian-bnb.timer`
  (home box, key 5, every minute; new `config/mm_live_avax_tokyo{,_guardian}.json` copies; dry runs: AVAX "main up").

## 2026-10-30 — mm: the stack judged, Premium + size curve, market scan, paper twins at $11/$100/$400, recorder on 72 markets

**Findings (mm_lab, judged day 26 Oct, scratch registry — nothing spent α; page `Market Making Findings`).** The registered
stack ($11 quotes · microprice fair · HL guard hold 1.5 s · 5 s pause · 0.5-tick lean) is +7.7 bps in-sample; of 24 ideas on
top only **requote by modify** passes every criterion (+7.8, 386 fills vs 282). **Size is the wall on Standard** (+7.7 → −0.1
bps from $11 to $100, dollars flat at $1–3/day) and **the wall is the 200 ms cancel delay**: on Premium latency (no cancel
delay, maker 0.4 bps — docs.lighter.xyz/trading/trading-fees) the same stack keeps +5.0 bps at $100 and +5.4 at $400,
$3 → $35/day on 17 markets. Tokyo alone: +3 bps on the frozen setting, ≈ 0 on the stack (the guard already removes those
fills), +2 with the Binance pull. One day, 41 looks: haircut by half before planning. $1–2k/month = Premium + Tokyo + modify
+ $200–400 quotes on ~35–70 screened markets, $15–20k collateral, judged over 20 clean days first.

**Built.** `mm_lab run … --scenario` (scratch registry only, never a holdout): an idea may ask for a latency below the venue
standard; the card carries a `scenario` note and can never PASS for the live setup. `mm_paper` gains the stack's knobs —
`--fair mid|micro`, `--skew-ticks T`, `--hl-guard-hold MS` (the judge's `hl_basis_ticks` guard: pull the bid when our mid sits
≥ half_width HL-ticks above the Hyperliquid-implied price, the ask below, held MS; OR-ed with the Binance pull in
`apply_pulls`; the HL feed starts for the guard as for the anchor; status `guard_pulls_*`). Units (deploy/ + installed, start
after the 16:10 ET rebuild of build/): `mm-paper-stack11-local` (the stack at $11 from this box, 24 markets — what live would
do with the stack today), `mm-paper-prem100-local` / `mm-paper-prem400-local` (stack + modify at $100 / $400 on Premium
latency 15/15 ms, maker 0.4 bps, loss stops $150 / $600, the 44 screened markets). **Market scan** (`research/programs/` → the
session scratch `market_scan.py`, public API only): 213 active Lighter perps; 44 fit all five screens (≥ $300k/day, 0.5–20
trades/min, 5 ticks < 10 bps, spread ≥ 4 ticks, Hyperliquid-listed for the guard), 46 fit four. `lighter-recorder-local` now
records **72 markets** (the 24 + 48 screened; one recorder per archive dir — the lock refuses a second writer; ~2 GB/day more,
407 GB free). Not built yet: modify in the live engine (`src/dex/live/engine.hpp` sends cancel + create only; the signer and
scheduler already carry modify), the net-beta line, the Tokyo instance (needs the founder's AWS console), Premium opt-in and
sub-accounts (founder, in the app).

## 2026-10-30 — vwap_level: the NY VWAP trend book built for paper + dry run; day cap on open P&L

**Why.** Founder: "optimize and launch" the VWAP strategy researched today (research/programs/ny_e2e.cpp + ny_e2e.py,
memory `ny-trend-e2e`). The research numbers quoted during the day were first found INFLATED ~3× by a day-cap bug that valued an
open split trade as two full contracts after the first had left (fixed, see memory `feedback-split-cap-bug`); the corrected book is
small but holds: hold-to-close with the +150/−150-pt day cap, walk-forward by year 2015-26 OUT OF SAMPLE **+3.9 NQ pts/session**
(2015-18 +6.3 · 2019-22 +2.2 · 2023-24 +3.1 · 2025-26 +3.1), 20 % of trades win, 36 % of days, worst day −170 pts/contract. Controls on
those trades before the 1.5-pt cost: same entries re-simulated +4.9, **opposite direction +1.3, random minute after the signal +3.4,
random other day +1.8** (t 4-5) — the edge is mostly the direction (the VWAP slope side), with ~1-1.5 pts from the timing. Uncapped it
earns more (+6.7) but is negative in 2025-26 (−0.5). The candidate menu was designed with all data visible, so forward paper is the
only clean test (R12 of docs/readiness_standard.md).

**Engine — `vwap_level`, a new trend mode** (`src/execution/trend_strategy.hpp`, mirrors the research line for line): trend side =
the session VWAP's slope over the last min(30, minutes since the open) minutes beyond 0.2 VWAP-SD (G0); G1 = G0 and, from 10:01,
the 10:00 path (|10:00 close − 09:30 open| / the 09:30-10:00 range ≥ 0.55) on the side of the open gap (≥ 0.1 prior-day ATR). Entries
on closed 1-minute bars at VWAP or the ±1 SD band on the trend side: **EW** wick (poke through, close back, wick ≥ half the bar,
market at the close), **EB** the same wick on a stop 1 tick past the wick bar within 3 bars (filled on the crossing tick, cancelled
if the wick's extreme gives way), **EL** leave (level touched in the last 10 bars, close 0.25 SD beyond it, EMA 7 over EMA 9), **EC**
EMA 7/9 cross with the close on VWAP's side. Stop = the level ∓ 0.5 SD (min 2 pts; EC 0.10 × prior-day ATR), handed to the host as the
per-trade distance; exit = hold to `win_end`. `vl_cells` picks gate + entries per slot; the default is the walk-forward's selection on
all years ≤ 2026 for the hold exit (`0935:G0:EW,EB;1000:G1:EB,EC,EL,EW;1030:G1:EB,EC,EW`). EMAs restart at the open; a bar that began
before the session is ignored. Tests: 12 new cases in `test_trend_strategy` (wick entry + exact stop, no wick / no slope / no cell →
silent, G1 open and closed by the gap, EB fill and cancel, EC after a dip, EW-only cell ignores the cross).

**Risk — a day cap that counts the open leg** (`OrbConfig::daily_profit_cap` / `daily_loss_flatten`, both 0 = off; `daily_loss_limit`
stays realised-only, nothing else changes): `RiskManager::update_unrealized` and `on_trade_pnl` halt at either edge
(`check_day_cap`), the paper broker flattens on the halt with reason `day_cap` / `day_stop`, `reset_daily` clears both. Live mirror in
the executor's tid=451 block on the broker's own day P&L (which carries the open position): halt + `flatten_now` + grid-notify, once a
day, reset at the date rollover. 4 new `test_risk_manager` cases. Per-strategy keys parsed in `paper_config.hpp`.

**Fleet + live config.** Paper `vwap_level_hold` (cap ±$300 = 150 pts at 1 MNQ) and the control twin `vwap_level_hold__nocap`
(config/paper_fleet.json, family `vwap_level`). `config/tradeify_vwap_config.json` = the live twin, **`dry_run: true`**, 2 MNQ, cap
±$600, label `tradeify_vwap_dry`. Not started; not replayed yet (RTH). Next, in order: backfill replay after the close, parity against
the research trades, start the dry-run unit, measure the live round-trip cost (every extra point of cost takes ~1.5 pts/session), 40
forward trades. Prop accounts only after that: at 4 MNQ on Lucid Pro 50K the corrected book reaches a first payout in 12-22 % of
accounts (eval fail 56-72 %) — the earlier 87-94 % figures were computed on the inflated trades and are void.

## 2026-10-29 — mm: guardian flatten, market ranking, E2 wider-quotes paper twin, Tokyo launch script

After the 2026-10-28 box reset stranded 1.23 AVAX for ~20 h (−$0.36 on $5; the quoting itself was ≈ +$0.02), founder: "do all".

- **Guardian** `scripts/mm_guardian.sh` + `deploy/mm-guardian.{service,timer}` + `config/mm_live_avax_guardian.example.json`: on a
  second machine with its own API key, when the main engine's status file is > 120 s old for 3 runs AND Lighter's public
  account endpoint shows a position with 0 open orders, it runs mm_live with a KILL file already in its own state dir
  (cancel-all, adopt, reduce-only IOC flatten, sticky halt), waits for flat, stops it and latches until `--reset`.
  `PAUSE` file = hold on purpose. New test `guardian_start_with_kill_file_flattens_and_never_quotes` (67/67). Needs the
  founder: a second Lighter API key and the timer install.
- **Market ranking** `scripts/mm_market_rank.sh` (nightly from `mm_gates.sh`) → `data/mm_gates/markets.{json,md}`: blocks a
  market for the next day when, over the last 3 complete days, fills ≥ 20, net < 0 and 10 s markout < −2 bps; a
  walk-forward check scores the rule on earlier days only. Adoption rule (fixed now): ≥ 7 scored days, allowed-only ahead
  on ≥ 5. Report only — no engine reads the list yet.
- **E2 wider quotes**: `mm_paper --half-width-ticks N` (0..50; in the start line) and `deploy/mm-paper-w7-local.service`
  (label `paper_w7` = paper_opt + half width 7). Started ahead of E1's 7 days on the founder's word; rule unchanged.
- **Tokyo** `scripts/aws_tokyo_launch.sh`: paste into CloudShell — imports the home SSH key, SSH-only security group from
  the home IP, latest Ubuntu 24.04, `--launch` starts a t3.medium (≈ $40/month) and prints the Lighter latency from there.
- Live: `mm-live@avax` enabled on boot and restarted 2026-10-29 08:55 UTC; `mm-live-watch.timer` installed.

## 2026-10-29 — mm_paper --venue extended: the paper market maker on Extended's live feed (label paper_ext)

Extended is the only venue whose nightly replay is net positive (+2.28 bps over 3 complete days, `scripts/mm_venues.sh`),
so it gets a 24/7 forward test on live data.

- `mm_paper --venue lighter|extended` (default `lighter`: every existing unit runs exactly as before). `extended` opens one
  book and one publicTrades websocket per market (new `src/dex/extended_ws.hpp`, now also used by `dex_recorder`) and
  converts them with the replay's own code: `venue::extended::book_event` (20 levels, shared with `hl_events.hpp`
  `load_archive`) and `parse_trades`, dropping each connection's first publicTrades message (a replay of recent trades —
  the archive's `"snap":true` lines). Price grid = `minPriceChange`, size grid = `minOrderSizeChange`, minimum =
  `minOrderSize` (`venue::extended::parse_markets`); maker 0 bps, taker 2.5 bps (flattens only). Strategy ticks stay
  Hyperliquid ticks, as in the replay.
- A market whose own book or trades stream is reconnecting is pulled on its own (`Portfolio::set_link`, events
  `link_down` / `link_up`); its halt lifts at the next tick once a fresh snapshot is in. Lighter never calls it.
- `--hl-anchor` and `--bn-pull` are refused with `--venue extended` (Lighter-only).
- status.json (extended only) gains `venue`, `streams_up` / `streams_total`, `markets[].link_down`.
- `deploy/mm-paper-ext-local.service` (written, NOT installed): frozen setting, 100 ms, `$11` quotes, the 32 coins
  dex_recorder records on Extended.
- Tests: `test_venues` — Extended market rules + the paper path yields the same books and trades as the replay of the
  archived copy; `test_lighter` — a link-down market is pulled alone.
- Known difference from the replay: the replay sizes $100 quotes continuously; the paper engine uses Extended's real size
  grid and minimums (e.g. AZTEC/PUMP 1,000 coins, ADA/ARB/DOGE 100), so some quotes are far above $11.

## 2026-10-29 — mm_live: three fixes from the 2026-10-28 live day (AVAX, $5)

- **Cancel lost to a fill = quiet resync.** All 31 sequencer rejects (21727) on 10-28 were a cancel that reached the
  exchange after its order had filled (fill always streamed first, < 1.5 s). Each raised a `nonce_frozen` HALT + alert.
  Now, when the rejected tx is a cancel of an order the tracker already holds terminal, the engine journals
  `cancel_race`, drops pending quoting and resyncs exactly as before, without the halt/alert; a race freeze still
  frozen after 10 s goes loud. Status gains `cancel_races`. Test `cancel_lost_to_a_known_fill_resyncs_quietly`.
- **Periodic reconcile: 800 ms REST timeout.** All 10 `stall` halts followed a periodic reconcile whose REST reads
  blocked the engine thread 2.6–3.7 s (stall guard 2 s → 10 s without quotes). Periodic reconciles now send their
  reads with `reconcile_fast_timeout_ms` 800 (client default 8 s); after `reconcile_fast_max_fails` 3 failed ones in
  a row the next uses the full timeout, so the REST equity the loss stops use cannot go stale. Not a full fix: the
  reads are still on the engine thread. Test `periodic_reconcile_uses_a_short_timeout_and_falls_back`.
- **Down alert.** The box reset at 12:24 UTC; `mm-live@avax` (disabled, started by hand) did not return and sat
  ~9 h holding 1.23 AVAX unreported. New `scripts/mm_live_watch.sh` + `deploy/mm-live-watch.{service,timer}`.

## 2026-10-28 — dashboard /mm: every market-making system on one page, logged (bot repo: ui/routers/mm.py, frontend mm page)

- Backend (`bot/ui/routers/mm.py`): `GET /api/mm/health` — one row per system (6 recorders incl. Binance, 7 paper engines incl.
  `paper_100`, the live maker's instances `mm-live@avax` / `@avax_100`, the nightly `mm-gates` and `mm-desk-cycle` timers, the RL
  artefacts, missing binaries) with unit state, status / log / archive ages, the last ALERT/ERROR/HALT line of its log and a verdict
  ok / warn / down; every read appends one line to `data/logs/mm_dash.log` (≤ 1/min). `GET /api/mm/rl` serves `data/mm_rl/results.json`.
  `GET /api/mm/live` now reports every configured instance (newest status first) with its unit state. `/api/mm/system` gains `live`
  and `rl` blocks. Log map fixed: `mm_live` → `data/logs/mm_live_avax.log` (the old key pointed at a file that never existed);
  `mm_paper_100`, `binance_recorder`, `mm_live_probe`, `mm_desk_cycle`, `mm_dash` added. 13/13 router tests (4 new).
- Frontend: `MmSystems` (the health table, open by default when anything is warn/down), `MmRlPanel` (RL phase 1 splits vs the
  shuffled control and the oracle), system map: Binance recorder, `paper_100`, an RL node, and the LIVE lane now greys only while no
  mm-live unit runs. `tsc --noEmit` clean. Backend restarted (dashboard-api-local); the frontend dev server (:3000) was found DOWN
  since the 14:25 reboot and started again (`pnpm dev`, nohup, log bot/frontend/dev.log).
- Found by the health row on first run: both live-maker instances down (the reboot; pilot units are not enabled by design).

## 2026-10-28 — mm_rl_label + mm_rl_judge: counterfactual quoting dataset and a contextual-bandit judge (RL phase 1)

- `src/dex/mm_rl_label_main.cpp` (build-exp target `mm_rl_label`): replays each coin-day archive through `hl::Simulator` once per
  action (always quote at 4/5/6/8 ticks, defences off) plus the frozen `--params` policy; writes one row per `--step-ms` window with
  the state at the window start (spread bps, top imbalance, depth within 10 bps, trades / buy share / $ in 60 s, 60-s range, 1 s and
  5 s mid change, ms since a ≥ 1 strategy-tick jump, hour) and each action's markout-adjusted $ from its fills in the window.
  Honest fill model (NoCross), Lighter grid via the params file's tick rule. 6 coins × 3 days ≈ 65 s.
- `src/dex/mm_rl_judge_main.cpp` (`mm_rl_judge`): per side × action ridge on the standardised state, policy = argmax ∪ pull,
  `--test-days` / `--test-coins` splits, shuffled-train control, oracle bound; reports $ and bps of filled notional.
- Result: no state information (learned ≈ shuffled on every split, Lighter and HL history); width 8 > 5 on Lighter; on Hyperliquid
  with its fee the learned action is "pull". Details and the rule in docs/market_making_plan.md ("RL phase 1").
- Data: `data/mm_rl/labels_v1.csv` (Lighter 2026-10-26…28), `labels_hist.csv` (Tardis 2024-11 → 2026-10), `params_hl_frozen.json`.

## 2026-10-28 — mm_live: leverage cap 5 → 20, $100 AVAX configs, stage-2 per-market configs (founder: "$200 × 20")

- `src/dex/live/gateway_config.hpp`: `risk.leverage` accepted 1..20 (was 1..5). Unchanged: the engine halts while the market's IMF
  differs from the config (`halt: leverage`), and risk.hpp's gross ≤ leverage × equity check. test_mm_live 64/64 (build-exp).
- `config/mm_live_avax_100{,_probe}.json`: $100 quotes, gross $110, stops −$10 / −$20, collateral cap 250, own state dir / label /
  status. `--check-config` OK with build-exp/mm_live. Binary copy to build/ at 23:15 EET (timer `mm-live-swap-20261028b`).
- `config/mm_live_markets/`: 10 per-market stage-2 configs (2 per account, budgets 15 + 12 req/min) + README; account/key fields
  to be filled from the app; nothing started. Runbook §4 has the founder's order of operations.
- Paper: `mm-paper-100-local` (label `paper_100`) = the optimised setting at $100 quotes beside `paper_opt` — the fill-scaling test.

## 2026-10-28 — trend engine: `gr_min_eff` and the 10:00-momentum knobs (two edge_lab PASS ideas become paper-expressible)

- `gap_or_retest` gains `gr_min_eff` (0 = off): the retest bar is taken only when |bar open − 09:30 open| / (RTH range so far) ≥ x —
  edge_lab `gap_or_retest_eff` (PASS +11.2 pts/trade, PF 1.61, 12/14 years) at 0.55.
- `tod_momentum` gains `tod_min_er` (efficiency of the lookback move, |net| / Σ|Δclose|), `tod_vwap_agree`, `tod_open_agree` and
  `tod_stop_atr` (stop = x × prior-day ATR via `take_stop_dist`, target `tp_r` × that) — edge_lab `m1_10am_all` (PASS +13.7, PF 1.66,
  11/14 years): 10:00, 45-minute lookback, er ≥ 0.3, both agreements, stop 0.25 ATR, 2R.
- Tests: 6 new `test_trend_strategy` cases (efficiency refused/taken; straight climb → LONG with the ATR stop; chop refused;
  below-the-open refused; open-agreement off → LONG). Built and run in build-exp only (RTH) — `build/` untouched.
- NOT yet on the fleet: replay check (label `exp_newmodes`, after the close) against edge_lab's walk-forward trades first, then the
  binary swap + ids `gap_or_retest_eff` / `m1_10am_all` at a 23:10 restart. Pre-registered in
  research/preregistered/2026-10-28_new_families.md (arsenal section).

## 2026-10-28 — FOMC skip on the London VWAP-SD wave (paper)

- `config/paper_fleet.json`: `skip_fomc_day: true` on `ww_ldn5_2sd`, `ww_ldn5_25sd`, `ww_ldn5_15sd` (founder: "yes add the FOMC
  skip after close"). The London wave lost on FOMC days in every period (NQ −47 / −13 / −38 pts per trade, `wave_days.cpp`);
  on 2026-10-28, an FOMC day, `ww_ldn5_2sd` had taken a paper trade at 03:50 ET. The switch already existed in
  `TrendStrategy::can_enter()` and the paper engine sets the FOMC flag on its 18:00 ET day roll, so no engine code changed.
- `tests/execution/test_trend_strategy.cpp`: three `vwap_wave` cases (FOMC day + skip → no entry; normal day → entry; skip off
  → entry). Passed in `build-exp/`. The NQ paper engine restarts after the close (one-shot user timer
  `fomc-skip-after-close`, 16:10 ET) to load it. `make hermes` was deliberately not run: it rebuilds every `build/` binary,
  including the live `mm-live@avax` market maker, from other uncommitted work in the tree.

## 2026-10-28 — readiness standard v1 + scorecard

- `docs/readiness_standard.md`: one standard for every setup before it is traded — gates R1-R12 with PASS / WARN / FAIL
  thresholds fixed before the first scorecard, and levels RESEARCH-READY / BUILD-READY / LIVE-READY.
- `scripts/readiness.sh` + `research/programs/readiness.cpp`: reruns the 18 edge_lab setups of the trading book on the full
  history (`build-exp/edge_lab`, second-market check added where a spec had none) plus the London wave, and writes
  `data/readiness/scorecard.{md,csv}` (copy of the first run: `research/programs/out/readiness_2026-10-28.md`).
- First result: 1 of 19 RESEARCH-READY (gap_or_retest), none BUILD- or LIVE-READY. The live-cost stress (R5) and the risk fit
  (R11) fail most setups; bdh_opt now fails its random-direction control on the full history (0.98 vs 0.99 needed).

## 2026-10-28 — edge_lab `--trades` also writes walk-forward trades; combined-book research

- `src/research/edge_lab_main.cpp`: with `--trades`, `edge_lab run` now also writes `reports/<id>.wf_trades.csv` — the
  walk-forward trades (each month traded with the variant best on the months before it), columns
  `date,entry_epoch,exit_epoch,dir,gross_pts,net_pts,mae,mfe,var,stop_pts,atr` (stop 0 = none). Reports are otherwise unchanged. Rebuilt in `build-exp/` only.
- Research (`research/README.md`): `wave_entries.cpp` (8 entry triggers × 15 filters on the VWAP-SD wave + shuffle control:
  nothing beats the EMA cross, nothing gives 2-3 trades a day with an edge) and `combo_book.cpp` (18 passed setups combined:
  ~2-2.7 trades a day, PF ~1.2 in 2016-24, flat in 2011-15).

## 2026-10-27 — trend mode `vwap_wave` (founder's VWAP-SD wave fade) on paper

- **New trend mode `vwap_wave`** (`src/execution/trend_strategy.hpp`): a tf bar trades through the anchor-session VWAP ±
  `ww_k` × VWAP SD and closes back inside → armed; the EMA `ema_fast`/`ema_slow` cross toward VWAP (close still on the band
  side) enters; stop = the wave's extreme + 1 tick (`stop_dist`, min `ww_min_stop`), target `tp_r` × that. Keys `ww_k`,
  `ww_min_stop`, `ww_expire_min`, `ww_last_entry`. Uses only `stop_dist` + `tp_r`, so it is live-runnable (not enabled live).
- **Paper fleet**: `ww_ldn5_2sd` (the research lead: 5m, 18:00 VWAP, 2 SD, closes 03:05–09:30 ET, 2R, flat 16:40),
  `ww_ldn5_25sd` (2.5 SD sibling), `ww_ldn5_15sd` (1.5 SD control, not selected by the search). Registered in
  `paper_strategies`; `paper-engine-local` rebuilt and restarted 2026-10-27 06:20 ET (collector: no dropped batches).
- Tests: six `vwap_wave` cases in `test_trend_strategy` (sell, buy mirror, both stop distances, silent through VWAP, silent
  after `ww_last_entry`). Replay 2026-09-20 → 10-23 (label `ww_check`): 22 trades on the 2 SD id, 5 at target — too few to judge.
- Research `research/programs/vp_wave_search.cpp`: volume-profile levels are not better than the VWAP band; found that
  `Day::npoca/npocb` (bars.hpp) pick sides of the 09:30 open — look-ahead for any entry before 09:30 (research/README.md).


## 2026-10-26 — market maker: honest fill model, archive-reader fixes

- `src/dex/hl_mm.hpp`: `hl::FillModel {Legacy, NoCross, Full}` (env `MM_FILLS`, default NoCross). NoCross fixes three
  optimistic flaws: a trade through our price fills at most the trade's size; an order arriving before a book update is
  checked against the book in force when it arrived; `finish().flat_pnl` pays the half spread to close. Full adds fills
  when a book runs over our resting quote — a stress bound, not an estimate. `MM_FILLS=legacy` reproduces every earlier
  result byte for byte (checked on both history sets). test_hl_mm 34/34 under every model.
- `src/zstd_daily.hpp` `ZstdLines`: a truncated frame (writer killed mid-frame) no longer ends the file — complete lines
  are kept, the cut line dropped, reading resumes at the next frame (`skipped_frames()`). Lighter BNB 2026-10-25:
  236,949 → 321,384 lines; Hyperliquid AAVE 2026-10-25: 0 → 98,061.
- `src/dex/lighter_feed.hpp`, `src/dex/venue_feeds.hpp` (Extended, Paradex): an update whose nonce/seq equals the book's
  is the recorder's day-roll repeat and is ignored, not a gap (replays lost hours after 00:00 UTC). A real gap or a step
  back still is one. test_lighter 11/11, test_venues 11/11.
- Rebuilt in build/: mm_sim, mm_robust, mm_regime, mm_opt (the 00:10 UTC gates now use them). NOT rebuilt: mm_paper and
  the recorders (running) — the paper engine still runs the Legacy model until its own audit fixes land.
- Results and decision: docs/market_making_plan.md §8 (2026-10-26).
- MM research loop (founder 2026-10-26): `mm_lab` judge (25a787e; honest NoCross fills, same-size baseline, Lighter
  60 req/min always on, frozen holdout per venue, alpha spending α/(k(k+1)), one counted holdout look per id; reviewed)
  + `scripts/starnet/desk_mm.sh` + `scripts/starnet/mm_desk_cycle.sh` / `mm-desk-cycle.timer` (every 4 h). StarNet resumed
  as the MM desk (7 Opus jobs, 40 calls/h, 300/day; NQ jobs disabled). First positive in-sample idea (HL guard + 5 s pause,
  +1.20 bps) still FAIL on coins/t-stat. Live probe PASSED on mainnet (acct 764037, AVAX; ack 538 ms, cancel 776 ms).
- Paper MM (550cac7, founder decision): $11 quotes with Lighter's size grid, inventory carried across 00:00 UTC
  (mark-to-market day rows; a restart records `position_discarded`), `paper_hl` shadow with an HL-anchored fair (k=1,
  causal, off when stale / > 200 bps), gates re-based ×0.11 (G2 range $0.99..$7.48, fail −$33, paper daily stop $16.50,
  G1 replays at $11). Deploy scheduled after US close (mm-paper-deploy-20261026.timer, 16:15 ET).
- Lighter live engine `mm_live` merged (src/dex/mm_live_main.cpp + src/dex/live/{transport,net,account_feed,sender,rest_api,
  journal,alerts,instance_lock,engine,driver,mm_live_config,offline,fake_exchange,fake_venue}.hpp; runbook
  docs/mm_live_runbook.md; unit deploy/mm-live@.service NOT installed): modes offline (full-day soak against an
  in-process fake venue, per-step invariants) / probe (one post-only order ≥ 20% below best bid, ack, cancel, dead-man
  check) / live (mainnet only, arming file required). Three adversarial reviews: dead-man health only from a confirmed
  schedule ≥ 60 s ahead, never aborted unless a cancel-all is confirmed with zero open orders; gross cap on worst-case
  exposure (closing orders allowed); persisted rate windows; account+key flock; unconfirmed Lighter codes treated as
  Unknown. test_mm_live 54/54 (soak at $12/$24, zero violations), test_lighter_gateway 57/57. hl_mm.hpp gained a
  pure extraction (quote_target/quote_allowed), mm_sim output byte-identical. No order has been sent yet.
- Observability for the paper MM (reviewed, merged, deployed 06:50 ET; both units restarted): `hl::QuoteReason` per side
  (quoting, no_book, halted, spread_narrow, jump_pause, imbalance_pull, inv_cap, kept — observational only, mm_sim
  output byte-identical before/after); new table `mm_paper_quotes` (migration `20261026_mm_paper_quotes.sql`) written on
  change ≤ 1/s/market + 60 s keepalive through its OWN bounded queue and drop ledger (`db_quote_drops_<label>.json`,
  never read by the gates); status.json `components{feed,reorder,sim,db,risk}` + per-market quotes, reasons and engine
  params; `scripts/mm_debug.sh` (read-only, --json: status | trace fill | trace market | why | replay | archive | db |
  gates) and `build/archive_check`; mm_sim `--t0-ms/--t1-ms`. Dashboard (bot repo, uncommitted patch applied): /mm
  sections A quotes + why lanes, B money waterfall + fill inspector + fill models, C system map with debug drawers,
  D live-test placeholders. Quote rows ≈ 180 MB/day per label, kept (founder rule).
- Lighter live gateway, OFFLINE core merged (`src/dex/live/`: signer wrapper — dlopen of the sha256-pinned v1.1.6 .so from
  a memfd, allowlisted symbols only (withdraw/transfer/change-pubkey never resolved), range checks before every call,
  explicit nonces, requires GODEBUG=asyncpreemptoff=1 at process start; mainnet-only config guard + arming file + 0600
  key file opened O_NOFOLLOW; order sizing to Lighter's min base/quote; nonce manager that freezes instead of guessing;
  60 s rolling rate limiter (54/min, 6 reserved for cancels) and cancels-first batcher; order state machine where
  Unknown/CancelPending count as live exposure and late fills are never lost; risk governor for the $5 pilot with
  persisted HWM/day baselines; far-from-market probe plan) + `tests/dex/test_lighter_gateway.cpp` 57/57 against a
  FakeExchange, 0 network syscalls under strace. Two adversarial reviews; all 9 reviewer cases are regression tests.
  Nothing sends anything yet: no account feed, sender, journal or binary.
- Paper engine audit fixes (reviewed adversarially, merged, deployed 05:50 ET; both units restarted): per-statement DB
  writes with retry from the in-flight statement and an idempotent `uid` on fills/events (migration
  `20261026_mm_paper_uid.sql`, applied with lock_timeout 2s; DDL failure → reconnect with backoff, never write on that
  connection); every dropped row counted per UTC day in a persisted `db_drops_<label>.json` (status.json gains
  db_dropped/db_errors/db_retries/db_queue/reorder_ms/late_trades); 250 ms reorder buffer releasing events in the
  backtest's order (no phantom book-before-trade fills); halts/requotes on exchange time, stale check on receive time;
  day roll lagged by the buffer; re-flatten after a halt once the cancel latency has passed; stricter gates (G1 ≥ 23.5 h
  and no gap > 15 min; G2 ≥ 23.5 h, every market present, no outage > 30 min — an outage = kill switch or ≥ half the
  markets halted at once — and zero DB drops). The engine now runs the NoCross fill model. Verified before deploy:
  old + new binaries side by side against an isolated schema `mm_selftest` with the new engine's connection cut
  mid-run → 1 retry, 0 drops, 0 duplicates, the old binary unaffected by the new column/index.

## 2026-10-25 — market maker: Lighter execution rules replayed (rate limit, split delays)

- `hl::Params::place_latency_ms / cancel_latency_ms` and `hl::Simulator::set_send_gate` (additive, `src/dex/hl_mm.hpp`):
  unset = identical output (mm_sim on tardis_extra byte-identical; test_hl_mm 28/28, test_lighter 10/10, test_venues 10/10
  in build-exp). build/ not rebuilt (the paper engine runs from it).
- `research/programs/mm_quote_rate.cpp`: the frozen setting sends ~410 transactions/min on 24 Lighter markets (p95 ~570).
- `research/programs/mm_rate_limit.cpp` + `research/preregistered/2026-10-25_mm_rate_limit.md`: Lighter Standard (60
  requests/min, ≤ 15 tx per batch, post-only 0 ms, cancel 300 ms) — one account loses on both history sets; main + 4
  sub-accounts keep 99–122 % of the no-limit result → the live path is built for 5 accounts.
- Lighter signer v1.1.6 pinned in `third_party/lighter_signer/` (gitignored .so; sha256 in the pre-registration notes).

## 2026-10-25 — market maker: "all data" view, regime filters on every dataset, days-to-skip test

- `scripts/mm_alldata.sh` (new, called at the end of `scripts/mm_gates.sh`, fail-open) writes `data/mm_gates/alldata.json`:
  Tardis history (tuned + never-tuned coins, `mm_robust --dash`, recomputed only when missing or the binary is newer), our
  Hyperliquid recording, Lighter's G1 rows, Extended/Aster/Paradex day rows, the regime filters on every dataset and the
  history split by weekday. Shown on the dashboard /mm page ("All data" section) and the 3D explainer (live Lighter mode).
- `mm_regime --params FILE` (additive): per-coin tick unit / venue grid / fees / delay from the mm_sim params format, so the
  regime test runs on Lighter in the strategy's tick unit. Without it the output is byte-identical (checked on tardis_extra).
  `build/mm_regime` rebuilt alone (Sunday, market closed).
- Pre-registered `research/preregistered/2026-10-25_mm_skip_days.md`: no day to skip (weekends positive in every set);
  the pre-registered regime rule changes nothing on history and does not rescue Lighter's first partial day.

## 2026-10-25 — Every zero-maker-fee venue recorded: Extended, Aster, Paradex (+ regime-filter study)
- Venue survey (fee ≤ 0.5 bps maker = the measured break-even; order book with a depth feed; account from Cyprus):
  only Lighter, Extended (0 maker + rebate by maker share, taker 2.5 bps), Aster (0 maker, Binance-shaped API) and
  Paradex (retail 0/0, API "Pro" maker 0.3 bps, AWS Tokyo) pass. Every regulated route a Cyprus resident can use
  (Backpack EU in Limassol, OKX X-Perps Malta, Kraken EEA derivatives) charges 1.5–2 bps maker; Hyperliquid 1.5 bps,
  dYdX 1.0, edgeX 1.2, MEXC 1.0 for API orders (and no MiCA licence); Binance ~2 bps and withdrew its MiCA application.
- `src/dex/venue_feeds.hpp` (pure parsers: Extended snapshot/delta books with seq, Aster depth20 snapshots + aggTrade,
  a Paradex SBE decoder for BookEvent/TradeEvent — Paradex has required SBE binary on public channels since
  2026-09-21 and refuses the plain `/v1` URL with HTTP 400) + `src/dex/dex_ws.hpp` (one TLS websocket to any host,
  User-Agent decorator — Extended refuses handshakes without one) + `src/dex/dex_recorder_main.cpp`
  (`dex_recorder --venue … --out DIR --symbols COINS`): archive lines `{"r","v":"<venue>","m"}` per Hyperliquid
  coin name; synthetic day-opening snapshots for the delta venues; sequence gap → reconnect; `DIR/markets.json`
  (venue market + price tick per coin). Extended's publicTrades stream opens with the market's RECENT trades (hours
  old on a quiet market) — tagged `"snap":true` and dropped by the loader, like Hyperliquid's. Measured live:
  Extended deltas carry `q` = change and `c` = absolute size; Paradex `deltas` takes no `@depth@rate` parameters.
- `hl_events.hpp::load_archive` dispatches on the `v` tag, so `mm_sim` / `mm_opt` / `mm_robust` / `mm_regime` replay
  the new archives unchanged. `tests/dex/test_venues.cpp` (10 tests incl. hand-built SBE frames). Units
  `deploy/{extended,aster,paradex}-recorder-local.service` installed and running (32 / 37 / 23 markets);
  `scripts/vps_setup.sh` takes the three venues; `scripts/lag_check.sh` reads every archive layout.
- `scripts/mm_venues.sh` (called by `mm_gates.sh` daily): the frozen setting replayed flat-to-flat on each venue's
  archive at its REAL maker fee (Extended 0, Aster 0, Paradex 0.3 bps) and its own grid, 100 ms delay (none imposes
  Lighter's 200 ms) → `data/mm_gates/venues.json` + dash tables + a section in `report.md`.
- FOUND on the first Paradex minutes: the API-visible book is a shell — AAVE-USD-PERP best bid 129.13 / ask 168.79
  (0.11 / 0.08 size) and 24 h volume 0 while the UI shows 135.92 / 135.99; SOL's API book 100.03 / 101.83 (1.8%)
  with its last trade 30 min earlier. The tight book is the interactive/RPI tier that API ("Pro") orders cannot
  rest in or match against; `market_summary.bid/ask` reports that tier. The recorder archives what an API maker
  sees (`order_book.<M>.deltas`), which is the honest input for G1 there — expect few fills.
- `mm_regime` (`src/dex/mm_regime_main.cpp`): regime filters as a pre-registered test — time of day (4 h blocks),
  5-min range in bps, trades/min, spread in bps; per bucket the setting quotes only in that regime (`set_halted`
  outside it); buckets with positive tuning net bps form the filter, judged on the holdout year against the
  unfiltered setting. RESULTS (`research/mm_regime/2026-10-25.md`): run 1 (buckets chosen on tuning) — activity filter
  +$598 vs +$446 unfiltered on the holdout year, spread filter +$519, all four +$577/0.84 bps; the volatility filter
  HURT (+$358: its low-vol buckets flipped from negative in tuning to the best on holdout — noise), time of day had no
  tuning signal. Pre-registered rule (written after seeing run 1, so the tuned-coin holdout +$709/0.97 bps, 10/12 days,
  worst −$18 is NOT clean): quote only while trades/min ≤ 20 and spread ≥ 2 bps. Clean test on the 15 UNSEEN coins:
  +$344 vs +$341 (0.64 vs 0.60 bps) on 17% less quoting time — same dollars, better per dollar, worst day −$52 vs −$41.
  Robust in all three sets: spread < 2 bps loses (−5.9/−2.0/−5.3 bps), a tape over 20 trades/min loses
  (−0.7/−3.7/−6.7 bps). Decision: a toxicity gate (busy tape, sub-2-bps spread) is a candidate for the frozen setting
  via the plan's door (pre-register → holdout → paper), not a change today; expected effect = less time at risk for the
  same money, not more money.
- Dashboard `/mm` (bot repo: `ui/routers/mm.py`, `frontend/src/app/mm/page.tsx`, nav "Maker"): gates, both paper engines,
  venue comparison, recorders, regime study and the documents, read from the files and tables above. Two accuracy fixes
  made while wiring it: (1) the paper equity curve reads the engine's `_total` row (summing the per-market rows double
  counted it), and "today" is scoped to the current run (`run_id` of the latest `start` event) because every engine
  start resets the simulators — 5 starts on 2026-10-25 (tick-unit fix, label/300 ms restart); (2) `mm_gates.sh` G2 no
  longer counts a day with a `start` event as complete (its daily row would cover only the hours after the last
  start) — plan §3 updated. Also: `build/mm_sim` had been built before `hl_events.hpp` learned the venue tag, so the
  first venue replays were empty; rebuilt (mm_sim, mm_opt, mm_robust) — any binary that replays archives must be
  rebuilt after a loader change.
---

## 2026-10-25 — Market-making plan with stage gates + the daily gate job (Phase 2 overview)
- `docs/market_making_plan.md`: objective, four stage gates with pass/fail numbers set from the holdout evidence
  (G1 Lighter re-test ≥ 10 complete days, ≥ +0.25 bps, 10 s markout ≥ −1 bps · G2 paper ≥ 20 days, cum > 0, ≥ 55%
  positive days, mean day inside +$9…+$68, ≤ 1 loss stop · G3 $250 pilot · G4 scale $2k/$5k/$10k), capital per gate,
  weekly cadence, append-only decision log. Past performance of the frozen setting: 24 sample days +$1,090, holdout
  +$446 (mean day +$37, 8/12 positive, max DD $63, daily Sharpe 0.68), 15 unseen coins +$341.
- `scripts/mm_gates.sh` + `deploy/mm-gates.{service,timer}` (00:10 UTC): computes the gates from the Lighter archive
  (`mm_sim --daily`, Hyperliquid tick unit, Lighter grid, complete UTC days only, never today) and the paper engine's
  Postgres rows → `data/mm_gates/gates.json`, `report.md`, flat tables in `data/mm_gates/dash/`, one Telegram line via
  grid-notify. `mm_sim --daily FILE`: flat-to-flat mode (fresh simulator per coin-day, taker flatten at the end).
- Dashboard "Market-Maker Gates" (claude.ai): past performance + one card per gate with live metrics and charts.
- Latency grid (mm_robust, holdout year, $100 quotes, Lighter fees; tuned 30 coins / 15 unseen coins): 20 ms +$853/+$475,
  50 ms +$864/+$474, 100 ms +$750/+$440, 150 ms +$655/+$372, 200 ms +$637/+$390, 250 ms +$595/+$403, 300 ms (today)
  +$446/+$341, 350 ms +$314/+$349, 500 ms +$194/+$201, 1 s −$78/−$78. Flat below 100 ms: a VPS in the venue's region
  is enough, colocation buys nothing. Lighter Standard from its region ≈ 200–220 ms → +35–40% (tuned) / +13% (unseen)
  over today; a zero-fee venue with no imposed delay (Paradex retail tier, if the edge transfers) ≈ 20–50 ms → ×1.9 / ×1.4.
- `mm_paper --label NAME` + `label` column on all four `mm_paper_*` tables (`migrations/20261025_mm_paper_label.sql`,
  PKs now include label): several instances share the tables. New unit `mm-paper-fast-local` = the SHADOW at 220 ms
  (label `paper_220`, status_paper_220.json) beside the official 300 ms engine (label `paper`), so the value of a
  server in Lighter's region is measured on the same live days; the gates read label `paper` only. Location does not
  change paper results — the model works in exchange time and the delay is a parameter — which is why a shadow with
  the server's delay, not a relocated engine, answers the question.
- `scripts/vps_setup.sh <venue>`: one-command bootstrap of a fresh Ubuntu 24.04 VPS as a venue recorder (toolchain,
  chrony, clone, build recorders + mm_sim + tests, /data/rithmic_dex/<venue>, user unit `dex-recorder-<venue>`, linger);
  `scripts/lag_check.sh DIR [day]`: p50/p90 exchange→box lag per market from an archive — the number that picks a region.
  Venues with recorders: lighter, hyperliquid; aster/paradex/extended stop with a message until their recorders exist.
- `docs/market_making_architecture.md` + the Claude Doc "Lighter Market Maker: Architecture and Shipping Plan"
  (with drawings): two-site architecture, server plan (region by measurement — Lighter and Hyperliquid both resolve
  to AWS CloudFront Frankfurt edges from here; 53 ms RTT, 142 ms exchange→box lag), live path (signer sidecar, dead
  man's switch, reconciliation), operations, the one-door optimization loop, KPIs per engine, sustainability checklist.

## 2026-10-25 — Lighter paper market maker, Phase 1: recorder + 24/7 paper engine (no keys, no orders)
- Founder: "create a system of all angles where we can run it and daily overview it". Venue = Lighter Standard
  account (0 fees; 200 ms maker/cancel delay imposed by the venue, so a close server cannot remove it): in
  `mm_robust` it beat Premium (0.4 bps, ~0 ms) on both coin sets (+$637 vs +$516-528; unseen coins +$390 vs +$251).
  Cyprus is not on Lighter's restricted list (lighter.xyz/terms, 2026-10-25); 214 perps, $10 minimum order.
- `src/dex/lighter_feed.hpp`: Lighter books (full "subscribed/order_book", then changed levels, size 0 removes;
  begin_nonce ≠ previous nonce = gap → untrusted until a new snapshot) and trades (the "subscribed/trade" replay is
  skipped; is_maker_ask = taker bought; deleverage / market-settlement skipped). `hl_events.hpp` replays Lighter
  archives, so mm_sim / mm_opt / mm_robust run on Lighter's own books. `src/dex/lighter_ws.hpp`: shared network code.
- `build/lighter_recorder` + `deploy/lighter-recorder-local.service`: 24 markets (the ones also tested on
  Hyperliquid) → `rithmic_dex/lighter/<SYM>/<day>.jsonl.zst`; each day file opens with a synthetic full snapshot.
- `build/mm_paper` + `deploy/mm-paper-local.service`: its own Lighter connection, the frozen setting
  (`mmpaper::frozen_params`: width 5, spread ≥ 4, imbalance 0.6, 2 s pause on 2-tick jumps, keep queue; 0 fees,
  250 ms) through `mmpaper::Portfolio`: 00:00 UTC flat-to-flat day roll, feed-down halt (no message 15 s or
  disconnected), per-market stale pull (120 s — quiet Lighter books are silent, not dead), daily loss stop $150,
  kill switch file `data/mm_paper/KILL`. Postgres `mm_paper_fills/_equity/_daily/_events`
  (`migrations/20261025_mm_paper.sql`), status `data/mm_paper/status.json`. Simulator gained `set_halted`,
  `flatten_now` (taker exit, excluded from markouts), `equity`, `inventory_usd`.
- Validation on the recorded ticks (same day): archive integrity 0 gaps / 0 crossed / 0 out-of-order across 24
  Lighter markets; live engine vs replay of its own archive 120 vs 122 fills, −$7.10 vs −$7.49; 3 replays of a frozen
  copy identical; equity rows continuous; NTP-synced, exchange→box lag 142–145 ms. **Found and fixed: the tick
  unit.** Every backtest measured width/spread/pause/requote in Hyperliquid ticks (5 significant figures, decimals
  capped by szDecimals — reproduced on 12/12 live HL coins); Lighter's grid is 100× finer on BNB, 10× on AAVE/DOT and
  3–10× coarser on 2Z/APEX/PYTH/SEI, so the engine had been quoting AAVE 10× too close. `hl::Params` gains
  `venue_tick` (Lighter's `supported_price_decimals`), `strat_tick_rule` (Book | Hyperliquid) and `hl_sz_decimals`
  (HL meta, fetched at start); distances use the strategy tick, rounding/post-only the venue grid. `mm_paper` flags
  `--tick-rule hl|book` and `--latency-ms` (frozen delay 250 → 300, the backtests' value); `mmpaper::Config::per_market`.
  Replay of 1.46 h of Lighter, old → corrected unit: 124 → 130 fills, AAVE 10 → 0, BNB 19 → 26, SEI 0 → 5, PYTH 0 → 3.
  Tests 28/28 + 10/10.
- Docs: `docs/market_making_system.md` (services, data formats, strategy + fill model, risk controls, evidence,
  runbook, limits, roadmap); visual explainer with 3D system map + queue model: claude.ai artifact "Lighter Market Maker".
- Tests: `test_lighter` 9/9 (book + gaps + synthetic snapshot round trip, trades, Lighter replay through the loader,
  halt/flatten, day roll, loss stop, feed-down, stale, kill switch); `test_hl_mm` 25/25.

## 2026-10-25 — DEX market-making research: Hyperliquid recorder + queue-aware MM simulator (research only)
- Founder, after the "algorithmic market-making" video: build, run and test a market maker where it could pay.
  BTC/ETH (Binance, Bitstamp, Hyperliquid) spreads are 0.001–0.4 bps against 1.5–30 bps resting-order fees, so
  the only candidates are mid/small Hyperliquid perps (2–10 bps spreads measured 2026-10-25) and Lighter (0 fee,
  ~200–300 ms delay on standard accounts). No orders, no keys, no Postgres anywhere in this change.
- `build/hl_recorder` (`src/dex/hl_recorder_main.cpp`): public websocket, l2Book **with `fast:true`** (default
  pushes a book every ~5 s; fast ≈ 0.55 s) + trades for 30 coins → `<out>/<COIN>/<UTC date>.jsonl.zst`,
  lines `{"r":recv µs,"snap":bool,"m":raw}`; `snap` = Hyperliquid's replay of recent trades on subscribe (must
  never fill). Refuses a missing `--out` (an unmounted second drive must not fill the root disk). zstd level 3:
  level 9 × 30 streams peaked at 326 MB and was killed by the unit's MemoryMax; level 3 peaks at 42 MB, ~350 MB/day.
  Unit `deploy/hl-recorder-local.service`, output `/media/theone/381C48C51C48803C/rithmic_dex/hyperliquid`.
- `build/mm_sim` (`src/dex/hl_mm.hpp`, `src/dex/mm_sim_main.cpp`): one post-only order at each best price, $ size,
  inventory cap; back-of-queue position on the aggregated book (trades at our price eat the queue first, trades
  through it fill us), cancels bounded Pessimistic (from behind us) / Optimistic (pro rata), latency on orders and
  cancels, post-only rejection, markouts 1/10/60 s, maker fee per fill + taker flatten. Four configs per coin:
  Hyperliquid (1.5/4.5 bps, 200 ms) and Lighter-on-Hyperliquid's-book (0/0, 300 ms) × both queue bounds.
  `--sweep` adds Hyperliquid at 50 / 500 ms; `--dash DIR` writes configs/equity/coins/markets.json (`{"rows":[…]}`)
  for the claude.ai dashboard "DEX Market-Making Sim" (minute equity per setup, markout curve 1/5/10/30/60 s).
- The video's strategy, not just its mechanics (`hl::Params`): quote around OUR fair price (`fair` mid or
  microprice) at a chosen `half_width_ticks` (0.5 on a one-tick market = join; small on a wide market = inside
  the spread, first in queue; larger = behind the best), leaning `skew_ticks` per order-size of inventory; tick
  read from the book. Quotes deeper than the visible book keep the deepest visible level's size as their queue
  (only trades shrink it).
- History: `scripts/hl_history_download.sh` (Tardis.dev free sample days — the 1st of each month, 2024-11 →,
  book_snapshot_25 = 5 levels + trades) → `rithmic_dex/tardis/raw/`. `src/dex/hl_events.hpp` loads either the
  live archive or Tardis CSV into one order: exchange time, a block's trades BEFORE its book (the snapshot
  already shows the traded size — book-first counts it twice).
- `build/mm_opt` (`src/dex/mm_opt_main.cpp`): every coin-day × 30 strategies (width 0.5/1/1.5/2.5/3.5 × skew 0/1/2 ×
  mid/micro) × 2 venues × 2 queue bounds from flat; walk-forward picks each coin's strategy from its previous 6
  sample days (pessimistic queue, ≥3 days, stand aside if not positive) vs "join" and "hindsight" (look-ahead
  ceiling). `--best-dir` writes best_<venue>.json for `mm_sim --params` (forward test of the frozen choice).
- Results, rounds 1-2 (width × skew × mid/micro): nothing profitable anywhere; skew and microprice only hurt.
  Round 3 adds defences against adverse selection (`hl::Params`): `min_spread_ticks`, `imb_pull` (pull the side the
  top-of-book imbalance leans against), `pause_move_ticks`/`pause_ms` (no quotes for 2 s after a ≥2-tick mid jump),
  `requote_ticks` (keep a resting order and its queue place for a 1-tick target change); grid = join + 120 settings,
  pessimistic queue. Two stricter tests: "one-setting" (one setting for all coins, re-chosen daily from the previous
  6 days) and "holdout" (one setting chosen on 2024-11..2025-10, judged on 2025-11..2026-10). At Lighter's zero fee:
  holdout +$446 (+0.52 bps, 8/12 days), one-setting +$495 (+0.30 bps, 14/18), per-coin +$188 (+0.11) — per-coin choice
  overfits; at Hyperliquid's 1.5 bps maker fee every method loses (best −$132). Holdout setting at both fees:
  width 5, spread ≥ 4 ticks, imbalance pull, pause, keep queue. Live forward test (1.4 h): +0.43 bps Lighter, −0.63
  Hyperliquid. Caveats: Lighter is simulated on Hyperliquid's book, 1st-of-month days only, coins picked by today's
  volume rank (survivorship), funding not modelled. `--best-dir` also writes best_<venue>_one.json.
- `build/mm_robust` (`src/dex/mm_robust_main.cpp`): the frozen holdout setting + 34 one-at-a-time variants, holdout year.
  Plateau: widths 3.5-7, spread filters 3-6, imbalance 0.5-0.8 all positive. Load-bearing: the jump pause (off →
  −$321), order delay (100 ms +$750, 500 ms +$194, 1 s −$78) and maker fee (0.5 bps ≈ break-even, ≥1 bp loses).
  18/30 coins positive, +$131 without the best 3. Mean holdout day $37, day-resampled 95% interval $9..$68 (12 days).
  On 15 coins never used in tuning (`rithmic_dex/tardis_extra`): +$341, +0.60 bps, 10/12 days, interval $8..$50.
- Validation `mm_sim --max-levels 5` on the live archive: 20 → 5 visible levels moves a 3.5-tick-wide strategy by
  0.01 bps — the thin history is fit for the test.
- `src/zstd_daily.hpp`: `ZstdDaily` moved out of crypto_collector (unchanged behaviour, optional level) + `ZstdLines`
  reader that treats a still-open file's unfinished frame as end of data. crypto_collector tests 18/18.
- Tests: `test_hl_mm` 11/11 (parsing, queue, trade-through, latency, cancel bounds, inventory cap, post-only, requote,
  capture/markout/fees/P&L, zstd round trip incl. an unfinished file). First 2-minute Sunday smoke: 7–9 fills, 10 s
  markout ≈ −2 bps — means nothing yet; a verdict needs weeks of recording.

## 2026-10-23 — paper_engine: the VIX regime line is logged only when it changes (log spam filled the root disk)
- Since 2026-10-15 (70723d6) `apply_vix(cur_date)` sits inside the main poll loop, so every paper engine wrote the same
  "[PAPER] VIX regime for …" line ~10 times a second — ~1 GB/day across the fleet logs; on 2026-10-23 the root disk fell to 1.4 GB
  free (logs compressed to `data/logs/*.upto-20261023.gz` and emptied in place, founder-approved). `apply_vix` now logs only when the
  day or the values change; set_vix is still applied on every call, so behaviour is unchanged. Built and unit-tested in `build-exp/`
  only; the running engines pick it up after `build/` is rebuilt and they are restarted (founder's call).

## 2026-10-22 — /flags page: the flag book (BOOK2 + RULE, NQ + ES) live, matched to the research (dashboard only; no engine change)
- Founder: "update a dedicated page on localhost. the flags page … has to be everything you suggested so far". The dashboard /flags page
  (bot repo, `frontend/src/lib/flags.ts` + `src/app/flags/page.tsx`) gains the FLAG BOOK: the wide candidate set of `flag_hhhl.cpp export
  … wide15` on the 1-5m charts, graded with the walk-forward 14-feature score (weights frozen for 2026, fitted 2014-2025), tagged BOOK2
  (4-5m, pole >= 3x, pullback 5-38 %, A/B, 2 open per market, $150 daily stop) and RULE (3-5m, pole >= 4x, 15-50 %, A, 5m HH/HL, with the
  09:30-09:35 break), traded with the flag-mid limit / 0.1-ATR stop / measured move / 15:55 at 2 micros, booked like `flag_prop_ev.cpp`.
  Shows: what limit to place now, fills, exits, $ after costs, the automatic daily stop, the flag's shape (flag_behavior Part A), the
  hold-don't-manage result (Parts B-D), the account numbers (flag_prop_ev prob / timing / dd / budget) and what was tested and dropped.
  Book alerts (desktop / Telegram / beep) for a limit to place, a fill, an exit, the daily stop. ES bars come from /api/history/bars and
  ES context from /api/ops2/sessions (no backend change). The old A-grade / TAKE box is folded as "Earlier setups".
- Validated: new `bot/frontend/scripts/flag-parity/book.js` — every NQ and ES day 2014-01 → 2026-10-16: research 3-5m wide flags
  19,684 NQ / 20,822 ES all found, 0 differences in the 14 features, HH/HL, ORB side, pullback, pole multiple, flag-mid entry, stop
  and net R; 2026 grades identical; 2026 BOOK2 / RULE booked trades identical (78/10 NQ, 61/13 ES; only x.125 print rounding).
  `scripts/flag_parity.sh` still PASS. Page-only flags (29 NQ / 43 ES) are ones the research drops because no entry could trade.
- Fixed in the shared page detector: a bear pole whose raw low sits exactly on a round 100 counted as "broke a level" (the research
  uses raw prices) — matters for the score; found by the book parity.
- Research tools: `flag_hhhl.cpp` prints the frozen 2026 weights with `FH_WEIGHTS=1` (stderr; exports unchanged, verified byte-equal);
  `flag_parity.cpp` takes `FP_SYM=ES` and now writes each day's `pre` bars (18:00 → 09:30) and the 1m buy volume (7th column;
  compare.js reads 6). flag_behavior Part D (short-horizon exits) recorded: nothing passes.

## 2026-10-22 — paper flag tilts: ft_min_pole_atr / ft_flow_max, sig_flag_3m(+__imb/__flow), working-fleet rows (paper only; swap scheduled 23:10 Cyprus)
- TrendStrategy mode flag_take gains two paper-only knobs (founder: "do all", research 2026-10-21 layer5.txt / flag_rank.cpp):
  `ft_min_pole_atr` arms a registered flag only when its pole is >= that × the prior-day ATR (the 3m standing rule uses 0.4);
  `ft_flow_max` arms only when the aggressor-BUY share of the flag bars' volume is <= that (0.5 = the pullback is counter-flow being
  absorbed: +0.39R vs +0.03R on 2023-26 3m flags, shuffle p = 0.015). FtBar carries bv; the registration log line now prints pole/ATR
  and the flag buy share and says why a flag is not armed. The executor refuses both keys (paper-only, like ft_tf).
- Fleet: `sig_flag_3m` (3m, ft_take false, pole >= 0.4 ATR, no Telegram), `sig_flag_3m__imb` (+ imbalance_min 0.5 — the book on our
  side at the break, +0.54R vs +0.18R, p = 0.028) and `sig_flag_3m__flow` (+ ft_flow_max 0.5). config/working_fleet.json gains
  candidate rows for sig_flag_take_4m/5m (missing since 10-20) and these three (variant rows point at sig_flag_3m as core).
- Tests: 5 flag_take cases for the knobs (every flag arms with ft_take=false; 0.61-ATR pole refused at 0.7, armed at 0.4; 88 %
  buyers in the flag refused, 25 % armed). test_trend_strategy ALL PASSED (build-exp).
- NOT yet running: built in build-exp during the pre-RTH window; a transient user timer `paper-engine-swap-20261022` installs
  build-exp/paper_engine into build/ and restarts paper-engine-local at 23:10 Cyprus (16:10 ET), refusing inside RTH. The new ids
  are upserted into paper_strategies at that start. `make hermes` not run (it rebuilds build/ — run it after the close).
- Research the same day (scratchpad, not committed): flag rank v2 pre-registered (4-check rank + creeping pauses) — rank-4 of the
  4-check rank +0.19 / +0.17 / −0.02R by era on 3m (FAILS the 2025-26 leg; clean pauses +0.20 / +0.24 / +0.15 pass, creeping pauses
  −0.06 in 2025-26 are what broke); levels (prior POC/VAH/VAL, prior/week/month H-L, naked POCs): BREAK +0.4 pts vs the same-day
  random-timing twin +3.3, REJECT −0.9 — FAIL, levels never beat a random entry in the same direction on the same day.

## 2026-10-20 — collector: the 60-s status line froze the Rithmic feed for ~20 s every ~80 s (fixed, deployed 10:01 ET)
- Symptom: /flags (and every live consumer) showed "last tick 17s ago"; the fan-out went silent for 16-27 s, then burst. The database had
  no gaps afterwards because ticks keep their exchange time, so it only showed live.
- Cause: `TickDB::summary()` ran `SELECT COUNT(*) FROM ticks` on the collector's io_context thread every 60 s. At 144M rows / 44 GB it
  took ~31 s, so the WebSocket read loop stopped for that long (log gaps of 18-27 s, each ending at the fan-out status line).
- Fix: new `TickDB::row_estimate()` (pg_class.reltuples, instant) for the status line and the startup log; `row_count()` (exact) kept
  for the tests and the one-off client path. Test `row_estimate` in tests/test_db.cpp (26/26). Rebuilt build/ and restarted
  rithmic-collector-local mid-session on the founder's word ("fix it now"); after it: 100 s sample, 3,753 NQ ticks, 0 silent seconds.

## 2026-10-18 — path × direction: confirmed rules, paper mode `path_dir`, pages; course indicators as filters (nothing adopted)
- research/preregistered/2026-10-18_path_direction_map.md: map 2010–18 → picks → 2019–24 confirmation → 2025+ holdout. CONFIRMED: the gap
  side (+28.26/trade) and the 45-min momentum side (+22.16) at the 10:00 candle close on a straight path (eff ≥ 0.55); cascade fails.
- Trend engine mode `path_dir` (src/execution/trend_strategy.hpp, tests in test_trend_strategy); paper ids `pd_gap_1000` / `pd_mom_1000`
  (config/paper_fleet.json, registered, backfilled 09-21..10-16 under label `backfill`). The forward paper engine is NOT rebuilt /
  restarted yet (founder's call).
- Plan page `live.path_now` / `live.pathdir` (scripts/daily_plan_live.jq) and the bot /orb Direction card show the path and the 10:00
  read as a paper candidate (never "allowed now" or the sprint trade).
- research/preregistered/2026-10-18_indicator_filters.md: RSI, MACD, VWAP band, Keltner, EMA, VWAP, value area, CVD as filters on it —
  mostly always on (redundant); none confirmed. Trade the rules unfiltered.
- research/preregistered/2026-10-18_path_direction_robustness.md: plateau PASS, no exit beats 2R, both-agree days corroborated on 2010–18
  (momentum-only days lost then) — strongest form: the gap rule, sized up when momentum agrees.
- research/preregistered/2026-10-18_daily_path_direction.md (founder: "on a daily can we set the path and direction?"): new DSL vars e5 r5 e10 r10.
  Daily direction alone fails; the daily PATH is a confirmed size rule on the gap rule — full size when the 10-session daily path is
  NOT straight (e10 < 0.429): 2019–24 +29.44/trade vs +28.26, holdout 36 trades +1,485 vs the excluded days −3.
- research/preregistered/2026-10-18_range_day_mr.md: fades on RANGE days (daily path not straight + choppy morning) — VWAP band, first-hour
  poke, 0.3 ATR to the open — all FAIL (−2.78 / −2.35 / +0.07). Plan page: new "Today · direction & path" panel (numbers.daily10 +
  live.regime_today, scripts/daily_plan.sh / daily_plan_live.jq + bot /plan): pre-market daily path / direction and size, then at the
  10:00 candle close TREND (trade the direction) / RANGE (stand aside) / MIXED. Founder: "everyday I wanna be able to see direction and path".
- research/preregistered/2026-10-18_path_direction_extensions.md: second chance after 10:00 FAILS; the gap rule replicates on ES 2019–24
  (PASS, +4.86 ES pts/trade) but ES 2025+ is flat; news days are not worse — no flag.
- Year by year the gap rule is positive in 13 of 15 full years (2013, 2017, 2019 not); prop sim (Select Daily 50K, 2020–24) 1 eval, never
  breached, $2.9k/yr at 2 MNQ, $6.8k/yr at 4 MNQ. Sizing book (2 / 1 / 0.5 units) beats flat in 2010–18, 2019–24 and 2025–26.
  research/preregistered/2026-10-18_london_path_direction.md: the same idea at the London open FAILS at discovery.
- research/preregistered/2026-10-18_gap_rule_checks.md: gap rule long and short legs both pay (not drift); VIX / ES agreement no rule;
  correlation with weak_day_long 0.19 per month — independent of the weakness bet.
- research/preregistered/2026-10-18_book_and_definition.md: two-edge book (GAP + WEAK long, opposite days skip the GAP short) 2011–26
  +14,170 pts with max drawdown 566 vs WEAK alone 1,395; the path rule survives a 5-min-close definition; no weekday effect.
- research/preregistered/2026-10-18_daily_book.md (founder: "20-50 points a day with 1 NQ"): every confirmed setup as one book, one position at
  a time — ~85 % of sessions traded; 2025 +21.7 pts/session, 2026 +27.1, 2019–24 ≈ +3 … +15 by year; extra trades/day add little.
  Per-day at the measured 2-pt cost (new edge_lab `--trades` flag): +10.6 pts/session 2019–26, median day 0, 36 % of days ≥ +20 /
  39 % ≤ −20, max drawdown 1,156 pts; 2025 is +12.2 without one +2,117 day. 1 NQ of it does not fit a prop account.
- research/preregistered/2026-10-18_high_winrate_book.md: high-win-rate exits — none qualifies (≥ 60 % win rate loses in 2010–18 at real
  cost); 2019–26 the 0.5R form wins 68 % of trades / 51 % of days for ~25 % fewer points than 2R. edge_lab variants.csv: `win` column.
- research/preregistered/2026-10-18_prop_daily_stop.md (founder: blowing accounts is okay, trade every day, take the P&L and stop):
  daily stops add nothing; the plain 2R book at 3 MNQ on a 50K plan pays ≈ $1.8k per account (Topstep 50K 5 MNQ ≈ $2.2k) in the test years.
- research/preregistered/2026-10-18_book_ablation.md: leave-one-out — keep the weakness long, the cascade and the gap retest; the 10:00
  gap / momentum rules add nothing inside the one-position book → book = W + C + R (≈ $1.9k Select Daily 50K / $2.5k Topstep per account).
- research/preregistered/2026-10-18_trend_scalp.md (founder: "1-3 trades 10-30 points each everyday … path and direction … momentum"):
  every fixed 10–30-point daily form fails at real cost, including the confirmed entries with small fixed exits — the edge needs ATR-sized exits.
- research/preregistered/2026-10-18_consistency.md (founder: "I cant have 1 winning day in 10 days"): scale-out makes more days green
  (≤ 66 %) but positive 10-day windows stay ≈ 60 % and a few big days still carry the profit — no consistent form found.
- research/preregistered/2026-10-18_book_management.md: break-even stops, earlier flat times and a daily-path filter on the cascade —
  none beats the book in both periods; it stays 0.35 ATR / 2R / flat 15:55. A 90 %-win-rate exit (10 pt target, 100 pt stop) nets −0.93/trade.
- research/preregistered/2026-10-18_cascade_orderbook.md: the order book (resting-size imbalance) as a cascade filter — the pick fails
  confirmation; a cascade running into stacked size against it earns far less in both periods (hypothesis for later, data ends 2026-03).
- research/preregistered/2026-10-18_cause_effect_effort.md: Cause & Effect (tight overnight / narrow prior day) and Effort vs Result (rvol)
  as cascade filters — no consistent effect; the one cell meeting the rule (mid prior-day range) contradicts the theory, not adopted.
- research/preregistered/2026-10-18_weekly_and_tom.md: two cascade rules pass the written test — skip a cascade WITH a straight week,
  size up cascade longs at the turn of the month — both to the forward record before any sizing change.
- research/preregistered/2026-10-18_weekly_tom_checks.md: neither rule replicates on both ES and the other NQ entries → forward record only.
- research/preregistered/2026-10-18_weakness_path.md: confirming the weakness long at 10:00, or cutting it on a straight-down morning,
  earns less in both periods — buy the 09:30 open and hold stays.
- research/preregistered/2026-10-18_book_stop_target.md: 15 stop × target cells — 0.35 ATR / 2R stays; it sits on a plateau.
- research/preregistered/2026-10-18_bos_morning.md (founder: BOS 09:30–11:30, 2–3 trades): all 24 variants lose in 2010–18; best 2019–24 +1.5 pts/session.
- research/preregistered/2026-10-18_cascade_es_vix.md: size up cascade SHORTS after the prior VIX close fell — passes on NQ in both periods
  and replicates on ES in every period; ES confirmation itself adds nothing.
- VestMarkets 5K (founder's account) addendum in 2026-10-18_prop_daily_stop.md: drop the weakness long ($150 daily limit), $100 risk ≈ 47 %
  pass in ~15 trades, ≈ $300 expected per $38 eval; several accounts on one strategy fail together — give each account ONE setup
  (cascade-only 51 % / retest-only 60 % pass, both fail 25 %).
- research/preregistered/2026-10-18_vix_short_checks.md: the VIX short effect also holds on gap-retest shorts; doubling size adds points
- research/preregistered/2026-10-18_multi_trade_day.md: sequential second trades add almost nothing (fit on 8 % of sessions); running cascade, retest and gap rule side by side (overlap allowed) is ADOPTED — +15.05 pts/session 2019–24 vs +6.66, drawdown 1,247 vs 1,139.
- research/preregistered/2026-10-18_side_by_side_adds.md: adding the 10:00 momentum rule or the weakness long (0.5 ATR stop) to the side-by-side book is not adopted (2010–18 miss / drawdown cap); F stays.
- research/preregistered/2026-10-18_late_entries.md: dropping the late cascade checks or ending the retest at 12:00 / 11:00 makes F worse; the late entries stay.
- research/preregistered/2026-10-18_combine_many.md: 13 strategies screened for combining; only the gap-down weakness long and the Asia open drive add to the side-by-side book (+1.9 pts/session 2019–24); not usable on Vest (no stop).
- research/preregistered/2026-10-18_price_action_validation.md: every price-action test re-checked — code, pipeline (76/76) and all 55 specs reproduce; no reversed or cost-hidden edge. data/edge_lab/validation/summary.* rewritten by the full run.
- research/preregistered/2026-10-18_follow_and_quad_close.md: following NQ's lead over ES fails at controls; data finding — the edge_lab NQ cache (Databento NQ.c.0, calendar roll) has no RTH bars on quarterly expiry Fridays and runs expiry week on the expiring contract. New specs research/ideas/nq_es_follow.json, quad_close.json.
  (+19 %) but more drawdown (+35 %) — on a prop account use 1.5× or keep 1×.

## 2026-10-18 — edge_lab: direction-trade follow-ups (path sizing, path runner, intraday Wyckoff)
- New exit rule `trail_path` (15-min trail runner only when the path at entry is straight, eff ≥ 0.55) with a gate-shuffle twin;
  test_edge_lab 597/597. research/preregistered/2026-10-18_direction_followups.md: `gap_or_retest_eff` (gap retest with path ≥ 0.55 at entry)
  PASSES every gate (+11.19/trade, holdout 2025+ 69 trades +2,349 pts) but is 1.44 × its complement (+7.77), short of the
  pre-registered 1.5 × — not adopted; cascade unaffected by path; `trail_path` worse than 2R; intraday Wyckoff too rare.

## 2026-10-18 — edge_lab: Wyckoff market phases (nothing adopted)
- New daily DSL variables `e20 r20 r60 uv20 p20` (src/research/bars.hpp, prior sessions only; test_edge_lab 594/594).
- research/preregistered/2026-10-18_wyckoff_phases.md (founder: accumulation / markup / distribution / markdown): none of 5 ideas beats
  random direction (74–86 % vs 99 %); each positive average sits in one era; the phase as a filter on the plan direction does nothing.

## 2026-10-18 — edge_lab: LuxAlgo-faithful SMC definitions; SMC with the day path + direction (nothing adopted)
- Review of the LuxAlgo SMC test (b9d4b4b): no look-ahead, runs reproduce exactly; but the order block and FVG were not
  LuxAlgo's definitions. New optional DSL argument `mode` 1 (`obh(tf, n, 1)` = lowest-low / highest-high block; `fvgt(tf, 1)` =
  bar-2 close + auto body threshold, wick-filled), default 0 unchanged (old ideas re-run identical); test_edge_lab 590/590.
- research/preregistered/2026-10-18_luxalgo_faithful.md: `smc_ob_retest_lux` −0.62/trade FAIL screen, `smc_fvg_fill_lux` −1.65 FAIL WF.
- research/preregistered/2026-10-18_smc_path_direction.md (founder: "incorporate path and direction"): OB / FVG retests only in
  the day direction (09:50 cascade / gap side) on a straight path (eff ≥ 0.30 / 0.55), `dir` = the day direction so the time
  control is a same-direction random bar. All positive (+0.97 / +2.43, reference `dp_base` +3.72) and all beat random direction,
  none beats random timing (1 % / 65 % / 59 %): the direction is the edge, the levels add no timing.

## 2026-10-18 — dashboard /orb cockpit: Structure + SMC tabs (regime, BOS / CHoCH, where to join; LuxAlgo-style layer)
- SMC tab (bot frontend/src/app/orb/SmcTab.tsx, also a Desk chart overlay): LuxAlgo-style swings / internal structure (N = 5 / 2),
  BOS / CHoCH, order blocks, FVGs, EQH / EQL pools + sweeps, premium / discount, strong / weak highs and lows, and the 09:30–09:45
  ORB with ±50 % targets — all from completed bars before the cursor. CONTEXT ONLY: the same concepts were tested in edge_lab
  (research/preregistered/2026-10-18_luxalgo_smc.md, commit b9d4b4b) and nothing was adopted (OB retest ≈ 0 after cost, FVG fill
  loses, premium / discount gate and ORB targets no better than the base).
- Founder: "a page that tells me what regime we are in, shows CHoCH and BOS and where to join". Bot dashboard `/orb?tab=structure`
  (frontend/src/app/orb/StructureTab.tsx; the old `/structure` and `/practice` URLs redirect to the /orb tabs), live for today and replay for past plan days. Regime: day efficiency
  since 09:30 (live-rota bands), 1-min tape acr(60), 1-min momentum er(45), 5-min structure, gap, VIX. BOS / CHoCH use the exact
  edge_lab definitions (last hour vs the prior 2 hours on 5-min bars; CHoCH = the 2 hours before pointed the other way), drawn on
  the chart with the prior 2-hour high / low. The only entry shown is the tested one, `bos_ema_gap` (2026-10-18_bos_ema.md: gap
  ≥ 0.1 ATR, BOS on the gap's side, 10:30–14:00 5-min EMA-9 pullback, next bar's open, stop 0.3 ATR, 2R). It does not skip the
  roll week the way the test did. Everything else on the page is context.
- The 2026-10-18 Lightning stacking result is PARKED (founder: "put aside for now"): the Plan page and playbook are back to the
  10-17 agree-only rule.

## 2026-10-18 — plan checks (stacking, news days, quiet markets), hand-trade review, forward scorecard timer
- Research (research/preregistered/2026-10-18_plan_checks.md, research/programs/planchk.cpp, on the engine's all-year trades —
  label `mom_hist` now also holds so_cascade_2r_nofomc, so_cascade_2r_vwap_stall, gap_or_retest, gap_or_retest__nofomc):
  the setups are one bet (correlation +0.6–0.7); on a 25K Lightning stacking raises blown accounts (the 20 % best-day rule) —
  PARKED by the founder, not applied; news days → no cascade on CPI / PPI days, no gap retest on FOMC days; VIX / ATR % stand-aside filters
  fail the walk-forward.
- Plan page: cascade / gap-retest status and the live panel respect news days (a stand-aside setup is shown, never taken, never
  sets the day's direction or the sprint trade); morning brief and the cascade / gap alerts follow. On an FOMC day the cascade is
  `on: false` too (it was shown "off" while still `on`, so the 09:50 level alerts would have gone out).
- Paper id `gap_or_retest__nofomc` (backfilled + all-year replay); dry `tradeify_gor` executor `skip_fomc_day: true`.
- `scripts/manual_review.sh` + `manual-review.timer` (weekdays 16:15 ET): your fills export vs the Plan page replayed at each
  entry minute, signed fill-vs-signal cost, ledger `data/manual_review/ledger.jsonl`, Telegram summary.
- `scripts/working_fleet_report.sh` + `working-fleet-report.timer` (weekdays 16:30 ET): forward scorecard, Telegram on a verdict
  change and on Fridays; config/working_fleet.json gains the six momentum ids and gap_or_retest__nofomc.
- Validation: hermes 23/23, golden replay identical, research_repro 21/21 (planchk added), plan_parity 12/13 (same 09-22 miss).

## 2026-10-17 (later) — momentum family, VWAP pullback with plan agreement, alerts, second-drive backup, validation
- Trend engine mode `mom_dir` (1-min momentum direction + 5-min entry `mom_entry` any / ema / vwap / dip, `mom_window`, `mom_eff`,
  `mom_last_entry`, `mom_need_plan` = the plan's cascade / gap-retest direction tracked inside the mode, done-after-a-loss via the
  closed trade's P&L) and PaperBroker `be_r` (break-even at be_r × the trade's stop; paper only — executor refuses it, leaderboard
  marks it not live-runnable). Tests in test_trend_strategy (13 mom_dir checks) and test_paper_broker.
- Paper ids `mom_dir_30_any`, `mom_dir_30_ema20`, `mom_dir_45_vwap`, `mom_dir_45_vwap_plan`, `mom_dir_45_dip`, `mom_dir_45_ema9_tight`;
  backfill (label `backfill`, 09-17 → 10-16) and every-year engine replays (label `mom_hist`, NQ bars 2010-07 → 2026-03).
- Plan page: momentum boxes (`live.mom` 30-min + EMA-20, `live.mom45` 45-min + VWAP + plan agreement), momentum windows include the
  hour before 09:30; alerts `mom-HH:MM` and `momv-HH:MM`.
- `scripts/local_backup.sh` + `local-backup.timer`: nightly copy to the second drive (pg dumps 14 there / 3 on the main disk — the
  main disk was 98 % full —, git bundles, owned market data). The Oracle off-box copy has been failing since ≥ 2026-09-27.
- Validation: `scripts/research_repro.sh` (20 / 20 research programs reproduce), `scripts/edge_lab_validate.sh` (60 / 60),
  `scripts/plan_parity.sh` (12 / 13 momentum entries flagged by the page; the miss is the post-data-gap ATR on 2026-09-22).
- Research ledger for the day: research/README.md "Ledger — 2026-10-17"; programs + outputs in research/programs/.

## 2026-10-17 — daily plan for hand trading, payout sprint, regime + EMA research, dry gap-retest unit
- Daily plan (`scripts/daily_plan.sh` + `scripts/daily_plan_live.jq`, dashboard /plan): "Right now" panel (which setup triggered,
  order flow, allowed / not allowed), EMA permission box (2-min EMA-9 / EMA-21, day direction, VWAP + open side, ≤ 13:55),
  "Payout sprint" block (`live.sprint`: the day's first signal, 0.5R target, the plan's own outcome). `daily-plan.timer` now
  runs every minute 09:00–13:59 ET (+14:01). New `scripts/plan_alerts.sh`: Telegram (grid-notify) morning brief, a warning one
  minute before each cascade check, gap retest armed, TRADE NOW with MNQ / stop / target — one per day per key.
- Research (all pre-registered under `research/preregistered/2026-10-17_*`): regime optimisation (9,408 rules, all sessions —
  FAIL; only "trending by 10:30 in the gap direction" carries, i.e. the cascade); fleet entries vs exits (exits lose the move;
  signals add nothing over the day's direction); re-entries (only after a winner); EMA permission, stops (125), entries × trails
  (96), opening regime, EMA sweep (2,880 incl. trend + momentum filters) — the EMA pullback is ≈ breakeven out of sample;
  live ORB rules −1.2 pts/trade; mtf_london_v5__sg negative everywhere; one-week payout sprint (Tradeify Lightning best:
  payout ≤ 7 / 20 trading days ≈ 6.7 % / 25 % on 25K) and manual execution (1 min late or 5 pts worse kills the sprint edge).
- Paper cascade: the 12:00 follow-any-move check removed from every `so_cascade_*` id (`drive_late_count` 4 → 3,
  `drive_late_last_min_atr` 0 → 0.3) and from the dry `tradeify_cascade` executor — it lost money (2026-10-17 tests).
  The ids keep their names; their rows before 2026-10-17 include the 12:00 trades.
- New dry executor `tradeify_gor` (gap retest, `config/tradeify_gor_config.json`, label `tradeify_gor_dry`, enabled).
- `nq-executor-local@tradeify` (the live ORB) DISABLED as well as stopped (founder 2026-10-17 "do all").
- Ops: the held BBO WAL (`data/backups/ticks.wal.bbo.pending-20261016`, 6.2 M rows) was replayed in the weekend close; every
  row was already present (merged, nothing new) — NQ / ES quotes and `book_1m` are complete 10-12 → 10-16.

## 2026-10-16 (later) — round 3: gap edge is not one setting; limit-entry paper twin; account mix and worst case
- `research/preregistered/2026-10-16_round3.md`. Gap-agree beats the plain cascade at every gap threshold 0.05–0.3 ATR
  (+7.5 … +9.1 vs +4.8). Overnight-range-break filter and the weak-day gap splits fail.
- `OrbConfig::entry_limit_ticks` / `entry_limit_secs` (PaperBroker only): a limit entry N ticks better than the last
  trade, filled at the limit only when a later tick trades through it, cancelled after the timeout (no trade). The
  executor refuses the key. Paper twin `so_cascade_2r_lim1` (working fleet variant). Tests in `test_paper_broker`.
- Account mix: a second account on the same trades doubles cash, not frequency; Flex + Daily gives the most paid months
  (4.5/yr). At 8 MNQ the cascade's worst day (−$2,882) exceeds the $2,000 trailing drawdown — the fast evaluation
  fails often by design (~5.7 evals a year per Flex chain).

## 2026-10-16 (later) — gap-agree confirmed on ES; VWAP exit on top; options expiry and 2× sizing do nothing
- `research/preregistered/2026-10-16_confirm_gap.md`. `es_cascade_gap_agree` PASSES (+1.97 vs +1.10 ES pts/trade, all
  eras positive): the gap filter holds on a second market. The VWAP thesis exit on gap-agree trades passes (+10.05 vs
  +8.59, drawdown halved). Options-expiry fade and skipping opex days fail. Doubling size on gap-agree days does not
  bring the first Flex 50K payout forward (16.0 → 17.8 weeks, more failed evals); trading only those days is slower
  still (~30 weeks).
- Paper candidates `so_cascade_2r_gapagree_vwap` (NQ) and `es_cascade_2r_gapagree` (ES fleet); deployed by the same
  after-close job.

## 2026-10-16 (later) — six new angles (pre-registered): two cascade context filters go to paper
- `research/preregistered/2026-10-16_new_angles.md`, controls at 99.2 %. ES agreement, relative volume, the afternoon
  drive, the 14:00 exhaustion fade and "yesterday closed at its extreme" all FAIL.
- **Gap agrees** PASSES: +8.59 pts/trade vs the cascade's +4.80; frozen holdouts +16.35 (2019–22) and +14.32 (2023–26),
  both above the plain cascade. The trades it removes still make money, so it is a candidate, not a change to the core.
- **Yesterday NOT at its extreme** (the complement of a failed test, opposite of the prediction) passes at +7.49,
  holdouts +9.60 / +14.68 — forward test only.
- `TrendConfig::drive_gap_agree` (gap ≥ x · day ATR in the trade's direction; no prior day → no trade) and
  `drive_prev_extreme` (skip a long when yesterday's IBS ≥ x, a short when ≤ 1 − x). Both apply to the main decision and
  every late check; a blocked check leaves the later checks armed. Paper only. Tests in `test_trend_strategy`.
- Paper ids `so_cascade_2r_gapagree` (0.1) and `so_cascade_2r_notext` (0.7); working-fleet candidates; deployed and
  backfilled by the 2026-10-16 after-close job.

## 2026-10-16 (later) — the cascade on big-tech earnings mornings (pre-registered): no edge; CPI untestable

`research/preregistered/2026-10-16_earnings_mornings.md`. 456 earnings releases (SEC EDGAR 8-K item 2.02: NVDA, AAPL,
MSFT, AMZN, GOOGL, META, AVGO, 2010 on) → 344 reaction sessions in `data/edge_lab/cache/events.csv`; edge_lab day fact
`earn` (`load_events`). Cascade on those mornings +7.04 pts/trade on 217 trades but random direction beaten only 74 %
(t 1.2), years swing −706 … +874 pts → no sizing candidate. CPI release dates could not be fetched (BLS / ALFRED refuse
scripted access). Every idea testable on owned or free data is now tested.

## 2026-10-16 (later) — cascade refinements (pre-registered): none beats the plain cascade

`research/preregistered/2026-10-16_cascade_refinements.md`. edge_lab's managed exits gain **add a unit** (`add_r`: buy one
more at that R in favour, both stops to the entry, the added unit pays its own cost) and a **trailing stop** (`trail_r`:
after +1R the stop follows the best price by that many R); tests (548 checks). Results vs the base +4.80 pts/trade:
re-entry (≤ 2 trades/day) +3.62, adding at +1R +4.62, trailing after +1R +2.56, first check at 09:45 / 09:55 / 10:00
+3.57 / +4.42 / +3.98 (the edge is not tied to one minute; 09:50 stays best), 2 units on VIX < 20 days better only in
2023–26. The fleet keeps the plain cascade.

## 2026-10-16 (later) — the cascade in the first 2 hours of every session (pre-registered): New York only

`research/preregistered/2026-10-16_cascade_all_sessions.md` (founder: "test the cascade on all sessions first 2
hours"). Same rule at the Globex (18:00), Tokyo (20:00) and London (03:00) opens, exit at the end of the 2 hours or held
to the next session, and the NY cascade cut at 11:30. Only `cascade_asia_2h` passes the gates (+4.3 pts/trade, 18/yr)
and it is not validated (whole-period best variant +0.4, random entry times did better, frozen holdout negative /
insignificant). Tokyo and London fail; the NY cascade cut at 11:30 makes +2.2 vs +4.8 held to 15:55. Fleet unchanged.
Also from the session analysis of the 2021–26 replays (no code): of ~4,700 fleet strategies in the NY first 2 hours and
~550 in London / Asia, none is significant in both 2021–23 and 2024–26; the best both-period positives are index beta
(`beta_day*`), faded trend rules (`trend_gap_go_20`, `globex_keltner_20_60m`) or noise.

## 2026-10-16 (later) — chart / candle patterns and the condition matrix (pre-registered): nothing validated

`research/preregistered/2026-10-16_patterns_and_conditions.md`. 18 pattern tests (engulfing, pin bar, inside / outside
bar, 3-bar reversal, double bottom/top, structure break, flag, MTF engulfing — standalone and in the cascade's direction,
controls 99.7 %): two pass the gates (`pat_3bar` +2.5, `pat_double_casc` +3.2) but neither had an edge in its development
years (frozen holdout); the rest fail. Condition matrix (breakout / reversal / trend / pullback × none, VIX ≥ 20, VIX < 20,
VIX/VIX3M ≥ 1, VVIX ≥ 100, 50-day trend, no FOMC; controls 99.8 % + both holdouts positive): no combination validated —
at this strict bar the plain cascade's random-day control (96 %) fails too, while its frozen holdouts stay positive (t
2.1–2.5). Unvalidated but notable: the cascade on VIX < 20 days and on VVIX ≥ 100 days.

## 2026-10-16 (later) — pipeline and data validation; two look-ahead holes and a stale ATR fixed

`research/validation/2026-10-16_pipeline_validation.md`. Data integrity clean (NQ/ES: every full day has its 09:30 bar
across DST, ~0.1 missing RTH minutes/day, no duplicates or bad bars, no roll jumps). **Look-ahead:** `lag()` now refuses a
negative lag; the pair price `xs` and the meta model's ES input use the latest bar that has started, never the next one
(tests added; re-runs unchanged). **Null markets:** 20 passing / near-miss ideas on two synthetic NQ histories with every
real structure destroyed → 0 of 40 pass (the cascade nets ≈ −cost there). **Parity** edge_lab vs paper engine on
the recorded sessions: same days, directions and entry times — and one real mismatch: **`PaperDb::session_atr14_before`
(paper engine + executor regime ATR) returned yesterday's stored ATR14, one day stale vs research**; now the mean of the 14
sessions before today (verified equal to edge_lab's ATR). Changes the stop size of every ATR-sized paper/dry strategy
from tonight's deploy; the golden snapshot is re-frozen with its diff kept for review.

## 2026-10-16 (later) — the prop plan against reality: Monte Carlo and measured live costs
**Fastest payouts:** Select **Flex** 50K with **6–8 MNQ in the evaluation and 2 MNQ funded** — median first payout
≈ 16 weeks at the corrected 1.5 pts/MNQ (real 2019–26 sequence: 82 trading days, paid within a year from every start),
~1 in 3 within 3 months, ~3 evals bought (Daily 50K ≈ 23–25 weeks; 25K accounts are not faster).

`research/2026-10-16_prop_plan_reality.md`. **Corrected the same day:** a first reading took `entry_slippage_ticks`
(UNSIGNED |fill − signal|) as a cost and reported 2.4 pts per MNQ. New `scripts/execution_costs.sh` computes SIGNED costs
from the stored prices: MNQ entries ≈ 1 tick better than the signal (median 0), stop exits ≈ 3 ticks worse, commission 0.91
→ ≈ **1.3 pts per MNQ round trip** (the research's 1.5 is conservative); `latency_logger.hpp`'s comment now says the
field is unsigned. The order path was not changed: entries are not where execution loses money. Original reading:
Live trades (45, 09-21 … 10-09): entries "slip 4.6 ticks" (unsigned), submit → fill median 1.2 s.
At that cost the cascade nets +4.38 pts/trade (random-day control 94 %) and the weak-day long +14.0 (passes). Monte
Carlo of year 1 (10,000 years from real 2019–26 months, Select Daily 50K, monthly withdrawal): cascade + VWAP/stall at
4 MNQ — first eval passes 45 %, any payout 73 %, first payout ~day 101, 3.1 months paid, $2,871 mean (worst 10 %: $0),
4.7 evals bought; at 2 MNQ 64 % / 58 % / $1,540 / 2.0 evals. Year 1 is far weaker than the continuous replay.

## 2026-10-16 (later) — free macro / options data as day filters (pre-registered): none adopted

`scripts/edge_lab.sh macro` downloads free FRED (10-/2-year yields, broad dollar) and CBOE (VVIX, SKEW) daily files and
merges them (curl + awk) into `data/edge_lab/cache/macro.csv`; edge_lab day facts `vvix skew y10 y2 y10c usdc` (last
observation dated before the day; test added, 543 checks). `research/preregistered/2026-10-16_free_macro_filters.md`:
cascade on VVIX ≥ 100 days +9.35 pts/trade vs +2.51 on the rest (fails controls; noted as a sizing hypothesis),
cascade after big yield moves +5.56 vs +4.91, weak-day after falling yields +29.8 (passes) vs +27.5 on the rest, weak-day
after a dollar jump +16.3 vs +22.4. Adoption needed the removed trades to lose money — none did.

## 2026-10-16 (later) — mega grid of entries / stops / targets / exits (pre-registered): no fleet change

Founder: "test as many variants as possible" (`research/preregistered/2026-10-16_mega_grid.md`). edge_lab gains
**break-even** (`be_r`: stop to entry once price has gone that many R in favour) and **partial exits** (`partial_r`:
half out at that R, the rest's stop to entry) — `simulate_managed`, 5 tests (539 checks) — and writes every variant's
in-sample result to `reports/<id>.variants.csv`. Cascade 2,800 variants (thresholds × stop 0.15–0.5 ATR × target
none/1–5R × break-even × partial): walk-forward +4.08 (worse than the 54-variant grid's +4.80); frozen-holdout pick beats
the current setting in 2019–22 but not in 2023–26 → kept. **All 2,800 variants positive in both holdouts.** Weak-day
3 × 384 (IBS × VIX × stop × target × break-even × exit 12:00/14:00/15:55): only 15:55 survives; its pick (VIX ≥ 25 only)
is better per trade but makes less in total — the fleet's existing +1 MNQ at VIX ≥ 25 already captures it.

## 2026-10-16 (later) — VWAP / EMA re-test and a frozen-setting holdout of every winner

- **VWAP / EMA, untested versions only** (`research/preregistered/2026-10-16_vwap_ema.md`, 5 tests at 99 %): VWAP
  hold on trend days −0.2, VWAP reclaim −0.5, EMA pullback with the 60-minute trend +2.1 (controls), cascade with a
  60-minute EMA filter +3.7 (worse than plain, not adopted). `ema_cross_vwap` (5-minute EMA9/21 cross in the day's
  direction, price beyond VWAP and the open) PASSES the gates at +6.79 — but the walk-forward stood aside in 109 of 184
  months, its whole-period best variant is +1.81 (t 1.6), and the frozen holdout shows no edge before 2019. Not in the
  fleet.
- **Frozen-setting holdout** (`research/preregistered/2026-10-16_frozen_holdout.md`; founder: "find winning runs and
  test that in data it has never seen before"): each winner's setting chosen on 2010–18 (or 2010–22) only, tested once
  on 2019–22 (or 2023–26). The cascade holds best (+6.9 / +10.0, t ≈ 2.4); weak-day +21 / +67 (t ≈ 1.8–1.9); strong
  open +6.0 / +13.0; ES cascade +1.3 / +1.2. Added to `config/working_fleet.json` evidence. Truly unseen data is only the
  forward paper test.

## 2026-10-16 (later) — owned-data ideas, pre-registered: nothing passes

Founder: "test all. I cant have more expenses" (`research/preregistered/2026-10-16_owned_data_ideas.md`, 9 tests,
controls at 99.5 % of 400 seeds). FAIL: trend-follower MA-cross trigger (18:00 +7.4 pts/trade but direction 75 %, loses
2010–18; 09:30 −1.1), failed-cascade reverse (+5.5, negative 2023–26), NQ–ES divergence (−2.4), Bitcoin weekend → NQ
Monday (09:30 +8.1 on 86 trades, negative 2023–26; Sunday 18:00 −3.1), the cascade on BTC / ETH at 10 bp cost (−2.9 /
−3.1 bp), and volatility-regime sizing in the payout sim (26 % of months paid vs 60 % for a fixed 4 MNQ). Not tested
(no free data): other markets, earnings days, CPI / auction days.
- **VIX term structure** (`research/preregistered/2026-10-16_vix_term_structure.md`; founder: "more mechanical"):
  edge_lab day fact `vts` = VIX / VIX3M (prior close, owned CBOE files). Cascade in backwardation −1.75 pts/trade (144),
  in contango +5.13 (fails random-day control 97 %), weak-day with the term-structure gate +25.6 on 222 trades (fails
  direction 94 %, 2024 −912). No filter adopted.
- edge_lab: day facts `sma100`, `sma200`, `xma` (net 50/100/200-day cross of yesterday's close); spec key `pair` with
  `xs` (the pair's move from its open in its own ATR, same minute) and `xr` (the pair's return since this market's prior
  RTH close); markets without a micro on our prop firm skip the prop gate (reported n/a); `scripts/edge_lab.sh export
  <X>LOG` = <X>USDT on a log scale (1 pt = 1 bp). Tests 534 checks.

## 2026-10-16 (later) — the working fleet: one list, written rules, two forward-test candidates

Founder: "run test and lets come up with our fleet of working strategies".
- **`config/working_fleet.json`** — every strategy that passed edge_lab (core: `so_cascade_2r`, `anyweak_day__vix20`,
  `es_cascade_2r`), the variants compared with them (`so_cascade_2r_vwap`, `_vwap_stall`, `so_cascade_3r_s30`,
  `es_cascade_k25_3r`) and two forward-test candidates, each with its rule, evidence and a keep / drop / promote /
  retire rule written before forward data exists (forward from 2026-10-19). **`scripts/working_fleet.sh`** scores it
  from `paper_trades` (`backfill` argument = the recorded-session replays, for orientation only).
- **New trend modes (paper only)** `asia_sweep` (fade a 5-minute sweep of the 20:00–03:00 range whose aggressors are
  trapped) and `round_break` (first 5-minute close beyond the 100-point band around the 09:30 open with flow behind it);
  keys `lf_delta_min`, `lf_stop_atr`, `round_step`; fail closed without aggressor data; 7 tests in
  `test_trend_strategy`. Paper ids `lf_asia_sweep`, `lf_round_break` at edge_lab's best fixed setting (a 0.05, stop
  0.25 ATR, 2R) — near-misses of the pre-registered box tests, forward-tested, never live on that alone. Deployed and
  backfilled from 2026-09-17 18:00 by tonight's after-close job.
- **Weak-day long, pre-registered fixes** (`research/preregistered/2026-10-16_weak_day_fixes.md`): exits and the meta
  model both FAIL — every thesis exit throws the full-day recovery away (+1.4…+2.3 vs +13.2). Kept as is, small size.
  edge_lab: no-stop ideas now use 0.25 × ATR as R in the meta model and the stall exit.

## 2026-10-16 (later) — search for strategies uncorrelated with the cascade; edge_lab months + correlation; prop uses the right micro

Founder: "find 2 more uncorrelated strategies" (target: ≥ 60 % positive months, low monthly correlation with
`so_cascade`, so a book of accounts pays most months).
- edge_lab reports now carry **Months**: share of positive months (all, since 2019), longest run without one, and the
  monthly correlation + "this or it positive" share against `corr_with` (default `so_cascade`, `weak_day_long`;
  `reports/<id>.monthly.csv`). Information, not a gate.
- **Bug fixed:** the prop gate valued every market as MNQ ($2/pt, 1.5 pts). It now trades the symbol's micro (MNQ $2 /
  1.5 pts, MES $5 / 0.6 pts; other symbols refused). Only ES ideas changed.
- 9 new ideas (all with a why): `es_cascade` **PASS** (+1.10 ES pts/trade, PF 1.20, 7/7 robust, all eras positive; MES
  break-even fee $1,495 at 2 MES, $1.9k/yr at 6 MES) — but monthly correlation with the NQ cascade 0.57, so half a new
  strategy. Dead: `overnight_drift` (dir 94 %; being long in cash hours makes more, +5.6 vs +3.1 — it is index beta, not an
  overnight premium), `overnight_asia`, `data_drift`, `quiet_pm_break`, `on_overshoot_fade`, `range_day_fade`,
  `highvix_vwap_fade` (−5.3), `weekend_gap_fade` (96 trades, controls), `postclose_drift`.
- **Paper (ES fleet, label `es`, MES $5/pt):** `es_cascade_2r` (mirror of NQ `so_cascade_2r`, all knobs ATR-relative) and
  `es_cascade_k25_3r` (edge_lab's in-sample best on ES: k 0.25, stop 0.25 ATR, 3R). Registered and backfilled
  (2026-09-18 … 10-16, label `backfill`) by the same after-close job as the NQ VWAP ids.
- **ORB 5 / ORB 15** (founder: "check for orb 5 and orb 15"; `orb5`, `orb15`: first 1-minute close beyond the range,
  stop = other side of the range or k × ATR, 1.5–3R, optional narrow-range filter, 36 variants each): both FAIL at
  controls — ORB 5 +1.52 pts/trade (random direction beaten in 84 %), ORB 15 +2.48 (88 %); both lose in 2010–18
  (−1.25 / −1.84) and win since 2019; positive in 42 % / 56 % of months since 2019; monthly corr 0.6 with the cascade (the
  same open flow, a worse trigger). The narrow-range filter and the range stop add nothing.
- **ORB 5 / 15 with order flow** (`orb5_of`, `orb15_of`: break taken only when RTH aggressor delta since the open
  agrees by ≥ f × volume; 2023-03 on, 6-month training): ORB 5 +5.49 pts/trade (433 trades), ORB 15 +4.09 — both FAIL at
  controls (random time / random day beaten in only 44–70 %; ORB 5 beats random direction 96 %). Same window without the
  flow condition: ORB 5 −0.95, ORB 15 +2.51, so the flow filter lifts ORB 5 by ~6 pts/trade — but 2024 carries every
  version (ORB 5 flow: 2023 −175, 2024 +1,939, 2025 −512, 2026 +1,125 pts) and the history is 2.5 years. The paper ids
  `ofo_ny5*` (since 10-14) agree it is not settled: recorded-session replay flow-agree 11 trades +$369 vs no filter 17
  +$779 vs flow-disagree 6 +$409. Monthly corr 0.55 with the cascade. Not an edge yet; the paper ids keep running.
- **ORB + order flow, round 2 — pre-registered** (`research/preregistered/2026-10-16_orb_order_flow.md`, founder: "test
  all. remember we dont want to overfit"): 8 tests written before any run, controls at 99 % for the family, ≤ 8 variants,
  development data to 2026-03-19, collector sessions after as a holdout. **Nothing passes** (table in the file): range-
  window flow, far-side liquidity pulled (positive every year 2023–26 but controls 58–96 %, and no live depth feed),
  absorption at the range edge (−2.3), a flow-flip exit (helps ORB on ~20 trades, nothing on the cascade), flow/book
  inputs to the meta model (no gain). New edge_lab pieces: `bk(field, n)` (order-book minutes from `mbo_1m`, exported as
  `NQ.book.csv`), `dwin` / `vwin` (aggressor delta / volume in a fixed window), exit rule `flow`, spec key `to`,
  `meta --book`; 9 new tests (523 checks).
- **Liquidity boxes × order-flow entries — pre-registered** (`research/preregistered/2026-10-16_liquidity_boxes.md`;
  founder: "a box between liquidities or orb or levels … entries with orderflow"): 15-minute range, overnight
  high/low, yesterday's high/low × sweep-and-reclaim fade / break-and-hold follow, flow 2023–26 at 99 % controls, plus
  price-only references 2010–26. All 12 fail (flow: −6.1 … +3.6 pts/trade; price-only sweeps lose on 16 years).
- **Every other liquidity box × order flow — pre-registered** (`research/preregistered/2026-10-16_liquidity_boxes_all.md`,
  founder: "test everything"): equal highs/lows, Asia and London ranges, yesterday's value area, naked POC, VWAP ± 2 sd,
  last week, last month, 100-point bands, consolidation × sweep / break, flow 2023–26 at 99.75 % (20 tests), plus
  price-only references 2010–26. **Nothing passes.** Closest: 100-point-band break with flow (+12.4, direction control
  99 % < 99.75) and Asia-range sweep with flow (+10.4, 96 %), but their whole-period best variants make only ~+5.5
  (t ≈ 1.3). New edge_lab pieces: `whi`/`wlo`, `eqhi`/`eqlo`, `floor`/`ceil`, day facts `ppoc pvah pval pwh pwl pmh pml
  npoca npocb` (RTH volume profile, last week/month, naked POCs); tests (530 checks).
- **Bug fixed: `hh(tf, n)` / `ll(tf, n)` always returned NaN** (the loop in `Market::series` never ran). Only today's
  `cnbox` specs used them (re-run); the StarNet desk's copy of edge_lab was told to re-copy and re-run its hh/ll ideas.
- The VWAP thesis exit does **not** carry to ES (every exit rule fails on `es_cascade`) — a caution on the NQ result; its
  paper ids decide.
- Book sim (Select Daily 50K, 2019–26, one withdrawal a month): NQ cascade 4 MNQ alone 60 % of months paid; + weak-day
  1 MNQ 70 %; + ES cascade 20 MES 78 % ($12k/yr, 8.6 evals/yr — the ES account burns most of them). Sign-only, cascade +
  weak-day + ES cascade have a positive month 91 % of the time.
- Trap recorded in research/README.md: `px` is the decision bar's open, so `px > hi_since(…)` is never true — use a
  completed bar (`cl(5,1) > lag(5, hi_since(9,30))`).

## 2026-10-16 (09:00 ET) — edge_lab meta (take/skip) and thesis exits on the cascade

Founder: copy what profitable discretionary traders do, programmatically — option 1 (skip the bad signals) and 2 (exit
when the reason for the trade is gone). New `src/research/meta.hpp`, `edge_lab meta|exits SPEC`, `scripts/edge_lab.sh
meta|exits`, gates in `research/README.md`, tests in `test_edge_lab` (514 checks: planted rule learned, no future
labels reach a year's model, base exit = the edge_lab path, VWAP exit leaves a reversing trade early).

Results on `so_cascade` (NQ, 1.0 pt real cost, walk-forward trades):
- **Thesis exit — PASS.** Close when a 5-minute bar closes back through VWAP (hard stop kept): +5.58 vs +4.80
  pts/trade, PF 1.36 vs 1.22, max drawdown 911 vs 1,244 pts, beats the path-blind random-timing twin in 100 % of 200
  seeds (twin +8,150 vs +12,951 pts). With the 60-minute stall rule: +5.82, PF 1.41. 2010–18 is slightly worse
  (+0.77 vs +1.04); the gain is 2019–26. Prop (Select Daily 50K, 4 MNQ): 32–40 evals over 14 years instead of 72,
  $2.7–3.2k paid/yr per account vs $2.4k. Walk-forward over all 8 rules (the honest multiple-testing number): +5.25
  vs +5.00/trade. Open-cross, stall alone, open runner, 15-minute trail: fail.
- **Meta-label — PASS, but borderline.** Trees take 59 % of signals: +8.30 vs +5.70 pts/trade (2014–26), random skip
  beaten in 96.2 % of seeds, shuffled labels in exactly 95 %, ridge cross-check barely better (+5.84). Prediction
  quintiles are not monotonic (Q4 +10.7, Q5 +4.6). Sensitivity (not tuning): 7 of 8 model settings improve
  (+5.4…+9.6 vs +6.35 on 2015+), 5 bins makes it worse. Leans on overnight range, trend vs SMA50, overnight position,
  yesterday's IBS. Treat as a candidate for forward paper, not an edge.
- **Paper fleet:** TrendConfig `drive_exit_vwap` (a completed 5-minute close back through the RTH VWAP closes the
  drive trade) and `drive_exit_stall_min` / `drive_exit_stall_r` (no ≥ r × stop in favour after N minutes → close);
  both off by default, 5 tests in `test_trend_strategy`. Ids `so_cascade_2r_vwap` and `so_cascade_2r_vwap_stall`
  (60 min, 0.5 R) beside `so_cascade_2r`. Deployed after the close by a one-shot user timer (build/ paper_engine →
  restart paper-engine-local → backfill the two ids 2026-09-18 … 10-16 under `backfill` → golden re-freeze only if
  nothing but the new ids changed → make hermes; log `data/logs/cascade_vwap_deploy.log`).
- **Monthly payouts (sim, Select Daily 50K, 2019–26):** withdrawing the maximum as soon as allowed leaves the balance
  at the +$2,100 line, so a losing week stops the next months; ONE withdrawal per calendar month pays in 49–60 % of
  months (cascade + VWAP/stall, 2–4 MNQ, 0.4–0.8 evals/yr, $5–7.7k/yr) vs 18–31 %. More copies of the same strategy add
  nothing (same months); the weak-day long on a second account adds a little (61 %). Ceiling: the cascade is positive
  in 67 % of months; cascade or weak-day positive in 85 % (monthly corr −0.05).
- **Control bug caught before trusting it:** the first random-timing twin re-timed only the trades the exit rule had
  closed — trades selected on their future (they later went back through VWAP) — and "beat" every rule by 2×. The
  twin is now a path-blind time exit over all trades with the rule's exit rate and holding times. The exit fill now
  also counts in the trade's MAE (prop breach test).

## 2026-10-16 (morning) — edge_lab: one pipeline every strategy idea goes through; the dead list re-tested at real cost

### Added
- **`edge_lab`** (`src/research/{bars,expr,edge_lab}.hpp`, `edge_lab_main.cpp`, `scripts/edge_lab.sh`, `research/README.md`,
  tests `test_edge_lab`, in hermes). An idea is one JSON file in `research/ideas/` (rule language over 1-minute NQ/ES bars
  2010-07 → now, a mandatory "why"). Gates: screen at the REAL cost (NQ 1.0 / ES 0.35 pt) → walk-forward (12-month
  trailing pick) → controls (200 seeds: random direction, random time with the rule's own direction, random day in the
  same month) → robustness (≥ 5/7 incl. eras, cost × 1.5, entry 1 bar late, ES, plateau; latest era must be positive) →
  prop fit (MNQ 1.5 pt through `select_daily_50k` eval → funded → re-buy). Report per idea in `data/edge_lab/reports/`,
  results in Postgres `research_ideas` / `research_runs` (`migrations/20261016_research_ideas.sql`). ~0.5 s per idea.
- Day facts `mtd` (month-to-date) and `prehol` (holiday follows) for calendar-flow ideas.

### Research (29 ideas, all in `research/ideas/`, `scripts/edge_lab.sh list`)
- **PASS (3):** `weak_day_long` (weak close → buy the open, hold to 15:55; +13.2 pts/trade net OOS, PF 1.36, beats
  random day 100 %, all eras +), `so_cascade` (+4.8, PF 1.22, 11/16 yrs), `strong_open` (+4.2, PF 1.17; a subset of the
  cascade). All three are tradeable only at today's real cost; 2010–18 is ≈ +1 pt/trade.
- **Skipping FOMC days does NOT help the cascade** here (+4.64 vs +4.80 pts/trade; day control 93 % vs 96 %) — the
  2026-10-15 "ADOPT" came from a 2.41-pt in-sample run. Keep `skip_fomc_day` off until forward data says otherwise.
- Last-hour momentum passes everything except the latest era (2023–26 negative) → FAIL. Near misses: month-end
  rebalancing (direction control 86 %), narrow-range breakout (93 %, 13/16 yrs).
- Dead at real cost: EMA cross / 60m-pullback, VWAP fade / follow, ORB, Asia / London open drives, gap fade / failed gap,
  midday trend, late SO alone, turn of month, Monday fade, pre-FOMC drift, pre-holiday, Friday de-risk, Tuesday
  turnaround, overnight-trend open, half-hour→last-half-hour. Vol-target de-lever short loses −15.9 pts/trade = the
  weak-day long from the other side.
- Control design notes (found while building): a random-time control that keeps the real trade's direction leaks the
  future (it beat the cascade 2:1); a random-day control drawn from the whole year scores the walk-forward's month
  choice. Both fixed; tests pin them.

---

## 2026-10-16 (night) — FOMC skip for the trend engine, the cascade as a dry-run 50K instance, flow-trade research

### Added
- `skip_fomc_day` (TrendConfig, off by default): no entries on an FOMC decision day. Hosts now pass today's FOMC
  flag as the second argument of `set_event_day(event, fomc)` from the `calendar` table (kind `fomc`, 137 rows
  2010-01 … 2026-12) — paper_main (start, day rollover, warm-up roll) and the executor (start, daily reset).
  Evidence: the every-day cascade on decision days PF 0.54 at real cost, t −3.8 (2010–26). 4 tests in
  `test_trend_strategy` (FOMC day blocks, other event days and normal days trade, off = unchanged).
- Paper ids `so_cascade_2r_nofomc`, `so_cascade_3r_s30_nofomc` (fleet 6,635). No backfill: 2026-09-18 … 10-15
  holds no FOMC day, so they equal their bases there; the next decision days are 2026-10-28 and 12-09.
- `config/tradeify_cascade_config.json` → `nq-executor-local@tradeify_cascade` (dry_run, label
  `tradeify_cascade_dry`, tag CASCADE): the cascade with the FOMC skip, sized as a Select 50K evaluation (4 MNQ,
  −$1,000 daily, $2,000 trail). Founder: "trade what works". Real-cost evidence: positive only since 2019.

### Research (scratchpad `rF_flows/`, no repo code)
- Five new flow hypotheses with priors written first (turn of month, mid-month payroll, leveraged-ETF last hour,
  week after quarterly expiry, VIX-expiry Wednesday), NQ + ES 2010–26, random-date controls: none positive in all
  eras after costs, none beats its control on both markets. Quarterly-expiry Fridays are untestable (NQ.c.0 ends
  09:29 on those days). Nothing to adopt.

### Fixed
- **NQ quotes had not reached Postgres since 2026-10-12 21:59 (Cyprus).** One collector BBO batch held two rows with
  the same (symbol, exchange, ts_event); `ON CONFLICT DO UPDATE` rejects such a statement whole ("cannot affect row a
  second time"), and the BBO WAL re-sent that batch plus everything after it on every flush — 6.2 M rows / 348 MB held,
  `bbo` / `book_1m` frozen (order-book gates, book overlays and the chart ran on no quotes). `TickDB::write_bbo` now
  merges same-key rows in the batch first (present side wins, absent side keeps — the ON CONFLICT rule); test
  `write_bbo_same_key_in_batch`. Found by the cost agent (book_1m had no NQ rows after 10-12).
- `scripts/collector_watchdog.sh`: `START_GRACE_S` (300 s) after the unit last became active. The collector's start
  (`SELECT COUNT(*) FROM ticks` over 123 M rows, schema statements, WAL replay) takes > 2 min on a cold cache, and the
  2-minute watchdog restarted it in a loop — 01:24–01:40 ET 10-16 lost ~17 min of Asia ticks.
- The held quotes are kept at `data/backups/ticks.wal.bbo.pending-20261016` (6.2 M rows, 10-12 → 10-16) — NOT yet
  loaded: the collector replays a WAL as one statement at start-up, which blocks live ticks for minutes. Load it in
  the weekend close (put it back as `ticks.wal.bbo`, restart the collector).

### Ops
- 2026-10-16 00:50 ET: a dashboard `SELECT 'live' …` sat in ClientWrite for 8 h holding `paper_trades`; the paper
  engine's `ALTER TABLE … ADD COLUMN IF NOT EXISTS` queued behind it and every paper-trade INSERT, the 02:40
  pg_dump and both restarts queued behind that (same pattern as 2026-10-14). Terminated with
  `pg_terminate_backend`.

## 2026-10-16 — every strategy family swept with walk-forward selection; the box theory fails; a three-strategy fear book

### Research (bar-level re-implementations of the fleet's families on NQ 1m 2010-07 … 2026-10, 2.41 pts/trade, $ per MNQ;
### `sweep.py` / `refine.py` in the session scratchpad — not fleet replays, so the live engines can differ in detail)
- **Box theory (founder: "ORB is set — top we sell, bottom we buy"): no.** 36 variants (5/15/30-min box, stop ¼–1 box, target
  middle / far side / hold, ± trail), limit fills at the edge: best PF 0.87, 3/17 years positive, gross edge ≈ 0 before costs
  (+0.04 box per trade). The mirror (ORB breakout, 600 variants) is PF 1.00 at best — the opening range alone carries no edge
  in either direction; the live ORB's results come from its other rules, not the box.
- **Walk-forward over 24 families × session windows (3,933 variants):** each year trade the variant that was best over all prior
  years. Only four cells earn anything out of sample — `weak_day` (prior close weak + VIX ≥ 20 → buy the open, 9–10/13 wf years
  positive), `so_cascade`, `supertrend` 60m RTH and `range_break` with order flow (2023+ only). Donchian, Keltner, EMA pullback,
  VWAP trend/fade, Bollinger fade, RSI-2, IB break, prior-day levels, failed breakouts, NR7, EMA ribbon, thrust fade, ORB retest,
  fib pullback, volume burst, delta divergence: negative after costs in EVERY window (NY open / 10–12 / PM / Asia / London), no
  parameter choice would have helped (hindsight > 0, blind and walk-forward < 0).
- **Refinement (1,840 variants):** weak_day is robust across ibs 0.25–0.4 × VIX 20–25 (PF 1.5–2.2, $1.2–1.3k/yr); entering at
  09:45 beats 09:30 by ~$15/trade; VIX ≥ 28 is PF 3.3 but trades only 8 of 17 years. **The mirror does not work** (strong close →
  short: PF 0.5–0.8 in 2023–26) — it is buy-the-fear, not mean reversion. A VIX rise ≥ 8 % the day before is an alternative
  trigger (PF 1.9, 13 tr/yr). Strong open: one check at 09:50, k 0.25–0.3 × ATR, hold to close, PF 1.2–1.3; **taking it only when
  it agrees with the weak-day bias (no shorts on fear days) lifts PF to 1.44, 8/8 wf years positive.** Supertrend(14, 3–4) on
  60/120m bars in RTH, exit on the flip, NO stop: PF 1.2–1.3, $470–740/yr, 10/17 years (any stop hurts it). Gap fade ≥ 0.75 ATR:
  PF 1.2, era-unstable. Order-flow ORB (`ofo_ny5`): PF 1.30 in-sample 2023–26, 2023 negative — unchanged from 10-14.
- **Trend-day pullback study (`study.py`, same scratchpad): 19 trend-day definitions (move ≥ 0.2/0.3/0.4 ATR at 09:50/10:30/
  11:00; efficiency ≥ 0.6/0.75; range ≥ 0.5/0.7 ATR; one side of VWAP) × 8 pullback definitions (0.1/0.2/0.3 ATR off the running
  extreme, 38/50/62 % of the leg, VWAP touch, 5m EMA20 touch) + market-at-detection × limit/resume × stop 0.25/0.125 ATR × 2R/hold/
  back-to-extreme × 1/3 trades = 3,876 variants, plus the same grid twice with the trend-day DIRECTION randomised per day.**
  Verdict: dead. Best real cell by walk-forward +0.35 R/trade (move 0.4 @09:50, 0.1-ATR limit, hold; 163 trades) against a best
  randomised cell of +0.27 R (same cell shape, 287 trades) — the grid's maximum is inside what no information produces. Every top
  real cell has NEGATIVE neighbours (mean of its 12 sub-variants −0.06 to −0.10 R) and is negative in 2010–18. Per regime (2019–26)
  the mean over all pullback variants is ≈ 0 or below while the mean of market-at-detection variants is +0.15 R for `move 0.3
  @09:50`; the pullback "best" beats the market "best" only because it has 8× more cells to pick from. In-sample 2019–26 the real
  grid is shifted right of the control (mean −0.03 vs −0.07 R, 31 % vs 20 % of variants positive): the 09:50 direction carries
  information, pullback mechanics mostly destroy it. Later detection (10:30/11:00, efficiency, range, VWAP-side) is weaker than
  09:50 in every form. Visual summary published as the "NQ Strategy Evidence" artifact.
- **Regime scan (`regimes.py` / `regimes2.py`): 24 pre-09:50 features — opening / first-5-min / overnight / prior-day volume,
  prior-day range, gap, overnight range and move, VIX level and change, realised vol 5/20, ATR14/ATR50, SMA20/50 position,
  09:30–35 range, prior-day efficiency and IBS, ES agreement, opening aggressor share, open outside prior range, weekday,
  turn of month — each cut in thirds and scored by the 09:50 momentum trade's R on signal days (2019–26), against a 300-shuffle
  permutation ceiling.** Two beat it: prior-day efficiency LOW (a balance day yesterday: +0.66 / +0.43 R in 2019–22 / 2023–26 vs
  +0.05 / +0.23 after a trend day; same best bucket in all three eras; p = 0.017) and the first 3 trading days of the month
  (+0.55 / +0.59 vs +0.20 / +0.07; p = 0.047) — about one of 24 would pass by chance, so the efficiency finding is a candidate
  for a paper variant, not a rule. Volume in every form, VIX level, realised vol, ES, weekday: p ≥ 0.28. Low opening volume halves
  the number of signal days (14 % vs 44 %) and does not improve them beyond noise. No regime makes small-move days worth
  following (every-day follow ≤ +0.17 R in its best bucket, +0.04 overall).
- **General settings + significance (`robust.py`, `zscores.py`):** each setting scored by the mean PF of its one-step
  neighbours, cells pooled over sub-variants. Weak day: the whole ibs 0.2–0.4 × VIX 20–28 region is PF 1.4–2.6 (100 % of 184
  variants PF > 1); general setting **ibs ≤ 0.3, VIX ≥ 20, buy 09:45, sell 15:55** (t 2.5 all years, 2.4 in 2019–26, yearly t 2.1,
  year-bootstrap P(≤0) 0.0 %, PF 1.56, 13/16 yrs). Strong open: k 0.3–0.5 × stop 0.2–0.3 all PF > 1.2 at 09:50; the PF peak
  (k 0.5) has 162 trades in 16 years, too thin; general setting **k 0.3, stop 0.3 ATR, hold to 15:55, no shorts on fear days**
  (t 3.5 in 2019–26, yearly t 2.4, bootstrap 0.2 %, PF 1.44, 10/17 yrs; over all years t 1.5 because 2010–18 is −1.3 at today's
  cost). Supertrend: 60m×4 / 120m×3 no stop, t 2.3 / 1.9 per trade but yearly t 1.2 / 1.5 (money in a few years, bootstrap 9 / 4 %).
  Turn of month t 1.9 recent, bootstrap 3 %. Cascade (t −2.9 all, 2010–18 −6.5) and gap fade (t 0.7) do not clear. All are
  post-selection survivors of thousands of variants: only the weak day and the 2019–26 strong open stay convincing after a
  selection haircut.
- **The book (weak_day + SO-agree + supertrend60):** $44k/MNQ over 16 years, 10/17 years positive — but $42k of it is 2020–26,
  yearly P&L correlations 0.4–0.7, and 2010–17 is flat to negative for all three. They are one bet on volatility regimes, not
  three independent edges; size them as one.

### Ops
- The 10-14 Postgres lock pile-up recurred 2026-10-15 ~23:50 Cyprus: a dashboard live-trade export stuck in ClientWrite, the
  paper_engine `ALTER TABLE paper_trades ADD COLUMN mae_pts` queued behind it, every later paper_trades INSERT / SELECT blocked
  (fleet not recording for 35+ min at the time of writing). Fix is `pg_terminate_backend(<ClientWrite pid>)`; the session could
  not run it (sandbox). The paper_engine should not issue DDL at startup while a reader can hold the table — move the migration
  to `migrations/`.

## 2026-10-15 (afternoon) — every-day momentum cascade on paper; direction, VWAP-band, prop-sizing and RL research

### Added
- `drive_late_last_min_atr` (`trend_strategy.hpp`, default −1 = off): replaces `drive_late_min_atr` on the LAST late
  check; 0 = follow any non-zero move. Paper id `so_cascade_2r` = `so_k25_2r_late` + a 4th check at 12:00 that follows
  the day's move → one trade on ~99% of days; `so_cascade_3r_s30` = the same with stop 0.3 ATR and 3R. 5 checks in `test_trend_strategy`. Off by default (golden unchanged).

### Research (2010-07 … 2026-10 NQ 1m, today's cost/ATR; scripts in the session scratchpad)
- **Cost caveat:** all figures below charge today's cost as a share of ATR in every year. At the real 2.41 pt per
  trade the cascade is PF 1.07 over 2010–26, negative in 2010–18 (cost was 6 % of ATR then vs 1 % now), +$8–10/MNQ per
  trade in 2019–26 — the edge only beats real costs since ~2019.
- Cascade (09:50 k.25 → 10:30/11:00/11:30 k.3 → 12:00 any): 249 tr/yr, PF 1.16, +0.022 ATR (~$13/MNQ), all eras,
  13/17 years; without the 12:00 step 169/yr PF 1.22, 15/17. The strong-open threshold was partly chosen in-sample.
- Prop sizing: 25k ($1k DD) fits 1–2 MNQ (one NQ stop = $1,450); 1 NQ with 15–50 pt stops: targets give PF < 1, hold-to-
  close has PF 1.2 but 11–33 % wins → 60–90 evals/yr. 50k Select Daily at 4 MNQ ≈ 11 payouts / $7.6k per account-year,
  break-even eval fee ~$500. Copies multiply money, not timing (a payout in ~1 month of 3); mixing strategies with a
  direction lock spreads timing slightly but cuts money ~⅔. Without a lock ~30 % of days would have opposite positions
  across accounts (Tradeify FTA §6.7).
- Direction signals (2023–26 order flow): VWAP side, VWAP ±SD bands, aggressor delta, book imbalance, 50-day trend and
  votes — 42 tests, none beyond chance. VWAP SD-band fade over 2010–26 on 1m (72 cells) and 5m (120 cells): 2/72 and
  0/120 positive in all eras; exits at VWAP always lose.
- Cascade robustness: survives +3 pt extra slippage per trade (PF 1.08), gone at +5; 3R / hold-to-close and a 0.3 ATR
  stop are a bit better (PF 1.16–1.19, 16/17 yrs at stop 0.3); thresholds chosen on 2010–18 hold on 2019–26 (all 45
  cells positive out of sample, chosen cell +0.027 ATR); ES same rules PF 1.06 (≈0 in 2010–18); weak when VIX < 15.
- RL: tabular Q-learning for daily size on a 50k (train 2010–18, test 2019–26): +$2.5k/yr vs fixed 4 MNQ +$7.3k; the
  learned policy is noise — fixed sizing stays.

## 2026-10-15 — late strong open + looser day-weakness in the paper fleet (research r1)

### Added
- `opening_drive` late re-checks (`trend_strategy.hpp`): `drive_late_count / drive_late_minutes / drive_late_step /
  drive_late_min_atr` re-check |price − 09:30 open| ≥ x × ATR at 10:30 / 11:00 / 11:30 only on days the main decision gave
  no direction (before any score filter), one late trade per day; `drive_late_only` makes the main decision a skip test.
  Off by default (golden replay unchanged). 9 checks in `test_trend_strategy`.
- Paper fleet (5 ids): `so_k25_2r` (strong open 09:50, k 0.25 day ATR, stop 0.25 ATR, 2R, hold to 15:55),
  `so_k25_2r_late` (+ late checks at k 0.30), `so_late_k30_2r` (late trades only), `wkday_ibs30_vix20` and
  `wkday_ibs50_vix20` (prior IBS ≤ 0.3 / 0.5 and VIX ≥ 20 → buy 09:30, sell 15:55).

### Research
- Late SO: +92 trades/yr on non-SO days, +0.10R net, all three eras, weekly P&L ρ ≈ 0 with the base; picked from ~18
  time × threshold cells — paper forward test decides. Like the base SO it is net negative in 2010–18 at that era's cost
  share. IBS ≤ 0.5: +10 trades/yr at the same edge. ES adds no independent trades (ρ 0.94); weakness with VIX < 20 = coin
  flip; SO filters (EMA vs VWAP, VIX, prior day, volume, overnight range, ES confirm, weekday) — none added; closing-auction
  proxies — nothing for NQ (ES month-end 15:50→16:00 = hypothesis only).

## 2026-10-14 — Order-flow ORB on NY 5m + Asia 15m in the paper fleet; a 13-hour DB lock pile-up cleared

Founder: "any orb on any session 5m or 15m … possibly order flow confirmation", then "yes do both and re-run the payout math".
- **Fix: `session_stats.atr14_pts` ran 8 % low (founder: "yes fix it", after a validation agent found it).** The ATR /
  volume / prior-close baselines in `refresh_session_stats()` counted any stored row as a session, including a 1-bar
  stray print on Sunday 2026-09-27 (range 0) and the collector's 13-bar partial first day — NQ atr14 for 10-14 read 265.8
  instead of 289.7. Both the paper engine and the executor read it (`session_atr14_before`, e.g. `rb_min_range_atr` on
  `ofo_ny5_wide`). Baselines now take only rows with ≥ 60 RTH bars (half days, ~210, still count);
  `refresh_session_stats(25)` recomputed the collector era (172 rows); the minute timer re-applies the file cleanly.
  The Databento history had three more such rows (NQ+ES 2018-06-15 1 bar, 2020-06-30 41 bars, ES 2023-06-16 1 bar);
  atr14 / vol_vs_20d / range_vs_atr / gap of the sessions in the 30 days after each were recomputed with the same rule.
- **Research (scratchpad `sessions2.py` / `of_focus.py`, 726 configs, Asia/London/NY × 5m/15m × break/fade/retest ×
  regimes):** nothing passes all eras 2011–2026 without order flow. With it (2023-03+, the only years with aggressor
  volume): first 1m close beyond the range, taken only when the range window's net aggressor volume Σ(2·bv−v)/Σv agrees
  with the break, stop at the other side, hold to the session end — **NY 5m PF 1.27, +11.4 pts, 130/yr; Asia 15m PF 1.24,
  +3.6 pts, 118/yr**; disagreeing breaks PF 0.97 / 0.79. London loses in every variant. The filter was chosen on these
  same years (in-sample); a random-direction control passed 0 times.
- **TrendConfig `range_break` gains `rb_of_filter` (+1 agree / −1 disagree / 0 off), `rb_first_only`, `rb_stop_range`
  and `rb_last_entry`.** `rb_stop_range` hands the range's other side to the paper broker (`TrendStrategy::take_stop_hint()`
  → `PaperBroker::set_stop_hint()`, only tightens `sl_points`) — **paper only**: the executor refuses a config carrying it
  and the leaderboard marks it not live_runnable.
- **Fleet:** `ofo_ny5`, `ofo_asia15` + controls `_dis` (order flow disagrees) and `_all` (no filter), family `of_orb`,
  registered under `tradeify`. Replay 2026-09-21..10-13 (label `ofo_check`): the C++ trades match the research rule
  11/11 (NY) and 13/13 (Asia) on entry minute and direction; P&L differs by the paper slippage. Paper engine restarted
  06:22 ET, warm-up clean, no collector queue drops. Tests: test_trend_strategy (+6), hermes 22/0/0.
- **Payout math (scratchpad `pay_of.py`, 2023-03..2026-10 only):** best use is the order-flow ORB in the EVAL (book 2 +
  OF 2 MNQ: pass median 29 days vs 44 for the book alone) and the book alone once FUNDED (1 MNQ) — 5 sequential $80
  accounts: net +$7.8k / 12 months, profit in 86 % of starts, first payout by month 3 in 27 % (book alone 17 %), months
  paid 5.1/12. Adding the ORB to the funded account LOWERS the result (wide stops vs the $2K trail). Month 1 stays ~1 %.
- **VIX-fall doubling (same day, founder: "yes add them"):** 162 regimes × 8,935 fleet strategies (8.3 M trades 2023+,
  pick 2023-24 / judge 2025-26, shuffled-label baseline) — no regime makes the fleet profitable (median PF 0.42 → ≤ 0.57,
  winners no more frequent than chance). On the order-flow ORB, only "prior VIX close fell ≥ 3 %" held in both periods on
  both sessions (NY PF 1.79 / 2.11, Asia 2.07 / 1.64; ~29 % of sessions). New TrendConfig `vix_chg1_max` (VixDay `chg1`,
  passed by paper + executor `set_vix`); fleet `ofo_ny5_vfall` / `ofo_asia15_vfall` = a second copy on those days, i.e.
  2× size together with the base id. Replay 09-21..10-13 picks the expected 7/7 days. Payout sim (eval book 2 + ORB 2,
  ORB 2× after VIX falls; funded book 1): 5 sequential accounts — profit in 96 % of starts, first payout by month 3 in
  34 % (27 % without), months paid 5.6/12; buying 1/month → a payout in 56 % of months 3-14, avg $1,730/mo. Month 1 still ~0 %.
- **Fixed — stale VIX regime (found by the validation review, same day):** `VixRegime` was loaded once at startup and
  `before()` returned the last row however old, so from day 2 a long-running paper_engine/executor gated on a stale VIX
  (all `hold_vix_*` / `vix_chg1_max` variants). Now `reload_if_changed()` runs at every `apply_vix` (paper + executor)
  and a close more than 5 calendar days old → unknown (gated variants stay out). The `vix_fetch.sh` cron ran at 16:45
  BOX time (Cyprus = 09:45 ET), before the close it needed: moved to `30 0,2 * * 2-6` (00:30 / 02:30 Cyprus = 17:30 /
  19:30 ET, after CBOE publishes; crontab backup in the session scratchpad). Tests: VixRegime chg1 / weekend / stale.
- **Independent validation (5 agents, same day) — corrections:** NY order-flow ORB reproduces (PF 1.27) but the CI
  is [0.99, 1.62], the OF filter itself is not significant (permutation p 0.12) and the top 5 days are 66 % of the
  profit → fragile. Asia order-flow ORB: the research dates dropped 32 losing trades (quarterly-expiry Fridays,
  holidays); on every weekday it is PF 1.17, 1.06 at 4 pts cost, < 1 without its top 5 days → treat as an artefact.
  VIX-fall doubling: NY consistent (p 0.047 uncorrected, not after multiple testing), Asia not shown. Book: no
  look-ahead; strategy 2 (midday) 93 % of its 2023-26 profit is 2025 → fragile; strategy 3 is lumpy (one day = +2,121
  pts); strategy 1 robust but modest. Payout sims reproduce exactly but ignore the 90/10 split, the $250 minimum and
  2025's weight: realistic first payout month 3-6, 30-55 % of months paid buying 1/month, $500-1,700/month.
- **Wide-range copy (`rb_min_range_atr`, same day):** research round 3 (honest protocol): flow fade/absorption outside the
  opening range — no edge (best 2023-24 config PF 1.13 → 0.84 in 2025-26); ORB + 10:00 move "PF 2.51" was look-ahead
  (decided at 10:00 it is 1.17-1.32); ORB on weakness days — no regime beats random day sets except "VIX fell ≥3 %"
  (PF 1.90, p 0.038 / 0.074); wide 09:30-09:35 ranges (≥ 0.21 × prior ATR14, the 2023-24 median) PF 1.43 (1.38 / 1.49) vs
  1.02 tight. New TrendConfig `rb_min_range_atr` (unknown ATR = no trade), fleet id `ofo_ny5_wide`; tests +3, hermes 22/0/0.
  **Out-of-sample 2010-2022 (plain ORB, no order flow exists then):** the NQ 5m ORB itself loses before 2019 (PF 0.67 /
  0.89 / 1.02 / 1.15 for 2010-14 / 15-18 / 19-22 / 23-26); "VIX fell ≥3 %" adds nothing before 2019 (0.61, 0.84; random
  p 0.76 / 0.61) and helps only 2019+ (1.21 p 0.08, 1.53 p 0.03); wide range adds nothing. These are recent-era effects.
  GC / CL have order flow only since 2026-09-28 (11 sessions) — not testable yet.
- **Incident found while testing:** the dashboard backend (`python -m ui.app`) left a `SELECT` stuck in ClientWrite for
  13.5 h (it stopped reading its socket); a research replay's `ALTER TABLE paper_trades` queued behind it, and every
  paper-fleet `INSERT INTO paper_trades` plus the 02:40 `pg_dump` queued behind the ALTER (~12 h of blocked trade writes).
  Cleared with `pg_terminate_backend` on the stuck read; the queued writes and the backup then completed. Root cause
  (backend reads not bounded) is still open — see the "Dashboard backend wedges" note.

## 2026-10-12 — Select Daily 50K config for the combo book; executor skips CME holidays / early closes

Founder: buying a Tradeify Select Daily 50K, "we just need to make sure it works".
- **Engine = research:** combo3 replayed through the C++ engine on NQ 1m bars 2010-07..2026-03 (label `combo_verify`,
  id `combo3_verify`): 709 trades vs 706 research days, avg $40.5 PF 1.55 vs $38.8 PF 1.49, median same-day diff $2;
  the day mismatches are mostly month-start days (the replay starts each month cold).
- **Fixed — holiday sessions:** 18 replay entries were CME holidays / early closes (Labor Day, Thanksgiving, Christmas
  Eve, July 4, MLK, Presidents', Juneteenth, Memorial Day); the 15:55 exit found the market shut and the position rode to
  the 18:00 reopen. `OrbDB::calendar_close_et_min()` + `market_close_et_min()` / `market_closes_before_flatten()`
  (orb_config.hpp): a trend engine whose flatten time is at/after that day's close takes no entries (holiday or early
  close from the `calendar` table, re-applied after every rollover and after the warm-up). Calendar rows cover
  2026-11-26 … 2027-09 — extend them yearly.
- **New `combo_stack` (TrendConfig, default true):** false = combo3 enters at the config qty whatever the signal count.
- **`config/tradeify_select50_config.json`** (dry_run, account_id placeholder): any combo3 signal → 2 MNQ at 09:30,
  sell 15:55, stop 36 pts/contract (= payout_sim's −$150 day stop incl. costs), $2K trail, −$1K DLL, consistency cap OFF
  (the 0.3 cap would freeze the book after its first big day). Sim (P5): eval pass 51 %, 12 % blown/60d, ~2.8
  payouts/month. Unit `nq-executor-local@tradeify_select50` runs it dry. Tests: test_trend_strategy (+10), hermes 20/0/0.

## 2026-10-12 — payout_sim: firm rules re-read from the firms' own pages, + Lucid Flex and MFF Rapid EOD

`src/paper/payout_sim.hpp` plans(): Apex split into `apex_eod_50k` / `apex_intraday_50k` ($2K trail, not $2.5K;
payouts need 5 days ≥ $250/$200 and a $52,600 balance), `topstep_50k` payout share 1.0 → 0.45 (≤ 50 % of the balance,
90/10), new `lucid_flex_50k` and `mff_rapid_eod_50k`. Unstated terms are marked ASSUMED in the comments. Result
(ledger P5): on the C1 combo book the daily-payout plans (MFF Rapid, Tradeify Select Daily) pay best; 5-day-cycle
plans pay slowly on ~30 signal days a year. `test_payout_sim` 28/28.

## 2026-10-12 — executor warm-up now rolls sessions, so a restarted hold engine knows the prior day

**Fixed:** the pg-feed warm-up replayed ticks into the strategy, but the session rollover is
driven by the wall clock (`today_date_str()`), so no `reset_session()` happened during the replay.
Hold mode only learns `prev_*` / `prev2_lo_` in `reset_session()`, so a restarted `tradeify_day`
/ `tradeify_combo*` had no prior day until it had run live through a whole session and an 18:00 ET
rollover (two of them for combo3). Every restart, Monday start or crash cost the next signal
silently. Now the warm-up rolls the session whenever a replayed tick's trading date changes
(`src/execution/executor_main.cpp`, pg_feed_loop). The three dry configs warm up 6000 min (back to
Thursday's open from a Monday restart). Verified live: three replayed rollovers, the reset line no
longer says "no prior day yet", and combo3 found Thursday 10-08's wide down day (range 578 pts vs
1.5 × ATR 445) as Friday's signal in the replay. `make hermes-fast` 20/0/0.

## 2026-10-12 — the combination book (ledger C1) runs dry on NQ and ES

Founder: "there must be a strategy or a combination of strategies that make money", then "run everything in the
matrix", then "yes" to forward-testing the result.

### Added
- `hold_combo3` (TrendConfig, hold mode, long only, default off): one unit per daily signal that is on at the prior
  close — weak close (IBS ≤ `combo_ibs` or close below the session-before low) with VIX ≥ `combo_vix_min`; big down
  day (body ≤ −1 ATR); wide down day (range ≥ 1.5 ATR, closed down). Entry at `hold_entry_hhmm` when ≥ 1; the count
  goes to `last_units()` and the executor caps it with `qty_max`. New `prev2_lo_` (the session before the prior one).
  5 tests in `test_trend_strategy`.
- `config/tradeify_combo_config.json` (MNQ, NQ ticks) and `config/tradeify_combo_es_config.json` (MES, ES ticks):
  `dry_run: true`, 09:30 → 15:55, 1–3 units, no stop; units `nq-executor-local@tradeify_combo{,_es}` enabled,
  labels `tradeify_combo_dry` / `tradeify_combo_es_dry`.

### Research (ledger C1, M1–M4)
- C1: the three signals, chosen on 2010–18 only and scored on 2019–26 (NQ + ES stacked, 1 micro per signal, cap 3):
  451 days, $158/day, PF 1.70, 8/8 years, max DD −$6.3k. Payout sim (test 2020–26): Select Flex 50K at 3 MNQ EV
  ≈ $2,200/account, eval pass 45 %, ~59 % blown within 60 days — it pays across several accounts, not one.
- M1–M4 (93 daily variants: 4 market phases, effort vs result, cause & effect, waves): 2 held out of sample, both
  repeat what C1 already trades; adding them by train-only selection lowered the 2019–26 result (PF 1.72 → 1.60).

## 2026-10-11 (late night) — validation pass: stale replay binary, consistency-cap freeze, broker refusal logs

Founder: "validate everything". S1 (day-session weakness long) reproduced from raw `bars_1m` in SQL and by a paper_engine MBO
replay of the fleet ids over Mar–Apr 2025 (ledger S14): prior-day values identical, trades match day for day, P&L within fills.
Two defects surfaced: (1) `build-hist/paper_engine` was built before today's hold filters and silently ignored
`hold_prev_ibs_max`/`hold_weak_any` (traded every day) — rebuilt; the 2,088 `nq_bars` rows it had written for the hold ids
(2021-06…11) were deleted and re-replayed with the current binary (529 rows). (2) The per-strategy `RiskManager` consistency
cap (paper fleet: 100 %, halt persists until a manual clear) froze a paper strategy for the rest of a replay after one day that
out-earned all its prior profit — a hold-mode profile. `consistency_cap_pct <= 0` now means OFF (`risk_manager.hpp`), the
paper fleet sets 0 (`paper_config.hpp`; the live executors keep their 30 % Tradeify cap), `PaperBroker` logs the two formerly
silent entry refusals (halt reason, cooldown), and `TrendStrategy::hold_daily_ok` logs the prior-day hi/lo/close/IBS/ATR it
decided on. Test `consistency_cap_zero_is_off` (test_risk_manager 44/44). All four paper fleets restarted on the fixed
binary with CME closed. Three new intraday ideas measured and closed (S11 NQ/ES pairs, S12 FOMC-day, S13 gap fade).
Hermes 22/22.

## 2026-10-11 (night) — intraday-only search closed; research ledger S1–S10

Founder: prop firms forbid overnight holds, so the weakness × VIX book is research-only. Measured every intraday door with the
data on the box (`docs/intraday_search_2026-10-11.md`, `scripts/sql/research_tests_2026-10-11c.sql`): the day-session leg of
the weakness edge survives (buy 09:30 after a weak close when VIX ≥ 20, sell 15:55: $53/MNQ, PF 1.60, 14/16 years, 33/yr) and
nothing else does — timing/dip/stop mechanics, 5,853 fleet strategies on the regime days, at-open conditions, the last hour,
a weekly-consistency search over 9,295 strategies, crypto hour/session sweeps and a walk-forward order-flow model are all at
or below cost out of sample. Payout cadence of every intraday sleeve on Select Daily 50K: 1–6% of weeks. No code change;
**Correction (P3):** the conviction-stack payout numbers of the evening (P1: 53% of 2-week windows, 28%/yr blown) are invalid —
the export carried one row per unit and `payout_sim` tested each unit's MAE separately; as one position the stack breaches a
$2,000 trail ~12×/yr. Venue sim (P2: FTMO Swing / Phidias Premium) finds no venue where the book pays weekly (FTMO 100k at
minimum size ≈ $700/month). `tradeify_book` keeps running dry for the record; the intraday sleeve runs dry as `nq-executor-local@tradeify_day`
(`config/tradeify_day_config.json` + `.env.tradeify_day`, label `tradeify_day_dry`, tag `WEAK_DAY`, 1 MNQ +1 at VIX ≥ 25, qty_max 2).

## 2026-10-11 — conviction sizing in the executor (the payout-sim book, dry-run)

The weakness×VIX book was simulated as a 1–4 unit stack and the executor could only size from `qty`. Now the strategy asks:
`TrendConfig` gains `stack_wc_units / stack_vix_units / stack_both_units` (+ `stack_wc_ibs` 0.3, `stack_vix_min / stack_vix_rise_min /
stack_vix_pct_min`, OR-gated). In `hold` mode `TrendStrategy::stack_units(dir)` runs right before each entry emit (dip and clock paths):
`1 + wc + vix + both`, logged `[TREND hold] conviction stack: N unit(s) (weak close …, VIX fear …)`, read back via `last_units()` (0 =
not configured). `executor_main` passes it to `OrderManager::set_entry_units()` before `on_signal`; the OM takes it over
`RegimeState::qty_for()`, caps with the new `OrbConfig::qty_max` (0 = off), floors at 1 and consumes it once. The two "fill qty exceeds
expected position size" warnings compare against `max(cfg.qty, position.qty)` so a 4-lot fill on a 4-unit entry is not flagged as
unowned. Tests: `test_order_manager` (`entry_units_from_strategy_capped_by_qty_max`), `test_trend_strategy` (4 / 2 / 2 / 1 / off).
`config/tradeify_book_config.json` now runs the stack (base = any weakness, `qty 1`, `qty_max 4`, strategy tag `WEAK_STACK`), still
`dry_run: true` on `nq-executor-local@tradeify_book`. Hermes 22/22. Paper fleets are untouched — PaperBroker sizes from the fleet's
`qty`, so the stack is live/dry-executor only (the per-unit P&L of the paper twins is what payout_sim stacked).

## 2026-10-11 — "do all" (second batch): firms, crypto, exits, earnings nights

- **Firm comparison in `payout_sim`** (MFF Rapid 50K from its own checkout page; Apex / Topstep from third-party summaries —
  approximations): for the 4-unit book, 250-day accounts, test 2020–26 — Tradeify Select Daily 53 % of 2-week windows,
  1.8 payouts/month, blown 28 %/yr; MFF Rapid 43 %, 1.5/month, blown 53 % (real-time trail, no DLL, daily payouts above a
  $2,100 buffer, min $500); Apex eval the easiest (95 % pass in a median 31 days, $2,500 trail) but payouts need 5
  qualifying days → 19 % of windows; Topstep 100 % blown ($1K DLL + 5 winning days); Growth worse than all. **Tradeify Select
  Daily stays the plan**; Apex is the cheapest eval to pass if an account is only needed as a pass. (Lucid: site blocked,
  third-party only: Flex = no DLL, no funded consistency, 5-day cycles.)
- **Conditional exits**: hold-to-close beats every early take / cut / target / trail on the gated book (research_tests X1).
- **Earnings nights**: +$38 vs +$48 per MNQ — mild, keep trading them (X2).
- **Crypto**: BTC "weak & own-fear" PF 1.46 but fading, TSMOM long bull-era only, ETH weaker, shorts negative — a crypto-prop
  sleeve at most (X3).
- **Multi-account model**: with 92 % pass / 28 %/yr blown / ~$1.6K per account-month, N funded accounts scale income linearly
  and make resets a budgeted cost; cadence per account does not change (same days pay).
- Not done (needs live fills): 18:00 entry execution study; not possible (paid data): options positioning / auction imbalance.

## 2026-10-11 — the switch (founder: "we wanna switch strategies to the ones that will work" → stop ORB now)

- **Live ORB stopped** (`nq-executor-local@tradeify`, +$337 / 30 trades since 09-21; the Growth 25K has ~$90 of room and
  cannot take any strategy). **MTF-Asia dry run disabled** (−$489 / 37). **Live-rota timers disabled** (`live-rota-*.timer`;
  the `sig_*` strategies have no proven edge). The account is idle — Tradeify wants ≥ 1 trade per week to stay active.
- **The book runs as its own dry-run executor instance**: `config/tradeify_book_config.json` (+ `.env.tradeify_book`, pg
  feed), unit `nq-executor-local@tradeify_book`, label `tradeify_book_dry`: any-weakness + VIX gate, buy 18:00, sell 15:55,
  1 MNQ, no orders. Proves the live path (VIX file, calendar, hold filters, EOD) for 20 sessions next to the paper fleet.
  The rsi2 unit arms after 10 RTH closes; the others after 1–2 sessions.
- Still to build before a funded account: conviction sizing in the executor (strategy-requested quantity, so the 4-unit
  stack runs as one instance), and Tradeify's answer on 18:00 entries (parked). Target account: a NEW 50K Select
  (Select Daily); never the 25K.

## 2026-10-11 — VIX regime: the conditioner that changes the size of the edge (founder: "do what we can for now")

### Research (free data: CBOE VIX/VIX3M/VIX9D/VVIX histories, yfinance ETF closes, FOMC dates from federalreserve.gov)
- **Buying weakness at the daily horizon is worth ≈ 0 when VIX < 15 and 3–8× its average when VIX ≥ 20, rose > 10 % in
  5 days, or sits in the top tercile of its year** — monotonic, in every year 2010–2026, NQ and ES (per MNQ, one-session
  18:00 → 15:55 hold: `ibs<0.3` VIX<15 → +$0.4, 20–30 → +$32, >30 → +$81; `rsi2<20 & VIX≥20` 221 trades, +$105, PF 2.09,
  14/16 years, ES PF 1.87; `ANY weakness & (VIX≥18 | rose>10% | pct≥0.66)` 681 trades, +$45, PF 1.51, t 3.4, worst year
  −$257). Backwardation (VIX/VIX3M > 1) and SPY in a drawdown (< 60-day high, below its 20-day mean) say the same thing;
  the unconditional beta hold is NEGATIVE in deep backwardation. Pre-FOMC drift (enter the evening before the decision,
  exit 15:55 on the day): +$41/MNQ, PF 1.55, 12/17 years, 8/year — small; the session AFTER the decision is −$42.
- **Payout simulator, conviction-sized book** (`anyweak` + `anyweak_vixany` + `wc30` + `wc30_vixany` stacked = 1–4 MNQ
  by signal strength and regime), Select Daily 50K, members chosen on 2010–19 and scored on 2020–26, 250-day accounts:
  eval pass 92 % / fail 8 % (median 58 days), **1.8 payouts/month, 53 % of 2-week windows paid, $1,590/month**, blown 28 %
  per year (7 % before the first payout). Flex: 23 % of windows. This is the first construction that meets the founder's
  payout goal in more than half the windows.

### Width test (founder: "there has to be") — 15 futures + 18 ETFs, daily, 2009–2026
- The weakness-long edge is an **equity-index phenomenon only** (NQ, QQQ, IWM, SPY, ES; YM/RTY marginal); commodities,
  rates, FX and grains are negative on it; strength-shorts, time-series momentum and own-volatility gates show nothing after
  costs. A first run produced t 7–9 "short edges" on bonds/grains/silver — a sign bug (cost ADDED on shorts) caught by the
  unconditional-baseline check, plus roll-gap drift in unadjusted continuous futures (ZN −3.4 ATR/yr of close→open gaps).
  So there is no second uncorrelated daily book in price action; the only diversification is NQ + ES (correlated).
  Ledger: `research_tests` M1.

### Stack-size curve (founder: "ignore [the Tradeify email] for now" → sizing), Select Daily, 250-day accounts, test 2020–26
- 50K: 1 unit (any weakness, 1 MNQ) eval pass 41 % / fail 59 %, blown 89 %/yr; +gate unit 79 % / 21 %, blown 56 %; +weak-close
  unit 90 % / 10 %, blown 32 %, 1.6 payouts/month, 47 % of 2-week windows; **4 units 92 % / 8 %, blown 28 %, 1.8/month, 53 %,
  $1,590/month**. Bigger conviction stacks are SAFER here: the eval is a race between +$3,000 and the −$2,000 trail, and the
  extra units fire only on the strongest days, so edge per day outruns the drawdown. 25K accounts do not work for this book
  (the $1,000 trail is too tight even at 1 MNQ: blown 57–100 %). Day-only fallback (2 units on VIX ≥ 20 days, 09:30 → 15:55):
  eval 47 % / 22 %, 1.2 payouts/month, 40 % of windows, blown 36 %, $430/month.

### VIX × intraday (founder: "can we combine vix with an intraday strategy")
- Split by the prior close's VIX: the intraday families go from losing to *less* losing (fleet 2024–26: ORB PF 0.36 → 0.81,
  trend 0.33 → 0.56, mtf ≤ 0.54, lv_conf flat); the 16-year ATR-ORB and a 16-year Keltner(20, 2 ATR) breakout have no
  positive VIX bucket. **Gap-and-go** is the one rule that turns mildly positive under the fear gate (bars 2013–26: +6.8
  pts/trade, PF 1.31, 8/14 years; off the gate PF 0.85); the tick replay's `trend_gap_go_20` is PF 3.2 on VIX ≥ 20 days,
  6/6 years 2021–26. The best intraday use of the regime is the **day-only weakness hold** (09:30 → 15:55 after a weak close,
  VIX ≥ 20): +$50–70/MNQ, PF 1.5–1.8, 11–13/16 years — about two-thirds of the overnight-session form, the fallback if
  Tradeify refuses 18:00 entries. Tick-replay "VIX ≥ 20 winners" like `keltner_ride_20_15m` (PF 2.15, 2021–26) do not
  survive the 16-year bar test: 2022 artefacts.
- Engine: a **generic VIX entry gate for every mode** (`vix_min / vix_rise_min / vix_pct_min / vix_any`, checked in
  `can_enter`; `hold_vix_*` keeps the hold-mode semantics via the same `vix_gate_ok`). Fleet (NQ): `trend_gap_go_{20,20__tr25,40}__{vix20,vixany}`,
  day-only holds `anyweak_day__{vix20,vixany}`, `rsi2_20_day__vix20`, `wc_ibs30_day__vix20` (+ the four `es_` day holds).
  Test: `vix_min on donchian`.

### Added
- `scripts/vix_fetch.sh` (CBOE VIX + VIX3M histories → `data/regime/`, fail-open; cron 16:45 ET weekdays — the crontab is
  not version-controlled, this line is its record; backup `backups/crontab.bak-vix-fetch-20261011`) and
  `src/paper/vix_regime.hpp` (`VixRegime::load/before`: level, VIX3M, 5-day change, trailing-252 percentile; the row for a
  trading day is the last close strictly before it).
- `hold` mode gates: `hold_vix_min`, `hold_vix_rise_min`, `hold_vix_pct_min`, `hold_vix_any` (OR), and `hold_weak_any`
  (the IBS / streak / RSI(2) / fear-body filters combine with OR = "any sign of weakness"); `TrendStrategy::set_vix`.
  paper_main and nq_executor load the regime at start and every rollover (unknown → gated holds stay out, logged).
  `set_event_next_day` is now also fed in the executor. 7 new checks in `test_trend_strategy`.
- **Calendar**: 137 historical FOMC decision dates (2010–2026) loaded into the `calendar` table, so `hold_pre_event` and
  `news_break` event-only variants see them in replays.
- **Fleet** (NQ + ES): `anyweak_h1`, `anyweak_h1__vixany`, `anyweak_h1__vix20`, `wc_ibs30_h1__vixany`,
  `wc_ibs30_h1__notcalm`, `rsi2_20_h1__vix20`, `rsi2_20_h1__vixany`, `fear18_h1__vixrise`, `fomc_drift_h1` — all
  one-session holds (Tradeify-legal pending the 18:00-entry confirmation). Engine replay 09-18..10-09 reproduces the
  research's days (`anyweak` 09-25/10-01/10-05/10-07/10-09, `wc30_notcalm` 10-01/10-05/10-07, every VIX-gated variant out
  in a 14–16 VIX regime). It also showed `hold_pre_event` counting NFP eves (10-01 entry before the 10-02 NFP) — new
  `hold_pre_event_fomc_only` (+ `calendar_fomc_day` in both DB classes, `set_event_next_day(any, fomc)`) keeps
  `fomc_drift_h1` on FOMC decision days only, as researched.

## 2026-10-11 — "do all": cadence research for the payout goal (founder: "is there anything we can explore … do all")

### Simulator (`payout_sim`, 28 checks)
- **Steady-state cadence**: `gap_med / gap_le10_pct / gap_le20_pct / payouts_per_month_after_first` and `win10_{1,2,3}acct_pct`
  — the share of non-overlapping 10-trading-day windows (from the first payout) holding at least one payout, for one
  account and for 2 / 3 accounts started 10 days apart on the same strategy.
- **Contract-aware portfolios**: members × size never exceeds the plan's contract limit (every member can be in a
  position at once).
- **Two-stage evaluation** (`run_eval(…, boost, boost_until)`): 2× size until half the target, 1× after;
  `eval2x_*` columns.

### Findings (lv_conf family, Select Daily 50K, test = later segments of 2022–2026)
- **Cadence ceiling ≈ one payout in every other 2-week window**: `win10` 47–51 % for every candidate that earns
  ≥ $150/month with ≤ 10 % blown (`trend_ema_pb_9_21_5m__lv_conf` 1 NQ 50 %, `trend_ema_pb_20_50_5m__lv_conf` 1 NQ 47 %
  at 1.5 payouts/month). **Staggered accounts do not raise it** (2 and 3 accounts: identical) — the same strategy pays
  on the same profitable days, so the gaps are market gaps, not account gaps. Different strategies per account would be
  needed, and they share the same market days too.
- **Two-stage eval**: helps `ema_pb_20_50` (pass 37 % → 56 % within 120 days, 0 % fail, median 71 days), hurts
  `ema_pb_9_21` (26 % → 10 %). Sizing the whole eval to 3–4 NQ fails 34–53 % — never.
- **Passive entries kill lv_conf**: limit at signal − 1 tick fills 78–85 % of the time, but the unfilled 15–20 % carry more
  than all the profit (market PF 1.43 → passive PF 0.35, −$15k vs +$12k on 4,222 trades). These are momentum entries;
  they must be taken at market. Research item closed.

### Fleet
- `__lv_conf` variants added to every ORB/trend base of the ES fleet (+24, `config/paper_fleet_es.json`, engine
  restarted) and of the overnight grid (+816, `config/night_fleet.json`, 1,764 ids — replay-only via `night-eval.timer`;
  roughly doubles its nightly replay).

## 2026-10-11 — Tradeify's real rules, the Select Daily plan and an evaluation model in the payout simulator (founder: "we wanna pass with the current tradeify rules")

### Rules read from help.tradeify.co (in a real browser — the help centre 403s plain fetches)
- **All positions must be flat by 16:45 ET every day; no holding overnight.** A trading day runs 18:00 → 17:00 ET, so the
  one-session holds (18:00 → 15:55) sit inside a trading day — to be confirmed with Tradeify support before going live —
  while **every multi-session variant (`*_h2`, `*_h3`, `*_xs`, `ds*_xup`, `fear18_*`, `dc20_h5`) is illegal on Tradeify: paper
  research only.** Trailing drawdown recalculates at EOD but is **enforced live against net liquidation** (an open
  position's MAE can breach it). Select evaluation: $1,500 / $3,000 target, $1,000 / $2,000 EOD trailing, no daily loss,
  **40 % consistency, minimum 3 days**, 1 mini on 25K, 4 on 50K, no time limit. Funded Select Flex: 5 winning days
  (≥ $100 / $150), 50 % of profit capped $1,250 / $2,500 (post 2026-09-01), no DLL. **Select Daily: payouts any day once
  the balance is above a buffer ($1,100 / $2,100), 2× the cycle's profit capped $600 / $1,250, minimum $250, DLL
  $500 / $1,000 — no winning-day count.** Every payout after the first needs a positive cycle (all plans).
- `src/paper/payout_sim.hpp`: `Plan` gains `buffer / payout_mult / min_payout` (Select Daily), `max_minis` (the plan's
  contract limit, 10 micros = 1 mini) and the evaluation parameters; new `run_eval()` (target, consistency, min days,
  live breach at the MAE); plans updated to the official numbers, `select_daily_25k/50k` added. `payout_sim_main`:
  sizes 10 MNQ / 2 NQ, sizes over the contract limit skipped, eval pass / fail / median days in the CSV and report.
  `test_payout_sim`: 26 checks.

### What the simulator says (chosen on the past, scored on the future)
- **A payout every two weeks is not reachable with anything in the fleet** under Flex or Growth (5 winning days per
  cycle: ≤ 4 % within 10 days) nor under Select Daily (best ≈ 6 % within 10 days, 9 % within 20).
- **Safest path**: the `__lv_conf` family (an entry that coincides with a price level — keltner, donchian, ema-pullback,
  ORB-10, ONH/ONL bases; PF 1.4–2.2 over 5 replayed years) on **Select Daily 50K at 1–2 NQ**: eval pass 25–37 % within
  120 trading days with 0 % failed (no time limit, so the rest is "not yet"), then $300–600 / month alive, 0 % blown.
  **Steady state after the first payout** (new `gap_*` / `payouts_per_month_after_first` columns): 1.0–1.5 payouts a
  month, median gap 1–6 trading days, 75–93 % of gaps ≤ 10 days — payouts cluster after good stretches, so "about every
  2–3 weeks on average". The front end is the slow part (eval + buffer ≈ 3–4 months). Its 2025-only window reads 3–4×
  better — that is the strong year, not the base rate. Its 2024 level months are not replayed yet (`data/history/priority.txt`
  now puts `nqx 2024-05 … 2025-12` first).
- **Faster, riskier**: the legal one-session hold portfolio (`wc_ibs30_h1 + wc_ibs30_h1_sl15 + wc_ibs20_h1`) at 1 MNQ on
  Select Daily 50K: eval pass 77 % / fail 20 % (median 88 days), then 17 % paid within 20 days, $840 / month, 10 % blown
  before the first payout; at 3 MNQ 47 % paid within 20 days but 41 % blown first.
- Growth: every hold variant ≤ 0 EV; `lv_conf` 8 % paid within 20 days. Flex: ≤ 6 % within 20 days for everything.

## 2026-10-11 — daily-context holds: the sweep that survived, wired into the fleet (founder: "try all and add to fleet")

### Research (`scratch` SQL/pandas on `bars_1m` + `session_stats`, NQ and ES 2010-07..2026-10, entry at the 18:00 reopen
after the signal session, exit at a 15:55 close, cost 2.41 pts/MNQ, one position at a time)
- Seven families, ~70 variants: weak close (IBS), RSI(2), down-day streaks, fear days, post-FOMC/NFP drift and fade,
  NQ/ES 5-day spread reversion, daily Donchian/SMA trend following, unconditional beta. Bar to survive: t ≥ 2.5, PF ≥ 1.2,
  both halves (≤2018 / ≥2019) positive in ATR units, ES t > 1. **21 survive, all long mean reversion after weakness plus one
  trend variant**; every short, every event rule and the spread fail. Strongest: `ibs<0.1 exit-on-strength` 304 trades,
  PF 3.12, 15/17 years, +$47.9k at 1 MNQ, worst year −$406; `ibs<0.1 hold3` PF 2.05 (ES 2.22); `ibs<0.2 exit-on-strength`
  501 trades PF 2.03 worst year −$226; `down_streak≥2 exit-up-close` PF 1.71; `fear hold2/3` PF 1.9; `rsi2<20 hold1`
  PF 1.61; `donchian20 hold5` PF 1.72. The full table is in the session scratchpad (`sweep.csv`) and summarised in TODO N11.
- Intraday, the same day: 69-indicator walk-forward LightGBM on 15m bars 2013–2026 (IC +0.02..0.04 OOS, 3–4× below
  cost; passive limit fills recover almost nothing — PF 1.02 → 1.03), day-type prediction at 09:45 (range IC 0.51 every
  year, ORB follow-through IC 0.17 every year) that no breakout or trend family converts into profit (ATR-scaled ORB loses
  on predicted high-range days, PF 0.8–0.9; the mid-range quintile is a +1–8 pts tilt, 9/14 years), EMA-pullback-in-trend
  structure at ~0 gross on 5m. The intraday search is closed on evidence; the edge in this data is daily.

### Added
- **`hold` mode daily-context filters + multi-session exits** (`src/execution/trend_strategy.hpp`, all off by default):
  `hold_prev_ibs_max` (prior RTH close position in its range), `hold_down_streak` (k lower RTH closes), `hold_rsi2_max`
  (Wilder RSI(2) of RTH closes), `hold_donchian` (prior close beyond the n closes before it), `hold_above_sma` (n-day SMA
  of RTH closes); `hold_days` (sessions to hold, 1 = unchanged), `hold_exit_ibs_min` (exit at the window end of a session
  that closed ≥ x of its range), `hold_exit_up_close` (exit once a session closes above the prior close). The exit is decided
  ONCE per session at the first window-end minute; the engine keeps a 260-deep RTH close history and counts sessions held
  across the 18:00 reset. 16 new checks in `test_trend_strategy`.
- **Paper only beyond one session**: `nq_executor` refuses a `hold` config with `hold_days > 1` or `hold_exit_*`
  (`--check-config` fails), and `strategy_leaderboard()` marks such ids not `live_runnable`. Multi-session variants switch
  the paper broker's own EOD off (`eod_flatten_hour 24`) — the strategy owns the exit.
- **18 NQ + 18 ES paper strategies** (`wc_ibs{10,20,30}_{h1,h3,xs}`, `wc_ibs10_h2`, `ds{2,3}_xup`, `fear18_{h2,h3,xs}`,
  `rsi2_20_h1`, `rsi2_20_sma50_xr`, `dc20_h5`, ES twins `es_*`), labels `tradeify` / `es`. Golden re-frozen (0 added: they
  enter at 18:00, outside the golden window). Engine replay over 2026-09-18..10-09 (label `wc_check`, log only — the ids
  were registered afterwards) reproduces the research's signal days exactly: IBS<0.1 → 10-01; IBS<0.2 → 10-01, 10-07;
  IBS<0.3 → 10-01, 10-05, 10-07; streak≥2 → 09-25, 10-09; no fear day; and the exits behave (h2 out after 2 sessions, h3
  after 3, `_xs` out the same session it closes ≥ 0.6 of its range, `ds2_xup` out on the first up close).
  One deviation found and fixed: `hold_rsi2_max` fired on 09-29 from a 5-close history — the filter now needs 10 RTH
  closes (α ½ has converged by then). Warm-up note: the close history only starts when the engine starts, so `rsi2_*`
  needs 10 sessions, `dc20_h5` 21 and `rsi2_20_sma50_xr` 50 before they can fire; the one-session filters fire from day 2.

## 2026-10-11 — fear-day hold filters + forward test of the one edge that survived

### Added
- **`hold` mode fear-day filters** (`src/execution/trend_strategy.hpp`, all off by default, in prior-day ATR14 units):
  `hold_prev_body_max` (prior RTH close − open ≤ value), `hold_prev_range_min`, `hold_prev_down`, and a dip entry
  `hold_dip_atr` / `hold_dip_until` (first bar from the entry time to the cutoff whose low reaches open − k × ATR).
  The engine now keeps the prior RTH open (`prev_open_`). Tests: 6 new checks in `test_trend_strategy`.
- **14 paper strategies** forward-testing it: `fear_bigdown_{open,dip25,dip50,open__sl1atr}` and
  `fear_bigrangedn_{open,dip25,dip50}` in `config/paper_fleet.json` (label `tradeify`), the same with `es_` in
  `config/paper_fleet_es.json` (label `es`). Research basis: `research_tests` R9/R10 — buying after a ≥ 1 ATR down
  day (or a ≥ 1.5 ATR wide down day) held on NQ and ES in both 2010–18 and 2019–26. About 15–20 signals a year.
  Engine replay over 2026-09-18..10-09 (label `fear_bf`) matches the research's signal days.

### Research (no code): what did not hold
- Weekly volume profile value-area edges with/without absorption (YouTube order-flow method), late-day reversals,
  intraday "drop from the high" buys, the confluence trend pullback (EMA/VWAP stack, impulse, pullback, trigger),
  and a walk-forward logistic / gradient-boosting model over 14 daily features — all logged in `research_tests`
  (R8, R10–R12) with numbers.

## 2026-10-11 — payout simulator, and three corrections to the history research

### Added
- payout_sim: daily risk rules (`payout::Rules`), train/test split (rules chosen on the first 60% of days), EV per account
  with a reset cost, greedy portfolios; regime `trend_b` (close vs 50-session average, `session_trend`) in `hist_trades_regime`.
- `build/walk_forward` + `scripts/walk_forward.sh` (`src/paper/walk_forward.hpp`, `tests/paper/test_walk_forward.cpp`): walk-forward parameter
  selection per strategy family × session window (asia, london, ny_open, ny_mid, ny_pm) with 3 / 6 / 12-month training,
  against blind and hindsight. Output `data/walk_forward/`.
- `build/payout_sim` + `scripts/payout_sim.sh` (`src/paper/payout_sim.hpp`, `tests/paper/test_payout_sim.cpp`, 13 checks): every
  history strategy, alone and per regime known at the open, through Tradeify Select Flex / Growth 25K / 50K rules at 1/2/3/5 MNQ
  and 1/2 NQ — payout within 10 / 20 trading days, blown before a payout, $ per month. Breaches tested at each trade's MAE;
  Growth trails intraday incl. open profit (MFE first, the conservative order); soft daily loss cuts the day. Output `data/payout/`.
- `scripts/sql/history_done.sql` + `scripts/history_done_sync.sh`: table `history_done` (mirror of the queue's done markers),
  views `hist_trades` (finished months only) and `hist_trades_regime` (+ prop trading day and the regime known at entry).
- `data/history/priority.txt`: `history_queue.sh` reads it first every loop (reorder without a restart). Now: 3 bars-vs-ticks
  checks, then NQ 1m bars 2023-02 → 2010-07 interleaved with `nqx` (level variants) on the finished MBO months.

### Fixed
- **Bar replay filled stops a bar's range past the stop**: `--dbn-bars` turned each 1m bar into 4 prints (O, L/H, H/L, C), so a
  stop between two of them filled at the next one. First bars-vs-ticks check (NQ 2026-01): bar stops −20.4 pts vs −11.2 on
  ticks, breakevens −6.2 vs +0.2, only 56 of 4,479 strategies matched. `hist::bar_path` now walks every 0.25 between the four
  points (≤ 40 prints per leg). `scripts/bars_vs_ticks.sh` + table `history_bar_reliability` decide which strategies' 2010–2023
  bar results walk_forward.sh / payout_sim.sh may use.
- **Half-replayed months were counted as complete** (`history_report.sh` read `paper_trades`): 5 running months entered the
  rankings. It now reads `hist_trades`. `beta_day` fell from +$6,316 to +$1,761.
- **Units: the paper fleet trades MNQ** (`point_value` 2). Every "per contract" history figure is per MNQ; the report says so,
  and the simulator's NQ sizes are 10× gross (its first version labelled MNQ results as NQ).
- **Regime look-ahead**: a 03:20 London trade was tagged with that day's 09:30 gap. `hist_trades_regime` uses the latest
  session whose open (gap) / close (day type) is before the entry; `tcf5_ldn · gap_big` disappears with it.

## 2026-10-11 — price levels in the paper fleet: 1,728 level variants

Founder: "lets implement levels into our strategies" — every level family, every use ("try them all").

- **`src/paper/paper_levels.hpp` LevelState**: one per paper_engine (host-owned like RegimeState), built from
  1-minute bars — seeded from the 45 days of `bars_1m` before the start, then fed every tick (a minute folds in
  when the next starts; a re-fed minute counts once). Families: prior RTH high/low/close + today's open (`day`),
  overnight high/low (`on`), opening range 5/15/30 (`or`), RTH VWAP ±1/2σ + prior closing VWAP (`vwap`), prior
  day POC/VAH/VAL (`vp`), naked POCs (`npoc`), prior week/month high/low (`wk`, `mo`), round numbers scaled to
  price (`round`: NQ 50, BTC 500). The RTH session closes into "prior day" at 16:00 ET, so overnight
  strategies see today's session as the prior day.
- **PaperBroker uses** (OrbConfig `lv_*`, distances × ATR — session_stats ATR14, else the mean RTH range the
  LevelState has seen, so the first days after a data gap still have one): `lv_room_atr` gate (next level
  ahead too close → `lv_room`), `lv_near_atr` gate (no level close → `lv_far`), `lv_target` (resting limit at
  the next level ≥ `lv_tgt_min_atr`·ATR ahead → exit `level_target`), `lv_stop` (stop beyond the nearest level
  behind, + buffer; only ever TIGHTENS `sl_points`). `lv_set` picks the families.
- **Calibration** (scratch tool over NQ 2025-10…2026-02 1m bars): with all families a level sits 0.031 ATR
  ahead at the median, so the gates use the key levels (day,on,vp,npoc,wk,mo): room p25 0.051, nearest p25
  0.026 ATR. Overlays (`scripts/fleet_add_variants.sh`, `ONLY=lv_`): `__lv_room` (0.05, key), `__lv_conf`
  (0.025, key), `__lv_tgt` (0.1, all), `__lv_stop` (min 0.01 + buf 0.005, all) on the 61 ORB + 371 trend
  bases. Golden day: lv_room skips ~30 % of entries, lv_conf ~75 %, lv_stop changes 48/901 trades.
- **Paper only**: `nq_executor` refuses a config with lv_* keys; `strategy_leaderboard()` marks `lv_*`
  overlays not live_runnable. History: the lv variants ride with `nqx` over every NQ month (the `nq` job
  replays the main fleet minus them, per-month config files so concurrent jobs never share one).
- Golden re-frozen: 0 removed rows, +2,993 rows, all `__lv_*`. Tests: 7 new (test_paper_broker 49/49).
  `make hermes` 20/20. Not yet: MTF (bracket broker) bases, the crypto mirrors, a live implementation.
- **A1 profiling** (gprof, `build-prof/`): replays are CPU-bound (262 s CPU / 270 s wall, ~0 system time —
  not Postgres). MBO day: 96 % per-tick (TrendStrategy::on_tick 41 %, PaperBroker::on_tick 25 %, dispatch
  20 %, ORB 10 %); ~half of all CPU sits in libc — every broker and trend strategy converts each tick to ET
  with `gmtime_r` (~185 M calls a bar-week) and compares mode/session strings per tick. → A2/A3.

## 2026-10-11 — history on all the data: night grid + winners on MBO, NQ back to 2010 from 1m bars

Founder: "we need to trade on all the data we have", then "find the best strategies".

- **Bar feed** `src/history/bar_feed.hpp`, `paper_engine --dbn-bars FILE…`: the years with only 1-minute
  bars (NQ 2010-07 … 2023-02) become 4 synthetic prints per bar — open, low/high (low first when the bar
  closed up), close; volume split over the prints, aggressor = print ≥ previous. An approximation: a stop
  and a target inside one bar resolve by that path. Label `nq_bars`, never mixed with tick history.
  `test_dbn` gains the path, sizes, window and roll-overlap cases (101 checks). Smoke week 2015-03:
  33,287 trades, 3,474 strategies, 2 min.
- **history_month.sh**: market `nqx` (night_fleet + staged winners/newmodes, 1,745 ids, merged into
  `data/history/configs/nq_extra.json`, label nq_hist) and `nqbars` (binary `build-hist/`). `nq` and `nqx`
  share a label, so each now deletes only its own ids before a replay (a redo of one never wipes the other).
- **history_queue.sh**: jobs `nqx` × every NQ month and `nqbars` 2023-02 … 2010-07; 6 slots while CME is
  closed (Fri 17:00 → Sun 18:00 ET, `--parallel-closed`), 2 otherwise. Fixed a race: a job just launched
  had not spawned its engine yet, so two slots filled 5 s apart and 3 replays ran on `--parallel 2`.
- **First ranking** (9 complete MBO months, 3,933 strategies ≥ 60 trades): 0 pass the robust gate
  (≥75 % months positive, PF ≥ 1.3, both halves positive); 41 are net positive; ~85 % lose before costs.
  Only 15-minute trend strategies are positive in both halves (`keltner_ride_20_15m__inv`,
  `roc_20_15m__inv`, `trend_supertrend_10_2_15m*`, `trend_gap_go_20`). `beta_on*` tops the raw ranking
  on 2025's overnight drift and loses all of 2026 — not an edge.
- `TODO.md`: the research pipeline (speed → correctness → walk-forward scoring → more strategies).

## 2026-10-10 — tick fan-out: every trade and quote to the dashboard in under a millisecond

Founder: "has to be tick", then "100–400 ms is too slow", then "do the same for NQ". New shared header
`src/tick_fanout.hpp` is a TCP server bound to 127.0.0.1 only. Each client gets one JSON line per trade
(`k:"t"`), quote (`k:"q"`) and closed mbo_1m minute (`k:"m"`). Each line carries a counter `n`, so a
consumer can see a dropped line.

- **crypto_collector**: every aggTrade, every bookTicker (not the 100 ms DB throttle) and every mbo_1m
  minute goes to port 8197 (`CRYPTO_FANOUT_PORT` or `--fanout-port`; 0 turns it off). The summary line
  gains `fanout clients= lines= dropped=`.
- **rithmic_engine (tick collector)**: every accepted trade and BBO goes to port 8198
  (`RITHMIC_FANOUT_PORT`). The 60 s status line gains `fanout … clients= lines= dropped=`. The trade `seq`
  copies db.cpp's rule (rank among identical (symbol, ts, price, size) rows).

The feed never waits on the fan-out:
- `publish()` does nothing when no client is connected.
- Otherwise it `try_lock`s a queue that only the fan-out uses and wakes the fan-out thread through a
  non-blocking pipe. If the lock is busy or the queue is full, the line is dropped and counted.
- A client more than 8 MB behind is disconnected. Only that client loses anything.
- The DB write path, batching and rows did not change.
- The Rithmic fan-out thread never logs, so it shares no lock with the Logger either.

The dashboard's `/ws/market` (bot `ui/routers/market_stream.py`) relays these lines to /live. It reads
Postgres too: once a second to pick up anything the fan-out dropped, and every 100 ms when the fan-out
is down. Tests: 7 new cases in `tests/crypto/test_crypto_collector.cpp`, covering line format, queue and
buffer caps, Rithmic seq rank, in-order delivery over loopback, and a slow client being dropped while
`publish` returns at once.

Measured on BTCUSDT over 60 s:
- Binance trade time to event time: ~150 ms. This happens inside Binance (aggTrade aggregates).
- Event time to the collector receiving it: ~124 ms. This is network and Binance push.
- Collector to fan-out client: 0.1 ms.
- Fan-out to browser socket: 0.3 ms p50, 0.5 ms p95.
- Trade count over the WS matched `ticks` exactly.

The NQ path was checked with unit tests and a fake fan-out only. CME is closed until Sun 18:00 ET.

## 2026-10-10 — NQ history from the owned Databento data: bars since 2010, MBO replays, order flow

Founder: "add all the mbo NQ data we have into the chart and strategies page", then "adjust all strategies on
the mbo data of 3 years and current data … for crypto we do the same". The data (Databento GLBX.MDP3, DBN v1
+ zstd) stays read-only in `/home/theone/Desktop/bot/data/raw`.

- **Decoder.** `src/history/dbn.hpp` is a header-only, streaming DBN reader (v1–v3 metadata, MBO, trades,
  OHLCV). Records are walked by their own length byte. `tests/history/test_dbn.cpp` uses synthetic v1/v2 buffers,
  plain and zstd, and checks the first bar of a real file. Spot checks matched the `databento` Python package
  record for record (MBO, trades, OHLCV, ES).
- **Bars.** `dbn_tool bars` loaded `bars_1m` NQ 5,192,922 and ES 5,438,283 rows, both back to 2010-07, with
  `ON CONFLICT DO NOTHING` (the collector's rows from 2026-09-19 win). Hours rebuilt from those bars equal the
  `ohlcv-1h` file exactly. `buy_volume` and `ticks` are 0 where only OHLCV exists. `dbn_tool mbo-1m` fills them in
  for MBO months. `session_stats` now covers 3,970 NQ and 3,993 ES sessions. Its baselines look back at most 30
  days (ATR), 45 days (volume) and 10 days (prior close), so the first collector day after the 2026-03-20 …
  09-18 gap starts fresh, as before. `PaperDb::session_atr14_before` has the same 10-day bound. Golden replay and
  hermes are unchanged.
- **MBO replay.** `paper_engine --dbn-mbo FILE…` reads MBO directly; nothing goes into `ticks`. Trades come from
  `T` records, with the aggressor taken from the side field (B = buy, at the ask: 127k of 144k prints at the
  touch, the rest sweeps through it, 3 on the wrong side). Top of book is rebuilt per instrument (add, cancel,
  modify, clear; zero unknown order ids over a month). At most one quote goes out per trade or per idle second,
  and only at event ends, so the quote rate is about one per trade (the raw top changes about 14 times per
  trade). A book waits for its snapshot, and the continuous-contract roll switches books. Check on 2026-02-24
  RTH: 400 one-minute bars rebuilt from the replay ticks against the OHLCV file, 396 identical and 4 off by one
  1-lot print at a minute edge, total volume equal. Daily trade counts, volume, high and low for 2026-02 equal
  the Databento trades file. `paper_engine --binance-agg FILE…` replays Binance aggTrades zips with the same row
  semantics as `crypto_backfill.sh` (no quotes).
- **Order flow.** `mbo_1m` (venue `GLBX`, symbol `NQ`, the crypto collector's table and columns) and `book_1m`
  are filled per minute, about 60 s per month.
- **Jobs.** `scripts/history_month.sh {nq|btc|eth} YYYY-MM` runs one idempotent month. NQ months use MBO
  through 2026-03 and the collector's Postgres ticks from 2026-09, under label `nq_hist`; crypto uses
  `crypto_hist`. `scripts/nq_history_replay.sh FROM TO` loops over months. `scripts/binance_history_download.sh`
  downloads data and verifies each zip against Binance's CHECKSUM. It stops if free space would drop below 40 GB.
  `scripts/history_queue.sh run` runs at most 2 replays and SIGSTOPs them in weekday RTH and in Asia. It writes
  `data/history/queue_status.json`. `scripts/history_report.sh` writes `data/history/report.md`: ranking, every
  year, overlay study and the walk-forward `adjust` proposal. Nothing changes a config.
- **Crypto cost model (coordinator audit).** The fixed `commission_rt` ($8.28 BTC) and `slippage_ticks` (41)
  were set at today's price, so 2020 history would have paid fees 3–16× too high. `PaperBroker` and
  `PaperBracketBroker` gain optional relative costs, set from the fleet keys `commission_pct` (round trip, as a
  fraction of notional, half per fill at its price) and `slippage_bps`. Both default to 0, which keeps
  `commission_rt` / `slippage_ticks`; NQ and the golden replay are unchanged (test `relative_costs_pct_and_bps`).
  `crypto_fleet.sh build` now emits `commission_pct` 0.001, `slippage_bps` (BTC 0.49, ETH 0.60), `knob_ref_price`
  and `knob_ratio`. Ids and params are unchanged and re-registered. `crypto_fleet.sh month-config CODE YYYY-MM`
  rescales the point knobs to a month's mean close, so history replays keep them constant in % of price. The
  forward units `paper-engine-local-crypto-{btc,eth}` were restarted on the regenerated configs and the new
  binary.
- **Caveats.** Each month replays cold. NQ.c.0 stays on the expiring contract until the roll Sunday, so about a
  week per quarter is thin (2023-03-16: 97k prints against about 440k on a normal day). There is no NQ data
  2026-03-04 … 03-05 or 2026-03-20 … 09-18.

## 2026-10-10 — every strategy replayed on crypto (BTC and ETH perpetuals)

Founder: "test all strategies for crypto", with history plus MBO going forward. `scripts/crypto_backfill.sh`
loads Binance USDⓈ-M daily aggTrades from data.binance.vision (free, no key) into `ticks` in the collector's
row format, source `binance_hist`. It is idempotent per symbol and UTC day and refuses while CME is open,
because a bulk COPY competes with the NQ collector's writer. Loaded: 2026-09-21..10-09, BTCUSDT and ETHUSDT,
38 coin-days, about 0.4 GB each. `BARS_ONLY=1` loads 1-minute klines straight into `bars_1m` (about 60 KB a
day). That was done for 08-25..09-20 so `session_stats` has an ATR14 from the first replayed day. Binance
stopped publishing futures bookTicker files in 2024, so replayed days have no quotes and book-gated variants
are judged on the forward feed only.

`scripts/crypto_fleet.sh build` mirrors all 4,845 `config/paper_fleet.json` strategies to
`config/paper_fleet_crypto_{btc,eth}.json` (ids `btc_*`/`eth_*`, label `crypto`). One contract is 0.1 coin.
Point knobs are scaled by the coin's mean 09:30–16:00 ET range ratio to NQ over shared sessions (BTC 5.45,
ETH 0.20) and snapped to the tick, as `fleet_expand.sh markets` does. Costs: 0.10 % of notional round trip
(Binance taker) and NQ's 0.75-pt slippage scaled by the same ratio. `register` / `replay FROM TO` (label
`crypto_hist`, refuses in weekday RTH and Asia) / `report` (writes `data/crypto/report.md`, gross and net).

## 2026-10-10 — the live executor leaked one Postgres connection per broker reconnect

Rithmic was down for the weekend, and `nq-executor-local@tradeify` retried the order plant about 110 times.
Each session opened an audit-log connection, but only the normal end of a session closed it. A failed
ORDER_PLANT connect leaves the session early (`co_return`), so every cycle leaked one. After 13 hours it held
88 connections, Postgres refused new connections to every process on the box (`remaining connection slots are
reserved`), and `make hermes` failed its database steps. An RAII guard in the session now closes it on every
exit path. The unit was restarted flat on the fixed binary at 05:30 ET with the founder's OK: box-wide
connections went from 99 to 8 and stay flat across reconnects. `make hermes` 18/18.

## 2026-10-10 — crypto_collector: Binance futures ticks/bbo and Bitstamp market-by-order

New standalone binary `crypto_collector` (`src/crypto/`), so crypto strategies can be tested on history and
forward. It streams Binance USDⓈ-M futures BTCUSDT/ETHUSDT trades into `ticks` and top of book into `bbo`
(exchange `BINANCE`, source `binance_fut`) in the NQ collector's row format: size in 0.001 lots, side `B`/`A`,
`seq` = aggregate trade id % 2e9 so trades in one millisecond keep exchange order. The parent backfill
(`binance_hist`) uses the same rules. Book quotes are thinned to the last one per symbol per 100 ms.
Binance has split its websocket routes: `aggTrade` is only served on `/market`, `bookTicker` on `/public`.
A single unrouted `/stream` URL gets quotes and no trades, so the collector opens two sockets.

It also records Bitstamp's BTC/ETH market-by-order stream (`live_orders_*`). Every message, and every REST
snapshot, is kept forever in `data/mbo/bitstamp/<pair>/<UTC date>.jsonl.zst`. An in-memory order book per
pair writes one `mbo_1m` row a minute (`migrations/20261010_mbo_1m.sql` documents each column). Bitstamp has
no sequence numbers, so resync is by time: after a REST snapshot, events at or before its microtimestamp are
skipped, and the book is re-snapshotted every 30 minutes.

The collector uses one Postgres connection with asynchronous commit and batched inserts. Its queue is bounded
and drops its own rows, so it cannot hold up the NQ collector's writer. It reconnects to Postgres and to each
websocket by itself. Unit file `deploy/crypto-collector-local.service` (not installed yet). Tests:
`test_crypto_collector` (11 cases, in `make hermes`).

## 2026-10-10 — paper ORB: a refused entry no longer locks the variant out for the day

The 10-09 entry below said the paper engine's release "behaves the same way". That was true for trend runners
only. When the paper broker refused an ORB signal (book / liquidity / regime gate, cooldown, cap), the ORB
strategy stayed "in position" with nothing filled. Nothing released it, so that variant sat out the rest of
the session. The release is now one helper, `paper::release_refused_entry()` (`paper_broker.hpp`), used for
both engines. ORB gets its trade count re-seeded one lower, as the executor's `settle_strategy()` does live;
trend gives the trade back itself. Test: `test_paper_broker` `orb_refused_entry_released_and_not_counted`
(fails without the re-seed).

`make hermes` never rebuilt `paper_engine`, so the 10-09 golden was frozen with the pre-fix binary. The golden
replay was testing a stale engine. `scripts/hermes.sh` now builds `paper_engine` too. Re-frozen golden:
4182 → 4555 trades, 0 removed: 132 ORB variants (today's fix) + 78 trend variants (the 10-09 trend fix,
captured for the first time). `make hermes` 18/18.

## 2026-10-09 — a refused entry no longer uses up max_daily_trades

Every engine counted a trade when it emitted the signal, and nothing gave the trade back when the
executor refused the entry before any order went out (book/liquidity/regime gate, chase, feed lag, risk).
So London early's 02:24 ET gate-blocked SHORT used 1 of its 2 trades, and the +16.5-pt 02:36 ET long was
refused at "2/2". NY RSI-2 at 11:45 and 12:00 ET (both `regime_eff_low`) was counted the same way.
Now a `not_executed:` release gives the trade back:
- `TrendStrategy::notify_trade_filled` and `MtfScalperStrategy::notify_trade_filled` do it themselves, only
  while the engine still holds the leg, so a second release cannot undercount.
- ORB (`orb_strategy.hpp`, no-touch) has its count re-seeded by the executor's `settle_strategy()`.

A release that follows an EXIT signal while the order manager is flat is now tagged `released:exit:…`, not
`not_executed:`. That keeps a trade that really happened from being given back. The paper engine's
`not_executed:entry_refused` release now behaves the same way for trend runners (paper ORB: fixed 2026-10-10, above). That added one trade to the golden day
(`sig_orb_5_15_10` LONG 09:35, +32.25 pts), which is re-frozen. Tests: `test_trend_strategy` "cap:" and
"release:" blocks, and `test_mtf_scalper` `not_executed_release_gives_trade_back`. `make hermes` 18/18.
The live unit was restarted flat at 16:28 ET.

## 2026-10-09 — live ORB on 2 MNQ

Founder: "2 MNQ for orb". `config/tradeify_config.json` qty 1 → 2 (one 15-pt stop = $63.64 against the
$187.18 trailing-drawdown room); validated with `--check-config`, the ORB unit restarted flat at 06:06 ET
(`[BROKER] exchange_net=0`, room 187.18, no `[BROKER-ROOM]` refusal). 1-MNQ copy in
`config/archived/live_history/tradeify_config.pre-mnq2-20261009-0606.json`. ORB is a fixed size; only the rota
windows size themselves from the room.

## 2026-10-09 — live rota: size each window from the drawdown room (1 NQ when it fits, else MNQ)

Founder: "check if we can do 1 NQ contract, if not do as many MNQ", with risk per trade = half the room.
`scripts/live_rota.sh` reads the newest `[BROKER-HWM]` room from either live instance's log and sizes the
window's strategy so one full stop (`sl_points` × $/pt × qty + `commission_rt`) fits in 0.5 × room: 1 NQ when it
does, otherwise the most MNQ that fit (max 10, min 1); no room reading → 1 MNQ. The generated config gets
`symbol`/`trade_contract`/`point_value`/`qty` accordingly and the Telegram hand-off line names the size. At the
2026-10-09 room ($187.18) no NQ stop fits (London early 10 pts = $201.82); sizes: London early 4 MNQ, band fade
3, VWAP / RSI-2 / breakout 2. The executor's own guard still refuses an entry whose stop exceeds the whole room.
The ORB instance stays 1 MNQ (`config/tradeify_config.json`).

## 2026-10-09 — live rota: 3 trades a day, matching the paper twins

`scripts/live_rota.sh` fell back to `max_daily_trades` 2 when a `sig_*` strategy sets none, while the paper
engine's default is 3, so the replays that picked each strategy assumed more trades than live allowed. The
fallback is now 3 (still capped at 3); strategies that set their own value keep it (`sig_ny_keltner_btp` and
`sig_ny_rsi2_btp` stay at 2). Found on 2026-10-09: London early missed a +16.5-pt paper long at 02:36 ET
because a SHORT the liquidity gate blocked at 02:24 had used up one of its 2 trades. That counting bug (a
refused signal still counts as a trade) was fixed separately the same evening, in the next entry up.

## 2026-10-09 — live rota: London windows handed back early (octal times)

`scripts/live_rota.sh` passes zero-padded HHMM times to `strategy_handoff.sh`, and bash `(( ))` read them
as octal. London early's hand-back time `0503` became 323, so the account went back to ORB at 03:23 ET
instead of 05:03. London late's `0918` is not valid octal, so that wait loop would error out and hand the
account straight back after the switch. `strategy_handoff.sh` now converts all three times with `10#`.
NY and Asia were unaffected: their times have no leading zero. After the fix the London early window was
re-armed at 03:47 ET (`systemctl --user start live-rota@ldn_e`).

## 2026-10-08 — manual signals on every session, with trail and exit alerts

Founder: "go on all sessions and wait for a signal for me to execute 1 contract … the most WR strategies
with the less drawdown … we will also trail and signal for me to exit."

- **Publisher generalised** (`src/paper/signal_publish.hpp`, `paper_main.cpp`): any trend-engine mode with
  `"publish_signals": true` publishes (was trend_confirm only; non-tcf states carry `"mode":"other"` and stage
  `watching`). The manual stop = the broker's working stop (initial, break-even, trail ratchet), tightened by
  trend_confirm's own trail. Telegram now sends, besides the entry (now "1 contract · 1R = $ NQ / $ MNQ"):
  `🔒 MOVE STOP` when the stop tightens by ≥ max(2 pts, ¼R) (and `live_signals.stop` follows it —
  `PaperDb::update_live_signal_stop`), `🟡 EXIT NOW — CLOSE` on a strategy / target / window exit, and
  `⚪ STOPPED OUT` on a stop, break-even or trail exit. Test: `signal_publisher_trail_and_exit_alerts`.
- **Signal set** (`config/paper_fleet.json`) — founder: "ORB, momentum / trend and a mean reverse strategy
  whenever the regime and conditions match", lowest drawdown "so we can pass the accounts", tight trail.
  Published as `sig_*` copies (the forward-test originals keep their settings and history):
  `sig_orb_5_15_10` (copy of the live ORB: 5-min range, 15-pt stop, 10-pt trail, 3 trades, entries to 10:30 ET),
  `sig_ny_trend_vwap_rgx` (`trend_vwap_5m__rg_expand` — only on expanding days: 23 trades / 8 sessions, 4 % losers,
  +$1,328, worst day +$5), `sig_ny_rsi2_btp` (`mr_rsi2_15m__btp`: 21 / 11, 33 % won ≥2 pts, 0 losers) and
  `sig_ny_keltner_btp` (`keltner_ride_20_15m__btp`: 17 / 10, 53 % won, 0 losers) — 09-21..10-07, backfill
  replay before 09-29, forward after — plus `sig_tky_band_fade_5m` (Asia 20:00–22:00) and
  `sig_ldn_donchian_55_5m` (London 07:00–09:15, `nt_ldl_trend_donchian_55_5m_s_g0`: 22 / 8, 0 losers). Regime
  gating did NOT help mean reversion (range/fade-gated copies: 2–10 trades, one losing) and regime-gated ORB
  copies only scratched, so neither is used. The tcf5_* set stopped publishing (max DD $2.6–7.4k at 1 NQ).
  **The low-loss records are mostly break-even scratches (median trade ~36 s)** — the stop moves to entry +1
  at +3 pts automatically, so the entry alert carries the BRACKET to set on the platform.
- **ORB engine publishes** (`SignalPublisher::on_tick_orb`, test `signal_publisher_orb_engine`).
- **Paper entry cutoff is minute-granular** (`last_entry_min` parsed by the fleet config; the paper broker's
  window used the hour only and would have stopped the ORB copy at 10:00). No existing strategy set the key.
  Test `entry_window_minute_cutoff`; parity test still passes.
- **Tight trail, decided by replay** (`config/ttrail_fleet.json`, 66 variants, label `ttrail`): every sig_*
  strategy × trail_step {2,3,4,6, current} × trail_delay_secs {0,300} + exact control. The evening deploy
  applies per strategy the variant with the highest share of trades won by ≥2 pts among those with net > 0,
  max drawdown ≤ the control's and ≥80 % of its trades (else keeps the current trail) and Telegrams the result.
- **Signals are for 1 MNQ** (founder, 10:10 ET: "switch the signals to MNQ" — the account has ~$300 of drawdown
  room, below one 18–20-pt NQ stop). Telegram entry / move-stop / exit texts take the instrument and $/pt from the
  fleet config (`OrbConfig::symbol` / `point_value`, MNQ / $2): "🟢 LONG / BUY MNQ … 1R 18.00 pts = $36 on 1 MNQ".
  Levels still come from the NQ feed (same index price). Tests assert the MNQ text.
- **Running today** (founder: "run these live"): the six sig_* strategies publish from a separate paper engine
  (`config/sig_live_fleet.json`, label `sig_live`, transient unit `paper-signals-live`, build-exp binary) — the
  main fleet was not restarted mid-session. The evening deploy stops it right before the main engine restarts.
- **Set revised 10:20 ET** (founder: "highest winning strategy with less drawdown … all sessions every day"):
  the paper ORB copy stopped publishing — on 09-21..10-07 it made PF 0.81 / −$23 on MNQ while the LIVE ORB made
  +173.9 pts with a worst trade of −2.25 (paper ORB does not reproduce live; investigate after the close).
  Added `sig_ldn_early_ema_pb_1m` (London 02:00–05:00, copy of `nt_ldn_trend_ema_pb_9_21_1m_s_g1`: 13 trades /
  5 sessions, PF 2.5, DD $25 on MNQ — thin). Coverage: Asia 20–22, London 02–05 and 07–09:15, NY RTH; no
  research yet for 18–20, 22–02 and 05–07 ET.
- **Live executor trade alerts** (`scripts/live_trade_alerts.sh`, user unit `live-trade-alerts`, enabled): the
  executor sends only incident alerts, so a read-only watcher turns its order stream into the same Telegram
  format — entry (fill on the `entry` order) with the account's BRACKET, each material `stop_loss` re-placement
  (break-even, trail), and the exit from the completed `live_trades` row (the executor writes it only at the
  close). Replayed today's three ORB trades in `--dry` mode before enabling. Starts at the newest rows.
- **Missing-window research** (founder: "add research for the missing windows tonight"): `config/gap_fleet.json`
  (1,700 `gw_*` variants, label `gap`) = the night grid's Tokyo template (224 trend/momentum/bounce bases, 44 mtf
  scalpers, 72 session ORBs, × stop sets × liquidity gate) moved to ue 16:00–16:55, ae 18:00–20:00, al1
  22:00–23:59, al2 00:00–02:00 and lm 05:00–07:00 ET (al split at midnight so no window wraps). `scripts/gap_eval.sh`
  runs `scripts/night_eval.sh` with NIGHT_CFG/NIGHT_LABEL/NIGHT_OUT (new env overrides, defaults unchanged) and
  Telegrams the lowest-drawdown strategy per window that clears ≥10 trades / ≥5 sessions / PF ≥1.5 / net >0 on
  1 MNQ. Nothing is added to the signals automatically.
- **Trade timeline** — founder: "fully show the entry, exit, full status of the trade alongside signals and
  exit". `live_signals.events` (JSONB, added by the schema list): `entry`, `breakeven`, `trail` / `stop`
  moves and `exit` (price, stop after the event, points, reason), appended by the publisher at the same
  moments as the Telegram alerts (`PaperDb::append_live_signal_event`). The dashboard shows it as a
  status strip (phase initial stop / break-even / trailing, now, open pts and $ NQ/MNQ, R, locked pts,
  best) on the Signals banner, the strategy card and under the Chart badge, plus BE / trail markers on the
  chart and a timeline column in the Signals history.
- Takes effect at the 16:08 ET paper-engine restart (deploy also builds and runs `test_paper_broker`).
  **Re-freeze golden** after it (`make golden` then `make golden-freeze`): two new ids add trades.

## 2026-10-07 — trend_confirm research grid + generic research evaluator

Founder: a dedicated up/down-trend momentum strategy with regime, bid/ask, liquidity and trend
confirmations (mode `trend_confirm`, built separately in the trend engine). Research tooling:
- `config/tcf_fleet.json`: 2,432 variants (label `tcf`). RTH 09:45–15:30 and post-ORB 10:30–15:30
  (1,024 each): tf {3,5} × entry {pullback, breakout} × ER min {0.30, 0.45} × VWAP slope {0, 0.2} ×
  delta flow {0, 0.55} × book imbalance_min {0, 0.6} × liquidity gate {off, ≥400/min & ≤25 pts/1k} ×
  trail {2.0, 3.0 ATR} × EMA exit {on, off} × min ATR {0, 4 (tf3) / 6 (tf5)}; overnight (globex anchor,
  128 each): London 02:00–09:15 gated (≥130/min & ≤70 pts/1k), the same London without the gate (to
  measure it), Asia 20:00–02:00 gated. Founder's reference move: 2026-10-07 04:30–07:30 ET, NQ
  31426 → 31249 — the report lists every trade any variant took in it.
- `scripts/research_eval.sh <config> <label> [report] [--force]`: generalises night_eval.sh — registers
  ids, replays each unreplayed session from the previous weekday 09:00 to d 16:05 under `<label>_tmp`
  (indicator warm-up) and keeps only session d's entries, [prev weekday 18:00, d 16:05) — Asia evening
  included, no duplicate warm-up rows, refuses in RTH / the Asia session,
  holds a per-label lock, refuses if `build/paper_engine` lacks a mode the grid uses, logs collector
  drops; report by every params key that varies, plus the top 25 consistent variants
  (`data/research/<label>/report.md|json`).
- `deploy/tcf-eval.{service,timer}` weekdays 16:45 ET (installed, enabled).

---

## 2026-10-07 — trend_confirm: a dedicated up/down-trend momentum mode with stacked confirmations

Founder: "a good uptrend / downtrend dedicated strategy, trend / momentum, with confirmations of the
regime, bid/ask line up, enough liquidity/volume and it's trending". New trend-engine mode
`trend_confirm` (`trend_strategy.hpp`, keys `tcf_*`); paper research only, no live config touched.
- **Trending:** own EMA stack fast > mid > slow (9/21/50) with mid rising vs 3 bars ago (mirror for
  downtrends); Kaufman efficiency ratio ≥ `tcf_er_min` over `tcf_er_bars`; session-VWAP slope over 6
  bars ≥ `tcf_slope_min` × ATR and the close on the trend side of VWAP.
- **Order flow / volume:** rolling aggressor buy share ≥ `tcf_flow_min` over `tcf_flow_bars` (≤ 1 − x
  for shorts), trigger-bar delta with the trade, trigger volume ≥ `tcf_vol_mult` × the 20-bar average.
- **Volatility:** tf ATR in points within [`tcf_min_atr`, `tcf_max_atr`] (0 = off).
- **Any session:** the VWAP anchor follows `session` (rth / globex / window) and entries follow
  `win_start`..`win_end` — London / Asia windows work exactly as NY does.
- **Entries:** `pullback` (a recent bar touched EMA-fast while the trend held, then a close beyond the
  prior bar's extreme) or `breakout` (a close beyond the prior `tcf_bo_bars` extreme).
- **Exits (strategy-managed, every tick):** stop = pullback structure ∓ 0.25 ATR capped at
  `tcf_stop_atr` × ATR; after +1R a `tcf_trail_atr` × ATR trail; optional close through EMA-mid
  (`tcf_exit_ema`) and fixed `tcf_target_r`. Reasons tcf_stop / tcf_trail / tcf_ema_exit / tcf_target.
- **Book alignment and liquidity** are not duplicated in the mode: variants combine it with the
  existing host gates (`imbalance_min`, `liq_vol_min` / `liq_impact_max`, `regime_min_eff`,
  `regime_with_move`, `rvol_min`), which run identically on paper and live.
- Every entry logs its confirmation values (ER, slope, flow, volume ratio, EMA stack, VWAP); a
  pattern bar that fails a confirmation logs which ones.
- Tests (`test_trend_strategy`, 8 new, suite 125 ok): uptrend pullback LONG at the trigger close;
  chop does not enter; selling flow blocks the long; breakout LONG; structural stop; trail after
  +1R; ATR outside [min, max] blocks; mirrored downtrend SHORT.
- **Reference move check (founder):** today's London downtrend, NQ 31426 → 31249 between 04:30 and
  07:30 ET. Scratch harness fed from `bars_1m` (1m bars with their aggressor-buy volume, no replay),
  defaults with tf 5 / session globex / window 02:00–09:15: 03:55 ET SHORT 31406.00 stopped 03:59 at
  31430.75 (−1R, −24.75 pts, a probe before the top); **05:10 ET SHORT 31386.25 held through the
  05:45–06:15 / 06:45 / 07:15 pullbacks and trailed out 07:59 at 31282.25 (+104 pts, +4.2R)**. Net +79
  pts. The pullback-short pattern itself fired on several earlier bars but was held back by ER / VWAP
  slope until the trend was established.

---

## 2026-10-07 — trend_confirm live state + manual-trading signals (dashboard feed)

Founder: "a dedicated live strategy page that handles this one and shows me the progress of a
pullback and a signal for me to take; if the strategy doesn't fully complete, don't create a signal".
Paper engine side (the page is in ~/Desktop/bot):
- `TrendStrategy::tcf_status(now_us)` — public live status of a trend_confirm strategy: stage
  (outside_window / no_trend / trend / pullback / trigger_ready / in_trade, plus `stage_flat` = the
  stage ignoring the strategy's own position flag), bias, every confirmation value + ok flag, the
  pullback (touched, bars since, touch price, trigger level/distance), EMAs/VWAP. The confirmation
  maths moved into one helper `tcf_confirm()` used by BOTH the entry decision and the status, so the
  page cannot show a check the strategy would fail (behaviour unchanged: 125 trend checks still pass).
- `src/paper/signal_publish.hpp` (new): for fleet strategies with `"publish_signals": true`,
  `live_signal_state` (one row per strategy, JSONB) is upserted at most every 5 s and at once on a
  tf-bar close / entry / exit; host gates the strategy cannot see are added (liquidity via
  RegimeState::liquidity, book imbalance via QuoteState) and a would-be trigger_ready that a host gate
  would block is shown one step back. `live_signals` gets ONE row only when the paper broker ACTUALLY
  OPENS the position (all confirmations + gates passed) — entry = broker fill, stop = strategy stop,
  1R/2R targets — closed with the broker's exit price/reason; each new row sends one grid-notify line.
  Replay/audit runs and warm-up publish nothing. PaperBroker gained last-exit accessors; PaperDb gained
  `upsert_signal_state` / `insert_live_signal` / `close_live_signal` and the two tables in its schema.
- Tests: `tcf_status` stage progression no_trend → trend → pullback → trigger_ready with no signal
  (test_trend_strategy); `signal_publisher_only_on_actual_entry` (test_paper_broker): a book-gate block
  writes state but NO signal row; a filled entry writes exactly one, closed on flatten.
- Open (not changed): in the paper engine a trend signal BLOCKED by a host gate is not released back to
  the strategy (the executor releases it since 2026-10-05) — the strategy may sit "in position" with
  nothing filled until its own exit logic or the session reset. The publisher shows the broker's truth.

---

## 2026-10-08 — signals say LONG / SHORT first

Founder: "need to know if it's long or short". Telegram now starts with "🟢 LONG / BUY NQ" or
"🔴 SHORT / SELL NQ" (signal_publish.hpp; deployed to the paper fleet after the 16:05 close — a
mid-London restart would flag every fleet session). Signals page: the banner leads with a large
coloured "▲ LONG · BUY" / "▼ SHORT · SELL", the browser notification title is "🟢 LONG — BUY NQ" /
"🔴 SHORT — SELL NQ"; chart markers read "LONG · ldn" / "SHORT · ldn" (dashboard, live now).
First London signal (02:00 ET): tcf5_ldn / _ng / _bo SHORT 31324 → trail exit 31257.50 at 03:22,
+66.5 pts (+2.24R); tcf5_ldn_book refused by its book gate (imbalance).

---

## 2026-10-08 — signal rows record the entry decision's own confirmations

First live trend_confirm signal (tcf5_asia, 00:00 ET, SHORT 31350.25 → stop 31379, −1.03R) was
recorded with `vol_ok: false, vol_ratio 0.00` although the engine's ENTRY line shows vol 1.44x: the
publisher read `tcf_status()` at the FILL, one tick into a fresh, empty forming bar. Now mode_tcf
saves the decision's values at entry (`TrendStrategy::tcf_entry_snapshot()`, stage "signal") and the
publisher writes those to `live_signals.checks`. Test `entry snapshot keeps the trigger bar's
confirmations`. Row 1 corrected from the ENTRY log (`checks.corrected` notes it). Paper fleet
rebuilt + restarted 00:42 ET (before London, before 03:00 so no restart-session flag), 0 collector
drops. Record-only change: no entry/exit decision differs.

---

## 2026-10-07 — trend_confirm 5m in the paper fleet + live Signals page; refused trend signals released

- **Paper fleet +9 `tcf5_*`** (founder: "add it to the paper fleet on 5m"): trend_confirm, 5m, pullback
  defaults — London 02:00–09:15 (liquidity gate / no gate / breakout / book-gate twins), Asia
  20:00–02:00 (liquidity gate), NY 09:45–15:30 (plain / liquidity / breakout), post-ORB 10:30–15:30.
  `publish_signals: true` → the paper engine writes `live_signal_state` (≤ every 5 s + bar close /
  entry / exit) and a `live_signals` row ONLY when the broker actually opens the trade (every gate
  passed), with a fail-open grid-notify line. Fleet 4,829 → 4,838; restarted 16:35 ET, 0 collector drops.
- **Bug fixed — a refused trend signal froze the strategy for the session** (paper engine; the live
  executor got the same fix 10-05): the trend engine marks itself in position after its signal
  callback, so a gate/cooldown refusal left it "in position" with nothing filled. paper_main now
  releases it when the broker has no position and no pending entry. Golden 2026-09-22: +258 trades
  from 170 gated trend variants (now taking their next setup), 0 removed, deterministic — re-frozen.
  ORB paper variants are not covered by this release (live ORB has no host gates); parity follow-up.
- **absorption_zone grid result (azq, 13 sessions): 0 trades.** Classifier fine (most days TREND);
  only 2 distinct absorption events in 13 sessions, 0 triggers — the spec's AND of narrow zone touch
  + volume + counter-flow + held close + 3-bar trigger is too strict for NQ 5m. Not loosened (founder's call).

---

## 2026-10-07 — absorption_zone: the founder's "Absorption Strategy Spec" as a trend-engine mode

Founder: "build all scenarios" of the spec (written for a Python backtester; built in the C++ trend
engine instead — same code on paper and live, replayable on recorded ticks, house no-Python rule).
New mode `absorption_zone` (`trend_strategy.hpp`, all keys `az_*`, 5m bars):
- **Day type** at +30 / +60 min: 5 votes — open vs prior value area, opening range (2 closes outside
  vs both sides traded), VWAP slope (|Δ6 bars|/ATR ≥0.3 / <0.15), cumulative delta (with price, ≤40 %
  retrace vs ≥2 sign flips), pullbacks (no VWAP touch since the OR break vs ≥2 VWAP crosses) → Trend
  (≥3, with the OR-break direction, not back inside the OR) / Balance (≥3) / Neutral. 60-min
  reclass: Trend back inside the OR → Balance; Balance breaking out with |cum delta| ≥ 3× avg bar
  volume → Trend; then frozen. `az_daytype=false` skips the classifier.
- **Setups:** Trend → absorption at the VWAP/EMA-20 zone (exists when |vwap−ema20| ≤
  `az_zone_width`×ATR, ±0.25 ATR) in the OR-break direction; Balance → absorption at VWAP ±2 SD
  (new volume-weighted SD bands), target VWAP. Absorption = zone touch + volume ≥ `az_vol_mult`×avg
  + delta against the trade ≥ `az_delta_thresh`×volume + close held in/beyond the zone; trigger =
  close beyond the zone with delta in favour within `az_trigger_window` bars. Optional divergence,
  EMA-200 bias, VWAP-slope filter, stacked-level count (prior POC/VAH/VAL/H/L, overnight H/L, VWAPs
  anchored at prior-day high/low and the week open), min R:R, one re-entry per zone if the new
  absorption has more volume, zone dead after 2 stops, −3R daily stop.
- **Exits** checked every tick by the strategy (stop = absorption extreme ∓ 2 ticks; targets per the
  spec). One contract cannot scale out, so `az_exit` = t1 (all out at target 1) / t2 (stop to entry
  at t1, out at t2) / trail (stop to entry at t1, out on a 5m close through EMA 20). The broker's
  sl_points is a catastrophe stop only.
- Tests (`test_trend_strategy`): balance fade fires and exits at VWAP; volume near-miss and a close
  below the zone do not fire; structural stop; t2 break-even; Trend-up and Balance day-type fixtures.
- **Grid** `config/azq_fleet.json`: 2,304 variants (setups × classifier on/off × exit × volume ×
  delta × divergence × EMA-200 × slope × zone width × entry window), replay label `azq`;
  `azq_bo_dty_trail_v12_d15_divn_ey_sy_z5_w1100` = the spec defaults. Paper research only.
- Not built: news calendar buffer and NYSE TICK internals (no feeds — the spec's stubs pass), the
  Excel journal column names (journal not supplied), true ⅓-scaling (needs ≥3 contracts).

---

## 2026-10-07 — live ORB switched to 1 MNQ (founder)

10-06: the ORB signalled 3 times (09:36 SHORT first); each was refused by the broker-room guard
(room $90.38 < one 1-NQ stop $301.82) and — the 10-05 fix working — released, so it could signal
again. With $90 of room no 1-NQ trade can ever pass, so founder chose "Switch to 1 MNQ":
`config/tradeify_config.json` symbol MNQ / trade_contract MNQZ6 / point_value 2 (qty 1, commission
1.82 = the measured MNQ fee, entries ≤10:30, 3/day unchanged; signals still from NQ ticks). Backup
`config/archived/live_history/tradeify_config.pre-mnq1-*.json`. `--check-config` OK; executor
restarted 00:4x ET (flat): `Trading contract: MNQZ6`, `room=90.38`, no BROKER-ROOM refusal (one MNQ
stop ≈ $31.82). pre_rth_check / execution_audit already handle MNQ (pv 2, contract prefix, room vs
stop). Note: ~2 straight MNQ stop-outs would use the room up again.

**Order test — PASS (09:01 ET, founder: "test that we can place a trade").** New
`nq_executor --drill probe` + `scripts/order_probe.sh [account] [--force]`: stops the live unit
(NO_DEPLOY held), confirms the exchange FLAT, sends 1 BUY LIMIT 100 pts below the last price,
waits for the exchange to accept it (`open`), cancels, waits for `complete` with nothing filled,
then always restarts the live unit. Refuses inside 09:25–10:35 ET and when not flat. Live result:
MNQZ6 LIMIT 31156.00 (last 31256.00) on RTG25785042011 via `simulator` — working at the exchange
195 ms after sending, cancelled, filled 0, balance unchanged $24,280.24. First attempt failed
safely (drill mode halts the strategy, which then ignores ticks → no price): the probe now prices
off the executor's own last tick.

---

## 2026-10-05 — no live trade today: trailing-drawdown room; guard now matches Tradeify; ORB release fixed

Founder: "why did we not take any trades today" → "please fix anything that made it to not trigger"
→ "add logs and debugging to check the flow is correct and won't break anything".

- **Why no trade (correct behaviour, unchanged):** the ORB signalled LONG at 09:35:04 ET and risk
  refused it — broker room $137 < one 1-NQ stop $301.82. Tradeify's own numbers (Growth 25k,
  balance $24,280.24, trailing max drawdown **$24,189.86**) put the real room at **$90.38**: a
  1-NQ trade that stops out fails the evaluation. Only a smaller contract (1 MNQ ≈ $32 per stop)
  fits — founder's decision, live config untouched.
- **Guard was LOOSER than Tradeify** (our mark 25,143.12 vs theirs 25,189.86, −$46.74): the
  high-water mark only saw sampled tid=451 balances and missed the intraday peak of 10-02's trade 2.
  New `notif::open_equity_peak()`: while a position is open, every tick raises the mark to
  last FLAT balance + (best open move + `hwm_margin_pts`, default 2.0) × point value × qty (Tradeify's
  mark implied ~1.3 pt beyond our highest recorded print; the collector had 30-s feed gaps then).
  Persisted once flat. On 10-02 it gives a floor of 24,206 — stricter than Tradeify's, never looser.
  Stored mark corrected to 25,189.86; startup now logs `halt when balance <= 24189.86`, `room=90.38`.
  Test `open_equity_peak_is_at_least_as_strict_as_the_broker`.
- **Bug fixed — a refused ORB signal blocked the rest of the day.** `OrbStrategy::check_breakout`
  sets `in_position` AFTER the signal callback, so every "release" the executor did INSIDE the
  callback (stale feed, book/regime gate, chase limit) was overwritten, and a risk rejection had no
  release at all. All engines now queue the release and `settle_strategy()` applies it after the
  callback (the trend engine already worked this way). Strategy logic untouched. Test
  `release_inside_callback_is_overwritten_release_after_works`.
- **Logs:** every entry signal leaves an `[ENTRY-FLOW]` trail (received → skipped/refused or order
  placed → released); `[BROKER-HWM] open-position peak …` and `persisted open-position peak …`.
- **Safety:** `nq_executor` used to START A LIVE EXECUTOR on `config/orb_config.json` for any
  unknown argument (it happened once today with `--help`: an old Legends config, after the close,
  killed within seconds — no orders, no rows, no session disturbed). Now `--help` prints usage, and
  an unknown argument or a missing `--config` exits 2. Every launcher already passes `--config`.
- Restarted after the close: `nq-executor-local@tradeify`, `@tradeify_mtfasia`. hermes-fast 16/16.

---

## 2026-10-04 — liquidity gate; overnight trend variants could never enter (fixed); Asia/London grid

Founder: trade momentum / trend on Asia and London when the book is not thin; "create as many
combinations as possible to check the stats".

- **Liquidity gate** (`paper_quote.hpp` RegimeState, live + paper): `liq_vol_min` (mean contracts
  per minute over the last `liq_bars` closed minutes, default 15) and `liq_impact_max` (points of
  1-min range per 1,000 contracts — a thin book moves far on little volume). Fail-closed while
  warming up. Off by default; no live config sets it. Test `liquidity_gate_reads_volume_and_impact`.
- **Bug fixed — overnight trend variants never entered.** The paper broker's entry window comes
  from `session_open_*` / `eod_flatten_*` / `last_entry_hour` (default 09:30–15:55); a trend
  variant's own `win_start`/`win_end` never reached it, so the 300 fleet trend variants with
  windows outside RTH took **0 overnight trades in 11 sessions**. `orb_config_for` now maps an
  out-of-RTH trend window onto the broker window (explicit keys still win; RTH windows untouched,
  golden unchanged). Test `trend_window_sets_broker_window_overnight_only`. Paper only — a live
  overnight trend config must still set the session keys itself.
- **Overnight grid** `config/night_fleet.json` (948 `nt_*` variants: 28 trend-engine bases, 11 mtf
  scalpers, session ORBs × Tokyo 20:00–22:00 / London 02:00–05:00 / London-late 07:00–09:15 ×
  stops × gate off/100-80/130-70/160-65). Replay-only research under label `night` via
  `scripts/night_eval.sh` + `deploy/night-eval.{service,timer}` (weekdays 16:30 ET);
  report `data/night/report.md`. First 9 sessions: the gate cuts losses in every window/family
  (e.g. London momentum median −$603 → −$173..−$231) but no group is clearly positive; 1 of 948
  combinations passes the consistency bar (`nt_ldl_mtf_htf30_v5_g0`, 39 trades, +$1,954, PF 1.55)
  — at 948 tries that is a lead for the forward test, not a result. Bounce loses everywhere.
- Hourly NQ liquidity (8 sessions): overnight 64–83 pts per 1k contracts vs 15–20 in US hours;
  best overnight windows 20:00 Tokyo, 02:00–04:00 London open, 07:00–08:30. The BBO feed is
  throttled (~3–4 quotes/s, size = order count) — spread/top size are relative only.

---

## 2026-10-04 — second-strategy paper test for 10:30–12:00 ET (slot 2); 11 candidates in the fleet

Founder: keep the ORB as is; find the best bounce / trend / momentum strategy for the window
after it where volume and volatility still give consistent trades. Paper only — no live config
or strategy code changed.

- Why 10:30–12:00: 15-min NQ range averages 75 pts there (ORB hour 106, after 14:00 ~47) on
  ~60 % of the ORB hour's volume (bars_1m, 9 sessions 2026-09-22..10-02).
- `config/slot2_fleet.json`: 11 windowed copies (`s2_*`) of the best live-runnable variant per
  family on the forward test (trend: vwap_trend ×2, supertrend, fib_pullback; momentum:
  opening_drive ×2, mtf flags/loose; bounce: rsi2, vwap_fade, failed_breakout).
- `scripts/slot2_eval.sh` + `deploy/slot2-eval.{service,timer}` (weekdays 16:20 ET): replays
  each new session under label `slot2`, rewrites `data/slot2/report.md`. Candidates were picked
  on sessions ≤ 2026-10-02, so the verdict uses later sessions only. Pass criteria fixed up front.
- Same 11 ids added to `config/paper_fleet.json` (4,818 → 4,829) for the live forward test.
- Golden re-frozen: +14 trades on 2026-09-22, all from `s2_*` ids; 0 existing trades changed,
  determinism identical.

---

## 2026-09-30 — execution validation every day; feed drops fixed; ORB live on 1 NQ, 3 trades, first hour

Founder: "every day from now on we must validate and audit the execution process to be 100%
everything works" (after a dry-run day — `dry_run: true` from the evening before, per "test it for
now" — produced five simulated NQ winners that never reached Rithmic), then "clear todays trades and
lets execute. also lets flip back to 3 trades instead of 5. and we only trade within the first 1 hour".

**Live config** (`config/tradeify_config.json`): `dry_run false`, label `tradeify`, NQ/NQZ6, qty 1,
`max_daily_trades 3`, new `last_entry_min` → entries until **10:30 ET** (OrbConfig gained
`last_entry_min`, default 0 = the old whole-hour rule; `orb_strategy.hpp` compares hour*60+min —
`tests/execution/test_orb_strategy.cpp::minute_cutoff_blocks_at_1030_allows_1029`). The day's
`tradeify_dry` rows were deleted (founder's ask). Executor restarted live at 10:47 ET: ORDER_PLANT +
PNL_PLANT connected, exchange flat, [BROKER-HWM] room $321.76.

**Daily execution validation** (three layers, all Telegram via grid-notify):
- `scripts/pre_rth_check.sh` (09:00 ET) now also asserts: dry_run false, label not `_dry`,
  point_value matches the symbol, contract matches the symbol and is neither expired nor past its
  roll date (`contracts`), qty ≥ 1, commission_rt > 0, ORDER_PLANT login since the last start,
  drawdown room ≥ one stop; the green line prints the config summary.
- `scripts/execution_watch.sh` + `execution-watch.timer` (every 2 min, acts 09:25–16:05 ET
  weekdays): unit active, not dry, broker sessions since the last start, executor log alive, no
  standing halt, exchange stop tracking the internal stop, feed fresh. Alerts once per transition.
- `scripts/execution_audit.sh` + `execution-audit.timer` (16:10 ET): the session's log block
  (live segments only) → mode, broker sessions, route, contract, every entry signal ended in a fill
  or a logged timeout, no rejects, live_trades rows = exit fills, qty = config, broker day_pnl vs
  recorded net within $1/contract + $2, exchange stop lag ≤ 15 s, BE moves replaced, no CRITICAL,
  max_daily_trades and the entry cutoff respected, halts, feed gaps > 30 s in RTH. JSON report in
  `data/execution_audit/<date>.json`, exit 1 on any FAIL. Run on 2026-09-29 it reproduces the
  audit's findings (fee gap $73.90, two "Exchange stop rejected — software SL fallback" CRITICALs
  that nobody had noticed, 137 s feed gap).

**The feed was dropping ticks — a pre-existing defect, found by the new audit.** The collector's
writer queue (`WRITER_QUEUE_MAX` 512) overflowed and DROPPED tick batches: 2,144 on 09-29, 888 on
09-30 (mostly 15:00–18:00 EEST), producing the 30–137 s RTH feed gaps, the executor's
`pg_feed_stale` halts and, on 09-30 17:49 EEST, an 85 s lag of the newest tick behind the clock.
Cause: the paper fleet upserted all 2,271 `paper_positions` rows every 2 s, each an autocommit
transaction with `synchronous_commit=on` (~300 fsync commits/s; 76.9 M lifetime updates on a
2,271-row table) — the collector's tick INSERTs waited on WAL/IO behind it. Fixes: paper flush is
change-only (per-row signature; a resting flat row is never rewritten), batched in ONE transaction,
every 5 s, on a session with `synchronous_commit = off` (paper data only — collector and executor
sessions untouched); `WRITER_QUEUE_MAX` 512 → 8192 so a burst buffers instead of dropping. Both
paper units and the collector restarted on the new binaries (the executor was flat and past its
entry cutoff). Verification: see the execution-audit report for 2026-10-01.

## 2026-09-30 — paper fleet: start-up warm-up, honest costs, gap-through stop fills, leaderboard validity columns

Audit follow-up (paper results + leaderboard). **Warm-up on start** (`paper_main.cpp`, fleet config
`warmup_bars` = 1600): a live start replays the last 1600 completed 1m bars of recorded ticks (start
resolved against `bars_1m`, so weekends and halts cost no bars) into every strategy with the brokers in
warm-up mode — entry signals are counted and dropped, resumed positions are still managed, no
paper_signals row, no position/account flush — then re-seeds today's counters, releases any strategy
that believes it holds a suppressed entry (the executor's "release whatever you think you hold") and
re-applies start-up halts. Until today a restart re-read 5 minutes: the momentum scalper needs 1500
completed bars (`warmup_bars`) and traded nothing for a day after every restart, and 3 of the first 6
forward sessions were restart days — the whole `qualifies` set on 2026-09-29 rested on them. Every
engine start is now a row in **`paper_engine_runs`** (migrations/014, also in `ensure_schema`; history
seeded from the engine logs' "Fleet ready" lines, 52 starts). **ORB gap re-feed**: after a feed gap on
the same trading day the flat ORB strategies get the session's recorded ticks re-fed (entries
suppressed) so they regain their opening range; trend/mtf keep bar history across the reset and are
deliberately not re-fed (double-counted EMA/ATR bars). NOTE: the Sunday/holiday case remains — a
restart right after a weekend finds fewer bars than 1600 in the window and warms with what exists.
**Costs**: `commission_rt` 1.0 → **1.82** per contract round trip (Tradeify, measured on 09-28/29) and
`slippage_ticks` 1 → **3** (live ORB entries averaged 4.4 ticks on a 4-tick marketable limit) in both
fleet configs; **stop fills never better than the crossing print** (a gap through the stop fills where
it printed — 10.8 % of stop exits had filled better than the NQ print by more than a tick) in both
brokers, tests added. **Break-even stop mirrors live**: the live OrderManager now sends the BE move to
the exchange regardless of the trail_step storm filter (trade 66 on 09-29 lost −8.25 × 5 lots because
a 9-pt BE move under trail_step 15 was dropped); `PaperBroker::sync_placed_stop(force=true)` places it
the same way, the parity test covers it. **Leaderboard** (`strategy_leaderboard.sql`, appended columns
only): `restart_sessions` (sessions with an engine start 03:00 ET → slot end), `trade_set_id` /
`trade_set_size` (identical trade sets — 7 mtf `__btp` variants share one), `positive_halves`,
`scratch_rate` (49 % of exits are breakeven scratches and `wins` counts them); Sharpe/Sortino over the
period's calendar sessions with flat days as 0 and NULL under 10 sessions (a 3-day strategy read 17.0);
`qualifies` needs a real profit factor (no-loss rows have none) and `restart_sessions = 0` — on the
7-day slot ranking 8 → **0** qualify. **Data repairs**: the 26 forward rows the 2026-09-23 09:43 ET
restart produced in its 5-minute catch-up (entered 09:40:53, exited 09:40:53–09:41:03, written 09:43;
prints confirmed, but no engine was running when they happened) relabelled `invalid_resume_20260923`,
paper_daily rebuilt — 09-23 counters now equal the trades (1762 / −4001.33) where they disagreed by 8
trades before. ⚠️ **A defect in this change's first deployment wrote 1,421 phantom rows** (12:00–12:05
UTC 2026-09-30): the warm-up ended after one page because `poll_ticks` hands a LIMIT-cut same-
microsecond group to the next page and the "history exhausted" test read the short page as the end,
so the rest of 09-29 was processed live with entries enabled (583 duplicates of forward rows, 838
signals the forward run never took). Relabelled `invalid_warmup_20260930` (not deleted — same rule as
09-23), paper_daily 09-29/09-30 rebuilt (tradeify 3815 / −20731.50 and 289 / −1993.23, both equal to
the trades; es 74 / −409.00), the end test now reads the tape's time, and a restart on the fixed
binary wrote 0 such rows. A second defect on the next restart: five resumed overnight holds
(`beta_on*`, entered 09-29 15:55/18:00) were flattened at their own entry tick — the trend strategy,
seeded "in position", judged its window end against replayed ticks from BEFORE the entry. During
warm-up a runner holding a resumed position now skips every tick AND every minute-boundary window-end
check older than that entry (the replayed 09:30 ET boundary of the previous day had queued a FLATTEN_EOD
on them; the broker already ignored the ticks), and the wall-clock EOD check is off while warming up
(the strategies' state is in the replayed past). The rows joined the quarantine label (1,432 total), the
positions were restored in `paper_positions` (direction is the TEXT `LONG`/`SHORT` the loader reads)
from the rows + the engine's "Resumed" lines, and the engine resumed them. NOTE for the gate: the two
paper units share `build/paper_engine` — stop BOTH before replacing it, or `cp` fails with "Text file
busy" and the restart runs the old binary. Golden re-frozen: 2438 → 2448 trades (costs move every P&L; +10 trades from
the wider fills). Replay mode never warms up and its `trades_only` store already skips paper_daily /
positions / account (verified: every upsert guards on `trades_only_`).

## 2026-09-30 — live executor: audit fixes (BE stop, fees + VWAP, account-wide drawdown, dry-run label)

From the 2026-09-30 validity audit. All in `src/execution/`; tests in `tests/execution/`.

- **Break-even stop reaches the exchange.** `update_stop_order_locked` gained `force`; the BE move
  bypasses the trail_step storm filter (2026-09-29 trade 66: sl 8 / BE 1 / trail_step 15 — the 9-pt
  BE move was dropped, the exchange stop filled at the original level, −$82.50 instead of ≈ +$10).
  Test `be_move_smaller_than_trail_step_reaches_exchange`. ⚠️ `test_parity_paper_vs_live`
  `regime_exit_trend` now FAILS by 64 ticks: `paper_broker.hpp` still models the old suppression
  for the BE move (its `placed_stop` stays at the initial stop while live now sends BE). The paper
  side needs the same exemption — owned by the paper-fleet change in flight, not done here.
- **Fees and VWAP on live rows.** `config/tradeify_config.json` `commission_rt` 0 → 1.82 (the
  MEASURED Tradeify MNQ fee per contract round trip: 09-28 $3.64 / 2 ct-RT, 09-29 $81.90 / 45 ct-RT;
  `_commission_note` says the NQ fee is still unknown). Multi-lot entries/exits record the
  qty-weighted average of the partial fills instead of the completing partial's price (09-29 rows
  61/64/67/68/69 were off by $8). Test `multi_lot_partial_fills_record_vwap_entry_and_exit`.
- **Trailing drawdown is account-wide and broker-anchored.** `OrbDB::get_total_pnl` /
  `get_peak_equity` sum EVERY strategy and instrument on the live label (a `_dry` label seeds from
  the label it rehearses for) — the MNQ ORB instance had seeded peak 25,367 from its own gross wins
  while the account was at 24,321. New `live_account_hwm` table + `notif::broker_hwm /
  broker_drawdown_breached / broker_drawdown_room`: the tid=451 balance feeds a persisted
  high-water mark (max of starting balance, stored mark, every balance seen) and entries halt when
  balance ≤ HWM − trailing_drawdown_cap, beside the existing broker daily-loss halt. Startup logs
  `[RISK-SEED]` (synthetic, account-wide) and `[BROKER-HWM] seed=… halt when balance <= …`.
  Test `broker_trailing_drawdown_on_reported_balances`. Today: HWM 25,000 → halt at 24,000; the
  account is at 24,321.76 — $321.76 of room, one full NQ stop.
- **Dry-run rows never land in the live history.** `OrbConfig::apply_dry_run_label()`: with
  `dry_run: true` the label must end in `_dry` (appended with a WARN otherwise; `base_label()`
  strips it for the seeds). `strategy_leaderboard()` and the board already exclude `%_dry%`.
  Tests `config_dry_run_forces_dry_label`; `config_valid_file_loads` updated to the rule.
- **loss_limits drift**: `migrations/20260930_loss_limits_max_daily_trades.sql` sets the dashboard's
  `max_daily_trades` row to the config's 5 (the executor never reads that table; apply by hand).

Gate: `make hermes-fast` 15 PASS / 1 FAIL (the parity case above). Dry-run unit restarted on the new
binary: `Historical total_pnl=-537.50 (account-wide, label=tradeify)`, `peak_equity=25208.00`,
`[RISK-SEED] … room=254.50`, `[BROKER-HWM] seed=25000.00 … halt when balance <= 24000.00`.

## 2026-09-29 — live is ORB only, on 1 NQ

**Then, founder: "test it for now" — `dry_run: true` on the same config; the instance opens no Rithmic session and simulates fills on the NQ feed until the founder flips it back.**

Founder: "lets run NQ for 1 contract not MNQ and we only keep ORB". `config/tradeify_config.json`: symbol MNQ→NQ,
trade_contract MNQZ6→NQZ6, point_value 2→20, qty 5→1 (archived copy in `config/archived/live_history/`), validated
with `--check-config`, executor restarted flat after the close. `config/tradeify_handoff_config.json` archived and
`strategy-rotation.timer` disabled — nothing else can reach the account. Risk limits untouched (SL 15 pts is now
$300 a trade; the −$500 daily loss limit halts after two full stops).

## 2026-09-29 — hand-off engine removed from live

Founder: "remove FIB_PB_1M_DEEP from the live". `strategy-handoff.timer` disabled and stopped, the
`tradeify_handoff` instance confirmed stopped, `config/tradeify_handoff_config.json` set to `dry_run: true`
(live copy archived under `config/archived/handoff_history/`), validated with `--check-config`. ORB
(`tradeify`, 5 MNQ) keeps running alone; the Sunday rotation still rewrites the hand-off config but
nothing starts it. Restore path is in CLAUDE.md (Local mode).

## [Unreleased]

### Changed — live size 5 MNQ on both ORB and the hand-off (2026-09-29, founder)
- `config/tradeify_config.json` qty 2 → 5, `config/tradeify_handoff_config.json` qty 1 → 5
  (previous files in `config/archived/handoff_history/*pre-qty5-20260929*`). Both validate; the ORB
  executor was restarted pre-market (06:39 ET) and reconciled flat. Per-trade risk at the initial
  stop: ORB 15 pts × $2 × 5 = $150, hand-off 8 pts × $2 × 5 = $80; the −$500 daily loss limit
  now halts after about three ORB stops. The rotation carries qty across promotions.

### Added — volume and volatility as generic filters, two new modes, everything forward-tests (2026-09-29)
- Founder: "add these and also the beta we have. we want to have everything as filters to fully
  understand what works and what doesn't." Filters, on OrbConfig so any base takes them, live and
  paper alike: **relative-volume gate** `rvol_min` / `rvol_max` / `rvol_bars` — the last closed
  minute's tick volume against the mean of the previous N minutes, kept by `RegimeState` from the
  tick sizes (`rvol_low` / `rvol_high` / `rvol_warmup` in the signal log); **volatility-targeted
  size** `vt_risk_usd` / `vt_qty_max` — contracts = risk ÷ (prior-day ATR14 × point value),
  `RegimeState::qty_for`, used by the paper broker's entry and by `OrderManager` for the entry and
  stop orders (dry-run fill too). The session-shape and with/against-move gates from 09-28 are the
  filter form of the beta idea and already sit on 100+ bases.
- Trend modes: **atr_break** (close beyond session open or prior close ± `ab_k` × ATR, prior-day
  ATR14 from the host via `set_day_atr`, fail-closed without it) and **vprofile** (the prior RTH
  session's volume profile in 1-pt bins → POC and a `vp_va_frac` value area; `break` through
  VAH/VAL or `fade` a touch toward the POC with a strategy-owned `vp_target` flatten).
- Tests: rvol gate on a synthetic tape, sizing (off / clamp / no ATR), a sized paper entry,
  atr_break (one per side, fail-closed), vprofile (POC, value area, fade, target).
- Matrix (`config/paper_volgrid_research.json`, label `volgrid`, 16 bases × 5 filters + 6
  atr_break + 4 vprofile, six sessions): rvol ≥ 2.5 +$32.8/ct but 3 trades instead of 20;
  rvol ≥ 1.5 +$10.8/ct and −$23 net (8 better / 4 worse); quiet tape ≤ 0.8 −$10.3/ct (1/7);
  vol-targeting changes size only ($/ct identical, 2-lot version +$113 net); atr_break and
  vprofile negative or tiny. All 90 are in the fleet per the no-pruning decision.

### Fixed — the paper engine rolled the trading day AFTER the 18:00 feed-gap reset (2026-09-29)
- Found while adding `beta_on_1800` (founder: the Tradeify-compatible overnight hold — enter at the
  18:00 ET Globex reopen, out 09:30, inside one session). It entered only every other evening: at
  18:00:00 the daily 17:00–18:00 maintenance hole fires the feed-gap guard, which resets flat
  strategies and re-seeds `trades_today` from the runner's day count — still the PREVIOUS trading
  day's, because the 18:00 rollover ran only after the tick batch. The 18:00 bar closed in between
  and the previous evening's hold blocked the new one (`trades_today=1/1`). `paper_main` now rolls
  the trading day per tick, from the tick's own time, before the gap guard; the wall-clock check
  after each batch remains. Affects every strategy that trades the 18:00 reopen (`orb_t1800_globex_*`,
  the Asia/Globex ids): their day counters now belong to the right day. Golden byte-identical
  (its window is RTH). Hold mode logs why an entry was skipped.
- Fleet: `beta_on_1800`, `beta_on_1800__htf`, `beta_on_1800__wide` (stop 400 — the 150-pt stop was
  hit on three of six nights) and `es_beta_on_1800`. Six-night replay: −$34, −$4, −$302, +$183,
  −$302, −$302 for the base — noise, as expected.

### Fixed — a resumed paper position was managed by catch-up ticks older than its entry (2026-09-29)
- Found through the dashboard's fleet audit ("max_daily_trades respected: violations 7", all
  `keltner_ride_15_1m_chand*` on 2026-09-23). The engine restarted at 09:43:08 ET, resumed 14 open
  shorts entered at 09:43:00 from `paper_positions`, then replayed its 5-minute tick catch-up from
  09:38 — and stopped every one of them on a 09:38:13 print, writing trades whose exit precedes
  their entry (−$21.5 each). Both paper brokers now ignore ticks older than the resumed position's
  entry for management (`on_tick` early return); regression test `resume_ignores_ticks_before_entry`.
- Audit hardening (dashboard `fleet_audit.py`): new check "exit after entry on every trade" (fails
  on impossible rows, names them); the sibling-subset check now applies only to ENTRY-gate overlays
  (sg/imb/micro/all/inv/sz/wait) and warns instead of failing — exit-side siblings (`__btp`, `__bx`,
  `__bbe`, targets, wider trails, regime exits) leave the market earlier and legitimately take
  entries their base sits out of; model-input coverage and the per-strategy KPI check are judged on
  the FLEET label (replay grids never get context). Insights per-strategy KPIs likewise read the
  fleet label only — that alone cleared 490 of 491 "mismatches". The feature-coverage check now
  treats NaN-heavy rows as expected when there is no history to read: the first recorded RTH day
  (recording started 2026-09-21 09:32 ET; even 1-minute returns are undefined for its first
  trades) and the first minutes after a 2h+ feed hole (the Sunday Globex open). Fresh audit after
  the quarantine: 0 fail, 0 warn, 58 ok.
- The 14 impossible rows (09-23 09:43 → 09:38:13 and one 09-25 sibling, 14 strategies, −$303 in
  total) were moved with their trade_context rows to the label `invalid_resume_20260923` — out of
  the fleet, still in the database, reversible with one UPDATE. Fresh audit: 0 fail, 1 warn, 57 ok.

### Added — beta-exposure strategies in the paper fleet (2026-09-29)
- Founder asked what strategies give beta exposure, then "for now add the rest in leaderboard
  rotation". New trend-engine mode `hold`: one entry at `hold_entry_hhmm` in `hold_dir`, exit at
  the window end via `check_eod` (windows may wrap midnight), optional filters `hold_tom` (day ≥ 28
  or ≤ 3), `hold_pre_event` (tomorrow is fomc/nfp — paper_main feeds `set_event_next_day`),
  `hold_up_day`. A hold position survives the 18:00 ET `reset_session`. The paper broker's entry
  window and EOD flatten now wrap midnight when EOD < open (overnight holds); normal windows are
  unchanged (test). Seven trend tests + one broker test.
- Fleet variants (1 MNQ, stop 150, no trail): `beta_on` 15:55→09:30 (the overnight premium),
  `beta_on__htf` (4h EMA-20 filter), `beta_on_tom`, `beta_on_prefomc`, `beta_on_short` (control),
  `beta_close` 15:00→15:59 on up days, `beta_day` 09:30→15:55, `beta_day__htf`; ES mirror gets
  `es_beta_on`, `es_beta_on__htf`, `es_beta_day`. Label `beta` holds the six-session backfill —
  noise at this horizon (overnight long −$433, short +$224, day long +$649, three 150-pt stops).
- Paper only by construction: Tradeify forbids holding through 17:00 CT and the live executor's
  EOD does not wrap midnight. Known edge: a Friday entry closes at the first tick after the weekend.

### Changed — every strategy runs for ever; stats by week, month and year (2026-09-29)
- Founder: "we want all to keep running for ever and get stats per week, month, year". The 1,040
  strategies retired on 09-26 are enabled again and the 466 research ids from the 09-28 grids are
  now fleet strategies too: `config/paper_fleet.json` = 2,170 enabled, paper_strategies all
  enabled, engine restarted — 2170/2170 active at 4.5 % CPU / 40 MB. CLAUDE.md fleet rule (4) is
  superseded: nothing is pruned again.
- Dashboard: leaderboard periods gain this month / this year / 90 d / 365 d (calendar periods are
  to-date, New York). New Strategies tab **Week · month · year** on `/api/cpp/strategies/periodic`:
  one row per strategy (paper label + live tags) with all-time total, $/contract, trades, positive
  periods / periods traded, and a cell per calendar period (net · trades); bucket week (Monday) /
  month / year, search, sortable columns, server-side paging.
- Strategies page (09-29 morning): registered ids outside the fleet config showed as `research` and
  left the fleet count — moot now that all ids are in the fleet, kept for future grids.

### Added — four trend modes, an ES mirror fleet, exit-side regime, and the trail-width finding (2026-09-28)
- Founder: "do all you said". Queue and status in TODO.md ("Build queue 2026-09-28").
- **Trend modes** (`trend_strategy.hpp`, strategy files otherwise untouched): `orb_retest` (enter on
  the pullback to the broken range edge, one per side), `gap_fade` (fade a ≥ gf_min_pts gap toward
  the prior close, strategy-owned `gap_filled` flatten), `news_break` (range from `nb_hhmm` for
  `nb_range_min`, first close beyond it; `nb_event_only` reads `set_event_day`, which paper_main
  and the executor feed from `calendar` kinds fomc/nfp), `ib_break` (initial balance break with a
  strategy-owned `ib_target` flatten at ib_ext × the balance). Ten tests in test_trend_strategy.
  Grid (label `newmodes`, 28 variants): gap_fade 2 gap days / 2 winners, news_break 14:00 five
  small winners, 08:30 flat (needs `session_open_hour: 8` — the paper broker's own entry window
  starts at 09:30), ib_break PF 0.35, orb_retest flat. Four keepers forward-test.
- **ES mirror**: `config/paper_fleet_es.json` runs the top 24 NQ bases on the ES feed as MES
  ($5/pt) under label `es`, ids `es_*`, point-denominated knobs scaled by the ES/NQ ATR14 ratio
  (0.144) and the engine's hard-coded NQ base exits written explicitly at ES scale. Unit
  `paper-engine-local-es.service` (deploy/, installed, enabled). Leaderboard: data label `es`.
- **Exit-side regime**: `regime_exit_min_eff`, `trail_step_trend`, `trail_step_range`, `tp_r_range`
  select the trail step / target from the session's efficiency at exit time; `RegimeState::
  trail_step_for / take_profit_for` are the one selector both the paper broker and
  `OrderManager` call (`set_regime` on both). Parity cases: trend and range shapes, 0 ticks apart.
  Grid (label `rgexit`, 64 variants on 8 bases): every trail-25 setting beat its base 8/8. The
  control (label `tr25`, plain `trail_step: 25`, no regime) beat the base by MORE on 7 of 8 —
  orb_t1000_2nd_5 $198 → $746, fib day $394 → $703, ichimoku $289 → $696. Conclusion: the fleet's
  trails (6/10/15) are too tight; the regime split adds nothing on this sample. Eight `__tr25`
  keepers forward-test. Follow-up: trail sweep 25/35/50; trail 25 proposed for the live hand-off.
- **Combined gates** (book fade + regime, label `combo`): 1–2 trades each, all losers — the gates
  block each other. Not kept.
- Research labels now in paper_trades: fibgrid, fibgrid2, rggrid, tpgrid, newmodes, combo, rgexit,
  tr25 (+ backfill from 09-26). Research ids stay registered with enabled=false; keepers enabled.

### Added — fixed take-profit exit, and why it is not the answer (2026-09-28)
- `tp_points` / `tp_r` (target = tp_r × sl_points) on OrbConfig and paper params, off by default.
  Paper broker: a resting limit that fills AT the target on the touch (`take_profit`). Live
  `OrderManager::check_trail_and_stop`: flattens at market on the touch through the software-stop
  exit path (cancels the exchange stop first). Parity test: same tick, same reason, long and short.
- Grid (`config/paper_tp_research.json`, label `tpgrid`, 24 bases × tp_r 1/1.5/2/3, six sessions):
  every R-multiple LOSES on average — Δnet per variant −$79 (1R), −$62 (1.5R), −$48 (2R), −$25 (3R);
  win rate barely moves, profit factor falls from 2.30 to 1.35–2.25. The fleet's edge is the
  trailing runner and a target caps it. Only 3R on the classic ORB bases (orb_3_15_*, orb_5_20_15,
  orb_5_morning) came out ahead; those five forward-test as `__tp2`/`__tp3`. Not for fib/trend.

### Added — the collector records eight instruments (2026-09-28)
- Founder: "start getting data from more instruments". `RITHMIC_EXTRA_SYMBOLS` now accepts
  `SYMBOL:EXCHANGE` per entry (config.hpp `ExtraSymbol`; default = the primary exchange), so
  CBOT/NYMEX/COMEX roots ride the same session: `.env` = `ES,RTY,MNQ,MES,YM:CBOT,CL:NYMEX,GC:COMEX`.
  Verified after the restart: ticks and BBO for all eight within a minute (LAST_TRADE|BBO for the
  extras; depth stays NQ-only). `contracts` gains MES/RTY/YM on the quarterly rule; CL/GC roll
  monthly and are not modelled. `bars_1m`, `book_1m` and `session_stats` pick new symbols up by
  themselves. Disk: 93 % full, 66 GB free — expect ~2.5x today's tick volume; retention needs a
  decision within about two months.

### Added — regime gate: every strategy can trade only in a session shape (2026-09-28)
- Founder: "what about regime filtering… lets try it". Evidence first: paper P&L per contract by the
  day's closing type flips sign for almost every family (ORB +4.2 trend / −1.8 range, fib_pullback
  +8.0 / −3.1, momentum scalper +0.3 / −9.6 with all of its −$23k on range days, vwap_trend and
  failed_breakout the mirror). The day type is hindsight, so the gate reads only what is known at
  entry time.
- `paper::RegimeState` (paper_quote.hpp, beside the book gate): open/high/low/last since the 09:30 ET
  open of the current trade date plus the prior day's ATR14 from `session_stats` → `range_atr`,
  `eff` (|last−open|/range), `move_atr`. OrbConfig keys, all off by default: `regime_min/max_range_atr`,
  `regime_min/max_eff`, `regime_min/max_move_atr`, `regime_with_move` (+1 with the session move,
  −1 against), `regime_min_minutes` (15). Fail-CLOSED when an ATR reading is asked for and no
  `session_stats` row exists — an ungated fallback would silently turn a variant into its base.
- Applied in the same slot as the book gate in both paper brokers and the live executor
  (`executor_main` seeds the ATR at session start and on the 18:00 ET rollover; blocked signals log
  the readings). `PaperDb::session_atr14_before` / `OrbDB::session_atr14_before`. Strategy logic
  untouched. Six tests in `test_paper_broker` (readings, warm-up, RTH-only, date reset, fail-closed
  ATR, with/against the move, a blocked paper entry).
- **Grid** (`config/paper_regime_research.json` → label `rggrid`, 24 top bases × 5 gates, six
  sessions): no gate raised net P&L on average — they block 55–80 % of entries, mostly the 30-min
  warm-up on early ORB entries (404 `regime_warmup` blocks) — but `rg_nochase` (≤0.5 ATR from the
  open) and `rg_trend` (eff ≥0.5, with the move) were better per contract on the fib/ORB-2nd bases
  (e.g. `fib_pb_1m_deep__am_x15__rg_nochase` $32.8/ct vs $26.6, `orb_t1030_2nd_5__rg_trend` $45.1
  vs $11.1 on 5 trades). 09-21/22 had no prior ATR row, so ATR-gated variants sat out those days.
  Eight `__rg_*` keepers added to the fleet for the forward test; 112 research ids stay registered
  but disabled.
- **Golden drift, new evidence (not caused by this change)**: the pre-change and post-change
  `paper_engine` replay the golden window byte-identically (504 trades, twice each), yet the file
  frozen at 20:11 the same day holds 408. Between the two runs `bbo` autovacuumed (21:03). The first
  diverging row is an ORB-2nd entry FILL (30953.75 vs 30954.00) at 14:35:28.500174, a microsecond
  that carries several ticks with the same `seq` and different prices — details in TODO.md.
  Golden re-frozen for the fleet change (8 new rows).

### Changed — hand-off FIB_PB_1M_DEEP: exits re-tuned, window 10:00–15:55 (2026-09-28)
- Founder: "find more trades and also optimize these trades". Method per the paper-fleet research
  rules: 162 replay variants over the six recorded sessions 09-21..09-28 (`config/paper_fib_research.json`
  → label `fibgrid`, `config/paper_fib_research2.json` → label `fibgrid2`; ids `fibr_x_*` exits,
  `fibr_e_*` entries, `fibc_*` combined; registered in `paper_strategies` then set `enabled=false`
  so they never qualify for the rotation).
- **Diagnosis**: 11 of the live twin's 18 trades were break-even scratches at +$0.50 after an average
  6-pt MFE — `trail_be_trigger` 3 pulled the stop to entry+1 within seconds. Trail exits averaged
  +$82 with 50-pt MFE; stops −$17.50.
- **Exits** (base 10–12 entries, 13 trades): every combination with `trail_be_trigger` 3 ranked
  last; means over the grid — BE 12: $217, 8: $201, 5: $190, 3: $127; trail 15: $229, 10: $172,
  6: $150; sl 8: $209 vs 12: $158. Winner sl 8 / trail 15 / BE 8 / delay 0 → $349 PF 3.84 vs the
  twin's $53. Today's single slot trade: $1 live → $133 under these exits.
- **Entries**: zone 0.5–0.786 ($102 mean) beats 0.382–0.786 ($57) and 0.382–0.618 (−$30); swing 30
  beats 20/45; cap 8 adds trades, not P&L; tf 2/3 min lose. More trades come from the WINDOW:
  10:00–15:55 (no ORB conflict) 21 trades / $419 vs 10–12's 13 / $349 at cap 4; the 12:00 hour is
  the weak one, 09:30–10:00 the best but ORB's.
- **Live** (`config/tradeify_handoff_config.json`, from Tuesday 10:00): trail_step 6→15,
  trail_be_trigger 3→8, trail_delay_secs 300→0, win_end 1200→1555, flatten 15:56, cap 4, qty 1;
  `paper_source` → `fib_pb_1m_deep__day_x15`. Previous file in `config/archived/handoff_history/`.
- **Fleet**: `fib_pb_1m_deep__am_x15`, `__am_x15b`, `__day_x15`, `__day_x15_m8` added (forward
  test; paper engine restart scheduled 16:02 ET by a transient timer). Golden re-frozen for the
  fleet change (the known ORB re-entry drift still applies).
- Caveat: six sessions, ~45 % win rate, P&L carried by a few $150–190 trades; replay of the base
  differed from its forward rows (22 trades / $127 vs 18 / $280), so read the forward test before
  trusting the exact figures.

### Changed — duplicate fill deliveries no longer log CRITICAL (2026-09-28)
- Rithmic reports one fill twice (tid=352 exchange notification, then the tid=351 COMPLETE).
  The second arrives after the basket is closed, so both executor fill branches treated it as an
  unowned fill on our account and logged `CRITICAL: … order we do not own` before the router
  classified it as a duplicate — on the first live FIB_PB_1M_DEEP session every exit alarmed.
  New `notif::unowned_fill_is_duplicate()` (the router's own key rule, shared) is asked FIRST;
  a duplicate logs `tid=35x duplicate delivery of a processed fill — skipped`, everything else
  keeps the CRITICAL line and the guards/halt path unchanged. Test 18 in
  `test_trade_end_invariant` pins the helper (true for the booked exit, false for an unknown
  tag or a different cumulative qty).
- Hand-off engine FIB_PB_1M_DEEP went LIVE 2026-09-28 at 1 MNQ, 10:00–12:00 ET (founder;
  `config/tradeify_handoff_config.json` qty 2→1, dry_run false; `strategy-handoff.timer`
  enabled). The Monday dry rehearsal was retired (timers disabled, config archived).

### Fixed — every process survives a Postgres restart (2026-09-26)
A `systemctl restart postgresql` (applying the shared_buffers/work_mem tuning) found three
processes that did not heal on their own:
- **paper_engine** sat on the dead connection for 6 min (9.6k failed writes). Every query
  now goes through `PaperDb::live()`, which `PQreset()`s a dead connection in place (at most
  once per 5 s). Verified with `pg_terminate_backend`: one WARN, then
  `[PAPER-DB] reconnected to PostgreSQL`.
- **rithmic_engine (collector)**: the writer thread already reconnected before each tick/BBO
  drain, but on a quiet weekend nothing is written, so nothing reconnected — and the status
  coroutine's `db_->summary()` failure was swallowed by `catch (...) {}`, so the per-minute
  status line simply went silent for 13 min. Now: the status path logs the failure and
  reconnects `db_` (opened read-only, so the io thread never runs schema DDL);
  `flush_sentinel`/`flush_metrics` call `ensure_db_connected()` like the drains; and
  `write_sentinel_alerts` returns how many rows it consumed, so alerts are held in
  `sentinel_pending_` (cap 5000) across a dead connection instead of dropped.
  Verified live: kill → `status query failed … DB connection lost, reconnecting` →
  `PostgreSQL reconnected` → status line back 60 s later.
- **nq_executor**: `OrbDB` already reconnects before every query (and re-takes the instance
  lock), but the standalone `AuditLog` connection had no owner to reset it, so `audit_log`
  went dark until the next process restart. `AuditLog::flush()` now repairs its connection
  itself (`PQreset`, 5 s rate limit, events stay buffered). Takes effect on the executor's
  next restart.

### Changed — the evening batch (2026-09-26, founder: "1,3,4,6,7,10. do all rest")
- **Hand-off engine is `FIB_PB_1M_DEEP`** (`rotate_handoff.sh --force fib_pb_1m_deep`: config
  generated from the paper params, validated, old `MTF_FLAGS_V5` config archived to
  `config/archived/handoff_history/`, `dry_run:true` carried). Monday's rehearsal config is a
  dry-run copy (label `tradeify_dry`). Tuesday go-live unchanged: flip `dry_run`, enable the timer.
- **Fleet pruned to 635 active of 1,675**: `nr7`, `supertrend`, `roc_momentum`, `trend_day`, all
  `globex_*`, and the overlays `__micro __imb __all __sz __wait __bx __bbe` set `enabled:false`
  (rows kept, `paper_strategies.enabled` mirrored); `__pm` set removed; `__open` siblings added
  for every 1-minute trend base (30); `__inv` on the new `__am`/`__open` winners (6 — the backfill
  shows the gate blocks trend entries almost entirely: 1–2 trades each, so expect them inert).
  Backfill re-run for the new fleet (130 s, 5,512 trades / 522 strategies); `__open` held:
  donchian_10 +12.9, ema_pb +11.5, keltner +9.6, delta_div_1m_30 +8.8, ema_ribbon_1m +7.7 per contract.
- **ORB post-stop cooldown runs on the engine clock** (`orb_strategy.hpp`, founder-approved: tick
  timestamps instead of `steady_clock`). Test `notify_trade_filled_cooldown_applies_to_all_exits`
  now also asserts re-entry AFTER the cooldown.
- **Total tick order in both pg feeds** (`PaperDb::poll_ticks`, executor pg feed): `seq` is only a
  0..4 batch sub-index, so `ORDER BY ts_event, seq` left 20 % of ticks in heap order and the golden
  replay drifted after a VACUUM; now `ORDER BY ts_event, seq, price, size` (the dedup key) plus a
  page-boundary guard that never splits a same-microsecond group. Live and paper now see the
  identical tick sequence. Golden `--twice` pairs: 90 → 0 differing rows; baseline re-frozen (394).
  **Residual**: runs minutes apart still differ by 10–24 ORB re-entry rows with md5-identical inputs
  — open defect, evidence and next step in TODO.md.
- **`live_order_events`** (`OrbDB::write_order_event`, never throws, one WARN a minute at most):
  new_order_sent / new_order_failed / cancel_sent / gateway_ack / gateway_reject / rithmic_notify
  (tid=351, raw fields) / exchange_notify (tid=352). Executor restarted; first rows Monday.
- **`audit_log` trimmed**: the collector no longer writes `ticks.written` per batch; the 1,799,790
  existing rows deleted, `VACUUM FULL` → 252 MB → 160 kB (461 real events). DB 2,217 → 1,979 MB.
- **Backup**: `scripts/pg_backup.sh` + `pg-backup.timer` (02:40 nightly, `--verify`, keep 14,
  Sunday off-box copy to Oracle — best-effort, Oracle unreachable tonight). First dump 65 MB / 7 s.
- **New tables/functions**: `contracts` (+ `third_friday()`, `front_month()`), `calendar`
  (+ `upcoming_events()`), `session_stats` (+ `refresh_session_stats()`), `book_1m`
  (+ `refresh_book_1m()`), views `bars_5m/15m/1h`; `refresh_bars.sh` applies and refreshes them
  every minute (1.7 s first run incl. the 10,885-row book_1m backfill). Decisions recorded in
  TODO.md: keep `idx_ticks_ts` (collector summary), keep ES (mtf_smt reference).

### Added — 63 paper-fleet variants: time-of-day windows + tape grid (2026-09-26, founder: "add new variation of strategies")
- The 7-day leaderboard BY SLOT (`strategy_leaderboard(7, true, …)`) showed the same modes winning in
  one hour and losing in another: fib_pullback +4.0/ct PF 2.5 and rsi2 +3.7 in 10:00–12:00 but
  −9.7 / −7.0 over lunch; vwap_fade +13.6/ct PF 9.9 only after 13:30; ORB +3.8 PF 2.9 in
  09:30–10:00 and −3.6 after; almost everything negative 12:00–13:30. Most variants trade all of RTH,
  so afternoon losses bury morning edges. New sibling variants (`base_id`/`overlay` like the book
  overlays): `__am` (entries 10:00–12:00, 14 trend + 6 mtf via `session_window`), `__pm`
  (13:30–15:55, 11 mean-reversion/fade), `__open` (09:30–10:00, 10), `__am_htf` / `__am_chand` /
  `__am_ts` (the never-varied generic knobs on the four AM winners), plus a `volume_burst_*` /
  `delta_div_*` parameter grid (10). Fleet 1,597 → 1,660; paper engine restarted, 1660/1660 active.
- **Backfill replay the same evening** (`paper_engine --account-label backfill --replay-from
  '2026-09-21 09:25' --replay-to '2026-09-25 16:05'`, 590 s, 13,051 trades / 1,298 strategies):
  the recorded ticks let every strategy, new ones included, be scored on the same five sessions
  instead of waiting for the forward test. Per contract: the `__open` window (09:30–10:00) was
  positive on all 9 variants (donchian_10_1m +12.9 PF 2.8, ema_pb_9_21_1m +11.5 PF 4.2, keltner +9.6,
  roc_6 +8.0 — each above its all-day base, i.e. the window removes losses); `__am` mixed
  (ema_pb_9_21_1m +8.7 PF 3.0, ichimoku_1m_fast +11.8, volume_burst_notrend +11.2, mtf_htf30 +4.5 vs
  base −3.9, mtf_flags_v5 +2.3 vs base −0.5; delta_div and supertrend lose 10–12); `__pm` NOT
  supported (vwap_fade_1m −1.6 on 25 trades — the earlier +13.6 came from overlay rows and the
  double-counted audit day); HTF gate helps ema_pb (8.7 → 12.6) and vwap_5m, hurts fib_pb
  (3.7 → −1.5); chandelier 2 ATR and 45-min time stop never triggered on 1-minute scalps (identical
  numbers — inert knobs there); tape modes only work on the 1-minute frame (volume_burst_1m_notrend
  +11.6 PF 5.4, cl05 +10.7, delta_div_1m_wide +8.3, _12 +6.4; every 2m/3m/5m variant negative).
  12–25 trades each over 5 sessions — directions, not verdicts.
- `strategy_leaderboard()` gained `p_paper_label` (default `'tradeify'`): it had excluded only the
  `golden` label, so the dashboard's `audit` replay of 09-25 was double-counted in every strategy's
  7-day stats (and would have fed Sunday's rotation). The dashboard endpoint takes `?label=` and
  the Leaderboard tab has a **data:** selector (live paper fleet / replay: backfill / audit).
- `mtf_flags_v5__am` is the honest paper twin of the live hand-off config (which trades 10:00–12:00,
  while `mtf_flags_v5` trades 09:00–12:00 and loses the 09:30–10:00 hour) — repoint `paper_source`
  once it has a week of data (TODO.md §4).
- Golden replay: re-frozen after the change (new variants add trades). NOTE the replay is not fully
  deterministic: `OrbStrategy`'s post-stop cooldown is `steady_clock` (orb_strategy.hpp:192, a
  strategy-logic file — not touched), so `orb_*_2nd*` re-entries vary with replay speed. Measured
  with two back-to-back replays of the same window: 20 differing rows on the pre-change fleet, 90
  on the larger one (all ORB families) — pre-existing, and it grows with fleet size because the
  replay runs slower. Founder's call whether the cooldown may switch to the engine clock.

### Removed — the old Python bot's Postgres mirror tables (2026-09-26, founder: "full tidy")
- Dropped `trade_log` (175 rows), `daily_stats` (1), `orders` (24), `gate_results` (114) —
  all last written 2026-05-11 by the retired Python dual-write — plus the never-written
  `trades`, `latency_log`, `session_summary`, and the three views over `trade_log`
  (`v_daily_pnl`, `v_equity_curve`, `v_loss_limit_status`). Rows archived first to
  `data/archive/legacy_pg_20260926/*.csv`. `loss_limits` stays (live risk limits).
- `TickDB::ensure_schema()` no longer creates them; `write_gate_result`/`GateResult` removed
  (no caller). `migrations/20260926_drop_legacy_tables.sql` sorts last so a fresh
  `provision_oracle.sh` ends in the same state.
- Dashboard (`~/Desktop/bot`): the `latency_log` query in `cpp_engine.py` is gone
  (`latency` stays `[]`), the dead `pg_insert_trade/daily_stat/order` helpers are removed,
  `pg_write_gate_result` is a no-op (its four callers are the legacy backtest pipeline),
  `scripts/pipeline_status.py` deleted. NOTE: `/api/stats/*` and `/api/chart/stats` were
  unaffected — they read the legacy SQLite file, not Postgres.
- Decided the same day: retention = keep everything for now (2.2 GB, ~200–250 MB/day,
  disk 93%); partitioning/TimescaleDB = leave as is (Timescale is not installed; the
  collector's `create_hypertable` WARNs at startup are harmless).

### Fixed — stale orders after a trade (2026-09-24 re-audit, 23 trade-end scenarios)
- **Breakeven before the stop's server id mapped left NO exchange stop**: the client-id cancel
  failed, `on_cancel_failed` re-adopted the old stop and cancelled the replacement, then the
  LATE-MAP cancel by server id killed the old stop too. A failure on the client-id attempt is
  now ignored once a server-id cancel for that stop is in flight.
- **A failed cancel from the PREVIOUS trade's stop was applied to the current trade** (swapped
  out its real stop — wrong direction after a reversal). Cancelled stops carry the trade they
  belonged to; only the same trade may re-adopt.
- **Entry/exit cancels went by client id** (EOD cancel of a pending entry, pending-entry timeout,
  stuck-exit retry) — Rithmic cannot route those, the orders kept resting. They now use the
  server id, or are re-sent by server id when it maps; a retried stuck exit is guarded like a
  cancelled stop.
- Daily-trade-limit no longer exits the process (outside cycle_mode): exiting in the same tick
  as the close skipped the post-close recancel window.
- Ghost-fill halt clears on any tid=451 update showing exchange flat + consistent (it could
  block entries for the rest of the session).
- New alarm: a cancelled stop unconfirmed for 60 s → CRITICAL log + grid-notify (2026-09-21:
  nine refused cancels left stops working 41–52 min).
- `scripts/strategy_handoff.sh`: ORB → trend handoff during RTH (one executor at a time),
  waits for flat + no pending stop cancel, hands back to ORB after the session.

### Fixed — remaining audit items (2026-09-24, afternoon)
- **Shutdown drain**: SIGTERM sets `g_draining` before `g_running=false`; the ORDER/PNL plant
  readers, heartbeat and the 1 s housekeeping loop keep running (tick feed stopped, strategy
  halted) so exit fills, cancel ACKs, "Cancellation Failed", late server ids and reconciler
  unwinds are still processed. Phase-2 runs ≥ 8 s and up to 25 s while a cancel is
  unconfirmed or the exchange disagrees with us.
- **Reconnect mid-trade**: when the startup snapshot unwinds a position this process does not
  own, the previous cycle's working orders are CANCELLED by server id (were kept as
  "protective stops" protecting nothing). The live stop's server id is persisted to
  `pending_stop_cancels` as soon as it maps.
- **Unwinds are retried**: NetReconciler re-acts every 15 s while a mismatch survives an
  action, cancelling the previous unwind (by server id) first; the executor re-checks the last
  exchange net every second (tid=451 updates only arrive on account changes).
- **tid=352 fills use the cumulative `total_fill_size`** (per-event sizes made the second equal
  partial look like a duplicate).
- **Partial entry/exit is consistent while pending**: any net between 0 and the full position on
  the position's side (was: only 0 or full → a partial entry was unwound after 5 s).
- **A replaced stop that fires before its cancel lands is the exit** (was routed as unowned:
  entries halted while in the trade, then a second exit flipped the net).
  Tests: test_trade_end_invariant 26/26 (#24–26 fail on 5eba64a).

### Added
- **Live executor runs any trend-engine variant (`"engine": "trend"`).** `run_executor` /
  `flush_position` are templated on the strategy type; `main` builds `OrbStrategy` or
  `TrendStrategy` (params read by `TrendConfig::from_json_string` from the same file) and runs
  the unchanged session loop — same OrderManager, orphan guards, NetReconciler, risk and broker
  day-P&L halt. ORB-only paths (chase filter, `seed_orb_range`, ORB minute log) are compiled out
  for trend. A trend signal that leaves the order manager FLAT (entry rejected, exit while
  already flat) releases the engine after `emit()` returns, so it cannot sit "in position" all
  day. Trend adds an executor backstop flatten at `eod_flatten_hour:min`. `rs_continuation` and
  `book_imbalance` are refused (the executor feeds no ES bars / BBO). Config validation: engine
  must be orb|trend and a trend engine needs its own `strategy` tag. First config:
  `config/tradeify_trend_config.json` (trend_supertrend_7_3_1m). Tests in test_trend_strategy.
- `scripts/stack_status.sh` / `make stack-status`: one index of every trading process — units
  with pid/RSS/OOM score, STRAY executors/collectors not owned by their unit, feed age, last
  broker line, memory and Chrome inside/outside the browser cap. Exit 1 = not ready.
- `scripts/overnight_live_test.sh`: unattended drill → live ORB (18:05 ET, 2 MNQ) → live trend
  (19:00–20:00 ET, 2 MNQ) → production hand-back, each start gated on PNL plant + `[BROKER]` +
  flat exchange; any failure stops everything, sets NO_DEPLOY and alerts.
- `scripts/pre_rth_check.sh` + `deploy/pre-rth-check.{service,timer}`: weekday 09:00 ET
  readiness report to Telegram.
- `deploy/dashboard-api-local.service`: the :8080 dashboard backend as a managed unit
  (MemoryMax 4G) instead of a terminal process. `deploy/browsers.slice` + `scripts/chrome-capped`
  (installed as the google-chrome desktop entry): Chrome capped at 10 GB.

### Changed
- **Trading date rolls at 18:00 ET** (`trading_date_str`, orb_config.hpp): the executor's
  "today" — trade_date, daily P&L seed, trades_today seed, rollover reset — now matches CME and
  Tradeify's daily reset (17:00 CT). An evening session no longer inherits the closed day's P&L
  and trade count (it previously did until midnight ET). RTH rows are unchanged.
- **Instance lock is per account** (orb_db.hpp `instance_lock_key`): one executor per account
  whatever its engine/strategy tag, so an ORB and a trend executor can never trade one account
  at once.
- Local units: executor + collector `OOMScoreAdjust=100` (user services defaulted to 200, which
  made a 7 MB executor a likelier OOM victim than browser tabs), `MemoryMin`, `CPUWeight/IOWeight
  1000`; paper engine `MemoryMin=64M MemoryMax=2G`.

### Fixed
- `collector_watchdog.sh`: `08xx`/`09xx` ET times were parsed as octal (`value too great for
  base`), so the market-hours check misfired 08:00–09:59 ET. Also adds a once-per-episode
  memory-pressure alert (< 2 GB available, or swap ≥ 95% with < 4 GB available).
- **Orphaned stop → hidden position → broker liquidation (2026-09-23, tradeify, ~$600).**
  A stop cancelled by CLIENT id (server basket not yet mapped) came back
  `Cancellation Failed` (tid=351 notify_type=17), which the executor did not handle; at
  FLAT the guard was purged as "confirmed"; 12s later the still-working stop filled
  2 MNQ and the fill was logged as `unknown user_tag … ignoring (not our order)`; the
  account stayed long 2 through five restarts (the tid=451 position snapshot was only
  requested when the DB said non-flat) until Tradeify auto-liquidated it 32 minutes later.
  `src/execution/order_manager.hpp`: client-id cancels are tracked (`client_only_cancels_`)
  and never purged as confirmed; `on_stop_server_mapped()` re-sends such a cancel by server
  id the moment the id arrives; `on_cancel_failed()` re-adopts the still-live stop (at its
  real level) while in a trade and cancels the replacement, or keeps the guard when flat;
  `net_qty_consistent()` + `NetReconciler` express "does the exchange agree with us".
  `src/execution/executor_main.cpp`: fills on our account for orders we do not track are
  routed into the order manager's stale-stop guards (FLAT → unwind/ghost-halt; in a trade →
  halt entries) instead of ignored; `Cancellation Failed` is handled; the tid=451
  subscription is unconditional on every start and reconnect; every update is reconciled
  against our state and a mismatch older than `net_mismatch_grace_ms` (new config,
  default 5000) is unwound once and halts entries; the broker's own `day_pnl` is checked
  against `daily_loss_limit` and halts + flattens (`RiskManager::halt_external`).
  Six regression tests replay the sequence (`tests/execution/test_order_manager.cpp`).
  **And the position feed itself never worked**: the whole log held zero tid=451 updates,
  because `RequestPnLPositionUpdates` was sent on the ORDER plant while Rithmic serves
  position/P&L on the PNL plant. The executor now opens a third session (`PNL_PLANT`
  login → tid=400 subscribe → tid=402 forced snapshot, `proto/rithmic.proto` gains 402/403),
  reads it in `pnl_loop`, heartbeats it, and halts entries (`pnl_plant_unavailable` /
  `pnl_subscribe_rejected`) when it is missing — no position truth, no trading. Verified
  live on tradeify: snapshot net 0 with 12 buys/12 sells, balance 24,584.52, day P&L
  -605.34 → broker guard halted at once.
  **Testable and drillable.** `src/execution/notification_router.hpp` holds the routing
  policy for unowned fills, cancel outcomes, the unwind plan (extra contracts → trade them
  away; position closed externally → `OrderManager::adopt_external_close`, never re-enter)
  and the broker-P&L check; `tests/execution/test_incident_replay.cpp` (new gate binary)
  replays the incident's own prices, ids and message order through it and asserts the
  position is closed within seconds in every variant. `nq_executor --drill orphan` +
  `scripts/drill_orphan.sh <account> recover|crash` run the same shape on the REAL account
  with one contract (strategy halted): an untracked BUY 1 after the exchange confirms flat,
  then the guards and the PNL-plant reconciliation must close it (PASS/FAIL, exit code,
  grid-notify); `crash` SIGKILLs the process before the unwind and proves the restart path.


### Added
- **Eleven more signal families in the trend engine, fleet 110 → 150** (founder: "add as
  many uncorrelated strategies with different variations"; `src/execution/trend_strategy.hpp`,
  `tests/execution/test_trend_strategy.cpp` 32 checks, `config/paper_fleet.json` +40).
  Trend: `trend_day` (recognises a trend day after N minutes — net move ≥ k×ATR and ≥ 80%
  of minute closes on one side of VWAP — then buys every VWAP / fast-EMA pullback),
  `failed_breakout` (turtle soup: a Donchian break that closes back inside within N bars
  is faded — the negative of the Donchian family), `keltner_ride`, `ichimoku`
  (Tenkan/Kijun/Senkou, cloud filter), `roc_momentum` (ROC in ATR units at a fresh
  extreme), `delta_trend` (price high confirmed by a session cumulative-delta high from
  the tick aggressor flag; divergence blocks), `fib_pullback` (38–62% retrace of the last
  impulse, resumption close). Mean reversion, the least correlated to everything above:
  `vwap_fade` (≥ k×ATR from VWAP then a turn back, target VWAP), `band_fade` (Bollinger
  close outside then back inside, target the mid), `rsi2_pullback` (Connors RSI-2 on the
  trend side of the slow EMA). Two generic overlays usable by ANY mode: `htf_tf_min` /
  `htf_ema` (higher-timeframe alignment gate in `can_enter`) and `chandelier_mult`
  (flatten k×ATR off the best price since entry). Bars now carry aggressor-buy volume.
  Replay 2026-09-21 (afternoon data only): 22 of the 40 new variants fired — losers
  `mr_vwap_fade_1m` −69.5, `fail_bo_10_1m` −52.0, `delta_trend_1m` −52.0; winners
  `trend_day_ema_1m` +100.0, `trend_tod_1530_close_drive` +46.5. Dashboard: analysis text
  for every mode (mean-reversion modes labelled as such), gate/exit rules, and
  coverage-aware silence reasons.

### Added
- **Four new models in the zoo (10 → 14)** (founder: "go for it"; dashboard
  `ui/services/models/`): **#11 exit_optimizer** — re-simulates every closed trade on its
  own recorded 1-minute path under a grid of break-even trigger / trail step / delay rules
  with the brokers' exact mechanics (incl. the live working-stop rule), chooses per engine ×
  session on earlier days and judges on later days against the live rule 3/10/300;
  **#12 signal_meta** — LightGBM classifier over the signal log (every base entry taken,
  with the book at the signal) predicting P&L > 0, with base rate and a gate backtest;
  **#13 overlay_uplift** — per overlay, the contexts (engine × session × spread × bid share)
  where the paired value vs the base is positive, bootstrap CI per context, regressor when
  ≥300 rows; **#14 fill_cost** — LightGBM regressor of the recorded book cost ($) from spread,
  book state, session, engine and hold time, vs the mean-cost baseline. All refuse below
  their minimum data and report a time-ordered hold-out; none is wired into trading.

### Added
- **Collector runs 24/7 with an external watchdog** (founder: "make sure that the collector
  runs 24/7 uninterrupted"; `scripts/collector_watchdog.sh`,
  `deploy/rithmic-collector-watchdog.{service,timer}`, installed as a user timer every
  2 min). Independent of the collector's in-process link watchdog: restarts the unit if it
  is not active or if the newest NQ tick is older than 120 s while CME Globex is open
  (Sun 18:00 → Fri 17:00 ET, daily halt 17:00–18:03 excluded), alerts once via grid-notify
  and once on recovery, rotates the append-only logs daily above 50 MB (copy + truncate,
  gzip), and writes `data/validation/collector_watchdog.json`. Drilled live: a forced
  stale threshold restarted the collector and alerted; the next run reported recovery and
  ticks resumed within seconds. Fleet audit: tick-feed and feed-hole checks are
  market-hours aware (closed market → warn, not fail) and show the watchdog's last run.
  State verified: units enabled + lingering, sleep-on-AC "nothing", no unplanned reconnect
  in 36 h; disk 93% used but the DB grows ~250 MB/day against 67 GB free.

### Changed
- **Live ORB allowed 5 trades a day** (`config/tradeify_config.json` `max_daily_trades` 3 → 5;
  founder: "add more trades a day to 5 live orb"). Worst case five full stops at 2 MNQ
  = −$340 plus $40 commission, inside the −$500 daily halt. Restarted flat before the open.
- **Live executor sized to 2 MNQ** (`config/tradeify_config.json` `qty` 1 → 2; founder:
  "make it 2 sure"). Per full 15-pt stop −$68, three stops −$204 (daily halt −$500),
  Monday's +96-pt trade would be +$376. Restarted flat at 07:05 ET before the open.

### Fixed
- **Paper trailing exits were tighter than live** (`src/paper/paper_broker.hpp`,
  `src/execution/order_manager.hpp` `exchange_stop()`, parity + broker tests): the live
  executor re-places its resting exchange stop only when the in-memory level is ≥
  `trail_step` beyond the last placed stop (cancel/resubmit suppression), and its software
  backstop watches the EXCHANGE stop — so the working live stop steps up in 10-pt jumps.
  The paper broker ratcheted every tick and exited at the in-memory level. It now keeps a
  `placed_stop_` with the same rule and exits against it; `stop_price_` stays the display
  value. The parity test now compares the two WORKING stops (0 ticks apart on all paths),
  and the golden file is re-frozen for this intended change (trail exits later, larger
  give-back — that is what live does). Board wording updated.

### Added
- **Validation system — every strategy, number and comparison has an independent check**
  (founder: "create a comprehensive plan … and create it"). Four layers:
  1. *Rules*: `tests/paper/test_parity_paper_vs_live.cpp` drives the paper broker and the
     LIVE `OrderManager` with the same config and price path and asserts the stop never
     differs by more than the tick snap, break-even fires on the same tick, and the exit
     reason matches (5 paths: BE-only long/short, trail long/short, plain stop). This is
     the test that would have caught the 2026-09-23 break-even mismatch. In hermes.
  2. *Numbers*: `scripts/golden_replay.sh` + `tests/golden/2026-09-22_rth_open.csv` — a
     frozen 09:25–11:00 window (830 trades across the 1,553-strategy fleet, bid/ask shadow
     included) replayed on every full `make hermes` and diffed trade-by-trade; `--twice`
     requires byte-identical output (determinism, verified). `make golden`,
     `make golden-freeze`. Fleet audit recomputes every strategy's n, wins, total,
     expectancy, profit factor and max drawdown in plain SQL and compares with the
     insights API (`Performance KPIs` section).
  3. *Live vs replay*: dashboard `ui/routers/validate.py` — `POST /api/cpp/validate/parity`
     replays the Globex day and matches each live trade to a replay trade (same strategy,
     direction, entry within 3 s), listing live-only, replay-only, P&L and exit-reason
     differences per engine; `GET /api/cpp/validate/status`. Scheduled in `ui/app.py`:
     fleet audit every hour, parity + audit at 18:30 ET, Telegram alerts via grid-notify on
     the first failure and on recovery (`data/validation/`).
  4. *Statistics*: the Compare leaderboard adds a bootstrap 90% CI and P(mean > 0) over
     per-base paired deltas and a verdict that stays "insufficient evidence" until ≥30
     paired signals across ≥2 sessions — direction is shown, decisions are withheld.
  Strategies page → Audit tab gains a Validation panel (golden, parity, hourly audit, hermes).

### Fixed
- **Paper break-even now matches the live executor** (`src/paper/paper_broker.hpp`,
  `tests/paper/test_paper_broker.cpp`): the paper broker moved the stop to break-even only
  after the 300 s trail delay, while `order_manager.hpp` moves it the first time MFE reaches
  `trail_be_trigger`, with no delay (the trail alone waits for the delay). Paper now does
  the same; the test that encoded the old rule was replaced by two that encode the live one.
  `PaperDb` seeding queries stay unscoped when no account label is set (tests, tools).
  Board wording for break-even / trailing corrected to the code.
- **Break-even on book flip could put the stop on the wrong side of the market**: a flip
  while the trade was under water moved the stop to entry+1 above price, which the paper
  broker then "filled" at a price better than reality. The overlay now moves the stop only
  when price is already beyond the break-even level (new broker test); its measured value
  is re-derived below.

### Fixed
- **Three honesty fixes found by auditing the book layer** (`paper_quote.hpp`, both brokers,
  dashboard `compare.py` / `paper.py`): (1) a book fill could look better than reality when
  the quote was stale during a spike — 246 of 1,668 replay trades beat the reported fill by
  more than $2; the honest fill is now never better than the print that triggered it
  (0 of 1,667 after), and the SQL back-fill applies the same floor. (2) "Take profit into
  pressure" fired 65 times at ~zero profit because slippage ate a one-tick gain; it now needs
  `book_tp_min_pts` (1.0) first. (3) The replay endpoint cleared audit trades but not audit
  signals, so gate values and blocked counts for the replay label accumulated across runs
  (they doubled between two runs); the signal log is cleared per replay too. Round-2 numbers
  were re-derived after the fixes.

### Added
- **Book overlays, round 2 — six more ways to use the bid/ask, as paired siblings** (founder:
  "lets try them"; `src/paper/paper_quote.hpp`, both brokers, `OrbConfig` paper knobs). Entry:
  `imbalance_max` (INVERTED gate — only when the book leans against the move; the round-1
  numbers showed the book at a breakout is contrarian). Management/exit: `book_exit_flip`
  (flatten when the book flips against the position), `book_be_on_flip` (stop to break-even
  on the flip, no trail delay), `book_tp_imbalance` (in profit and the book stacks in favour →
  take profit). Sizing: `book_size_agree` (+N contracts when the book agrees at fill).
  Execution: `fill_wait_secs` (wait up to N s for a 1-tick spread or a microprice lean).
  Siblings `__inv __bx __bbe __btp __sz __wait` for the 105 bases with ≥2 live trades →
  fleet 923 → 1553 (1.3% CPU, 30 MB). Compare page: entry gates are scored by "what they
  removed", exit/sizing/execution overlays by paired Δ P&L, with the book-exit count per
  sibling; a "Live executor vs the book" line gives the real account's slippage beyond the
  touch at signal time. Model features `bbo_imb_open15` / `bbo_imb_persist_open15`
  (opening-book pressure and its persistence). Unit test: 55 checks.

### Added
- **The paper fleet reads the book: honest fills, entry gates, a signal log, an
  order-book family, and ~300 sibling variants to compare against** (founder: "Honest
  paper fills, Entry gates on the signal engines, New signal families, Data-quality and
  execution analytics"). `src/paper/paper_quote.hpp` (new): `Quote`/`QuoteState` — spread
  in ticks, bid-share imbalance, microprice, freshness (5 s), the gates and the honest
  market fill. Both paper brokers now take the collector's BBO stream (`PaperDb::poll_bbo`,
  one-sided rows forward-filled; the runner applies quotes in tick-time order, live and in
  replay). **Every paper trade carries its bid/ask SHADOW fill** (`entry_bbo`, `exit_bbo`,
  `pnl_bbo_usd`, `spread_entry/exit_ticks`, `fill_model`; migration 013) whatever fill
  model it ran with — buy at ask, sell at bid, stops no better than the touch — so the cost
  of the book is measured on the same trade. `OrbConfig` gains paper-only knobs (no strategy
  logic touched): `fill_model` (`last_slip` default | `bbo`), `spread_gate_ticks`,
  `spread_gate_rel` (× rolling spread), `imbalance_min`, `microprice_lead`, `base_id`,
  `overlay`. A gated signal is logged, taken or `blocked:<reason>`, with the book at that
  instant, in the new `paper_signals` table — join a sibling to its base by time to see
  exactly what a gate removed. Trend engine: `on_quote` + mode `book_imbalance` (sustained
  bid share ≥ x for N s with a tight spread → with the pressure; flat when it normalises).
  Fleet 197 → 923: 179 bases (every strategy that has traded + every non-09:30 session variant) × 4
  overlays (`__sg` spread ≤ 1.5× rolling, `__imb` bid share 0.55, `__micro`, `__all`) +
  10 `book_imb_*` variants across sessions (one on `fill_model=bbo`); 3.7% CPU, 23 MB. Bases are untouched;
  siblings carry `base_id`/`overlay` in their params. Unit test: 49 checks incl. gates,
  fills and the imbalance mode. Replay of 2026-09-22 RTH across 923: 619 trades, all with
  shadow fills — reported avg $1.60/trade vs $0.57 at the book (≈ $1.03 spread cost at a
  2.2-tick entry spread); gates logged 619 taken / 172 blocked on imbalance / 52 on
  microprice. Dashboard: **Compare page** (`/compare`, `ui/routers/compare.py`) — honest-fill
  panel (same trades, reported vs at-the-book, by session / engine / strategy, winners that
  flip to losers), overlay leaderboard (better/worse/same bases, Δ P&L, paired Δ expectancy,
  signals blocked), base-vs-siblings table, and a signal-by-signal view per base (book at
  the signal, each sibling's decision and outcome). Replay reasons are sibling-aware ("gate
  removed every signal — imbalance ×3"); board analyses list the overlay rules; the fleet
  audit gains a "Book layer" section (shadow fill on every trade, sibling ⊆ base signals,
  shadow never better than reported). Model feature `bbo_spread_rel_1h` (spread regime).

### Changed
- **Paper fleet account envelope switched off** (`config/paper_fleet.json`
  `daily_loss_limit` / `trailing_drawdown_cap` = 0, both disable their check). 197 strategies
  × 1 MNQ on one $25k envelope is not an account: on 2026-09-22 the fleet ran +3.1k by 10:13
  and gave back 2.6k, the $1k trailing cap latched at the 18:00 rollover, every strategy was
  halted and the evening session gathered nothing. The risk unit is the per-strategy
  `strategy_daily_loss_limit` (−250/day) and the per-strategy max-drawdown KPI; the account
  envelope stays available for a curated live-sized subset later. Halt cleared with the
  fleet stopped (peak reset to equity).

### Fixed
- **Live executor took no trade on 2026-09-22: its session open had been rewritten to
  17:31** (`config/tradeify_config.json`, dashboard `cpp_engine.py go_live`). The go-live
  endpoint defaulted `open_in_minutes=20` and PATCHED `session_open_hour/min` into the
  account config file; the 17:30 ET go-live on 09-21 (single-feed switch) therefore left
  `session_open=17:31` on disk, the 24/7 unit reloaded it at 17:30, the ORB window
  17:31–17:36 sat inside the Globex halt, no range ever formed, and the executor logged
  "ORB building … (no range yet)" for the whole 09-22 session while the feed was complete.
  Config restored to 09:30 (`git checkout`), executor restarted flat at 18:04 ET. go-live
  now defaults to the RTH open; `open_in_minutes` / `session_open_*` are explicit-only test
  overrides and documented as persisting in the file. The fleet audit gains a "Live
  executor" section (session open must be 09:30, dry_run, trade_route, contract, today's
  ORB/trades) so a drifted config is red on the strategies page before the next open.

### Fixed
- **End-of-window flatten was batch-granular in replay** (`src/paper/paper_main.cpp`): the
  runner asked strategies to flatten once per poll batch on the wall clock (5,000 ticks ≈
  minutes of replay time), so a strategy whose window ends at 14:00 could be stopped out at
  14:04 in a replay while live (100 ms polls) would have flattened at 14:00:00 — audits did
  not match live. The check now also runs on every minute boundary of TICK time in both
  modes; verified: `mr_vwap_fade_5m_midday` exits `signal_flatten` at 14:00:00 (−3.0) instead
  of `stop` at 14:04:58 (−25.5). Found by the fleet audit (`scratchpad/audit_fleet.py`:
  every closed trade checked against its own strategy's window, flatten time, daily cap,
  P&L arithmetic, direction sign and MAE ≤ P&L ≤ MFE — 0 failures after the fix).
- Per-strategy KPIs (dashboard `insights.py`): expectancy, max drawdown of the cumulative
  curve, average hold, trades/day and a per-session split, shown on the strategies page.
- **Strategies page as a control centre** (dashboard `strategies/page.tsx`): four tabs —
  Fleet, Replay, Audit, Insights & KPIs — with live badges (audit fail/warn, replay traded
  count, trade count); the Fleet tab gains a search box (name, engine, any param), family
  filters (ORB / MTF / Trend / Mean reversion), session filters (RTH, pre-market, London,
  Asia, evening, Globex day, derived from each strategy's own window) and status filters
  (traded today / never traded / halted); each row's drawer shows its KPIs (expectancy,
  profit factor, max drawdown, hold, trades/day, win rate, MFE capture, sessions) and a
  "view trades on chart" link (`/chart?paper=<id>` deep link); the Replay tab gains presets
  (yesterday RTH, today so far, last overnight, last 24 h) and a name filter.
- **Chart page shows the fleet** (dashboard `chart/page.tsx`, `paper.py chart_trades`,
  `chart.py /api/data/range`): defaults to the Paper Fleet source over the collector's own
  tick window (`pg_start`/`pg_end`), overlays every strategy's entries and exits with one
  stable colour per strategy and the strategy name on the marker, unions the executor's
  real fills as `LIVE <account>`, groups the selector by engine, and adds a "Strategies in
  view" legend (n, W/L, P&L, open positions) that isolates a strategy on click.
- **Fleet audit on the strategies page** (dashboard `ui/routers/fleet_audit.py`,
  `GET/POST /api/cpp/fleet-audit[/run]`): the five audit sections (processes & feed, fleet
  state, trade integrity, model input data, KPIs) as a collapsible panel with a run button —
  seconds to run, no replay, no writes; the last result is cached and shown on load.

### Fixed
- **Top-of-book (BBO) had been silently dropped since the collector was written**
  (`proto/rithmic.proto`, `src/client.cpp`, `src/collector.cpp`). The collector subscribed
  `LAST_TRADE|BBO` on every connection, Rithmic acknowledged (`rp_code=0`) and streamed
  ~150 BestBidOffer frames a minute, but the proto carried invented field numbers
  (1542xx/1543xx) so every frame parsed with no bid and no ask and was dropped before
  the counter — `bbo=0` in every status line, 0 rows in `bbo`, and nothing said why.
  Verified on the wire with a raw-frame dump + `protoc --decode_raw`: bid 100022/100030,
  ask 100025/100031, orders 159000/159002, lean (micro) price 154909, is_snapshot 110121;
  presence_bits 1 bid / 2 ask / 4 lean. The "depth" request sent update_bits 64, which
  is HIGH_BID_LOW_ASK (template 153) — not depth; it is off by default now
  (`RITHMIC_MD_DEPTH_BITS`). ORDER_BOOK (bit 4, template 156) answers with an EMPTY book
  (presence_bits 0) on the Tradeify login, i.e. aggregated L2 is not entitled; depth-by-order
  (160) never arrives. Diagnostics kept: per-template frame counts in the status line,
  `ResponseMarketDataUpdate` rp_code logging, `RITHMIC_MD_DUMP_DIR` raw dumps,
  `RITHMIC_MD_EXTRA_BITS`. Dashboard: four top-of-book features
  (`bbo_spread_ticks_1m`, `bbo_imbalance_1m`, `bbo_microprice_dev_ticks`, `bbo_updates_5m`)
  in `features.py`, NaN for trades before the fix.

### Added
- **All-sessions fleet, 150 → 197** (founder: "want strategies to trade on all markets to
  gather more data per session"). The trend engine gains a session anchor
  (`session` = `rth` | `globex` | `window`: what VWAP, cumulative delta and the "session
  open" used by opening_drive / gap / trend_day are measured from) and entry windows that
  cross midnight (`win_start` > `win_end`, e.g. 2000–0230, with the flatten at the wrapped
  end). 47 new variants: **Asia** 20:00–02:30 (Tokyo-open ORBs, 21:30 HK-open momentum,
  Donchian, VWAP/band fades, Keltner, supertrend, NR7, RSI-2, delta, two MTF windows),
  **London** 02:30–07:30 (03:00 drive, Asia-range break, 03:30 EU-cash momentum, trend day,
  the full mode set, MTF), **US pre-market** 07:00–09:25 (08:30 data-release momentum,
  drive, fades, MTF), **US evening** 18:00–23:00 (Globex reopen drive, Donchian, fades,
  Keltner, RSI-2, MTF) and four **whole-Globex-day** trend followers on 15/60-minute bars.
  Every session now feeds the dataset; insights gain a per-session bucket
  (`by_session`, ET: Asia / Asia late / London / US pre-market / RTH open / midday / close /
  US evening) on the strategies page. Caveat recorded up front: overnight paper fills at one
  tick of slippage are optimistic in a thin book — trust the fill-quality model before
  sizing anything there.

### Fixed
- **Whole fleet halted `account_trailing_dd` on a phantom peak; seed queries read audit rows**
  (`src/paper/paper_db.{hpp,cpp}`, `src/paper/paper_main.cpp`). Two residues of the first,
  un-isolated replay on 2026-09-21: (1) it had written the phantom post-gap P&L into the LIVE
  `paper_account` row (peak 26,532 vs a real day peak of 25,472), so the persistent
  trailing-drawdown halt fired at the next restart and every strategy sat idle; the row is
  rebuilt from the label's own closed trades (equity = peak = 25,457.5). (2) `sum_pnl`,
  `sum_pnl_since` and `count_trades_since` matched on `strategy_id` alone — `paper_trades`
  is keyed by strategy across labels, so the 101 audit rows were seeding live daily trade
  counts, P&L and halts at every restart. All three are now scoped by
  `PaperDb::set_account_label(fleet.account_label)`. Operational note: the fleet persists
  its in-memory account state back to `paper_account` while running — repair the row with
  the unit STOPPED, or the repair is overwritten before the restart reads it.

### Added (earlier today)
- **Trend engine — 11 configurable trend modes, 28 fleet variants (fleet 82 → 110)**
  (`src/execution/trend_strategy.hpp`, `tests/execution/test_trend_strategy.cpp`,
  `src/paper/paper_main.cpp` engine `"trend"`, `config/paper_fleet.json`). One
  header-only `TrendStrategy` driven by `TrendConfig{mode, tf_min, win_start/win_end,
  allow_longs/shorts, exit_on_flip, time_stop_min, …}` builds 1-minute → `tf_min` bars
  in ET (a bar closes when its bucket's last minute completes) and emits the same
  `OrbSignal`s the ORB does, so it shares the plain `PaperBroker` (stop / BE / trail
  from the strategy's `OrbConfig` overrides). Modes: `donchian` (N-bar channel close),
  `ema_pullback` (fast/slow EMA, touch-and-resume), `vwap_trend` (retest of a sloping
  session VWAP), `opening_drive` (first N minutes' direction ≥ k×ATR, pullback entry),
  `gap_go` (open gap vs prior RTH close, unfilled after a wait), `pdhl_breakout`
  (prior-day or overnight high/low with volume), `squeeze` (Bollinger inside Keltner
  then a break), `supertrend` (band flip; opposite flip flattens and re-enters once
  flat), `nr7` (narrowest-of-N break), `rs_continuation` (NQ leads the ES reference
  feed by ≥ bp), `tod_momentum` (continuation at a clock time). 14-check unit test in
  the hermes gate. Replay audit 2026-09-21 (afternoon data only): 12 of 28 variants
  fired, with losers recorded (`trend_donchian_10_1m` −64.5, `trend_supertrend_7_3_1m`
  −51.0, `trend_rs_es_15m` −36.5) alongside winners.
- **Feed-gap guard in the paper engine** (`src/paper/paper_main.cpp`,
  `paper_config.hpp` `feed_gap_reset_secs` = 300). A hole in the tick stream longer
  than the threshold (collector down, forced logout, box asleep) now restarts the
  session state of every orb/trend strategy that is flat and not halted (daily trade
  counters re-seeded); open positions keep their stops, halts stay latched, MTF keeps
  its bar history. Why: on 2026-09-21 the feed had no ticks 09:33–11:01 ET, and the
  first tick back fired 36 "entries" across the fleet (an ORB range built on one
  minute of ticks, Donchian channels with a 90-minute hole) — all winners by
  construction of the jump, +$1,081 of phantom P&L. Replay of the same day with the
  guard: 62 trades / +1,059.5 → 26 trades / −21.5. Logged as
  `[PAPER] WARN feed gap …`. Applies identically in replay so audits match live.

### Fixed
- **Trend runners crashed the fleet at start-up (SIGSEGV, 20 systemd restarts)**
  (`src/paper/paper_main.cpp`): the trade-close hook and the position-resume path
  branched on `strategy` (ORB) vs "else bracket broker", so a `trend` runner
  dereferenced a null `PaperBracketBroker`. Both now branch on which broker exists;
  a resumed trend position also seeds the strategy's in-position flag
  (`TrendStrategy::seed_open_position`) so the flip-exit and time-stop see the leg.
- **Stop cancels were being refused by Rithmic (rp_code=1045) — every trailing-stop
  update left the superseded stop WORKING** (`proto/rithmic.proto`,
  `src/execution/executor_main.cpp`, `tools/cancel_stops_main.cpp`). `RequestCancelOrder`
  omitted `manual_or_auto` (tag 154710, the field new orders send as
  `manual_or_auto_select`); Rithmic answered each cancel with `ResponseCancelOrder`
  `rp_code=1045` and no notification, and the executor never parsed tid 317, so the
  refusal was invisible — 2026-09-21 on Tradeify, 9 stale SELL stops sat "trigger
  pending" behind 725 silently refused re-cancels. All cancel builders now send
  `manual_or_auto=2` (AUTO); verified live: all 9 cancelled within 200 ms.
  `cancel_stops` also cancels by Rithmic's `server_basket_id` (the client `MNQ-…` id
  is refused too), logs tid 317 responses, and bounds its close. This supersedes the
  "cancel ACK reverse map" fix, which could not have helped.
- **ORDER_PLANT login refusal no longer hammers Rithmic** (`src/execution/executor_main.cpp`):
  a rejected login (`rp_code=13` — returned both for "too many rapid logins / duplicate
  session" and for bad credentials) used to `co_return` into the 10s cycle loop, i.e. a
  fresh login every ~13s that kept 13 coming back on its own. The rejection is now logged
  with the server's text plus an audit row, and the cycle loop backs off 300s
  (`g_reconnect_delay_s`, reset to 10s on the next successful login).
- **SIGTERM works outside a live session.** `main()` set SIGINT/SIGTERM to `SIG_IGN` and
  relied on the session's `asio::signal_set`, which is only armed after ORDER_PLANT login —
  so `pkill -SIGTERM` was a no-op for an executor stuck in the connect phase or the
  reconnect sleep. Both now route to `handle_signal` (flag only), the sleep is sliced 1s,
  and the handler is re-armed before each sleep.
- **Subscription rejections log the server's reason** (order updates tid=309, market data
  tid=101) instead of just the numeric `rp_code`; a rejected order-update subscription
  also writes an `audit_log` error.

### Added
- **`pg` market-data source: the executor trades on the collector's Postgres ticks**
  (`RITHMIC_MD_PROVIDER=pg`; `orb_config.hpp` `md_provider`/`md_feed_symbol`/`md_poll_ms`,
  `executor_main.cpp` `pg_feed_loop`). A prop-firm login allows ONE TICKER_PLANT session,
  so the executor's own MD login and the 24/7 collector could not coexist (each kicked the
  other every ~35s on 2026-09-21). In pg mode the executor opens no MD session at all:
  `pg_feed_loop` polls `ticks` (symbol `md_feed_symbol`, default NQ, every `md_poll_ms`)
  from "now" (never replays history; the ORB is restored from `live_sessions`) and feeds
  the same `process_tick` handler the WebSocket loop uses. A stale-feed watchdog
  (`tick_timeout_s`, active window or in-position) halts NEW entries with reason
  `pg_feed_stale`, writes an `audit_log` error and fires `grid-notify`; the first tick
  after that unhalts. "MD connected" (`md_up()`) reports feed freshness in pg mode.
  Enabled for `tradeify` via `.env.tradeify` (`RITHMIC_MD_PROVIDER=pg`); verified live
  mid-session: ORB/trade count restored, order plant OK, ticks ~300 ms behind the wire.
- **24/7 collector as a systemd user unit** (`deploy/rithmic-collector-local.service`,
  installed to `~/.config/systemd/user/`, `Restart=always`): the local box's only
  Rithmic MD session. Feeds the paper fleet, the chart and pg-mode executors.
- **Whole local stack under systemd user units, enabled at boot, linger on**
  (founder: "lets have it running 24/7"): `deploy/paper-engine-local.service` and the
  template `deploy/nq-executor-local@.service` (EnvironmentFile `.env` + `.env.%I`,
  `Restart=always`, NO_DEPLOY guard, SIGTERM with a 45s stop window for the exit fill).
  The executor's own midnight-ET rollover plus the live_sessions/live_trades restore on
  restart make a wrapper unnecessary. The dashboard's Go Live / Stop / Paper ▶■ now drive
  the units when installed (`systemctl --user restart|stop`), so a stop is never undone
  by `Restart=always`; without the units the nohup path is unchanged.
- **Trade context dataset** (`migrations/011_trade_context.sql`, computed by the
  dashboard's new `ui/routers/insights.py`): for every closed live/paper trade, the
  opening-range size, entry minutes after 09:30, distance beyond the level at fill,
  pre-5/15-minute range and volume, overnight (Globex) range, open gap, day range at
  entry, hold time, MAE/MFE and MFE capture — all from the collector's `ticks`. Served as
  win-rate/expectancy buckets on the dashboard's /strategies page ("What good trades
  look like"). Buckets under 20 trades are flagged thin.
- **Trade-quality model** (dashboard `ui/services/trade_model.py`, LightGBM): a classifier
  for p(win) and a regressor for expected P&L over the trade-context features (+ the
  strategy's stop/trail and hour of day). Time-ordered hold-out (latest 30%), reported
  against the win-rate baseline, plus a "trade only what the model liked" replay on the
  hold-out and gain-based importances. Refuses to train below 60 closed trades or 12 of
  either class (today: 22 trades, 21W/1L → refused, by design). Endpoints
  `GET /api/cpp/insights/model`, `POST /api/cpp/insights/train`, `POST /api/cpp/insights/score`;
  auto-retrains daily 16:30 ET; model scores annotate best/worst trades on /strategies.
  Verified on a synthetic set with a planted signal (AUC 0.70 out-of-sample, planted
  drivers ranked top). **The executor does not consult it** — strategy logic untouched;
  wiring a gate is a separate, explicit decision.
- **Model zoo — ten analysis models** (dashboard `ui/services/models/`, page `/models`,
  API `/api/cpp/models[/train-all|/{name}/train|/{name}/predict]`, daily train-all
  16:30 ET), ranked by expected payoff: 1 day-type classifier (pre-open, from overnight
  bars), 2 trade filter, 3 adaptive stop & trail (quantile regression on MAE / MFE),
  4 breakout-failure (events mined from ticks at every opening-range cross), 5 variant
  selection (Thompson bandit over the paper fleet), 6 exit/stall model (trade paths
  rebuilt from ticks, 30 s samples, stall-rule replay), 7 regime clustering (k-means on
  hourly bars, P&L per regime per strategy), 8 fill-quality (live trades only),
  9 trade-management policy search (offline-RL baseline replaying real tick paths under a
  trail/BE/time-stop grid), 10 GRU sequence model on 1-minute bars. Shared rules in
  `base.py`: refuse below the model's minimum data, time-ordered hold-out only, baseline
  next to every score. All ten refuse on 2026-09-21 data (3 days of ticks, 22 trades) and
  all ten train correctly on synthetic sets. None is consulted by the executor.
- **Paper fleet 24 → 82 strategies** (`config/paper_fleet.json`, founder: "as many
  different, different times, different timeframes"): ORB at other session times (07:00
  and 08:30 pre-market, 10:00/10:30 second range, noon, 13:30, 15:00 power hour, 18:00 and
  21:00 Globex, 03:00 London, 04:00 EU — each with an eod/last-entry that keeps the session
  on one ET date), range lengths 1/2/30/60 min, entry/management rules (confirmation buffer,
  no-chase, trail-now/late, break-even variants, one-shot/five-shot, morning-only, cooldown,
  wide-stop/tight-trail, tight), and MTF scalper variants (HTF 5/30/60 min; flag-retest,
  sweep, onset, FVG, stochastic, all triggers; open/afternoon/Globex/London/all-day
  sessions; long-only/short-only; fixed 15/35 bracket; VWAP; long hold; no time stop;
  SMT on 30-min HTF). Every key is one the engines already parse; verified 82/82 active.
- **Feature builder + validation** (dashboard `ui/services/features.py`,
  `ui/services/data_quality.py`, `migrations/012_trade_context_features.sql`): per trade, a
  50-feature multi-timeframe vector (1/5/15/60-min bars: returns, realized vol, ATR,
  range position, EMA9−21, EMA slope, volume z, VWAP distance, plus session context)
  built ONLY from bars that closed before the entry — the builder asserts the invariant —
  stored in `trade_context.features` with a validation verdict (NaN-heavy / out-of-range
  rows flagged, not used blindly). Data-quality report per trading day (RTH coverage,
  gaps, out-of-order, duplicates, bad prints, spikes, ES parity, feed staleness); days
  under 80% coverage are excluded from the day-level models. Feature selection
  (`FeatureSelector` in models/base.py): NaN/constant drop, |corr|>0.95 pruning,
  permutation importance on a time-ordered validation tail — fitted on the training
  slice only, applied consistently at predict time — wired into the trade filter,
  adaptive risk, breakout, exit, fill-quality and day-type models.
- **Account-list verification after ORDER_PLANT login** (tid=302 `RequestAccountList` →
  303, new messages in `proto/rithmic.proto`; `ResponseLogin` gains `fcm_id`/`ib_id`).
  The executor adopts the fcm/ib Rithmic reports for the configured `account_id` and
  refuses to proceed (300s backoff, audit row) when that account is not in the login's
  list — which is exactly what `1088 user has no permission to this account` meant on
  2026-09-21: the Tradeify configs carried the Rithmic *username* (`RTU…`) as
  `account_id`; the tradeable account is the `RTG…` id the list returns.

### Changed
- `config/tradeify1_config.json`: `trade_contract` MNQM6 → MNQZ6 (June contract had
  expired; MD subscription failed `rp_code=7`, no ticks).
- `config/tradeify_config.json` + `config/tradeify1_config.json` (+ the `.env`
  `RITHMIC_ENV_TRADEIFY_ORDER_ACCOUNT` / `RITHMIC_TRADEIFY_ACCOUNT` aliases):
  `account_id` RTU989361488 → **RTG25785042011**, the account Rithmic's account list
  returns for this login (RTU… is the username). Verified live: order-update
  subscription now `rp_code=0`. Both labels are the SAME prop account — run only one;
  `tradeify` carries the 25K Growth limits (-500 / 1000), `tradeify1` the template's.

### Removed
- **`tradeify1` account label retired** (founder: "remove tradeify1"). It was a
  dashboard-created duplicate of the same Rithmic account as `tradeify` with the template's
  loose limits ($50k / -$1000 / $2000 vs the real 25K Growth -$500 / $1000). Config moved to
  `config/archived/tradeify1_config.json` (the dashboard ignores `archived/`), its env file
  and backup moved alongside (mode 600), its `live_position`/`live_sessions` rows deleted;
  it never closed a trade.

- **Paper-engine replay / audit mode** (`src/paper/paper_main.cpp`, `paper_db.*`; founder:
  "audit, validate and test to see all strategies are live taking trades, bad ones too"):
  `paper_engine --replay-from "YYYY-MM-DD HH:MM" --replay-to … [--account-label audit]`
  runs the whole fleet over RECORDED ticks with the engine clock driven by tick timestamps
  (EOD, day rollover), no sleeps, no control polling, then exits. `PaperDb::set_trades_only`
  isolates it: only `paper_trades` (label `audit`) is written, no strategy/position/daily/
  account rows, and every `load_*` returns empty so a replay never inherits the live
  fleet's day counts or positions. Dashboard: `POST /api/cpp/paper/replay {from,to}`,
  `GET /api/cpp/paper/audit`, "Replay audit" section on /strategies with per-strategy
  results and a stated reason for every silent strategy. Learning queries exclude the
  `audit` label. **Incident worth the line**: the first replay (before isolation) overwrote
  the live fleet's `paper_strategies.account_label` and doubled today's `paper_daily`
  counts, because those tables are keyed by `strategy_id` alone — a SECOND fleet label on
  this schema collides with the first. Repaired from `paper_trades`; the isolation flag is
  the fix, the shared key is the standing caveat.

### Operational notes
- **Collector + executor cannot share the Tradeify login.** With the `tradeify` executor
  live (MD + ORDER_PLANT), starting `build/rithmic_engine` (reads `RITHMIC_AMP_*`, aliased
  to the same Tradeify credentials) made Rithmic force-logout the executor's MD (tid=77)
  every ~35s. Collector stopped; it needs its own MD login before the chart's intraday
  ticks and the paper fleet can run alongside a live Tradeify executor.
- Local launches (`~/Desktop/bot` backend, `CPP_LOCAL=1`) used to `.`-source `.env` /
  `.env.<account>`; an unquoted password containing `<` was truncated silently and the
  executor looped on `rp_code=13` for hours. Values in both files are now quoted and the
  backend loads them literally (systemd `EnvironmentFile=` semantics).

---

## 2026-09-20 — Paper per-trade MAE/MFE (excursion tracking)

### Added
- **MAE/MFE per paper trade** (`src/paper/paper_broker.hpp`, `paper_bracket_broker.hpp`):
  both brokers track max adverse/favorable excursion (points) per leg on every tick
  (exit tick folded in) and persist `mae_pts`/`mfe_pts` on the `paper_trades` row.
  Columns added via idempotent ALTERs in `PaperDb::ensure_schema()` +
  `migrations/010_paper_mae_mfe.sql`.

---

## 2026-09-20 — Paper fleet manual control channel (paper_control)

### Added
- **DB-backed manual control channel** for the paper fleet: new `paper_control`
  table (`migrations/009_paper_control.sql`, also ensured by `PaperDb::ensure_schema()`)
  with `(id, strategy_id, action, created_at, consumed_at)` and a pending-row index.
  The dashboard INSERTs a row; the engine polls unconsumed rows once per second
  (in-order by id), applies the action, and stamps `consumed_at`. Actions: `disable`
  → `halt_trading("manual_disable")`; `enable` → `unhalt_trading("manual_enable")`,
  refused with a WARN when the strategy's RiskManager is halted (halt left in place);
  `flatten` → broker `flatten("manual", ...)` at the last known price (safe no-op when
  flat). Unknown strategy ids and unknown actions are WARN-logged and consumed so a
  bad row is never re-applied. Poll errors rate-limit to one WARN per error-state entry,
  same as `poll_ticks`. Works with the market closed — the main loop spins on zero ticks.

### Changed
- **Startup enabled-merge**: `paper_strategies.enabled` is now operator-owned — the
  config seeds it on first insert but `upsert_strategy` no longer overwrites it on
  conflict. A config-enabled strategy whose DB row says `enabled=false` is still built
  at startup but immediately halted (`manual_disabled`) so a dashboard disable survives
  engine restarts. Config-disabled strategies keep the existing skip behavior.

---

## 2026-09-20 — ES reference feed (SMT live) + fleet feed-symbol starvation fix

### Fixed
- **Paper fleet consumed zero ticks**: `paper_fleet.json` polled `symbol='MNQ'` while the
  collector writes `symbol='NQ'` (front-month feed). Every strategy had been silently
  starved since the fleet launched — hidden by the weekend close. New explicit
  `feed_symbol` fleet field (default = `symbol`): trade the micro label (MNQ P&L maths)
  on the NQ feed, same price series. Verified live: 24/24 strategies now consume ticks.
- **`poll_ticks` WARN spam**: a missing `ticks` relation logged one WARN per 100ms poll
  (thousands of lines during the test_db window). Now logs once per error-state entry.

### Added
- **ES reference feed for the MTF SMT/intermarket module** (Pine v5 §1.8, previously
  inert): `RITHMIC_EXTRA_SYMBOLS` (comma-separated) makes the collector subscribe extra
  symbols LAST_TRADE|BBO alongside the primary (no depth); `.env` sets `ES`. The paper
  engine polls `reference_symbol`, aggregates ticks into 1m bars (minute-rollover, same
  convention as the strategy's own bars) and fans them out via
  `MtfScalperStrategy::on_reference_bar` to strategies that wired a reference feed
  (`wants_reference_feed()`). New fleet variant `mtf_smt_v5` (trigger_mode `smt`,
  `use_smt_entry`, reference ES, positive expected correlation) — fleet now 24.
- 4 new MTF tests: SMT bull divergence fires long, SMT inert without feed, correlation
  gate blocks uncorrelated reference, gate passes correlated/up-trending reference
  (37/37 green). End-to-end smoke over the weekend: synthetic NQ+ES ticks injected into
  `ticks` (source='synthetic', deleted after) → collector subscribed ES, engine logged
  `Reference feed wired (ES) — SMT machinery live`.

---

## 2026-09-19 — Paper fleet engine + MTF scalper port + collector heartbeat fix

### Added
- **Paper fleet** (`src/paper/`): local paper-trading engine running 20+ strategies
  (ORB variants + MTF scalpers) on a single account, fed by the PG tick stream — no
  per-strategy Rithmic sessions. Tables `paper_strategies/paper_positions/paper_trades/
  paper_daily/paper_account` (`migrations/007_paper_fleet.sql`), NOTIFY channel
  `paper_update`, config `config/paper_fleet.json`. Two broker modes: ORB-style exits
  (`paper_broker.hpp`) and strategy-driven brackets (`paper_bracket_broker.hpp`).
- **MTF Scalper** (`src/execution/mtf_scalper_strategy.hpp` + config): C++ port of the
  Pine v6 strategy, 33 unit tests (`tests/execution/test_mtf_scalper.cpp`). SMT filter
  disabled (no DXY feed locally). `auto_mode_flag_fix` defaults to intended semantics.

### Fixed
- **Collector weekend death spiral** (`src/client.cpp`): `receive_loop` no longer cancels
  the Beast read on heartbeat timeout; a sibling `link_watchdog` coroutine owns all
  heartbeat sends and closes the socket only after 2.5× heartbeat-interval silence.
  `LoginError` carries `rp_code` — 13 retries every 300s, other codes terminal.
- **Paper engine correctness**: ORB strategies now receive `notify_trade_filled` (was
  capped at 1 trade/day); bracket broker clears stale phantom exits; reversal flips
  supported; MTF halt resets at day rollover; restart-resume flattens at entry instead
  of feeding stale state; `MtfScalperStrategy::seed_state` added; daily-loss double
  count and `init_bracket` ratchet fixed.
- **`test_db` destroyed live data**: the suite created `ticks_test` then renamed it over
  the production `ticks` table and dropped `ticks`/`audit_log` on teardown. All tests now
  run inside an isolated `rithmic_test` schema via `options='-c search_path=rithmic_test'`
  on the connstr, recreated fresh at start and dropped at exit; catalog queries pinned to
  `schemaname/table_schema = 'rithmic_test'`. Verified: production row counts identical
  before/after a full run with the live collector writing.
- **Account mismatch**: `RITHMIC_TRADEIFY_ACCOUNT` and `RITHMIC_ENV_TRADEIFY_ORDER_ACCOUNT`
  in `.env` pointed at `RTSL25815692164`; aligned to the real Tradeify 25K account
  `RTU989361488` (matches `config/tradeify_config.json`).

---

## 2026-09-18 — Config/schema/doc drift fixes + local mode docs

### Changed
- **live_sessions primary key**: promoted from `(session_date, instrument, strategy)` to
  `(session_date, account_label, instrument, strategy)` locally, reusing the existing
  `live_sessions_acct_inst_strat_idx` unique index (`ADD PRIMARY KEY USING INDEX` — no table
  rewrite, brief lock). Two accounts trading the same instrument on the same day no longer
  collide. Migration `migrations/006_live_sessions_account_pk.sql` (idempotent `DO $$` guard)
  added for Oracle — **not run anywhere but local**.
- **Trade routes**: `trade_route` set to `"simulator"` in `config/MNQ_config.json`,
  `config/MES_config.json`, `config/MYM_config.json` (was `"Rithmic Order Routing"`, the route
  that silently cancels orders). `config/live_config.json` untouched (already `"simulator"`, frozen).
- **`.env.tradeify1`**: added `RITHMIC_TRADEIFY1_SYSTEM="Tradeify"` and
  `RITHMIC_TRADEIFY1_URL="wss://rprotocol-mobile.rithmic.com:443"` — executor was falling back
  to system `LegendsTrading` + wrong URL.
- **`audit_daemon`** (`src/audit_daemon_main.cpp`):
  - `write_metrics` INSERT fixed to match the real schema: `quality_metrics(metric, value,
    labels_json, ts)` (was nonexistent `labels`/`recorded_at` columns).
  - Config checks now honor `AUDIT_CONFIG_PATH` (default `config/live_config.json` preserved).
  - Data-freshness check queries `AUDIT_TICK_SYMBOL` (default `NQ`, matching the collector's
    `RITHMIC_SYMBOL`) instead of hardcoded `MNQ`.
- **Tradeify 25K config** (`config/tradeify_config.json`): `starting_balance` 25000,
  `trailing_drawdown_cap` 1000, `daily_loss_limit` -500, `trade_contract` `MNQZ6`,
  `trade_route` `"simulator"`, `order_env_prefix` `RITHMIC_TRADEIFY`.

### Removed
- **Legacy tables dropped locally**: `nq_trades`, `nq_session`, `nq_position` — all 0 rows,
  superseded by `live_trades` / `live_sessions` / `live_position`; nothing wrote to them.

### Docs
- **CLAUDE.md**: new "Local mode" section — dashboard `:3000`, backend `:8080` with
  `CPP_LOCAL=1` spawning collector + executor as `nohup` subprocesses; `deploy/*.service`
  are Oracle-only; warning to kill local executors before Oracle failback (no cross-host
  single-writer guard yet).
- **RUNBOOK.md**: per-account configs throughout — `nq_executor@tradeify` /
  `nq_executor-24x7@tradeify` (was nonexistent `nq_executor@RTH` / `nq_executor-24x7@default`);
  dry_run edits now target `config/tradeify_config.json`, with a note that frozen
  `config/live_config.json`'s `dry_run` is not read by any binary.
- **DATA.md**: `ticks.source` is no longer "Always `amp_rithmic`" — provider is Tradeify now.
- **scripts** (`hermes_lifecycle.sh`, `agents/deploy_manager.sh`, `provision_oracle.sh`):
  default Oracle service `nq_executor@RTH` → `nq_executor@tradeify`; provisioning checklist
  points at `config/tradeify_config.json`.

### Known issues
- `config/tradeify_config.json` and `config/tradeify1_config.json` share
  `account_id` `RTU989361488` — two configs point at one Rithmic account. Left unchanged
  pending a second account; do not run both executors simultaneously.

---

## 2026-05-09 — Hermes full lifecycle + multi-agent fleet

### Added
- **Hermes lifecycle** (`scripts/hermes_lifecycle.sh`): time-aware CI loop with 4 phases keyed to
  Eastern market hours — PRE_MARKET (fleet + deploy), PRE_SESSION (fast + Oracle health),
  SESSION (fast every 30 min, no deploy), POST_SESSION (fleet + session post-mortem + push),
  OVERNIGHT (fast every 90 min). Makefile targets: `hermes-lifecycle`, `hermes-lifecycle-once`,
  `hermes-lifecycle-local`.
- **`doc-syncer` fleet agent**: 5th specialist agent that audits all docs (CLAUDE.md, CHANGES.md,
  DATA.md, RUNBOOK.md) and Obsidian decisions against current code, fixes stale content, and
  creates missing decision notes automatically on every fleet run.
- **Obsidian vault** (`~/obsidian/rithmic/`): full vault setup with `.obsidian/` config (core
  plugins, daily notes, graph colors), templates (daily, session, decision), pre-seeded decision
  notes (simulator route, trail_be_offset, cancel+resubmit), and daily digest auto-generation.
- **`scripts/obsidian_daily.sh`**: generates/updates daily digest note aggregating all hermes runs
  and open audit warnings for the day.
- **`scripts/obsidian_session.sh`**: pulls trade data from PostgreSQL and writes a session
  post-mortem note. Accepts optional `DATE=YYYY-MM-DD` argument.
- **Makefile targets**: `hermes-note`, `hermes-fleet`, `hermes-fleet-fast`, `hermes-lifecycle`,
  `hermes-lifecycle-once`, `hermes-lifecycle-local`, `obsidian-daily`, `obsidian-session`.
- **Weekly digest**: lifecycle generates `daily/week-YYYY-WW.md` automatically on Fridays
  post-session with hermes health stats and session P&L summary.

### Removed
- ncurses dashboard (`src/dashboard.cpp`, `find_package(Curses REQUIRED)`) — UI lives in
  `bot/frontend` (Next.js). Removing also drops ncurses as a hard build dependency on Oracle.

---

## 2026-05-09 — Hermes codebase cleanup + doc refresh

### Removed
- **Dead callback machinery**: `OrderModifyCallback`, `modify_cb_`, `set_modify_callback()`,
  and `send_modify_order()` — the modify path was registered but never invoked; the executor
  uses cancel+resubmit instead. Removed from `order_manager.hpp`, `executor_main.cpp`, and both test fixtures.
- **Unused variable**: `constexpr int OFFSET = 20` in `executor_main.cpp` (shadowed by `UNWIND_OFFSET_TICKS`).
- **15 stale files**: old audit fragments (`docs/audit_gap_T{1,2,3}.md`, `AUDIT_GAP_REPORT.md`,
  `audit_gap_coordinator.md`), superseded deploy files (`deploy/nq_executor.service`, `deploy/update.sh`),
  archived configs (`config/legends_config.json`, `config/archived/tradeify_config.json`),
  orphaned scripts (`backup_pg.sh`, `cpp_build_check.sh`, `migrate_account_label.sql`, `validate-remote.sh`),
  stale docs (`docs/architecture.html`), untracked artefacts (`ticks.wal`, `rithmic.duckdb`, two `.docx` playbooks).

### Docs
- **RUNBOOK.md**: Full rewrite — Python-era workflow replaced with C++ operator procedures.
- **DATA.md**: Fixed unique index definition (5-column, not 3); removed Python psycopg2 example; updated file layout.
- **CLAUDE.md**: Fixed key files table (removed deleted `nq_executor.service`, added `nq_executor_24x7@.service`); removed "never push mid-session" rule.
- **engine_architecture.html**: Corrected audit check count (20 → 17 everywhere).

---

## 2026-05-04 — Hermes iteration 36 — dry-run full ORB cycle verified + FORCED_LOGOUT root cause fixed

### Fixed
- **Oracle session conflict**: Production `nq_executor` on Oracle VM was holding an
  active TICKER_PLANT session for `PAPA121797704102` (LegendsTrading), causing
  immediate FORCED_LOGOUT on every local dry-run connection. Stopping Oracle service
  releases the Rithmic session; local executor connects cleanly.
- **`src/execution/executor_main.cpp`**: Added 3-second ASIO-awaitable cooldown after
  FORCED_LOGOUT (tid=77) before reconnecting, preventing rapid reconnect storms from
  hammering the Rithmic server.
- **`src/execution/executor_main.cpp`**: Removed system-info probe from the MD reconnect
  loop — probe is only needed at initial startup. Probe→close→reconnect during each
  reconnect was adding unnecessary session churn.
- **`bot/frontend/src/app/live/page.tsx`**: Fixed `ReferenceError: cfg is not defined`
  — `cfg` state lives inside `EnvironmentCard`, not `LivePage`. Removed the
  `cfg?.dry_run` references from the Order status span; `op_connected=true` in dry-run
  (set by the C++ fix) is sufficient to show green "Connected".

### Added
- **`src/execution/executor_main.cpp`**: Executor now shuts down cleanly when the daily
  trade limit is reached and position is flat. After the last trade closes, logs
  `"Daily trade limit reached (N/N) — shutting down"`, flushes audit, sets
  `g_running=false` and stops the io_context. Previously the process stayed alive until
  EOD flatten time even when no further trades could be taken.

### Verified
- Full ORB dry-run cycle end-to-end: MD connected → 2-min range built (27861–27877)
  → SHORT breakout at 27860.75 → BE+offset trail → stop exit → DB write → 3 trades
  completed, +$2.00 daily P&L, daily limit respected, executor self-terminated.

---

## 2026-05-04 — Hermes iteration 35 — MD connection architecture restore + live page fix

### Added
- **`scripts/use-env.sh`**: Bash replacement for deleted `use_env.py`. Reads
  `RITHMIC_ENV_{NAME}_{ORDER,MD}_*` blocks and writes active aliases used by the
  C++ executor: `RITHMIC_LEGENDS_*` → ORDER_PLANT, `RITHMIC_AMP_*` → TICKER_PLANT.
  Applies per-env JSON config overrides via `jq`. No Python — pure bash.

### Fixed
- **`src/execution/orb_config.hpp`**: Reverted MD credential reading back to
  `RITHMIC_AMP_*` (original design). The `RITHMIC_MD_PROVIDER` dynamic lookup
  added in commit 7314556 broke compatibility with the env switcher pattern.
  Legends/Tradeify use WebSocket; AMP uses C++ R|API+ SDK.
- **`src/execution/executor_main.cpp`**: Executor now creates the `audit_log` table
  on startup via its own `audit_conn` (previously the table was only created by the
  `rithmic_engine` tick collector schema, not by `nq_executor`). Eliminates
  `relation "audit_log" does not exist` error flood during audit flush.
- **`src/execution/executor_main.cpp`**: MD plant system info probe now logs all
  available Rithmic system names and warns if the configured system is not in the
  list — aids diagnosis of login failures.
- **`src/execution/executor_main.cpp`**: `PQexec()` calls for audit schema creation
  now check result status and log errors instead of silently discarding failures.

### Infrastructure
- **`bot/.env`**: Set `CPP_PG_HOST=127.0.0.1 CPP_PG_PORT=5432` so the live page
  WebSocket (`/ws/cpp`) reads from local PostgreSQL during dry-run testing. The
  executor dry-run writes to local PG; the frontend now sees live position + price.
- **`bot/.env`**: Set `PG_PORT=5432` so `live.py` REST endpoints also read from
  local PG instead of Oracle SSH tunnel during local development.
- **AMP out of credits workaround**: Configured Legends credentials in `RITHMIC_AMP_*`
  with `USE_RAPI_SDK=OFF` (WebSocket mode). In dry-run, ORDER_PLANT is not opened
  so no session conflict; Legends TICKER_PLANT connects successfully. For live trading
  with real orders, AMP credits must be restored (or Tradeify MD configured).

### Results
- Hermes: **7/7 PASS** (build + 4 unit tests + db test + audit_daemon)
- Dry-run verified: live page at localhost:3000/live shows `md_connected=true`,
  live MNQ price (27810+), session equity, ORB state — all updating in real-time.

---

## 2026-05-04 — Hermes iteration 34 — OrderManager tests + silent failure fixes

### Added
- **`tests/execution/test_order_manager.cpp`** (19 tests): First test coverage for
  `OrderManager` — previously the most critical untested component. Covers the
  complete position state machine: FLAT → ENTRY_PENDING → IN_TRADE → exit lifecycle,
  rejection retry logic (3-strike rule → entry halt), trailing stop activation,
  software SL fallback, PnL calculation (long/short), dry-run auto-fill, MFE/MAE
  tracking.
- **CMakeLists.txt**: Added `test_order_manager` build target and CTest entry.
- **scripts/hermes.sh**: Added `test_order_manager` to unit test loop and build targets.

### Fixed
- **`src/execution/executor_main.cpp`**: 16 `ParseFromString()` calls were ignoring
  the bool return value — corrupted/truncated protobuf messages would silently
  produce zero-value fields. All calls now check the return and `continue` on failure.
- **`src/execution/orb_config.hpp`**: `load_dotenv` opened a `std::ifstream` without
  checking if the file opened successfully. Added `if (!f) return;` guard.
- **`src/db.cpp`**: `ensure_schema()` now closes stale open sessions (>2 h, no
  `ended_at`) on startup, eliminating the `session_health WARN` in `audit_daemon`
  that appeared after process crashes.

### Results
- Hermes: **7/7 PASS** (build + 4 unit tests + db test + audit_daemon)
- Audit daemon: **13 PASS / 0 FAIL / 0 WARN** (session_health WARN resolved)

---

## 2026-05-04 — Python purge + C++ Hermes runner

### Removed
- All Python files (`.py`), Python test suites, `requirements*.txt`, `pytest.ini`,
  `strategy/`, `ui/`, and all Python scripts from `scripts/`.
- `deploy/audit_daemon.service` and `deploy/live_trader.service` (dead / non-production).
- `scripts/quality_gate.sh` and `scripts/run_fast_tests.sh` (Python-dependent wrappers).

### Added
- **`scripts/hermes.sh`**: C++-only Hermes CI runner (build → unit tests →
  audit_daemon) replacing `scripts/hermes_session.py`. Writes
  `data/hermes_findings.json`. Supports `--fast` flag to skip DB test.

### Changed
- **`Makefile`**: fully rewritten with C++-only targets (`build`, `configure`,
  `test-unit`, `test`, `hermes`, `hermes-fast`, `push-eod`, `deploy`, `deploy-dry`,
  `clean`). No Python dependency.
- **`CLAUDE.md`**: rewritten for C++-only stack. Audit daemon explicitly documented
  as local/testing only — not deployed to Oracle.

### Architecture note
- Production (Oracle) runs `rithmic_engine` + `nq_executor` only.
- `audit_daemon` is a local-CI tool — never deployed to Oracle.

---

## 2026-05-04 — Hermes iteration 33 — cmd_status and cmd_verify test coverage

### Added
- **`tests/test_use_env.py`**: 9 new tests covering 2 previously-untested public
  functions in `scripts/use_env.py` (file grows from 21 → 30 tests):
  - `cmd_status` (5 tests): active env appears in output; password is masked as `***`;
    unset values show `(not set)`; available envs listed; warning when no envs found.
  - `cmd_verify` (4 tests): unknown env prints ERROR; missing credentials → SKIP;
    subprocess mocked — exit 0 → PASS; exit non-zero → "CHECK OUTPUT" message.

### Metrics
- Tests: 747 (+9); fast gate collects all 747
- All gates green (mypy 18 files, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 32 — hermes_session test coverage

### Added
- **`tests/test_hermes_session.py`** (22 tests): first dedicated coverage for
  `scripts/hermes_session.py`. Covers all 6 public functions via `_run` mocking:
  - `_run` (3 tests): `TimeoutExpired` → `(-1, "TIMEOUT…")`; `FileNotFoundError` →
    `(-2, "…not found")`; stdout+stderr combined.
  - `check_tests` (7 tests): PASS/FAIL by `passed`/`failed`/`error` counts; skipped
    parsed; `check` field reflects `fast` flag; failure lines extracted from output.
  - `check_mypy` (3 tests): PASS when clean; FAIL with `error_count`; check name.
  - `check_ruff` (3 tests): PASS by exit code 0; FAIL with issue extraction;
    indented context lines not counted.
  - `check_audit` (3 tests): PASS/FAIL by `failed` count; zero when no regex match.
  - `git_status` (3 tests): uncommitted file count; recent commits parsed;
    empty output → zeros.

### Metrics
- Tests: 738 (+22); fast gate collects all 738
- All gates green (mypy 18 files, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 31 — no_deploy test coverage; final annotation sweep

### Added
- **`tests/test_no_deploy.py`** (20 tests): first dedicated coverage for
  `scripts/no_deploy.py`. Covers all 5 public functions:
  - `is_locked` (2 tests): absent → False; present → True.
  - `set_lock` (4 tests): creates file; payload contains reason and timestamp; overwrites.
  - `clear_lock` (3 tests): removes file; no-op when absent; leaves nothing.
  - `get_lock_reason` (5 tests): None when absent; returns reason; includes timestamp;
    non-JSON plain-text fallback; empty JSON object handled.
  - `lock_required` (6 tests): allows when unlocked; sys.exit(1) when locked; both
    `@lock_required` and `@lock_required(path=...)` call forms; `functools.wraps`
    preserves `__name__`; positional args passed through.

### Improved
- **`live_trader.py`**: annotated the `load_dotenv` fallback stub (`-> None`).
- **`scripts/flatten.py`**: annotated the inner `on_notify` closure
  (`n: object, -> None`).
- **`scripts/no_deploy.py`**: annotated the inner `wrapper` closure (`-> object`).
  All three were the last remaining unannotated public-name functions across the
  18 mypy-covered files.

### Metrics
- Tests: 716 (+20); fast gate collects all 716
- All gates green (mypy 18 files, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 30 — test coverage for audit_daemon helpers

### Added
- **`tests/test_audit_checks.py`**: 12 new tests covering 4 previously-untested public
  functions in `scripts/audit_daemon.py`:
  - `check_log_file_sizes` (4 tests): missing LOG_DIR → INFO; empty dir → INFO;
    files under 200 MB → PASS; any file over 200 MB → WARN.
  - `log_failure` (2 tests): FAILURE line appended to fail file; `LOG_DIR` created
    when it doesn't exist.
  - `write_metric` (2 tests): INSERT INTO `quality_metrics` called with correct args;
    DB errors do not propagate.
  - `write_event` (2 tests): INSERT INTO `audit_log` called with correct args;
    DB errors do not propagate.

  All new tests use `monkeypatch.setattr(audit_daemon, "LOG_DIR", ...)` and
  `monkeypatch.setattr(audit_daemon, "FAIL_FILE", ...)` for file isolation, and
  `MagicMock()` connections for the DB-writing helpers.

### Metrics
- Tests: 696 (+10); fast gate collects all 696
- All gates green (mypy 18 files, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 29 — complete parameter annotation sweep; module-level pytest marks

### Improved
- **`live_trader.py`**: annotated two remaining unannotated parameters:
  `_handle_shutdown(frame: object)` (signal handler frame — widened to `object`
  per stdlib convention) and `_on_exit(exit_ts: datetime.datetime)`.
- **`scripts/audit_daemon.py`**: annotated `conn: Any` on 9 functions that previously
  had bare untyped `conn` parameters: `process()`, `check_data_freshness()`,
  `check_rejection_rate()`, `check_gap_count()`, `check_session_health()`,
  `check_pnl_sanity()`, `check_slippage_sanity()`, `check_trade_table_consistency()`,
  and `run_all_checks()`.
- **`migrate_parquet.py`**: annotated 5 remaining gaps — `_load_env() -> None`,
  `_connect() -> Any`, `_save_progress(p: dict) -> None`, `_load_file_fast(conn: Any)`,
  `_load_file(conn: Any)`.
- **`tests/test_features.py`**, **`tests/test_audit_data.py`**,
  **`tests/test_audit_system.py`**, **`tests/test_use_env.py`**: added module-level
  `pytestmark = pytest.mark.fast` to all four files that previously relied on
  per-function `@pytest.mark.fast` decorators. Module-level marks are idiomatic,
  prevent accidental unmarked tests when new functions are added, and are consistent
  with all other test files in the project.

### Metrics
- Tests: 686 (unchanged); fast gate still collects 686/695 correctly
- All gates green (mypy 18 files, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 28 — Optional[] modernization across all mypy-covered files

### Improved
- **`models.py`**: replaced 19 `Optional[X]` usages with modern `X | None` union
  syntax (PEP 604); removed `from typing import Optional` import entirely.
- **`live_trader.py`**: replaced 10 `Optional[X]` usages (function signatures and
  class attribute annotations) with `X | None`; removed `Optional` import.
- **`go_live.py`**: replaced 2 `Optional[X]` usages with `X | None`; removed
  `Optional` import.
- **`scripts/no_deploy.py`**: replaced 5 `Optional[X]` usages with `X | None`;
  removed `Optional` from the `from typing import ...` line.
- **`scripts/eod_summary.py`**: replaced 1 `Optional[float]` → `float | None`;
  removed `from typing import Optional`.

  All changed files already had `from __future__ import annotations`, so the
  `X | None` syntax is valid at runtime for all supported Python versions.

### Metrics
- Tests: 686 (unchanged)
- All gates green (mypy 18 files, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 27 — mypy 18 files, full return annotation sweep

### Improved
- **`scripts/hermes_session.py`**: added to mypy target list (17 → 18 files); the script
  already passes mypy cleanly — coverage was simply missing.
- **`scripts/contamination_audit.py`**: annotated all 15 previously-unannotated public
  functions — `check_no_negative_shift()`, `check_dedup_index_in_source()`,
  `check_validator_price_bounds()`, `check_sentinel_exists()`, `check_wal_crash_recovery()`,
  and all 9 DB-dependent `check_*` functions — as `-> list[dict]`; annotated `conn`
  parameters as `conn: Any`; annotated `main() -> None`.
- **`scripts/audit_daemon.py`**: annotated `write_metric() -> None` and
  `write_event() -> None` — the only two unannotated public functions in the file.
- **`scripts/no_deploy.py`**: added `# type: ignore[misc]` to the inner `wrapper()`
  closure (generic `*args/**kwargs` wrapper without concrete signature) so mypy
  reports it cleanly rather than requiring a concrete overload.

### Metrics
- Tests: 686 (unchanged)
- Mypy targets: 17 → 18 files
- All gates green (ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 26 — standards check tests, pipeline_run tests, future imports

### Added
- **`tests/test_pipeline_run.py`**: 31 new fast tests for `scripts/pipeline_run.py`
  — covering `_fmt_time()` (6 edge cases), `PipelineReport.total_s`, `run_stage()`
  (success / error / cache-hit / no-cache paths), `SessionMetrics.win_rate` and
  `avg_pnl` (zero-trade edge cases), `MLComparisonReport._agg()` (empty / single /
  multi-session), `run_ml_comparison()` mock mode, `_load_comparison_store()` (missing
  file, corrupt JSON, valid file), and the save/load round-trip.
  `pipeline_run.py` had zero prior test coverage.
- **`tests/test_standards_check.py`**: 39 new fast tests for
  `scripts/cpp_standards_check.py` and `scripts/python_standards_check.py`
  — covering `_resolve_scope()` (glob expansion, dedup), `_is_excluded()` (name
  patterns, build prefix, wildcards), `_scan_regex_absent()` (no violation, violation
  found, comment skipping, known_violations downgrade to WARN, invalid regex, excluded
  files), `_scan_regex_present()` (compliant, missing, invalid regex), and
  `run_rules()` dispatch for all check types plus unknown-check SKIP.
  Both scripts had zero prior test coverage.

### Improved
- **`scripts/cpp_standards_check.py`**: added `from __future__ import annotations`.
- **`scripts/python_standards_check.py`**: added `from __future__ import annotations`.
- **`scripts/formula_audit.py`**: added `from __future__ import annotations`.
- **`scripts/cross_system_audit.py`**: added `from __future__ import annotations`.
  All four scripts were the last production scripts in `scripts/` lacking PEP 563
  lazy-annotation support.

### Metrics
- Tests: 632 → 686 (+54)
- All gates green (mypy 17 files, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 25 — config_schema_audit tests, future import

### Added
- **`tests/test_config_schema_audit.py`**: 7 new fast tests for `run_audit()` and
  `_result()` in `scripts/config_schema_audit.py` — covering import failure (FAIL
  CRITICAL), missing config file (FAIL CRITICAL), valid config (PASS), schema
  violations (FAIL with parsed field errors), and the unparseable-error fallback.
  `config_schema_audit.py::run_audit()` had zero prior test coverage.

### Improved
- **`scripts/config_schema_audit.py`**: added `from __future__ import annotations`
  for consistency with all other scripts in the repo.

### Metrics
- Tests: 625 → 632
- All gates green (mypy 17 files, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 24 — mypy 17 files, migrate_parquet and flatten annotations

### Fixed
- **`migrate_parquet.py`**: fixed 3 mypy errors caused by the ternary assignment
  `progress = {...} if args.reset else _load_progress()` producing a union type
  that confused dict-access inference.  Added `from typing import Any`, annotated
  `_load_progress()` as `-> dict[str, Any]`, and explicitly typed the `progress`
  variable as `dict[str, Any]`.  Also annotated `main()` as `-> None`.

### Improved
- **`scripts/flatten.py`**: added `from __future__ import annotations`; annotated
  `parse_args(argv: list[str] | None = None) -> argparse.Namespace` and
  `async def run(stop_basket: str) -> None`.
- **`scripts/hermes_session.py`**: mypy target list expanded 16 → 17 files
  (added `migrate_parquet.py`).

### Metrics
- Tests: 625 (unchanged)
- Mypy targets: 16 → 17 files
- All gates green (ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 23 — mypy full-sweep 16 files, CLAUDE.md fix

### Improved
- **`scripts/hermes_session.py`** mypy target list expanded from 11 → 16 files:
  added `scripts/use_env.py`, `scripts/no_deploy.py`, `scripts/flatten.py`,
  `scripts/config_schema_audit.py`, `scripts/pipeline_run.py`.  All 16 pass
  `--ignore-missing-imports --disable-error-code=import-untyped` cleanly —
  mypy now covers every non-test Python script in the repo.

### Fixed
- **`CLAUDE.md`**: corrected audit daemon description from "22-check" to "23-check".

### Metrics
- Tests: 625 (unchanged)
- Mypy targets: 11 → 16 files (full script coverage)
- All gates green (ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 22 — mypy 11-file coverage, file-handle shadow fixes

### Fixed
- **`scripts/cpp_standards_check.py`** and **`scripts/python_standards_check.py`**:
  renamed `with open(RULES_PATH) as f:` to `as _fp:` (and updated the
  `yaml.safe_load` call accordingly).  The variable `f` was later reused as a
  loop variable over findings dicts; mypy was (correctly) flagging 26 errors
  from the type mismatch.  The file handle is now `_fp` in both scripts.

### Improved
- **`scripts/hermes_session.py`** mypy target list expanded from 9 → 11 files:
  added `scripts/python_standards_check.py` and `scripts/cpp_standards_check.py`.
- **`scripts/python_standards_check.py`** and **`scripts/cpp_standards_check.py`**:
  annotated `main()` with `-> None` return type.

### Metrics
- Tests: 625 (unchanged)
- Mypy targets: 9 → 11 files
- All gates green (ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 21 — mypy 9-file coverage, emergency_flatten tests, dead YAML removed

### Fixed
- **`scripts/cross_system_audit.py`**: removed dead YAML loading block (`_rules` was
  assigned but never referenced) and the unused `import yaml` / `RULES_PATH` that
  accompanied it.  This also fixed 12 mypy errors where the `f` loop variable was
  inferred as `TextIOWrapper` due to the earlier `with open(…) as f:` in the same
  scope.

### Improved
- **Mypy coverage**: expanded target list in `scripts/hermes_session.py` from 5 to
  9 files — added `scripts/eod_summary.py`, `scripts/formula_audit.py`,
  `scripts/cross_system_audit.py`, `scripts/contamination_audit.py`.  All 9 now
  pass `--ignore-missing-imports --disable-error-code=import-untyped`.
- **`scripts/formula_audit.py`** and **`scripts/cross_system_audit.py`**: annotated
  `main()` with `-> None` return type.
- **`tests/test_live_trader.py`**: 3 new fast tests for `_emergency_flatten()` failure
  paths — `conn=None` skips gracefully, DB error writes `AUDIT_HALT` sentinel,
  `WAITING` state skips trade-close without touching the cursor.

### Metrics
- Tests: 622 → 625
- Mypy targets: 5 → 9 files
- All gates green (ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 20 — ORB bar window constants, audit threshold constants

### Improved
- **`live_trader.py`**: extracted `_ORB_BARS_MAX = 120` and `_ORB_BARS_DISPLAY = 60`
  as named module-level constants.  The two bar-capping sites and the state-JSON
  display slice now reference these constants (no more bare `120`/`60` literals).
- **`scripts/audit_daemon.py`**: extracted three quality-threshold constants —
  `_REJECTION_RATE_WARN_PCT = 5.0`, `_GAP_COUNT_WARN = 50`,
  `_SLIPPAGE_WARN_TICKS = 6.0`.  The three check functions that compare against
  these values now reference the constants.

### Metrics
- Tests: 622 (unchanged — non-behavioral refactor)
- All gates green (mypy, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 19 — RTH constants, silent swallow fix, type hints

### Fixed
- **`migrate_parquet.py` silent swallow** (`_load_progress`, line 67): corrupt
  progress JSON now prints a WARN to stderr instead of silently resetting state.

### Improved
- **`scripts/audit_daemon.py`** — extracted `_RTH_START_UTC`, `_RTH_END_UTC`,
  `_WEEKEND_GRACE_S`, `_OFFHOURS_FRESHNESS_S` as named module-level constants.
  The two RTH comparison sites (`check_data_freshness`, `check_process_liveness`)
  now reference these constants instead of bare magic numbers.
- **`scripts/contamination_audit.py`** — added `from __future__ import annotations`
  and `from typing import Any`; annotated `_load_env() -> None`,
  `_pg_connect() -> Any`, `_pass(…) -> dict`, `_fail(…) -> dict`.

### Metrics
- Tests: 622 (unchanged — no new tests needed; changes are non-behavioral)
- All gates green (mypy, ruff, 23 audit checks)

---

## 2026-05-03 — Hermes iteration 18 — get_conn, build_from_trades, compute_live_features tests

### Added
- **`test_models.py`**: 5 new tests covering previously untested public functions:
  - `get_conn()` passes PG_* env vars to `psycopg2.connect`; falls back to
    localhost/5432/rithmic defaults when PG_* vars absent (patches `_load_env`).
  - `build_from_trades` edge cases: all-loss trades (`win_count=0`), positive
    `start_equity` produces correct `end_equity`, drawdown from non-zero baseline.
- **`test_live_trader.py`**: 4 new fast tests for `compute_live_features()`:
  - Returns a non-empty dict; `config=None` uses `orb_period=5`; config override
    applied; missing `orb` key falls back to default.

### Metrics
- Tests: 613 → 622 (fast gate: 597 → 606)
- All gates green (mypy, ruff, 23 audit checks)

---

## 2026-05-02 — Hermes iteration 17 — audit_log noise, fast test marks, log size check (f77380c)

### Fixed
- **`write_event()` log level** (`scripts/audit_daemon.py`): demoted from `WARN`
  to `DEBUG` when the `audit_log` table does not yet exist.  Previously every
  standalone Python audit run (C++ engine not started) emitted a spurious WARN;
  the message is now only visible at `--log-level DEBUG`.
- **`tests/test_models.py` — `pytest.mark.fast`**: added module-level
  `pytestmark = pytest.mark.fast`; 26 `unittest.TestCase` tests were previously
  invisible to the pre-commit gate (`make test-unit`) and are now included.
- **`tests/test_ui_kill.py` — `pytest.mark.fast`**: added module-level
  `pytestmark = pytest.mark.fast`; 10 Flask endpoint tests are now included in
  the pre-commit gate.

### Added
- **Audit check #23 — `check_log_file_sizes()`** (`scripts/audit_daemon.py`):
  scans all files matching `data/logs/*.log` and emits a `WARN` result for any
  file that exceeds 200 MB, catching runaway log growth before disk space is
  exhausted on the Oracle VM.

### Metrics
- Fast tests in pre-commit gate: +36 (26 from `test_models.py` + 10 from
  `test_ui_kill.py`)
- Audit checks: 22 → 23

---

## 2026-05-02 — Hermes iteration 16 — run_audit coverage, migrate_parquet tests, dev deps (a82fe68)

### Added
- **`TestRunAuditIntegration`** (`tests/`): verifies `run_audit()` orchestrates all
  6 check domains and returns a valid findings list whose entries contain the
  correct keys.
- **`tests/test_migrate_parquet.py` (11 fast tests)**: first direct test coverage
  for `scripts/migrate_parquet.py`, organised into three groups:
  - `_load_progress` (3): missing-file default, valid JSON round-trip, corrupt-file
    fallback to empty state.
  - `_save_progress` (3): JSON write correctness, automatic directory creation,
    tmp-file cleanup on success.
  - `_prep_df` (5): dtype coercion, column aliasing (`aggressor_side` → `side`),
    within-file deduplication, missing columns coerced to `None`, empty DataFrame
    passthrough, invalid `side` value handling.

### Fixed
- **`requirements-dev.txt`**: added `mypy>=1.0` and `ruff>=0.4`, which are invoked
  by the `make hermes` gates but were previously absent — fresh installs would
  silently fail those gates.

### Metrics
- Test count: 597 → 613

---

## 2026-05-02 — Hermes iteration 15 — _gate_db unit tests, cross_system_audit coverage (50285a0)

### Added
- **`TestGateDBUnit` (5 tests)** (`tests/`): covers `_check_db_connection` in
  `go_live.py` — env-var resolution, port fallback to `5432` when `PGPORT` is
  absent, missing required keys, psycopg2 connection error, and gate result
  wrapping (PASS / FAIL return shape).
- **`tests/test_cross_system_audit.py` (30 fast tests)**: first direct test
  coverage for all 7 check functions in `scripts/cross_system_audit.py` —
  `tick_value`, `point_value`, `symbol` consistency, Python defaults, micro-ORB
  point value, `trade_route`, and `risk_params_consistency`.  All tests are
  marked `@pytest.mark.fast` and run in under 2 s total.

### Metrics
- Test count: 562 → 597

---

## 2026-05-02 — Hermes iteration 14 — gate tests, eod_sync tests, CLAUDE.md fix (52813ad)

### Added
- **`TestGateAccountEquityUnit` (6 tests)**: unit tests for `_gate_account_equity`
  in `go_live.py` — equity above threshold (PASS), below threshold (FAIL), missing
  env var, DB unreachable, zero-equity edge case, and gate result shape.
- **`TestGateMlModelUnit` (5 tests)**: unit tests for `_gate_ml_model` in
  `go_live.py` — model file absent (FAIL), model fresh within 30 days (PASS),
  model stale beyond 30 days (FAIL), boundary at exactly 29 days 23 hours (PASS),
  and gate result wrapping.
- **`TestRunCppSync` (4 tests)** (`tests/test_eod_summary.py`): cover
  `run_cpp_sync` — script missing (WARN), exit 0 (PASS), nonzero exit (FAIL), and
  `--dry-run` flag forwarding.

### Changed
- **`go_live.py` — `_gate_ml_model`**: now enforces a 30-day staleness check on
  the ML model file (previously only checked for existence); stale models are
  blocked from live promotion.

### Fixed
- **`CLAUDE.md` — key files table**: "18-check quality daemon" corrected to
  "22-check quality daemon" to match current audit surface.

### Metrics
- Test count: 547 → 562

---

## 2026-05-02 — Hermes iteration 13 — complete audit check coverage, final cleanup (eec69e0)

### Added
- **`check_process_liveness` tests** (3): outside RTH window → INFO (no check
  performed), inside RTH with processes present → PASS, inside RTH with no
  processes → WARN.
- **`run_contamination_audit` tests** (4): script missing → WARN, script raises
  error → WARN, all checks pass → PASS, some checks fail → FAIL.

### Fixed
- **`requirements.txt`**: `psutil` entry moved from the `# Database` section to
  the correct `# System monitoring` section.

### Updated
- **`CHANGES.md`**: added changelog entries for Hermes iterations 10–12.

### Metrics
- Test count: 540 → 547

---

## 2026-05-02 — Hermes iteration 12 — full audit check test coverage 22/22 (f975c31)

### Added
- **28 new tests** covering 8 previously-untested audit check functions; all 22/22
  audit check functions in `scripts/audit_daemon.py` now have direct unit tests.
- **`check_zombie_trader` tests** (4): process-count variants — no processes, one
  process (healthy), two processes (FAIL), psutil unavailable (SKIP).
- **`check_hermes_session_freshness` tests** (4): weekend skip, today's session
  present (PASS), stale session (WARN), file absent (WARN).
- **`check_rejection_rate` tests** (3): below threshold (PASS), above threshold
  (WARN), no `live_trades` table (SKIP).
- **`check_gap_count` tests** (3): no gaps (PASS), gaps detected (WARN), no
  `ticks` table (SKIP).
- **`check_session_health` tests** (2): healthy session (PASS), unhealthy session
  (WARN).
- **`run_cpp_tests` tests** (3): binary missing (SKIP), tests pass (PASS), tests
  fail (FAIL).
- **`run_python_tests` tests** (3): pytest passes (PASS), pytest fails (FAIL),
  subprocess error (FAIL with message).
- **`run_type_check` / `run_lint_check` tests** (3 each): clean run (PASS),
  violations found (WARN), subprocess error (FAIL).

### Metrics
- Test count: 512 → 540

---

## 2026-05-02 — Hermes iteration 11 — audit_data tests, contamination logging (e2d7355)

### Added
- **22 new fast tests** for `scripts/audit_data.py`: cover `_load_env` (env
  present, env missing), `_pg_connstr` (full params, defaults), `check_schema`
  (tables present, table missing, DB error), `check_date_range` (in range, gap
  detected, no ticks), `check_tick_counts` (counts OK, low count, no ticks),
  `check_bars` (bars valid, bar anomaly), `check_side_parity` (balanced, imbalanced),
  and main CLI error handling (missing env, DB unreachable).

### Fixed
- **`scripts/contamination_audit.py` — 3 bare `except` swallows** in optional
  view queries: replaced with `except Exception` handlers that log at `DEBUG`
  level.  Runtime behaviour is unchanged (the views are best-effort); failures
  are now observable in the debug log stream rather than silently discarded.

### Metrics
- Test count: 490 → 512

---

## 2026-05-02 — Hermes iteration 10 — flatten + eod_summary test coverage, CHANGES update (81f7fd9)

### Added
- **16 new tests for `scripts/flatten.py`** — a critical emergency-flatten CLI
  that previously had zero test coverage.  Tests span import safety (no
  side-effects on import), argparse validation (missing args, bad symbol, bad
  direction, `--help`), coroutine structure (`flatten_position` is a coroutine),
  and end-to-end behaviour (dry-run path, AUDIT_HALT sentinel check).
- **28 new tests for `scripts/eod_summary.py`**: `_compute_max_drawdown` (7
  cases — empty, single, flat, rise-only, drawdown, multiple drawdowns, partial
  recovery), `write_eod_summary` (10 cases — normal write, DB error, zero trades,
  missing columns, date filter, duplicate key, crash-safe path, field types),
  `main` CLI (6 cases — no args, date flag, env missing, DB unreachable, output
  path), import safety (5 cases).

### Updated
- **`CHANGES.md`**: added changelog entries for Hermes iterations 7–9.

### Metrics
- Test count: 446 → 490

---

## 2026-05-02 — Hermes iteration 9 — zombie check, session freshness, formula tests (01bf0d7)

### Added
- **`check_zombie_trader()` audit check** (`audit_daemon.py`): FAILs if more than
  one `live_trader.py` process is running simultaneously, preventing the
  double-trading risk that arises when a prior instance is not fully shut down
  before the next one starts.
- **`check_hermes_session_freshness()` audit check** (`audit_daemon.py`): emits a
  WARN on weekdays if no Hermes session has been recorded for today, ensuring the
  quality loop is run on every trading day.
- **42 new fast tests** (`tests/`): five test classes covering all audit functions
  in `scripts/formula_audit.py`; tests are marked `@pytest.mark.fast` and run in
  under 2 s total.

### Fixed
- **`audit_daemon.py` — docstring**: updated check count from "16 checks" to
  "22 checks" to reflect the current audit surface.
- **`_emergency_flatten` — silent PID-unlink swallow** (`live_trader.py`): the
  last remaining silent `except` in the emergency-flatten path now logs at
  `DEBUG` level instead of discarding the error, making transient filesystem
  issues observable.

### Metrics
- Test count: 404 → 446

---

## 2026-05-02 — Hermes iteration 8 — gate unit tests, anyio dep (f746375)

### Added
- **`anyio>=4.0`** to `requirements-dev.txt`: the package was referenced by the
  async test marker but was not listed as a dev dependency, causing environment
  setup failures on clean installs.
- **14 new preflight unit tests** (`tests/`): cover `_gate_ssl_cert` (4 cases),
  `_gate_drift_halt` (4 cases), and `_gate_prop_firm` (6 cases), closing a gap
  in gate coverage that left three preflight checks untested.

### Metrics
- Test count: 390 → 404

---

## 2026-05-02 — Hermes iteration 7 — config schema, gate ordering, dep fix, audit logging (255b1a2)

### Fixed
- **`LiveConfig` schema** (`config/live_config_schema.py`): `commission_rt`,
  `tick_value`, and `starting_balance` added as required fields; the
  `tick_value` validator now rejects the NQ value (`5.0`), catching an
  instrument-mismatch that would silently corrupt P&L on MNQ.
- **`go_live.py` — `_ALL_GATES` ordering**: all instant file/dict gates are now
  executed first; the DB-connection gate (≤10 s) and ML-hash gate are moved to
  the end of the sequence, reducing average preflight time on the happy path.
- **`requirements.txt`** — `psutil>=5.9` added: the package was used by multiple
  modules (process checks, memory gates) but was absent from the production
  dependency list.
- **`audit_daemon.py` — 2 remaining bare exception swallows**: `check_drift_halt`
  and the PostgreSQL reconnect path now log at `WARN` level instead of silently
  discarding the exception, making connectivity and drift-halt errors observable
  in the audit log.

### Updated
- **`CHANGES.md`**: changelog entries for Hermes iterations 4–6 added.

---

## 2026-05-02 — Hermes iteration 6 — type annotations, temp cleanup logging (dde80cf)

### Added
- **`live_trader.py` — return type annotations**: `_pg_connect`, `_pg_connect_with_retry`,
  and `_make_position_from_db` now carry explicit return type annotations.
- **`live_trader.py` — `conn` parameter annotations**: 9 private methods that accept a
  database connection now declare `conn: psycopg2.extensions.connection` in their
  signatures, eliminating implicit `Any` types flagged by mypy.
- **`audit_daemon.py` — return type annotations**: 8 functions/methods annotated with
  explicit return types, bringing mypy coverage in line with `live_trader.py`.

### Fixed
- **`_promote_config` — silent OSError swallow**: temp-file cleanup failure is now logged
  at `DEBUG` level instead of being silently discarded, making transient filesystem errors
  observable without cluttering normal output.

---

## 2026-05-02 — Hermes iteration 5 — silent swallows, KeyError guards, test coverage (957532f)

### Fixed
- **5 silent exception swallows**: bare `except`/`pass` blocks replaced with explicit
  handlers that log at `WARNING`, `DEBUG`, or `ERROR` level as appropriate, ensuring
  all suppressed exceptions are now observable in logs.
- **`config.get("orb", {})` guard** (`live_trader.py`, 2 sites): direct `config["orb"]`
  key access replaced with `.get("orb", {})` to prevent `KeyError` when the `orb` section
  is absent from the config.
- **Zero-price close warning** (2 sites): an `ERROR` log is now emitted when a trade close
  is attempted at `price=0.0` with no tick available, converting a silent data-integrity
  issue into an observable fault.
- **`audit_daemon.py` — stdlib UTC**: `pytz` dependency removed; all UTC references now
  use stdlib `datetime.timezone.utc`, eliminating a soft dependency.
- **`_load_live_config`**: logs `WARNING` on failure instead of silently returning
  a default/empty config.
- **`_emergency_flatten`**: `commission_rt` is now passed consistently, preventing a
  `NameError` / wrong-value path that could corrupt P&L on forced flattens.

### Added
- **11 new tests**: `_gate_trade_route` (×4), `_gate_audit_daemon` (×3),
  `Trade.for_date` (×2), `Trade.get` (×2) — covering previously untested public
  interfaces.

### Metrics
- Test count: 379 → 390

---

## 2026-05-02 — Hermes iteration 4 — deploy target, flatten argparse, CHANGES.md update (3fbd11c)

### Added
- **`make deploy` target** (`Makefile`): runs the `hermes-fast` gate, pushes to
  `origin main`, SSH-es to the Oracle VM, runs `git pull`, and conditionally restarts
  the `live_trader` systemd service — full one-command deploy pipeline.
- **`make deploy-dry` target** (`Makefile`): prints every step of the deploy sequence
  without connecting to the remote, enabling safe rehearsal of the deploy path.
- **`CHANGES.md`**: changelog entries documenting all Hermes iterations 1–3 added
  (this file).

### Changed
- **`scripts/flatten.py` — argparse refactor**: replaced raw `sys.argv` indexing with
  `argparse`; the script now provides `--help`, validates arguments, and produces clear
  usage errors on bad input.

---

## 2026-05-02 — Hermes iteration 3 — reconcile_position, help text, session logging, model tests (ecef05f)

### Fixed
- **`_reconcile_position()`** (`live_trader.py`): replaced the stub implementation
  with a real query against the `live_trades` DB table; on startup the method
  finds any open trade for today's session date and returns it so the engine
  resumes the correct position state without manual intervention.
- **`start()` — active trade ID restore**: `_active_trade_id` is now set from
  the reconciled open trade returned by `_reconcile_position()`, eliminating a
  class of bugs where a restarted process treated an existing open position as
  flat.

### Added
- **`strategy/micro_orb.py` — `restore_position()`**: new state-hook called by
  `live_trader` during startup reconciliation; allows the strategy object to
  re-synchronise its internal state from a persisted trade record without
  altering any signal logic.
- **4 reconciliation tests** (`tests/`): cover the full startup-reconciliation
  path — open trade found, no open trade, malformed row, and DB error handling.
- **4 `models.py` tests** (`tests/`): cover `write_crash_safe` round-trip,
  `for_date` query, `_Date` type alias, and `SessionSummary` field validation.
- **`hermes_session.py` — per-iteration diff block**: each Hermes run now
  appends a `git diff HEAD~1..HEAD` block to `data/logs/hermes_session.log` so
  the exact changes for every iteration are preserved in the session history.
- **`--help` text** across 11 scripts (`go_live.py`, `live_trader.py`,
  `audit_daemon.py`, `use_env.py`, `hermes_session.py`, and six supporting
  scripts): all entry points now expose a consistent `--help` interface
  describing flags, environment variables, and exit codes.

### Metrics
- Test count: 371 → 379

---

## 2026-05-02 — Hermes iteration 2 — audit hardening, integration tests, architecture doc (46941c3)

### Fixed
- **`audit_daemon.py` — ctest handling**: `run_ctest_check` now distinguishes
  between a missing test binary (result: `SKIP`) and an actual test failure
  (result: `FAIL`); previously both cases were reported as `FAIL`, masking
  environment issues.
- **`audit_daemon.py` — silent except blocks**: three bare `except: pass` blocks
  replaced with `except Exception` handlers that log at `WARN` level, ensuring
  errors in `check_pnl_sanity`, `check_open_position`, and
  `check_trade_table_consistency` are always observable.

### Added
- **5 integration tests** (`tests/test_integration.py`): cover the full
  tick → signal → DB write path for both LONG and SHORT entries; each test
  spins up an in-process `live_trader` instance against a test database, feeds
  synthetic bars, and asserts that a `live_trades` row is written with the
  correct direction, entry price, and trade ID.
- **`engine_architecture.html` v4**: updated architecture diagram now includes
  the Hermes improvement loop, end-of-day deploy pipeline, all 14 preflight
  gates in `go_live.py`, and all 20 audit daemon checks.

### Metrics
- Test count: 366 → 371

---

## 2026-05-02 — Hermes iteration 1 — crash safety, gate hardening, test coverage (5bbbf81)

### Fixed
- **`live_trader.py` — crash-safe session write**: `start()` now wraps the main
  run loop in a `try/finally` block that guarantees `_write_session_summary()`
  is called even if an unhandled exception escapes the loop.  A
  `_session_summary_written` boolean flag prevents the summary from being
  written twice when the `finally` block runs after a clean shutdown path that
  already called the method.

### Added
- **`go_live.py` — Gate: RAM check (`_gate_ram`)**: preflight now asserts that
  at least 2 GiB of free RAM is available before promoting to live; exits with
  a clear error message if the threshold is not met.
- **`go_live.py` — Gate: C++ build check (`_gate_cpp_build`)**: preflight
  verifies that the C++ executor binary exists and is executable; blocks
  promotion if the build artefact is absent or stale.
- **13 new unit tests**: cover `_write_trade_close` (commission deduction, zero
  qty guard, DB error path), `_write_session_summary` (normal write, crash-safe
  finally path, duplicate-write guard via `_session_summary_written`), and
  `_cancel_trade_open` (success, already-cancelled, network error).
- **`CHANGES.md`**: added this changelog with full project history from initial
  commit through the Hermes loop foundation (see commit `4d8ef9a`).
- **`.gitignore`**: added `NO_DEPLOY_DOES_NOT_EXIST_TEST` to prevent the test
  artefact created by `tests/test_go_live.py` from appearing as an untracked
  file in `git status`.

### Metrics
- Test count: 290 → 366

---

## 2026-05-02 — Hermes quality loop + audit checks #17/#18

### Added
- **Hermes improvement loop** (`scripts/hermes_session.py`): runs pytest, mypy,
  ruff, and the audit daemon in sequence; writes `data/hermes_findings.json`
  for the agent to act on each iteration.
- **Makefile targets**: `make hermes` (full check), `make hermes-fast` (tests +
  mypy + ruff, no slow audit), `make push-eod` (gates must be green before
  pushing to `origin main`).
- **CLAUDE.md**: documents the Hermes agent role, what-to-improve priority
  order, file boundaries (strategy/ is off-limits), and Oracle deployment
  notes.
- **Audit check #17** (`run_type_check`): mypy is run on key source files every
  audit cycle; any type error raises a WARN in the audit daemon.
- **Audit check #18** (`run_lint_check`): ruff (F, E7, E9, W6 rules) is run on
  sources every cycle; violations raise a WARN.
- **Test suite expansion**: 335+ tests passing; new test modules
  `test_live_trader.py` (EOD-flatten, reconnect-limit), `test_use_env.py`
  (21 tests for `_parse_env`, `_write_env_updates`, `cmd_switch`).
- **Audit checks**: `check_trade_table_consistency` (duplicate open-position
  detection) and `check_config_schema` (Pydantic validation every cycle).
- **Feature tests**: `tests/test_features.py` — 69 unit tests covering all 74
  ORB/ML features produced by `strategy/features.py`.
- **deploy/live_trader.service**: systemd unit for `live_trader.py`; blocks
  start on `NO_DEPLOY` or `AUDIT_HALT` sentinel; `Restart=no` (manual review
  required after crash); 30 s graceful shutdown for EOD flatten.

### Fixed
- **`models.py`**: introduced `_Date` type alias so `SessionSummary.date` no
  longer shadows the built-in `date` name; fixed `write_crash_safe` and
  `for_date` type annotations to pass mypy.
- **`live_trader.py` — type safety**: `conn` typed as
  `psycopg2.extensions.connection`; `current_position()` None-return guarded;
  `session_date` asserted non-None before DB writes; `rollback` guarded on
  None connection.
- **`live_trader.py` — silent failures**: `_update_trade_order_id` now logs a
  WARNING instead of swallowing the error silently; `_reconcile_position` logs
  unexpected errors (non-`UndefinedTable`).
- **`live_trader.py` — emergency flatten**: writes `AUDIT_HALT` sentinel and
  fires a Slack alert when `emergency_flatten` fails.
- **`live_trader.py` — reconnect limit**: `_bar_loop` halts and writes
  `NO_DEPLOY` after 10 consecutive reconnect failures.
- **`live_trader.py` — alert delivery**: failures from `_send_alert()` are now
  logged at WARNING rather than swallowed.
- **`audit_daemon.py` — Python 3.9 compatibility**: added
  `from __future__ import annotations` to resolve forward-reference errors.
- **`audit_daemon.py` — missing tables**: `check_pnl_sanity` and
  `check_open_position` now handle absent `ticks`/`live_trades` tables
  gracefully.
- **`audit_daemon.py` — escalation constants check**: extended to also validate
  `sl_points`, `trail_step`, and `qty` against prop-firm limits.
- **`audit_daemon.py` — alert delivery**: failures are now logged at WARNING
  instead of being silently swallowed.
- **`go_live.py` — Gate L**: now accepts a locally running `live_trader`
  process in addition to the systemd service; removed erroneous
  `trade_route=simulator` block from the preflight gate.
- **C++ tests (`test_orb_strategy.cpp`)**: updated to reflect `in_position`
  semantics (see 2026-05-01 below); tests now pass with the new state-machine
  API.

### Infrastructure
- `data/alerts/` directory created by `audit_daemon` on startup.
- `requirements.txt` updated to pin production dependencies.

---

## 2026-05-01 — MD provider selection + strategy and recon fixes

### Added
- **Dynamic `RITHMIC_MD_PROVIDER` selection** (`live_trader.py`): market-data
  provider is now chosen at runtime from the `RITHMIC_MD_PROVIDER` environment
  variable, supporting `legends`, `tradeify`, and `amp` without code changes.

### Fixed
- **`fix(strategy)` — `in_position` flag** (`src/execution/orb_strategy.hpp`,
  tests): replaced the two separate `long_taken` / `short_taken` boolean fields
  in `OrbSession` with a single `in_position` flag. Eliminates a class of
  state-machine bugs where one flag could be set while the other was stale.
- **`fix(recon)` — startup reconciliation** (`live_trader.py`):
  - Auto-cancels any residual open orders detected in the broker on startup,
    preventing ghost orders from prior sessions.
  - Stops the process (exits cleanly) when the market-data gateway returns an
    auth rejection, rather than spinning in an infinite reconnect loop.
- **`fix(client)` — `LoginError` on auth rejection**: the Rithmic client now
  raises `LoginError` immediately on auth rejection to break the retry loop
  instead of retrying indefinitely.

### Chore
- `.gitignore`: added `*.wal` and `*.docx` patterns.
- Untracked `__pycache__` directories removed from git history (already covered
  by `.gitignore`).

---

## 2026-05-02 (early) — Systemd control plane, order-flow, Slack alerts

### Added
- **Slack alert wiring** (`live_trader.py`): `_send_alert()` is now called on
  entry, exit, flatten, and prop-firm gate failures (non-dry-run only).
- **UI endpoints** (`ui/routers/live.py`): `/api/live/state` and
  `/api/live/orb` added for frontend consumption.
- **`scripts/test_live_cycle.py`**: integration-style test script for the full
  live trading cycle.

### Fixed
- **Phantom trade on restart** (`live_trader.py`): `_replay_historical_bars`
  no longer calls `_on_signal`; state-machine is updated from historical bars
  without submitting any orders.
- **`_write_state` tick poll**: only polls the latest tick when
  `current_position` is not None.
- **`compute_live_features`**: now passes `orb_period_minutes` from config
  (was hard-coded to 5 while config specified 15).
- **`strategy/features.py` — MACD history loop**: rewritten from O(N²) nested
  loop to O(N) incremental EMA pass.
- **`strategy/features.py` — `prev_day_*` features**: explicitly zeroed with
  documentation; were previously returning silent wrong data.
- **Architecture diagram** (`engine_architecture.html`): updated for systemd,
  order-flow, and alert paths (v2).

---

## 2026-05-02 (audit) — 24/7 audit daemon with escalation engine

### Added
- **Escalation engine** (`scripts/audit_daemon.py`): enforces
  `quality_rules/escalation.yaml` at runtime — three WARNs within 60 min
  escalate to ERROR; 30 min unresolved escalates to CRITICAL; two clean passes
  auto-resolve. State persists to `data/escalation_state.json` (atomic write)
  so restarts never amnesty open incidents.
- **`check_trading_constants`**: validates `point_value`, `tick_value`, symbol,
  and `commission_rt` against MNQ spec every cycle; a mismatch writes the
  `data/AUDIT_HALT` sentinel.
- **`check_pnl_sanity`**: flags any `|pnl_usd| > $500` in `live_trades` over
  the last 24 h.
- **`audit_daemon.service`** (`deploy/`): `Restart=always`, `EnvironmentFile`,
  journald logging.
- **Gate L** (`go_live.py`): preflight check that the audit daemon is active
  and `data/AUDIT_HALT` is absent before promoting to live.
- **`_check_audit_halt`** (`live_trader.py`): startup gate — refuses to start
  if `AUDIT_HALT` sentinel is present.
- **46+ unit tests** (`tests/test_audit_checks.py`): cover all check functions
  and all `EscalationEngine` branches (WARN accumulation, INFO exemption,
  native-critical gate, state-persistence round-trip, auto-resolve,
  clean-counter reset).

### Fixed
- Table name `trades` corrected to `live_trades` throughout audit daemon.
- Three false-positive escalations corrected.
- `pytest` subprocess no longer triggers disk writes from the log handler inside
  audit subprocess context.

---

## 2026-04-30 — C++ quality, security hardening, reliability

### Added
- **C++ unit tests** (`tests/test_orb_strategy.cpp`): `RiskManager` and
  `OrbStrategy` covered; integrated with CMake/ctest.
- **AuditLog integration** (`src/executor_main.cpp`): C++ executor now writes
  structured entries to the audit log on entry, exit, and risk events
  (H-AUD-1, H-AUD-2).
- **`check_trade_table_consistency`** (`audit_daemon`): detects duplicate open
  positions in `live_trades`.
- **`check_config_schema`** (`audit_daemon`): runs Pydantic validation of
  `live_config.json` every cycle.
- **`use_env.py`** environment switcher: `_parse_env`, `_write_env_updates`,
  `_discover_envs`, `cmd_switch` for switching between `legends`, `tradeify`,
  and `amp` credential sets without editing `.env` manually.

### Fixed
- **`_submit_order`** (`live_trader.py`): `NotImplementedError` replaced with
  `CRITICAL` log + `sys.exit(1)` — unimplemented paths can no longer silently
  pass (C7).
- **`_reconcile_position`** (`live_trader.py`): now queries the `live_trades`
  C++ table for open positions on startup instead of relying on Python-only
  state (H-PY-1).
- **Trade record ordering** (`live_trader.py`): DB record is written before
  order submission, eliminating orphaned positions if the process crashes
  immediately after submitting (H-PY-2).
- **`commission_rt`**: moved from hard-coded constant to `live_config.json`
  parameter (H-PY-3).
- **P&L sanity check** (`live_trader.py`): warns before DB write if
  `|pnl_usd| > $5000` (H-PY-4).
- **`config/live_config_schema.py`**: `MES`, `MYM`, `M2K` added to valid
  symbol set (N-5).
- **`_load_config`**: `ImportError` and validation error now produce distinct
  log messages and exit codes (N-3).
- **Trailing-DD spike** (`RiskManager`): equity snapshot is now taken
  atomically, eliminating a race that caused spurious trailing-drawdown
  breaches.
- **SIGTERM flatten** (`executor_main.cpp`): `asio::signal_set` registered for
  `SIGINT`/`SIGTERM`; position is flattened immediately on signal (H-REL-2).
- **15 s login timeout** (`sdk/`): MD and `ORDER_PLANT` login loops now time
  out after 15 seconds rather than blocking indefinitely (H-REL-1).
- **Concurrent latency tracking**: replaced single `pending_` scalar with a
  map to support simultaneous entry + stop latency measurement (H-REL-5).
- **Security — SQL injection** (`orb_db.hpp`): all SQL in `flush()` now uses
  parameterized queries; `libpq` keyword=value connection strings quote values
  to prevent injection (H-SEC-3).
- **Security — credential leakage**: Rithmic username masked in login log
  lines; DB password redacted from `--status` output; hardcoded
  `NQ_FIRE_TEST_ORDER` live-order hook removed (H-SEC-4, H-SEC-5).
- **`news_blackout_min` default**: raised from 2 to 5 minutes per industry
  practice (N-4).
- **Exit order type**: exit orders now use LIMIT instead of MARKET (Legends
  rejects MARKET on exits); stale-stop unwind also uses LIMIT.
- **Partial-fill guard** (`order_manager`): fill notification handler now
  validates fill quantity before updating position.
- **Audit buffer cap** (`audit_daemon`): re-queued batch is capped at
  `MAX_BUF` to enforce the buffer invariant (N-2).
- **`tick_value`** added to `live_config.json`: `0.50` for MNQ
  (0.25 pts × $2/pt), preventing an off-by-two P&L calculation.

---

## 2026-04-29 — Rithmic R|API+ SDK, environment switcher, order routing

### Added
- **Native Rithmic R|API+ SDK v13.7.0.0** (`sdk/`): TCP market-data path
  integrated; `ALERT_FORCED_LOGOUT` handled in the alert callback.
- **`use_env.py`** initial version: `.env` restructured with named env-sets;
  `config/envs/` overrides directory for per-environment config overlays.
- **Paper env override**: `--paper` flag applies paper-trading config to all
  relevant files; `account_id`/`fcm_id`/`ib_id` cleared when switching to
  paper/test.
- **`update.sh`** (`deploy/`): one-command Oracle redeploy handling `git stash`
  and untracked-file conflicts; includes SELinux `chcon` step.

### Fixed
- **Order routing** (`executor_main.cpp`): trade-route discovery made async
  with a 5 s timeout; template ID comments corrected (312 = `RequestNewOrder`,
  314 = `RequestModifyOrder`).
- **EOD cancel race** (`order_manager`): handles the case where a cancel and
  fill arrive simultaneously at EOD without leaving a stuck `PENDING_EXIT`
  state.
- **Exit orders** (`order_manager`): exit rejection retries capped at 3;
  entries halted after cap is hit.
- **Stop unwind** (`order_manager`): `last_stop_for_unwind_` cleared when
  position goes FLAT.
- **DB null-result guard**: `PQexecParams` result is now checked for null;
  throws instead of silently returning.
- **`status_log` coroutine** (`collector`): converted to a proper coroutine to
  prevent dangling reference.
- **`is_news_blackout()`** (`live_trader`): implemented with CPI/FOMC/ISM
  schedule (was always-false stub).
- **Equity seeding** (`RiskManager`): `peak_equity` initialised from
  `starting_balance` config value, not hard-coded `50000`; historical P&L is
  loaded on startup.
- **SQL injection in sentinels**: `write_sentinel_alerts` now uses
  `PQexecParams`.
- **`_bar_loop` import**: deferred strategy imports moved to module top-level
  to avoid import latency on first bar.
- **Security**: hardcoded credentials removed from docstrings.

---

## 2026-04-28 — MNQ migration, multi-instrument, initial audit system

### Added
- **Multi-instrument tagging**: `instrument` + `strategy` columns added to
  `live_trades`/`live_position`; per-instrument config files supported.
- **Schema rename**: `nq_*` tables renamed to `live_*` prefix
  (`live_trades`, `live_position`, `live_session_summary`).
- **NQ 15-min ORB executor** (`src/execution/`): full Legends order plant
  integration, AMP MD feed, dry-run simulation, and order fill detection.
- **Initial audit system** (`scripts/formula_audit.py`,
  `scripts/cross_system_audit.py`, `scripts/python_standards_check.py`,
  `scripts/cpp_standards_check.py`): `make audit` and `make quality-gate`
  targets.
- **`quality_rules/`**: YAML definitions for MNQ contract constants, config
  invariants, and escalation thresholds.
- **`nq_executor.service`** / **`nq_executor@.service`**: systemd template
  units for the C++ executor on Oracle.
- **`legends_price` column** (migration): added to `live_position` for
  Legends-specific fill price tracking.

### Fixed
- **MNQ constants**: `point_value` corrected to `2.0`; `tick_value` to `0.25`;
  `commission_rt` to `0.50/side`; symbol set to `MNQ`.
- **`sl_points` / `stop_loss_ticks` mismatch**: aligned to prevent 3.75×
  error in stop distance.
- **`_poll_latest_bar`** SQL fixed; commission correctly deducted in
  `_write_trade_close`.
- **Deploy path**: all Python files purged from the Oracle push path
  (C++ executor only on Oracle).
- **`live_trader.py`**: Pydantic config validation added at startup.
- **`go_live.py` — Gate K**: blocks `trade_route=simulator` from live
  promotion.

---

## 2026-04-23 — Live trader foundation, UI dashboard, preflight gates

### Added
- **`live_trader.py`**: Python ORB trading loop with `NO_DEPLOY` gate,
  position reconciliation on startup, SIGTERM handler for clean shutdown,
  EOD flatten, and configurable reconnect logic.
- **`go_live.py`**: formal paper→live promotion script with multi-gate
  preflight (gates A–L including model checksum, equity check, audit daemon).
- **`strategy/features.py`**: `compute_features()` producing all 74 ORB/ML
  features used for signal generation.
- **`backtest.py`**: re-exports `compute_features` for backtesting use.
- **`MicroORBStrategy`** (`strategy/`): state-machine strategy with ORB logic.
- **`models.py`**: `Trade` and `SessionSummary` dataclasses with PostgreSQL
  read/write helpers; `write_crash_safe` for atomic EOD writes.
- **`migrations/001_trades.sql`**: unified `live_trades` + `session_summary`
  schema.
- **`migrations/002_*`**: reconciles `live_trader`/`models.py` schema
  divergence; adds `crash_exit` column.
- **Flask UI dashboard** (`ui/`): position panel, kill switch
  (`/api/live/kill` restricted to localhost), reconnect status, real-time
  chart via `NOTIFY live_tick`.
- **`no_deploy.py`**: `NO_DEPLOY` lockfile management.
- **C++ ORB parity binary** (`build/orb_strategy`): compiled from
  `src/execution/orb_strategy.hpp` for Python/C++ signal parity tests.
- **Pytest markers**: `@pytest.mark.fast`, `@pytest.mark.slow`,
  `@pytest.mark.live`, `@pytest.mark.feature_parity` — wired into
  `pytest.ini` with `make test-unit` / `make test-fast` targets.
- **`kill_test_suite.py`** + `model_checksums.json` for CI infrastructure.
- **1 s position flush** + `NOTIFY live_tick` in C++ executor for chart
  streaming.

### Fixed
- `live_trader.py`: `daily_pnl` accumulated in `_on_exit`;
  `_write_trade_close` returns float.
- Dashboard SQL queries updated to canonical column names.
- `bar` dict accepted with both `'ts'` and `'timestamp'` keys in features.
- Duplicate DDL removed from `live_trader.py` (now lives in `models.py` only).

---

## 2026-04-14 — Lifecycle layer, schema alignment

### Added
- Full lifecycle layer: `DataSentinel`, session tracking, contamination audit.
- PG schema aligned with bot's SQLite: missing columns and tables added.

### Fixed
- `parallel_group` heartbeat replaced with Beast timeout to prevent 60 s
  disconnect loop.
- Migration index creation moved after `ALTER TABLE` to fix re-run on existing
  DBs.

---

## 2026-04-09 to 2026-04-12 — C++ engine rewrite

### Added
- **C++ engine** (`src/`): full rewrite with PostgreSQL + TimescaleDB storage;
  WAL crash recovery, tick validation, non-blocking flush.
- BBO/depth support, async audit logging, `test_connection` binary, ncurses
  live dashboard.
- Oracle Linux 9 deploy script (`build.sh`) with Boost 1.83 from source.
- `TCP_NODELAY`, flush-threshold tuning, process priority for sub-100 ms
  tick-to-PG latency.

### Fixed
- Timestamp drift threshold widened to 48 h to cover Fri→Sun weekend gap.
- `pg_class` estimate used for tick count (avoids 270 M-row full scan).
- `ensure_schema` no longer drops `idx_ticks_unique` on every startup.
- One-sided BBO updates accepted; dedup unique index fixed.
- Rithmic `RequestHeartbeat` (template 18) now acknowledged to prevent 60 s
  disconnect loop.

---

## 2026-04-07 — Initial commit

- Rithmic AMP 24/7 tick engine with DuckDB + Cloudflare R2 storage.
