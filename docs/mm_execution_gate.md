# Market making — execution gate (can we execute what we calculated?)

Founder 2026-11-04: "create a checklist/gate. We want to have a clear vision if we are able to execute what is
calculated to start generating money." This gate sits on top of `docs/market_making_plan.md` §3 (G1–G4): G1/G2 ask
"is there an edge on paper", this asks "is the paper the thing we can actually run, and does it survive running it".

## TL;DR gate — the one that decides (founder 2026-11-04: "as long as we can make money we run it, we dont want to be too risk averse")

| # | Check | Pass when | Today |
|---|---|---|---|
| 1 | Can we run it? | The live account can send the orders the setting needs (same setup on paper and live) | **FAIL** — TIA 5,185 orders held by the quota, 0 fills; paper winner is a different tier/size/market count |
| 2 | Makes money on paper at real speed + real fees? | Paper copy on the Tokyo server, ~1 week: up overall, more up days than down | **UNKNOWN** — only `paper_tokstd100` is up (+$85, mostly one day, simulated speed) |
| 3 | Makes money live, small? | 1–2 weeks small: net P&L > 0 after fees, roughly in line with paper | **NOT STARTED** — 3 real fills |
| 4 | Loss capped? | Stops + guardian in place | **PASS** — −$0.50/position, −$2.50/day, −$5 total; guardian flattens + alerts |

All four pass → run it and add size step by step while it stays positive; a losing step goes back one step. The lower
bar means we will sometimes run a setting that loses; check 4 caps that at $5. Shared doc:
https://claude.ai/artifact/C9Sn2MmzM6abw8cnLPuesg. The ten boxes below are the detailed reference behind checks 1–3,
not extra hurdles.

**Rule (detailed reference).** Real money beyond today's pilot collateral (~$30) needs every box below at PASS. Each box names its source
and a number; "looks fine" is not a status. A box that cannot be measured is UNKNOWN, which blocks like a FAIL.
Thresholds marked *(proposed)* are drafts for the founder to confirm; once confirmed they change only with a dated
line in the decision log at the end.

## Verdict on 2026-11-04: NOT READY — X0 and X4 block everything downstream

| # | Box | Status 2026-11-04 |
|---|---|---|
| X0 | One execution spec, used by paper AND live | **FAIL** |
| X1 | Data is complete and legitimate | **PARTIAL** |
| X2 | Latency is what the simulator assumed | **FAIL** (Standard) / PASS (Premium) |
| X3 | Fees are what the plan assumed | **FAIL** (spec) / UNKNOWN (charged) |
| X4 | Request capacity covers the setting | **FAIL** |
| X5 | Live fills match the paper twin (G3) | **NOT STARTED** |
| X6 | The matched paper twin makes money | **UNKNOWN** |
| X7 | Every KPI is gathered and fresh | **PARTIAL** |
| X8 | Risk, monitoring and code are in order | **PARTIAL** |
| X9 | The money is worth it | **UNKNOWN** |

Order to clear them: **X0 → X4 → X2 + X3 → X6 → X5 → X9**. X1, X7, X8 run alongside.

---

### X0 · One execution spec, used by paper AND live
One file fixes: venue, account tier, fee schedule, quote size, market list, request budget (accounts × rate),
latency assumption, quoting parameters. The paper twin and the live engine both start from it; any field that
differs is a FAIL.
- **Source:** the spec file vs the paper unit's arguments vs `config/mm_live_*_tokyo.json`.
- **Pass:** every field identical, or the difference listed with its measured effect.
- **Today:** the only profitable paper setting (`paper_tokstd100`: Standard tier, 0 fee, $100, 44 markets, 300
  requests/min, 210 ms) and live TIA (Premium tier, 0.4 bps maker, $14, 1 market, ~4 requests/min after the free
  credits) share almost nothing. **Decision needed: which tier.**

