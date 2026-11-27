# /flags — live reference (2026-11-19)

Everything on `http://localhost:3000/flags` and everything behind it, read from the code on 2026-11-19 (01:10 Cyprus = 18:10 New York, 2026-11-18).
Nothing here is advice. Where a comment and the code disagree, the code is quoted and the disagreement is listed in section 7.

Short names used for files:

| Short | File |
|---|---|
| PAGE | `bot/frontend/src/app/flags/page.tsx` |
| WF | `bot/ui/routers/wickflags.py` |
| DP | `bot/ui/routers/dayplan.py` |
| FL | `bot/ui/routers/flags.py` |
| MS | `bot/ui/routers/market_stream.py` |
| TS | `rithmic_engine/src/execution/trend_strategy.hpp` |
| OC | `rithmic_engine/src/execution/orb_config.hpp` |
| RP | `rithmic_engine/research/programs/wick_flag_replay.cpp` |
| BOT cfg | `rithmic_engine/config/abk_flags_config.json` (the deployed dry-run flag bot) |
| PAGE cfg | `rithmic_engine/config/lucid50flex_flags_wide_config.json` (the config the page replays, "arm F") |

All clock times are New York (ET). Cyprus = ET + 7 h. "Minute of day" means minutes since midnight ET: 570 = 09:30, 585 = 09:45, 600 = 10:00, 690 = 11:30, 955 = 15:55, 960 = 16:00.

---

## 1. Summary and data path

The page is a hand-trading desk for NQ (Nasdaq-100 futures) in the New York morning. It shows which 1-minute "flags" the engine's rule finds today, the exact order prices for each, a second setup (the first 15-minute range), a 10:00 momentum card, a macro "day plan", other-session windows, a trade journal and the dry-run bots' fills. It places no orders.

Data path:

1. **Ticks.** The collector (`rithmic-collector-local`, the box's only Rithmic market-data session) writes every NQ trade to Postgres `ticks` and quotes to `bbo`, and publishes them on `127.0.0.1:8198`.
2. **Bars.** Every minute at second :05, `bars-1m.timer` runs `scripts/refresh_bars.sh`. It rolls ticks into `bars_1m` (1-minute open/high/low/close/volume), quotes into `book_1m`, and refreshes `session_stats`. **Only completed minutes are stored** (`scripts/sql/bars_1m.sql:33`).
3. **Engine replay.** For each request the backend exports the last 7 days of NQ `bars_1m` to a temporary file and runs the C++ rule over them twice (`data/flags_forward/wick_flag_replay`, built from RP + TS). Each bar becomes 4 synthetic prices (RP:147).
4. **API.** FastAPI on `:8080` (`dashboard-api-local.service`) returns JSON: `/api/wickflags`, `/api/flags/dayplan`, `/api/wickflags/sessions`, `/api/wickflags/journal`.
5. **Page.** Next.js on `:3000` proxies `/api/*` to `:8080` (`frontend/next.config.ts:15-27`), polls every 15-30 s, and opens one WebSocket (`/ws/market`) for the live price and the in-progress candle.

---

## 2. The strategy rules as coded

Terms. **Pole** = a fast one-way push. **Flag** = the short pause after it. **Wick candle** = the last bar of the flag, with a long wick against the trade and a close on the trade side. **Trigger** = the stop-order entry price. **R** = the distance from entry to stop. **Gap** = the 09:30 open minus the prior full session's close. **ATR** = the average daily range of recent sessions, in points.

### 2.1 The flag rule (TrendStrategy mode `wick_flag`)

The rule runs on each completed 1-minute bar (`wf_on_m1`, TS:1329) and on each tick (`wf_on_tick`, TS:1411). Values are identical in BOT cfg and PAGE cfg unless a row says otherwise.

| Rule | Exact condition in the code | Key = value (both configs) | Enforced at |
|---|---|---|---|
| Chart | Only charts listed in `wf_tfs`. Bars are built from 1-minute bars, aligned to 09:30. | `wf_tfs` = "1" | TS:1278-1281, 1353-1356 |
| Session | Session = 09:30 for 390 minutes. Its open, high, low and VWAP start at the first bar. | `wf_sess_start` 930, `wf_sess_len` 390 (defaults) | TS:1330-1340 |
| Direction D | D = +1 if the last 1-minute close is above the 09:30 open, −1 if below. Flags are only looked for in direction D. | — | TS:1341 |
| VWAP side | The close must be on side D of the session VWAP (volume-weighted average price, typical price × volume). **This check is always on.** | — (no key) | TS:1342 |
| Straightness | \|close − open\| ÷ (session high − low) ≥ `wf_straight`. At 0.0 it never blocks. | `wf_straight` = 0.0 | TS:1342 |
| Gap side | D × (09:30 open − prior full-session close) > 0. No prior session → no flag. "Full" = the prior session traded to at least 15:30. | `wf_gap` = true | TS:1343; prior close TS:923-928 |
| Earnings / CPI skip | No flag all session if any line of the listed files has a time ≥ prior session's day 16:00 and < today 09:30. Checked once per session. An unreadable file is logged and skipped. | `wf_skip_news` = `research/programs/inputs_earnings/megacap_earnings_edgar.txt,config/skip_days/cpi.txt` | TS:1344-1350, 1294-1326 |
| Time window | The wick candle must START at session minute ≥ `wf_from` and < `wf_to`. So wick candles from 09:30 to 11:29; registrations are stamped 09:31 to 11:30. In practice the first possible registration is stamped 09:37 (the scan needs 7 bars, TS:1363). | `wf_from` 0, `wf_to` 120 | TS:1357 |
| One position | No scan while a position is open. A pending order is dropped if a position opens. | — | TS:1357, 1460, 1464 |
| Per-chart cap | At most 5 filled flags per chart per day (hard-coded). | — | TS:1357 (`c.nd >= 5`) |
| Max per day | Entries refused once `trades_today ≥ max_daily_trades`. A trade is counted when the entry signal fires. | `max_daily_trades` = 2 | TS:1248, 1241; OC:88, 403 |
| Green stop | If on: no new flag once the day's closed P&L is positive. | `wf_green_stop` = false (off) | TS:1358, 983-988 |
| Pole | Pole top H = bar `h`; no later bar exceeds H. Pole start L = lowest low (bull) in bars `h − wf_pole_bars … h − 3`. No bar between breaks L or H. Length M = \|H − L\| ≥ `wf_pole_x` × the session's average bar range on that chart. At least `wf_pole_up` of the pole's bars close in direction D. | `wf_pole_x` 3.0; `wf_pole_bars` 15, `wf_pole_up` 0.6 (defaults) | TS:1364-1377 |
| Flag | 2 to `wf_flag_bars` bars after the pole top. Pullback from H between `wf_pull_lo` × M and `wf_pull_hi` × M. Flag high − low ≤ `wf_flag_range` × M. The shortest valid flag length wins. | `wf_pull_lo` 0.05, `wf_pull_hi` 0.7, `wf_flag_range` 1.0; `wf_flag_bars` 12 (default) | TS:1365, 1378-1380, 1408 |
| Wick candle | The last bar. Wick against the trade ≥ `wf_wick` × its range. Close position ≥ `wf_pos` (0 = far end, 1 = trade-side end). | `wf_wick` 0.3, `wf_pos` 0.5 | TS:1381-1384 |
| Trigger | Bull: wick-candle high + 0.25 × `wf_trig_ticks`. Bear: low − 0.25 × `wf_trig_ticks`. A stop order. | `wf_trig_ticks` 1 (default); `wf_entry` "break" (default) | TS:1396 |
| Stop | Bull: wick-candle low − 0.25. Bear: high + 0.25. | — | TS:1396 |
| Order life | Live until `m0 + 2 × tf` minutes, where `m0` is the START of the last 1-minute bar of the wick candle. On the 1-minute chart: wick candle 10:10 closes at 10:11:00; the order is live 10:11:00 → 10:12:00. **One minute.** | — (hard-coded 2) | TS:1398, 1414, 1355 |
| Cancel | Dropped if price trades at or through the stop before the trigger ("the wick gave way first"). | — | TS:1421 |
| Entry | First tick at or beyond the trigger inside the order's life. Fill = the trigger price. Needs R > 0.25 pts. | — | TS:1422, 1428, 1465 |
| Target | Trigger ± `wf_tgt_k` × M (measured from the trigger, not the fill). Handed to the executor as an absolute price. | `wf_tgt_k` = 2.0 | TS:1467-1468, 1097; `executor_main.cpp:783-784` |
| Size | If `wf_risk_usd` > 0: contracts = round(`wf_risk_usd` ÷ (R × point value)), between 1 and `qty_max`. Else `qty`. | BOT: `wf_risk_usd` 0, `qty` 10 → always 10 MNQ (= 1 NQ). PAGE: `wf_risk_usd` 130, `qty_max` 10 → 1-10 MNQ. | TS:1474-1477; RP:185 |
| Exits | Stop or target, whichever first. In the replay the stop is checked before the target on every price (RP:156-157). No trail, no break-even (`trail_step` 50000, `trail_be_trigger` 50000 put them out of reach; `wf_trail_r` 0). | `tp_r` 0.0 | RP:156-169 |
| End of day | Flat at 15:55 (`win_end` 1555). The replay closes at the close of the 15:54 bar. | `win_end` 1555, `eod_flatten_hour/min` 15/55 | TS:1134-1142; RP:234 |
| Day loss stop | Replay: no new entry once the day's closed $ ≤ `daily_loss_limit`. | BOT −1500; PAGE −300 | RP:184; OC:111 |

Registration is logged as `[TREND wick_flag] <date> <HH:MM> 1m bull flag · pole … · wick candle … → stop order …, stop …, target …` (TS:1406). The HH:MM is the time of the tick that closed the wick candle, so it is the wick candle's CLOSE time. The log prints the 1× target; the page recomputes it with `wf_tgt_k` (WF:508-509).

### 2.2 What the page adds on top (the TAKE label)

The page labels each flag with `takeOf` (PAGE:67). A flag is **TAKE** only if all five hold:

| Check | Source field | Where set |
|---|---|---|
| On the gap's side | `gap_side` | WF:504 |
| Not an earnings morning | `earnings_skip` (any mega-cap release since the prior 16:00) | WF:505, 53-66 |
| Not a CPI morning | `cpi_skip` (Postgres `calendar`, kind `cpi`) | WF:506, 245-260 |
| 1-minute chart | `chart_ok` = (tf == 1) | WF:511 |
| Registered before 11:30 | `window` = "midday" if `time >= "11:30"` | WF:510 |

TAKE does **not** check the 2-a-day limit, whether a trade is already open, or the order's expiry. Those are handled by the ticket's state machine (section 4.3).

### 2.3 Second leg: ORB 15 on the gap side

ORB = opening range breakout. On the page this is computed in Python (`_orb15`, WF:263-298), not by the engine.

| Rule | Condition | Line |
|---|---|---|
| Needs a gap | `gap_side` long or short, else status `no_gap` | WF:267 |
| Range | High and low of the 15 one-minute bars 09:30-09:44. Fewer than 15 bars → `forming` (live, before 09:45) or `none`. | WF:268-273 |
| Trigger | Gap up: range high + 0.25. Gap down: range low − 0.25. | WF:275 |
| Stop | Range midpoint − 0.25 (long) / + 0.25 (short), rounded to 2 decimals. | WF:275 |
| Entry | First bar from 09:45 whose high (low) reaches the trigger, before 11:30. Fill = the trigger, or the bar's open if it opened beyond it. | WF:277-284 |
| Expiry | Not touched by 11:30 → `expired`. | WF:280, 296-297 |
| Exit | Stop (checked from the entry bar on), else the open of the 15:55 bar. No target. | WF:286-293 |
| Skip | `skip` = "earnings" or "cpi" on those mornings. | WF:526 |
| Size shown | `mnq_at_130` = round(130 ÷ (risk pts × 2)), 1 to 40. | WF:276 |

The dry bot for this leg is `nq-executor-local@lucid50flex_orb15` (`config/lucid50flex_orb15_config.json`: mode `range_break`, `rb_from` 930, `rb_to` 945, `rb_touch` true, `rb_stop_mid` true, `rb_gap_first` true, `rb_last_entry` 1130, `max_daily_trades` 1, `qty` 1 MNQ, same `wf_skip_news` files).

### 2.4 10:00 momentum (M10 card)

Computed in Python (`_m10_day`, WF:308-361). Constants WF:307.

| Rule | Condition |
|---|---|
| Read bar | The 09:59 bar (final). Before it exists, the latest bar so far ("forming"). |
| Move | Close of the read bar minus the close 45 one-minute bars earlier (46 closes; they reach back before 09:30). |
| Efficiency ratio | \|move\| ÷ sum of the 45 absolute one-minute changes. Must be ≥ 0.30. |
| VWAP check | Read-bar close on the move's side of the 09:30-09:59 VWAP. |
| Open check | Read-bar close on the move's side of the 09:30 open. |
| Signal | All three true → side = sign of the move. Else `no_signal`. |
| Entry | Open of the 10:00 bar, 1 NQ. |
| Target / stop | +15.25 pts / −30 pts from the entry. Stop is checked first in a shared minute. |
| End | Close of the 15:54 bar. |
| $ | (pts − 0.25) × 20. |

### 2.5 The macro day plan

Computed in Python (`_build`, DP:103-162). A read, not a signal.

| Item | Exact definition | Line |
|---|---|---|
| Full session | A day with ≥ 330 RTH bars (09:30-15:59) in `bars_1m`. Needs ≥ 15 of them before the day or the route returns 404. | DP:105-107 |
| ATR (day plan) | Mean of (high − low) of the last 14 full sessions. | DP:109 |
| Prior close | Last RTH close of the last full session. | DP:108, 110 |
| IBS | (prior close − prior low) ÷ (prior high − prior low). **Weak close** = IBS ≤ 0.30. Page shows "strong" at ≥ 0.70. | DP:110, 125; DayPlan.tsx:91 |
| 5-session change | 100 × (last close − close 5 sessions earlier) ÷ that close. | DP:111 |
| Trend | Prior close vs the mean of the last 200 full-session closes (200 sessions; they span the 2026-03-19 → 09-21 data hole). | DP:112, 116 |
| VIX | Last row of `data/regime/VIX_History.csv` dated strictly before the day (column 5 = close). `vix_stale` = that row is older than the last full session. | DP:77-89, 117 |
| VIX bucket → range | < 15 calm 0.94 % · < 20 normal 1.33 % · < 30 elevated 1.96 % · else fear 2.96 %. Range pts = prior close × %. | DP:33, 134 |
| Fear lean | Weak close AND VIX ≥ 20. Long only. | DP:126 |
| Softer signs | VIX ≥ 30; VIX up > 3 in a day; 5-session change < −3 %. | DP:128-130 |
| Stand aside | CPI morning, mega-cap earnings, FOMC day (same helpers as the flag list). | DP:119-124, 138 |
| Watch labels | Hot week = 5-session change > +3 %. a200_fear = above the 200 AND VIX ≥ 20. Labels only. | DP:140 |
| Gap size | \|open − prior close\| ÷ ATR: small < 0.15, medium < 0.5, else large. Fill odds 90 / 62 / 30 %; straight-first-hour odds 33 / 36 / 43 %. | DP:35, 146-151 |
| Path | From 09:30 to a cut-off: straightness = \|move\| ÷ range, move in ATR. **Straight** = straightness ≥ 0.55 AND move ≥ 0.25 ATR. **Choppy** = straightness < 0.30. Else middle. Needs ≥ 5 bars. | DP:92-100 |
| First hour | Path to 10:30. Final once ≥ 55 bars. `vs_gap` = with / against (not for small gaps). | DP:148-152 |
| The read | Path to 09:50 once the 09:49 bar exists; replaced by the path to 10:00 once the 09:59 bar exists. Straight → `status` "straight" with its side. Else "none". Before 09:50 → "forming". | DP:154-160 |
| Points left | ATR × 0.045 at 09:50, 0.048 at 10:00, 0.028 at 10:15, 0.017 at 10:30, 0 at 11:00; "right %" 74 / 78 / 82 / 84 / 86. | DP:37, 144 |

---

## 3. Every parameter

### 3.1 Config keys (BOT cfg vs PAGE cfg)

`wf_*`, `mode`, `session`, `win_*` are parsed in TS:650-715. The rest in OC:335-446.

| Key | BOT cfg | PAGE cfg | Unit | What it does | If it moves |
|---|---|---|---|---|---|
| `account_label` | abk_flags | lucid50flex_flags_wide | — | Row label in `live_trades` (dry runs add `_dry`) | Page panels read fixed labels (section 4.14) |
| `strategy` | ABK_FLAGS | WICK_FLAG_WIDE_LUCID50F | — | Strategy tag | — |
| `dry_run` | true | true | — | No orders reach an account | — |
| `engine` / `mode` / `session` | trend / wick_flag / rth | same | — | Selects the rule and the 09:30-16:00 anchor | — |
| `symbol` / `trade_contract` | MNQ / MNQZ6 | same | — | Traded contract (signals come from NQ ticks) | Roll to H7 is due before 2026-12-10 |
| `point_value` | 2 | 2 | $/pt | MNQ dollar value | Changes sizing and $ |
| `commission_rt` | 1.82 | 1.82 | $/contract round trip | Subtracted in replay $ (RP:137) | Changes `bot` $ |
| `qty` | 10 | 3 | contracts | Size when `wf_risk_usd` = 0 | BOT: fixed 10 MNQ |
| `qty_max` | 10 | 10 | contracts | Cap on any size | Caps risk sizing |
| `wf_risk_usd` | 0.0 | 130.0 | $ | Size each flag to this risk | PAGE "bot" trades are 1-10 MNQ |
| `max_daily_trades` | 2 | 2 | trades | Daily entry cap | More flags a day |
| `daily_loss_limit` | −1500.0 | −300 | $ | No new entry once closed $ ≤ this | PAGE replay stops earlier |
| `daily_loss_flatten` | −3000.0 | −1000.0 | $ | Executor flattens on realised + open leg (not in the replay) | — |
| `starting_balance` | 150000.0 | 50000.0 | $ | Account model | — |
| `trailing_drawdown_cap` | 15000.0 | 2000.0 | $ | Account model | — |
| `win_start` / `win_end` | 930 / 1555 | same | HHMM | Entries allowed in [start, end); flat at end | Changes the flatten time |
| `eod_flatten_hour` / `_min` | 15 / 55 | same | — | Executor end-of-day flatten | — |
| `tf_min` | 1 | 1 | min | Base bar | — |
| `sl_points` | 100 | 100 | pts | Fallback stop; the flag hands its own absolute stop | — |
| `tp_r` | 0.0 | 0.0 | R | No generic R target; the flag hands an absolute target | — |
| `trail_step` / `trail_be_trigger` | 50000 / 50000.0 | same | pts | Out of reach → no trailing, no break-even | Lower values would add a trail (tested and rejected) |
| `wf_tfs` | "1" | "1" | minutes | Charts scanned | Adding 2-5 adds charts |
| `wf_from` / `wf_to` | 0 / 120 | same | min after 09:30 | Wick candle start window | 120 = until 11:30 |
| `wf_gap` | true | true | — | Gap-side filter | false = both sides of the day |
| `wf_green_stop` | false | false | — | Stop after a green day | — |
| `wf_skip_news` | 2 files | same 2 files | paths | Earnings + CPI skip | "" = no skip |
| `wf_tgt_k` | 2.0 | 2.0 | × pole | Target multiple | Page reads it as `tgt_k` |
| `wf_straight` | 0.0 | 0.0 | ratio | Session straightness floor | 0.55 = the old strict rule |
| `wf_pole_x` | 3.0 | 3.0 | × avg bar | Minimum pole length | Higher = fewer, bigger poles |
| `wf_wick` | 0.3 | 0.3 | share of bar | Minimum wick | — |
| `wf_pos` | 0.5 | 0.5 | share of bar | Close position | — |
| `wf_pull_lo` / `wf_pull_hi` | 0.05 / 0.7 | same | × pole | Pullback band | — |
| `wf_flag_range` | 1.0 | 1.0 | × pole | Max flag range | — |
| `wf_pole_up`, `wf_pole_bars`, `wf_flag_bars` | not set → 0.6, 15, 12 | same | — | Pole quality, look-back, flag length | TS:369-370 |
| `wf_first_pb`, `wf_entry`, `wf_trig_ticks`, `wf_confirm`, `wf_trail_r`, `wf_sess_start`, `wf_sess_len` | not set → false, "break", 1, false, 0, 930, 390 | same | — | Variants, all off | TS:336-364 |

The page's flag LIST does not use PAGE cfg as written. It uses a modified copy (WF:491): `wf_gap` false, `wf_green_stop` false, `wf_skip_news` "", `max_daily_trades` 99, `daily_loss_limit` −1e9, `wf_risk_usd` 0, `qty` 1, `qty_max` 1, `wf_to` 210 (13:00), `wf_tfs` "1,2,3,4,5". The page's "bot" trades use PAGE cfg unchanged (WF:497).

### 3.2 Constants hard-coded in the page and routers

| Constant | Value | Where |
|---|---|---|
| Momentum since open: weak ≤ / strong > | 0.113 / 0.257 ATR | WF:146, 226-227 |
| Momentum last 30 min: weak ≤ / strong > | 0.106 / 0.223 ATR | WF:146 |
| 30-min look-back bar | last bar ≤ registration minute − 31 | WF:235 |
| Order life (page) | 2 chart bars added to the registration time | PAGE:184, 247, 309-310, 529 |
| Order life (other sessions) | registration time + 2 min | WF:668 |
| Order life (engine) | wick-bar start + 2 × tf min | TS:1398 |
| Default risk per flag | $130 | PAGE:212, 217, 457 |
| Risk input | min 25, step 5 | PAGE:457 |
| Size formula (page) | round(risk ÷ (pts × 2)), 1 to **40** MNQ | PAGE:188, 430, 528 |
| Size formula (API `mnq_at_130`, flags) | round(130 ÷ (pts × 2)), 1 to **10** | WF:521 |
| Size formula (API, ORB) | same, 1 to 40 | WF:276 |
| Max flags a day (page) | 2 | PAGE:306, 313, 350; FlowRail.tsx:50; HandRules.tsx:37-38 |
| Flag window (page) | 570 ≤ minute < 690 | PAGE:308, 349 |
| ORB range / arm / expiry | 570-585 / from 585 / 690 | WF:268, 277, 280; PAGE:290, 312 |
| "In trade" until | minute 955 | PAGE:288, 303, 532 |
| Midday label | registration time ≥ "11:30" | WF:510 |
| Scan end | `wf_to` 210 (13:00) | WF:491 |
| Chart frames | 1, 2, 3, 4, 5 min; default 1 | PAGE:55, 207 |
| Chart RTH bounds | 570 to 960 | PAGE:135, 274 |
| Book strip colours | > +0.002 blue, < −0.002 red, else grey | PAGE:141; bookColors.ts |
| Book bucket edges | from `book_flag_research.json`: −0.0127, −0.0041, 0.0019, 0.0091 | PAGE:98-101 |
| Page poll, main | 15 s (live day only) | PAGE:255 |
| Clock re-render | 1 s live, 15 s otherwise | PAGE:220 |
| Day plan poll | 30 s | DayPlan.tsx:55 |
| Other sessions poll | 20 s | SessionFlags.tsx:116 |
| FlowRail clock | 1 s | FlowRail.tsx:36 |
| LIVE badge | stream status "live" AND tick age ≤ 15 s | PAGE:364 |
| Stream stale / reconnect | 5 s stale; back-off 1 → 15 s; 3 failed connects = fallback | market_stream.ts:53, 178-180 |
| `/api/wickflags` cache | 20 s per day | WF:480 |
| `/api/flags/dayplan` cache | 20 s per day, dropped after 600 s | DP:174, 178 |
| `/api/wickflags/sessions` cache | 30 s per day | WF:691 |
| Range model cache / M10 history cache | 1800 s each | WF:211, 368 |
| Replay timeout / build timeout | 60 s / 180 s | WF:123, 97 |
| Bars loaded for the replay | day − 6 days … day | WF:110, 122 |
| Context straightness OK | ≥ 0.55 (returned, not shown) | WF:442 |
| Day plan path cuts | straight ≥ 0.55 and ≥ 0.25 ATR; choppy < 0.30 | DP:98 |
| Gap size cuts | 0.15 / 0.5 ATR | DP:147 |
| VIX buckets | 15 / 20 / 30 → 0.94 / 1.33 / 1.96 / 2.96 % | DP:33 |
| Weak close / fear | IBS ≤ 0.30; VIX ≥ 20 | DP:125-126 |
| Full session | ≥ 330 RTH bars | DP:105 |
| M10 | target 15.25, stop 30, ER ≥ 0.30, look-back 45, cost 0.25 pt, 30-session history | WF:307, 360, 365 |
| M10 countdown | shown in the last 30 min before 10:00 | M10Card.tsx:35 |
| ORB tick | 0.25 | WF:275 |
| Range model | VIX9D ≤ 5 calendar days old; ≥ 500 VIX rows; ≥ 800 sessions with ≥ 350 bars; ≥ 500 fit rows; bands = 10/25/75/90th percentile of residuals | WF:175-199 |
| Range vs ATR words | < 0.85 quieter, > 1.15 wider | RangeForecast.tsx:23 |
| Reach-odds windows | 09:45-11:15 (585-675) and 15:00-15:30 (900-930) | LevelOdds.tsx:35 |
| Reach-odds distances | 0.10, 0.25, 0.50, 1.00, 1.50 ATR; "at price" < 0.07 ATR | LevelOdds.tsx:15-17, 55 |
| Other sessions | trail 0.5 R, no target, 1 NQ = $20/pt, cost $5, forward need 40, since 2026-11-09 | WF:604, 616, 736 |
| Journal $ | MNQ $2/pt, NQ $20/pt; commission MNQ 1.82, NQ 4.0 | WF:753-754 |
| Journal verdict | < 30 trades "too few"; avg ≥ 0.5 R "fast-payout"; ≥ 0.2 R "rule-like"; else "no edge yet" | WF:805-807 |
| Journal plan panel | risk $300, max 2 trades, day stop −$600, day cap +$600, target $3,000, min 2 days, drawdown $2,000, lock at +$2,100, floor +$100 | FlagJournal.tsx:16 |
| Telegram alert | id ≤ 80 chars, text ≤ 600; once per id per backend run; 20 s timeout | FL:35-49 |

---

## 4. Every feature on the page, top to bottom

Unless noted, numbers come from `GET /api/wickflags?day=` (field paths below are in that response), refreshed every 15 s on today's date and once on a past date. On a past date nothing polls.

### 4.1 Onboarding overlay (`FlagsOnboarding.tsx`)
- **Sees:** an 8-step guide on the first visit. "How to use" reopens it.
- **Stored:** `localStorage["flags-onboarding-done-v1"] = "1"` when closed.
- **Note:** static text. Parts are out of date (section 7.12).

### 4.2 Header bar (PAGE:356-372)
- **Date picker.** Any day up to today (New York date). Changing it reloads everything for that day.
- **LIVE badge** (today only). Green "● LIVE price · tick Ns · data HH:MM ET" when the WebSocket is live and the last tick is ≤ 15 s old. Red "NOT LIVE" otherwise. "data HH:MM" is when the last poll succeeded.
- **🔔 sound.** Beep + browser notification on a new TAKE flag, an ORB event, a 10:00 event. Turning it on asks for notification permission.
- **✈ Telegram.** Also posts each alert to `POST /api/flags/notify`.
- **Stored:** `flags-alerts` = `{"sound":true,"telegram":false}`; `flags-tf` (chart frame); `flags-risk-usd`.
- **Errors:** a red line under the bar shows the last fetch error (for example `HTTP 401`).
- Alerts are not sent for flags already present on the first load (PAGE:240-252).

### 4.3 Flow rail (`FlowRail.tsx`)
- **Sees:** six steps (Before the open → Opening range → Range order → Flag window → In a trade → Done), the current one highlighted, one sentence "now", a "next" with a countdown, and a thin progress bar.
- **Source:** the page's own state (`state.kind`, PAGE:296-314), `flagsTaken`, the gap side, and the browser clock in New York time (ticks every second).
- **Blocked days:** all steps struck through with the reason (no gap / earnings / CPI / calendar unknown).
- **Past date:** "Past session — this is a review."
- The countdown turns yellow in the last 120 s.

### 4.4 Day plan card (`DayPlan.tsx`, id `fl-dayplan`)
- **Source:** `GET /api/flags/dayplan?day=`, every 30 s on today's date. Definitions in section 2.5.
- **Headline:** one sentence. Stand-aside days first; before the open the regime and expected range; after 09:50 the read.
- **Step 1 Regime:** VIX prior close and bucket (`regime.vix`, `vix_bucket`), expected range (`range_pts`, `range_pct`), trend (`above_200`), yesterday's close (`ibs`, `weak_close`), fear lean (`fear_lean`), calendar (`stand_aside`, `calendar_unknown`), watch labels (`watch`).
- **Step 2 The day so far:** gap (`category.gap_pts`, `gap_size`), fill odds (`fill_pct`), flag side (`gap_side`), first hour (`first_hour.kind` and side), versus the gap (`vs_gap`).
- **Step 3 The read:** `read.status`, side, time, and a bar chart of `read.left` (points usually left, % the early side is right). The current time slot is yellow.
- **Step 4 How we enter:** static text filled with the gap side, 0.25 × ATR, and whether the fear lean is on.
- **Missing data:** "Day plan loading…"; on an error with no earlier data "Day plan unavailable (…) — the rest of the page works without it". Before 09:30 step 2 says the open has not printed. `vix` null → "–". A stale VIX is only said in the tooltip of the VIX row.
- **Stored:** `flags.dayplan.open` ("0" = collapsed).

### 4.5 Section nav (`SectionNav.tsx`)
Sticky chips that scroll to each section. The "Flags" chip shows the number of TAKE flags.

### 4.6 Trade ticket (id `fl-window`, PAGE:391-462)
The one thing to do now. The state is chosen in this order (PAGE:296-314):

| # | Condition | Title shown |
|---|---|---|
| 1 | `context.earnings` not empty | NO TRADES TODAY (earnings) |
| 2 | `context.cal.unknown` | CHECK THE NEWS CALENDAR |
| 3 | `context.cal.cpi` | NO TRADES TODAY — CPI |
| 4 | no gap side | NO GAP → NO TRADES (or NO PRIOR SESSION) |
| 5 | past date | "… · session over" with the count of TAKE flags and bot $ |
| 6 | a TAKE flag entered and still open before 15:55, or a bot trade open | IN TRADE · FLAG |
| 7 | ORB triggered and open | IN TRADE · ORB 15 |
| 8 | ≥ 2 TAKE flags entered and ORB not armed | DONE FOR TODAY |
| 9 | before 09:30 | "… from 09:30" |
| 10 | 11:30 or later | WINDOW CLOSED (09:30-11:30) |
| 11 | latest TAKE flag "not triggered" and now < registration + 2 × tf min | PLACE THE FLAG ORDER NOW · BUY/SELL STOP |
| 12 | ORB armed (09:45-11:30, no skip) | ORB 15 ARMED · BUY/SELL STOP price |
| 13 | before 09:45 | ORB RANGE FORMING (n/15 bars) |
| 14 | otherwise | WINDOW OPEN · waiting for a flag |

Four tiles under the title:

| Tile | Value | Source |
|---|---|---|
| Morning gap | `context.gap` (09:30 bar open − prior 15:59 bar close) | `bars_1m`; WF:415-420, 444-446 |
| Expected range | `context.range_fc.pts` with the 50 % band; falls back to `context.atr` | VIX9D model, WF:165-225 |
| Range so far | `context.high − context.low`, and % of the forecast | today's RTH bars |
| Move since the open | `context.mom_now` = (last close − open) × gap direction ÷ ATR, with strong / normal / weak | WF:450-451; ATR from `session_stats.atr14_pts` of the latest earlier session (WF:147-156) |

When a flag is attached to the state, six boxes: BUY/SELL STOP (`trigger`), STOP (`stop`), TARGET n× (`target`, n = `tgt_k`), size at your risk (page formula, also "1 NQ risks $…" = pts × 20), momentum into it (`mom_open`, `mom_30`), and "order valid until" or R:R. Each price has a copy button.

Right column, "Today's checklist": the ORB box (range, trigger, stop, risk, MNQ at $130, result), then five ticks: gap side; no earnings; no CPI ("?" in yellow when unknown; "FOMC day (caution)" is appended when `cal.fomc`); inside 09:30-11:30; flags taken n/2. Then the risk input and "bot today" = sum of `bot[].usd` with each trade's time and exit reason.

Missing data: "loading…" until the first answer. `–` where a number is null.

### 4.7 Trading it by hand (`HandRules.tsx`, id `fl-hand`)
Five steps filled with today's side, the ORB trigger and stop, the target multiple and flags taken; a row of "tested and lost — don't" chips; a "Why" fold. All text is static except those numbers. A late note appears by clock: before 11:00 "early", 11:00-11:30 "late — the edge thins", after 11:30 "window closed".
**Stored:** `flags.hand.open`.

### 4.8 Chart (id `fl-chart`, PAGE:102-179, 469-488)
- **Candles:** built in the browser from `bars` (1-minute RTH bars, New York wall-clock epochs) for the chosen frame, aligned to 09:30. On today's date the WebSocket's in-progress 1-minute candle replaces or extends the last bar (PAGE:267-279); if the stream is not live, only polled bars show.
- **VWAP:** dotted line, cumulative typical price × volume from 09:30, computed in the browser.
- **Book strip:** bottom 15 % of the pane. Mean of `book` (per-minute `book_1m.avg_imbalance − 0.5`; + = bids heavier) per candle.
- **Markers:** a circle under/over the wick candle of every flag on that frame (yellow TAKE, purple after 11:30 on the gap side, grey otherwise) with its book bucket; blue arrows at the page-config bot's entries.
- **Lines:** click a flag row to draw entry, stop, target, pole top, pole start.
- **Frame buttons:** 1m-5m; a dot marks a frame with a TAKE flag (only 1m can have one). A new flag switches the chart to its frame automatically.
- **Missing:** "no bars for this day" / "loading…".

### 4.9 10:00 momentum card (`M10Card.tsx`, id `fl-m10`)
- **Source:** `m10` in the main response; rule in section 2.4. Hidden if the server could not compute it.
- **States:** Waiting for 09:30 → Read so far (with a countdown in the last 30 min) → NO TRADE TODAY or SIGNAL … AT MARKET NOW → IN TRADE (live points from the stream price, $ = pts × 20 − 5) → TARGET / STOPPED / CLOSED 15:54.
- **Three checks** shown as ticks: straight 45 min (ER), VWAP side, open side.
- **History:** `m10.history`, the same code on the last 30 sessions that have a 09:59 bar; one chip per signal day with its $.

### 4.10 Expected range (`RangeForecast.tsx`, id `fl-range`)
- **Source:** `context.range_fc`. Hidden when null.
- **Model:** log(RTH range ÷ open) regressed on yesterday's value, the 5-session mean, the 22-session mean and log of the prior VIX9D close; refit on every session before the day (`session_stats`, sessions with ≥ 350 bars, from 2011-02). Priced off today's open, or the prior close before the open (`basis`).
- **Sees:** forecast points, the 50 % and 80 % bands, the 14-day ATR and a word for the comparison, a bar with today's range so far, and the VIX9D close used with its date. Yellow "older than the last session, refresh pending" when `stale`.

### 4.11 Reach odds (`LevelOdds.tsx`, id `fl-levels`)
- **Levels:** prior day high / low / close, overnight high / low (prior close → 09:29, skipping 16:00-17:59), open, VWAP, today's high / low, the two round hundreds around the last price. Same prices merge into one row.
- **Odds:** two fixed tables typed into the component (30 min, 60 min, by 15:55), interpolated by distance in ATR. Shown only when `context.last_time` is 09:45-11:15 or 15:00-15:30; otherwise "—".
- **Missing:** "no price yet" / "ATR not available".

### 4.12 Order book research (`BookResearch.tsx`, id `fl-book`)
Static study read from `data/flags_forward/book_flag_research.json` (generated 2026-11-10): R per flag in five book-imbalance groups for two periods. Hidden if the file is missing. The text itself says the effect is most likely chance.

### 4.13 Flags table (id `fl-table`, PAGE:498-547)
- **Rows:** `flags[]`. Default: TAKE flags only. "show skipped flags too" shows all (all five frames, both gap sides, to 13:00).
- **Columns:** time (registration = wick-candle close), chart, side, take? (TAKE / skip reason), entry (`trigger`), stop, target, risk pts, R:R (target distance ÷ risk, page-computed), MNQ at your risk, order until (time + 2 × tf min), momentum, result (`status` and `r_result`), journal button.
- **Result:** `not triggered`, `stopped`, `target`, `closed 15:55`. Today before 15:55 a "closed 15:55" row shows as OPEN. `r_result` = points ÷ max(0.25, \|entry − stop\|), no costs.
- **"I took this"** pre-fills the journal form.
- **Fold:** static research numbers, then `rule` from the server.

### 4.14 Other sessions (`SessionFlags.tsx`, id `fl-sessions`)
- **Source:** `GET /api/wickflags/sessions?day=`, every 20 s on today's date.
- **Windows** (WF:557-565): NY 08:30 (entries 55 min), Asia open 18:00 the evening before (entries 60, flat after 384), London 03:00 (60 / 385), NY pre-market 07:00 (145), China/HK 21:30 the evening before (60 / 325), NY midday 11:30 (weak), NY last hour 15:00 (weak). Weak ones are hidden until "show WEAK".
- **Rule replayed:** PAGE cfg with `wf_gap` off, no news skip, both sides, each window its own session, 0.5 R trailing stop at each 1-minute close, no target, flat at the window end, cap = `max_daily_trades` (2). Midday and last hour keep the 09:30 session and use `wf_from`/`wf_to` 120-330 and 330-380.
- **Per window:** tier badge, times, status, research numbers typed into the router, three confirmation ticks, the dry book's forward count toward 40 (`live_trades` label `flags_sess_<book>_dry`), a ticket (place order / in trade with the stop to move / wait / done), the replayed trades, the dry book's fills.
- **Alerts:** order to place or stop to move, in TRADE windows (and WATCH if switched on).
- **Stored:** `flags.sessions.alerts` = `{sound, telegram, watch}`.

### 4.15 Journal (`FlagJournal.tsx`, id `fl-journal`)
- **Source:** `GET /api/wickflags/journal` on load and after each save (no polling). Saves with `POST`.
- **Storage:** `rithmic_engine/data/flags_forward/journal.jsonl`, append-only. A correction is a new line with the same id; delete writes `deleted: true`. It holds 2 trades today, both under account `live-1`.
- **Stats:** trades, win rate, average R, total R, average win / loss, $, days, verdict (all accounts together).
- **Plan panel:** for the account typed in the form (default `eval-1`): today's trades and $, STOP reasons, progress to $3,000, drawdown room on an end-of-day trailing $2,000, best-day share.
- **Form:** account, day, time, side, contract, qty, entry, stop, exit, chart, note.

### 4.16 What the research says (`FlagFindings.tsx`, id `fl-findings`)
Static text, collapsed by default. No data source.

### 4.17 Dry-run executors today (id `fl-dry`, PAGE:555-570)
- **Source:** `dry` = today's rows of `live_trades` for seven fixed labels (WF:67): F `lucid50flex_flags_wide_dry`, O `lucid50flex_orb15_dry`, E `…_flags_gapx_dry`, D `…_flags_gap_dry`, A `…_flags_dry`, B `…_flags_risk_dry`, C `…_flags_book_dry`.
- **Sees:** per arm the day's $ and each fill. "no fills (not running, or no flag)" when empty.
- See section 7.4: only arm O is running today.

---

## 5. Every API route the page calls

Auth for all HTTP routes: the JWT middleware (`bot/ui/auth.py:97-130`) requires a valid token on `/api/*` unless `API_AUTH_DISABLED=true`. The page sends `Authorization: Bearer <next-auth accessToken>` (`api.ts:17-23`). On this box an unauthenticated call returns 401. Page-side timeout: 60 s (20 s for notify).

### 5.1 `GET /api/wickflags?day=YYYY-MM-DD` (WF:474-548)
`day` optional (default: today in New York). Cached 20 s per day. Rebuilds the replay binary first if it is older than RP or TS. If there are no NQ bars in the 7-day span it returns only `ok`, `context {day, bars: 0}` and empty `flags`, `bot`, `dry`, `bars`.

| Field | Type | Meaning |
|---|---|---|
| `ok` | bool | true |
| `tgt_k` | number | `wf_tgt_k` of PAGE cfg |
| `rule` | string | Rule text (partly hard-coded) |
| `bars` | [[t,o,h,l,c,v]] | Today's RTH 1-minute bars; `t` = New York wall-clock time as an epoch |
| `book` | [[t, v]] | Per-minute `avg_imbalance − 0.5` |
| `book_research` | object / null | Contents of `book_flag_research.json` |
| `context.day`, `bars` | string, int | Day; number of RTH bars today |
| `context.prior_day`, `prior_close`, `prior_high`, `prior_low` | | Last day that has a 15:59 bar; its 15:59 close; its RTH high / low |
| `context.on_high`, `on_low` | number | Overnight high / low |
| `context.earnings` | [{ticker, accepted_et}] | Releases from prior day 16:00 to today 09:30 |
| `context.atr` | number / null | `session_stats.atr14_pts` of the latest earlier session |
| `context.cal` | {cpi, fomc, nfp, ppi, known_until, unknown, error?} | Calendar; `unknown` = day is past the last loaded CPI date, or the query failed |
| `context.range_fc` | object / null | `pts, lo50, hi50, lo80, hi80, basis, vix9d, vix9d_date, stale, n_fit, last_session, last_range` |
| `context.open, high, low, last, last_time` | | Today's RTH values so far |
| `context.vwap, vwap_ok, straight, straight_ok, context_ok, direction` | | Session VWAP and the old "context" checks (not shown on the page) |
| `context.gap, gap_side` | number, long/short/none | Open − prior close |
| `context.mom_now, mom_now_label` | | Move since the open in the gap's direction, in ATR |
| `flags[]` | | One per registration in the scan run: `time, tf, side, pole_low, pole_high, pole, pole_x_bar, wick_low, wick_high, trigger, stop, target, gap_side, earnings_skip, cpi_skip, chart_ok, window, mom_open(+label), mom_30(+label), status, entry_time?, exit?, r_result?, risk_pts, rr, mnq_at_130, book` |
| `bot[]` | | Trades of PAGE cfg as written: `tf, side, time, entry, stop, target, units, exit, pts, usd, reason` (stop / target / eod) |
| `dry` | {arm: [fill]} | `time, side, entry, exit, stop, qty, usd, reason` |
| `orb` | object | `status, side, bars, range_hi, range_lo, trigger, stop, risk_pts, mnq_at_130, entry, entry_time, exit, exit_time, reason, pts, r, skip` |
| `m10` | object / null | `day, status, target_pts, stop_pts, er_min, read_time, er, move, side_read, vwap, last, open, checks{er,vwap,open}, side, entry, stop, target, exit, exit_time, pts, usd, now, open_pts, history[]` |

`flags[].book` = the book reading in the minute before the entry (or before the registration), signed to the flag's side.

### 5.2 `GET /api/flags/dayplan?day=` (DP:165-179)
Cached 20 s. 400 on a bad date; 404 with fewer than 15 full sessions before the day.

| Field | Meaning |
|---|---|
| `regime` | `prior_day, prior_close, atr, vix, vix_date, vix_stale, vix_bucket, range_pct, range_pts, above_200, sma200, trend_note, ibs, weak_close, week_pct, fear_lean, fear_soft[], stand_aside[], calendar_unknown, watch{hot_week, a200_fear}` |
| `category` | `open` (null before the open), `gap_pts, gap_atr, gap_size, gap_side, fill_pct, straight_pct, first_hour{kind, side, straightness, move_atr, move_pts, bars, last}, first_hour_final, vs_gap, high, low, last, last_min` |
| `read` | `status` (before / forming / straight / none), `side, at, path, so_far, ref, r950, r1000, left[{at, pts, right_pct}]` |
| `source` | Text |

### 5.3 `GET /api/wickflags/sessions?day=` (WF:685-742)
Cached 30 s. Returns `ok, day, forward_since, forward_need, rule, windows[]`. Each window: `key, label, start, entries_until, flat, status` (upcoming / entries open / managing / done), `trades[]` (`side, time, entry, stop, exit, pts, reason, risk_pts, r, usd_nq`), `flags` (count), `pending`, `cap, usd_nq, dry[] | null, tier, research{usd_trade, usd_yr, years, r_2010, es}, ticket{kind, …}, forward{trades, wins, usd, first, last}`. Bars after "now" are dropped before the replay.

### 5.4 `GET /api/wickflags/journal` and `POST /api/wickflags/journal` (WF:795-823)
GET returns `trades[]` (stored fields plus computed `r`, `usd`, `risk_usd`) and `stats`. POST body: `id?, day, time, account, side, instrument, qty (1-100), entry, stop, exit?, tf?, gap_side?, note, deleted`. 400 if side is not long/short or the stop equals the entry. Returns `{ok, id}`.

### 5.5 `POST /api/flags/notify` (FL:32-49)
Body `{id, text}`. Runs `grid-notify <text>` (Telegram). Each id is sent once per backend run; a failed send frees the id. Returns `{ok, sent}`.

### 5.6 `WS /ws/market?venue=rithmic&symbol=NQ&token=<jwt>` (MS)
Opened directly to `:8080` (`market_stream.ts:142-146`). Checks the token itself. Frames: `snapshot` then `tick` (ticks, quotes, and state: `price, bid, ask, tick_ts, candle{time,o,h,l,c,v,n}, …`), a heartbeat every 1 s. The candle time is a real UTC epoch; the page shifts it to the bars' wall-clock convention (PAGE:270-272). Source: the collector's fan-out on port 8198, with Postgres as fallback.

---

## 6. The automation around it

Read from `systemctl --user list-timers --all` and `crontab -l` on 2026-11-19.

| Unit / job | Schedule | Runs | Writes | Alerts |
|---|---|---|---|---|
| `rithmic-collector-local.service` | always | tick collector | Postgres `ticks`, `bbo`; fan-out :8198 | — |
| `rithmic-collector-watchdog.timer` | every 2 min | collector watchdog | restarts the collector on a stall | — |
| `bars-1m.timer` | every minute at :05 | `scripts/refresh_bars.sh` | `bars_1m`, `book_1m` (NQ, ES), `session_stats` (last 3 sessions) | stderr only |
| `dashboard-api-local.service` | always | `python -m ui.app` on :8080 | serves every route above | — |
| cron `vix_fetch.sh` | Cyprus 00:30 and 02:30 Tue-Sat; 05:30 Tue-Sat (22:30 ET); 15:30 Mon-Fri (08:30 ET) | `scripts/vix_fetch.sh` | `data/regime/VIX*_History.csv` | log `data/logs/vix_fetch.log` |
| `earnings-refresh.timer` | Mon-Fri 08:45 and 16:45 ET | `scripts/earnings_refresh.sh` (SEC EDGAR, 7 tickers) | `research/programs/inputs_earnings/megacap_earnings_edgar.txt` | exit 1 on a failed fetch; old file kept |
| `flags-daily.timer` | Mon-Fri 16:40 ET | `scripts/flags_daily.sh` | `data/flags_forward/<day>.txt`, `report.md`, `plan_1nq.csv`, `book_log.csv`, `cache/` | One Telegram line on a parity or fill mismatch, or a path below the band's 5th percentile |
| `abk-forward-report.timer` | Mon-Fri 16:45 ET | `scripts/abk_forward_report.sh --quiet` | `data/abk_forward/report.md`, `report.json`; then `research/programs/out/forward_trade_tags.txt` | Telegram when an account turns RED (once per change) |
| `nq-executor-local@abk_flags`, `@lucidflex_abk_flags`, `@etfeod_abk_flags` | always (dry run) | the flag bots (same flags at 10 / 3 / 2 MNQ) | `live_trades` `<label>_dry`, `data/logs/nq_executor_<label>.log` | — |
| `nq-executor-local@lucid50flex_orb15` | always (dry run) | ORB 15 bot | `live_trades` `lucid50flex_orb15_dry` | — |
| `nq-executor-local@flags_sess_{0830,asia,china,last,london,midday,pre}` | always (dry run) | other-session books | `live_trades` `flags_sess_*_dry` | — |
| `nq-executor-local@m10so_t1`, `@m10so_hold` | always (dry run) | 10:00 scale-out bots | `live_trades` `m10so_*_dry` | — |
| `execution-watch.timer` | every 2 min | `execution_watch.sh tradeify` | — | watches the `tradeify` unit only (no `--dry-books` in the installed unit) |

What `flags_daily.sh` does (script lines 21-25, 47-118, 145-202): for each running flag book it replays that book's own config through the same binary and compares the day's entries (chart, side, minute ± 1, price) with the executor's log and with its `live_trades` rows. Then it prints totals since the start, the "1 NQ plan" by exit type, and the order-book log (`flag_book_log.py`, 4 of 100 flags so far). The arms it follows: the three `*_abk_flags` books; the older `lucid50flex_flags*` arms are skipped as "not running".

`forward_trade_tags.py` labels each dry trade of one account (`lucidflex_abk`) with the day's gap size, first-hour path and the two watch labels, using the same definitions as the day plan card.

Files with no automatic refresh: `config/skip_days/cpi.txt` (hand-built, dates to 2027-12-10), the Postgres `calendar` table (CPI to 2027-12-10, **FOMC to 2026-12-09**, NFP to 2027-04-02), `data/flags_forward/book_flag_research.json` (2026-11-10), `band.csv` (2026-11-04).

---

## 7. Known limits and caveats

### 7.1 A flag reaches the page after the engine's order has already expired
The engine arms the order at the first tick after the wick candle closes and keeps it for one minute on the 1-minute chart (TS:1398). The page's replay can only see that flag once the NEXT minute's bar is in `bars_1m`, which happens at second :05 after that minute ends, plus up to 20 s of cache and 15 s of polling. Example: wick candle 10:10; engine order live 10:11:00-10:12:00; the page shows the flag from about 10:12:05-10:12:40.
Checked on a scratch replay of 2026-11-16: registration stamped 10:11, entry in the 10:11 bar, stopped in the same bar.
Consequences:
- A flag the engine fills is first seen on the page as already entered (the ticket jumps to IN TRADE, or the row already says stopped).
- "PLACE THE FLAG ORDER NOW" appears only for flags whose trigger did NOT trade in the engine's window. The engine and every backtest would have cancelled that order.
- A hand entry from this ticket is therefore never the tested trade. The research numbers quoted on the page do not describe it.

### 7.2 "Order until" is one minute later than the engine's
The page adds 2 × tf minutes to the registration time, which is the wick candle's close (PAGE:184, 529). The engine adds 2 × tf minutes to the wick candle's last 1-minute bar START (TS:1398). The comment at PAGE:184 cites the engine line but the result differs by one minute. Same in the other-sessions ticket (WF:668).

### 7.3 Before the open the ticket says "NO GAP → NO TRADES"
The gap needs today's 09:30 bar, which reaches `bars_1m` at 09:31:05. Until then `gap_side` is missing, so the state machine takes the "no gap" branch (PAGE:301) and the flow rail says "Standing aside today — no morning gap". The "from 09:30" branch (PAGE:307) needs a gap side and a time before 09:30 together, which cannot happen on a live day. The day plan card handles the pre-open correctly.

### 7.4 The dry-run panel reads arms that are stopped
The panel's labels are fixed (WF:67). No `nq-executor-local@lucid50flex_flags*` unit is loaded; the last `lucid50flex_flags_wide_dry` fill is 2026-11-11. The flag bots that run (`abk_flags`, `lucidflex_abk_flags`, `etfeod_abk_flags`) are not shown anywhere on the page. Only "ORB 15" (arm O) can show fills. "No fills" for F does not mean no flag.

### 7.5 The flag list, the results and "n/2 taken" come from a different run than the bot
The list is the scan run: all five charts, no gap filter, no skip days, no daily cap, one position at a time (WF:491). A position opened there by a 2-5 minute or against-the-gap flag blocks the scan, so a 1-minute flag the real bot takes can be absent from the list. `flagsTaken` counts TAKE flags entered in the scan run, so it can exceed 2 and can differ from `bot[]`. The page's "bot" trades use PAGE cfg ($130 risk, −$300 day stop), not the deployed BOT cfg (10 MNQ fixed, −$1,500).

### 7.6 The rule still needs price on the gap side of the open and of VWAP
`wf_straight` 0.0 removes the straightness filter only. The VWAP-side and open-side conditions are always on (TS:1341-1342). The page's rule text and checklist do not mention them. `context.vwap_ok` is returned but not displayed.

### 7.7 The 11:30 edge is labelled differently
The engine accepts a wick candle that starts at 11:29 (`wf_to` 120); it is stamped 11:30. The page labels any flag with time ≥ "11:30" as "after 11:30 · not traded" (WF:510). The bot would take it.

### 7.8 Several numbers have two definitions on the same page
- **ATR.** Ticket, momentum and reach odds use `session_stats.atr14_pts` of the latest earlier session (the 14 sessions before THAT session). The day plan uses the mean range of the last 14 full sessions including yesterday.
- **Expected range.** The ticket tile and the range panel use the VIX9D regression. The day plan uses the VIX bucket × prior close.
- **CPI.** The page reads Postgres `calendar`. The bots read `config/skip_days/cpi.txt`. They are maintained separately.
- **Prior close.** Page: the 15:59 bar of the last day that has one. Day plan: last RTH close of a ≥ 330-bar session. Engine: last RTH tick of a session that traded to 15:30.
- **10:00 read.** Day plan: straightness ≥ 0.55 and ≥ 0.25 ATR from the open. M10 card: 45-minute efficiency ≥ 0.30 plus VWAP and open. The dry bot `m10so_t1` uses `pd_stop_atr` 0.15 and a 1R target, not the card's fixed 30 / 15.25 points.
- **Risk.** Ticket default $130. Journal plan panel $300.
- **Size cap.** Ticket up to 40 MNQ (PAGE:188); API and config 10.

### 7.9 Stale-data paths that do not stop the page
- VIX: the file is fetched after ~21:10 ET. A stale VIX is flagged only in a tooltip, and the fear lean is still computed from it.
- VIX9D older than 5 calendar days → the range panel disappears with no message.
- FOMC dates end 2026-12-09. Only CPI has an "unknown" guard; after that date an FOMC day shows as clear.
- Earnings file unreadable → the page logs a warning and shows "no mega-cap earnings".
- `bars_1m` has no NQ bars on 2026-11-12 and from 2026-03-19 to 2026-09-21. The "200" trend average, the M10 history and the range model run across those holes.
- A stalled `bars-1m.timer` freezes flags, ORB, M10 and the day plan while the live candle and the LIVE badge keep moving (they come from the WebSocket).
- All caches are in memory; a backend restart also clears the "already sent" Telegram ids.

### 7.10 Not everything is the engine's own code
The header comment says "the page computes nothing of its own, so it cannot disagree with the bot" (PAGE:5-6). True for the flag geometry only. ORB 15, the 10:00 card, momentum, the day plan and the range forecast are Python in the routers. The ORB uses 1-minute bar highs and lows, not ticks, and its stop can land off the 0.25 tick grid (2-decimal rounding of a midpoint, WF:275).

### 7.11 The replay is bar-based
Each 1-minute bar is replayed as 4 prices: open, then low and high in an order chosen by the bar's direction, then close (RP:147). The true order inside a minute is unknown. A flag that triggers and stops in the same minute is a guess. `r_result` and replay $ carry the config commission only, no slippage.

### 7.12 Texts that disagree with the code
- "the page refreshes every 30 s" (PAGE:313): the poll is 15 s.
- Onboarding still describes arm E ($130, 1.25× pole, stop after the first winner, at most 5 flags) and a "context checks" card; its "show me on the page" targets `fl-gap` and `fl-ctx` do not exist.
- `docs/flags_plan_2026-11-08.md` step 4 says "1.25× target"; the configs say 2.0.
- `docs/macro_plan_2026-11-18.md` says the forward report runs 16:35 ET; the timer is 16:45 ET.
- `docs/flags_playbook.md` says the live target is passed as an R multiple; the code passes an absolute price (TS:1097).
- TS:326 says the order is "valid 2 chart bars"; on the 1-minute chart it is one bar after the wick candle.
- "A flag can print from 09:30": the first possible registration is 09:37.
- The day plan's "Read · bot … stop a quarter of a normal range" names no unit; no config read for this document has a 0.25 ATR stop.

### 7.13 Smaller points
- `FlagJournal` and its wrapper both carry the id `fl-journal`.
- The plan panel shows only the account typed in the form (default `eval-1`); the two stored trades are under `live-1`.
- In the day plan's time bars the 10:15 slot is highlighted for 10 minutes only, so nothing is highlighted 10:25-10:30.
- The first poll after opening the page never alerts; a flag that printed seconds before is silent.
- A backend rebuild of the replay binary (when RP or TS is newer) can take up to 180 s on the first request.