### X1 · Data is complete and legitimate
- **Pass:** every day used for a decision has ≥ 23.5 h of books for each market (`mm_gates` complete-day rule);
  every archive file decompresses to the end; no IP block or silent-feed window in the period; the simulator
  counts each trade once; the holdout boundary is untouched for the tested spec.
- **Today:**
  - The Lighter 28 Oct files (AVAX, BNB seen) report zstd corruption at the end. The size of the loss is not measured yet.
  - On 1 Nov the home box was IP-blocked for ~12 h. The fix (90 s data watchdog, e6fdd3c) waits for the founder's rebuild + restart.
  - Liquidations were double-counted, now fixed in 6f0d7e9; the paper engines pick the fix up at the same restart.
  - Stocks, FX, commodities and BTC/ETH/SOL start recording after the 30 Oct holdout boundary, so they have no in-sample data.
  - Paradex's API book is a shell (500–5,500 bps spreads) and must not be quoted.

### X2 · Latency is what the simulator assumed
- **Source:**
  - live journal: create→ack and cancel→ack ms, median and p90 (`mm_live_report.sh`);
  - `server_offset_ms`;
  - Tokyo→Lighter RTT;
  - race share = fills that arrived while our cancel was in flight.
- **Pass:** measured cancel p90 ≤ the spec's assumption; race share ≤ 30 % *(proposed; from the Premium test target)*;
  RTT ≤ 5 ms.
- **Today:**
  - Premium: cancel 37 / 39 ms (p50 / p90), RTT 1.8 ms → PASS.
  - Standard: Lighter's fee page (read 2026-10-31) states a 300 ms cancel/modify delay, but `paper_tokstd100` assumes 210 ms. The paper is ~90 ms optimistic exactly where adverse fills happen → FAIL until it is re-run at 300 ms (or the delay is measured live).
  - Race share live: Standard 75 % (24/32, 31 Oct); Premium too few fills to measure.

### X3 · Fees are what the plan assumed, and the P&L survives them
- **Source:** the `maker_fee` / `taker_fee` field on OUR trades in Lighter's trade stream (account id = 764037), summed
  per day, vs the spec's schedule; P&L recomputed after the charged fees.
- **Pass:** charged = spec within 0.05 bps per fill; paper twin net of the spec's fees > 0.
- **Today:**
  - Spec mismatch: the paper winner assumes 0 bps; the live account is Premium at 0.4 bps maker / 2.8 bps taker. That is 0.4 of the paper's +3.2 bps edge before anything else.
  - Charged fees: not reconciled. No tool reads our fees back from the exchange, and live has only 3 fills.

### X4 · Request capacity covers the setting
- **Source:**
  - the live status file: `quota_held`, `place_throttled`, `rate_limited`, `requests_last_min`;
  - mm_lab's `rate_limit` field for the spec's request budget.
- **Pass:** held + throttled ≤ 5 % of order attempts *(proposed)*; the spec's simulated request rate ≤ what the account is
  allowed.
- **Today:**
  - TIA has held 5,185 attempts and throttled 590; it rests a quote only a few seconds at a time and has 0 fills → FAIL.
  - The market screen (2026-11-03, in-sample, not a pass) measured request capacity as the biggest lever, 3–4 bps on the same 10 coins: one shared account −1.94 bps; one account per market +1.27 bps (+4.69 at width 8).
  - Caveat: Premium's volume quota is shared by every sub-account of one L1 address, so extra sub-accounts do not add Premium quota. Extra capacity means the Standard tier, or more L1 addresses.

### X5 · Live fills match the paper twin (= plan G3)
- **Source:** live journal fills vs the paper twin running the SAME spec on Tokyo over the same hours.
- **Pass:**
  - ≥ 100 real fills *(proposed)*;
  - real fill count within 20 % of the twin's;
  - real fill price vs the twin's ≤ 1 bps;
  - the daily P&L sign agrees on ≥ 70 % of days *(proposed)*.
- **Today:** 3 real fills ever, and no twin with the live spec on Tokyo. Not started.

### X6 · The matched paper twin makes money
- **Source:** the paper twin running the X0 spec on the Tokyo server (`deploy/mm-paper-tyo.service`, once the spec is set),
  P&L after the spec's fees.
- **Pass:**
  - ≥ 14 complete days *(proposed; plan G2 uses 20 at home)*;
  - cumulative > 0;
  - ≥ 55 % positive days;
  - no single day > 40 % of total profit *(proposed)*;
  - 10 s markout ≥ −1 bps;
  - the mm_lab version of the spec passes in-sample, then its one holdout look.
- **Today:**
  - `paper_tokstd100` (home box) +$85.44 on $266k over 3 days, but $81.69 of it on 2 Nov, a home feed-outage day.
  - It simulated Tokyo latency on a box that receives ~240 ms later, and it is not the live spec (X0).
  - Every other paper engine is negative: the main `paper` −$20.03 over 8 days, the live twins −$8.33 / −$8.66.

### X7 · Every KPI is gathered and fresh
Each KPI must exist for every live label and every paper twin, written at least daily. A missing or stale KPI is a FAIL.

| KPI | Live source | Paper source | Gathered today? |
|---|---|---|---|
| P&L $ / day, after fees | journal + exchange collateral | `mm_paper_daily.pnl` (DB) / `] day ` log lines (--no-db) | live yes · Tokyo paper log-only |
| fills, $ traded | journal | `mm_paper_daily` | yes |
| fee charged | exchange trade stream | spec | **no** |
| 10 s markout bps | journal + book | `mm_paper_daily.mk10_bps` | paper yes · live **no** |
| cancel / ack ms, race share | `mm_live_report.sh` | sim assumption | yes (daily report has no TIA/BNB row until 2026-11-04 00:10) |
| quota held / throttled | status file | sim | live status only, **not in the daily report** |
| quoting uptime % | status `quoting` over the day | equity rows | **no** |
| feed health (gaps, silent minutes) | status / watchdog | `mm_paper_events` | yes |

### X8 · Risk, monitoring and code are in order
- **Pass:**
  - stops configured: position −$0.50, day −$2.50, total −$5 (TIA);
  - the guardian flattens a stranded position AND alerts on a silent main, flat or not;
  - the kill switch has been tested;
  - the daily report has a row per live label;
  - the code Tokyo runs is a pushed commit.
- **Today:**
  - stops configured ✓;
  - guardian flat-down alert added 2026-11-03 ✓;
  - code in git locally (6f0d7e9, e6fdd3c) but **not pushed**, and Tokyo runs an uncommitted tree on 498ebe4 ✗.

### X9 · The money is worth it
- **Pass:**
  - X6's net $/day at the spec's size, × 30, exceeds the Tokyo server and data costs with margin *(founder to set the target)*;
  - the plan's capital step (G4) holds the edge at the next size.
- **Today:** unknown. No matched, after-fee, real-latency daily figure exists yet.

---

## Decisions needed (founder)
1. **Tier (unblocks X0, X2, X3, X4):**
   - **Standard:** 0 fee, high request rate, 300 ms delay.
   - **Premium:** fast cancels, 0.4 bps fee, about 4 requests/min after the free credits.
2. **Request capacity test:** pre-register mm_lab with 2 / 5 / 10 accounts (`rate_limit.accounts`) on Lighter: the biggest measured lever.
3. **Per-market in-sample split:** give markets that started recording after 30 Oct (stocks, FX, commodities, BTC/ETH/SOL) their own split so they can be screened.
4. Confirm or change the *(proposed)* thresholds above.

## Decision log (append only)
- 2026-11-04 — Gate created. Verdict NOT READY; blocking boxes X0 (spec mismatch) and X4 (quota-starved live quoting).
