# Research + launch overview — 2026-11-10

One page for the day's work: what was tested, what it means for the book, what is running, and what is left to build and test.
Every test was pre-registered (research/preregistered/2026-11-10_*.md), has a program in research/programs/ and an output in
research/programs/out/, and a row in research/README.md. An independent read-only audit of the first ten programs found no bug that
changes a verdict (README row "AUDIT OF THE 2026-11-10 PROGRAMS").

## 1. The book (unchanged by today's tests)
- **Flags (arm F):** 1m wick flags on the side of the morning gap, entries 09:37-11:30 ET, stop 1 tick past the wick, target 2 × the
  pole, ≤ 2 a day, skip CPI and mega-cap earnings mornings. ~+0.3 R a flag, ~16-20 % winners; the edge is the rare runner.
- **Weak-day long:** weak prior close + VIX ≥ 20 → buy 09:30, sell 15:55, no stop.
- **Cascade (opening drive):** 0.2/0.35 ATR, stop 0.25 ATR, 3R.
- **10:00 path trade (paper `pd_gap_1000`):** gap side + straight path at the 10:00 close → one entry at market, stop + 2R.
- What the market is doing, in one line: **intraday momentum / gap-and-go** — the gap and the first 20-30 min set the morning's
  direction; the edge is being on that side and keeping the runners. Levels, patterns, filters and entry timing add nothing.

## 2. Today's tests and verdicts
| # | Test | Verdict | What it means |
|---|---|---|---|
| 1 | Flags only in the founder's hours (flat at 11:30) | FAIL | Flags already enter in his hours; trades open past 11:30 earn 51 % of P&L — let the bracket run |
| 2 | Skip filters (10 entry-time features) | FAIL 0/10 | Take every gap-side flag |
| 3 | Exits (1×-4× targets, trails, BE, half off, hold) | FAIL | Keep 2 × pole |
| 4 | Short time stops 5-30 min | FAIL 0/8 | No time stop |
| 5 | Level reach model | FAIL (calibration only) | Distance + time give honest touch odds — shown on /flags as "Reach odds" |
| 6 | Liquidity levels + gap (swings, equal H/L, PDH/PDL) | FAIL 0/8 | Not magnets — touched ~1 pp LESS than blank prices (untested edge of range) |
| 7 | Target in front of a level / wider stops | FAIL | Keep stop 1 tick past the wick |
| 8 | "All flags" after the 10:00 / 09:50 direction (± trail, 2-winner cap) | FAIL | Direction is real, flags ≈ random same-side entries; trails lose |
| 9 | CPI day → next 1-5 days | FAIL | Continued 3-5 days in 2019-26, reversed 2010-18 — era-dependent lean only |
| 10 | 10:00 trade: limit at a better price | FAIL | Limits miss the days that run — pay the market |
| 11 | News skip for the night session books | FAIL (3/42 ≈ chance) | No skip; 08:30 on CPI still positive |
| 12 | Half-day sessions (prior-close definition) | keep as is | Page, engine and research agree (early closes skipped) |
| 13 | Web ideas round 3 (crypto weekend, LETF close, 0DTE reversal, quarter-hour) | FAIL 0/4 | Priced in, too small after cost, or reversed |
| 14 | Order book at the flag break | FAIL (H1 reversed) | Book stacked WITH the flag: +0.49/+0.50 R vs +0.20/+0.16 against, both periods — post-hoc, forward-only |
| 15 | ES leads NQ by seconds | FAIL | Real (t 4.9) but R² 0.0002, loses after cost |

## 3. Launch accounts (prop)
| | months paid 2010-19 / 2020-26 / 2025-26 | net $/yr | notes |
|---|---|---|---|
| Lucid Flex 50K 3/1/3 | 56-61 / 62-63 / 61 % | +$15-18k | bots allowed (official page); median first payout ~64-97 sessions |
| ETF EOD 50K 2/1/2 | 27 / 28 / 22 % | +$3.5-6.5k | real caps + 30 %-of-best-day rule cut it to ~⅓; **bots need written approval** |
| Combo, independent legs netted (R0) | 70 / 72 / 67 % | +$22.1k / +$22.2k / +$21.2k | the tested setup |
| Combo, one position at a time (R4) | 65 / 60 / 67 % | ≈ same $ | weak-day long blocks ~41 flags + 43 cascade trades/yr |
- Survives +2 ticks slippage on every entry and stop (62 / 68 / 67 %, ~+$21k).
- No account-wide daily flatten: every level −600…−1,500 paid fewer months; the per-leg catastrophe flattens on the dry books cost ~8 pp in 2010-19.
- Eval-bigger / funded-smaller sizing and volatility sizing: FAIL — keep fixed sizes.
- A 20-session forward month spans −$6.0k … +$13.6k (Lucid, middle 90 %): the forward test proves execution, not the edge.

## 4. Running now
- Six dry books since 2026-11-10: `nq-executor-local@{lucidflex,etfeod}_abk_{flags,weak,cascade}` (pg feed, `_dry` labels).
- Account-level forward report `scripts/abk_forward_report.sh` → `data/abk_forward/report.md` (timer written in deploy/, founder installs).
- /flags: Reach-odds panel; CPI checks fixed (pre-open, unknown dates, ORB alert on skip days); calendar + skip file filled to 2027-12.
- Collector feed restored (abk books were fighting it for Rithmic market data — `.env.<book>` with `RITHMIC_MD_PROVIDER=pg`).

## 5. To implement (go-live gates — docs/golive_plan_2026-12.md)
1. **Independent-legs executor** (founder's choice 2026-11-10) — design in docs/multileg_executor_design.md: a new `legs` book (one
   strategy + order manager per leg, one resting stop per leg, broker sees the net), NOT an extension of `multi`. ≈ 3-4 engineering
   weeks + 2 weeks shadow → the 3-leg account is realistic mid/late January 2027. Phase 0 safety fixes first (instance lock keyed
   on the label not the account; the abk/lucidflex/etfeod dry configs point at the Tradeify account RTG25785042011).
2. **Per-firm credentials** (founder enters the Lucid / ETF Rithmic logins) → per-config `order_env_prefix` + `account_id`, order probe.
3. **Contract roll** MNQZ6 → MNQH7 before 2026-12-10.
4. **ETF written bot approval** — or ETF stays dry / manual.
5. Forward gates: ≥ 20 sessions, all units ran, report not RED, flags-leg parity with the /flags replay.
6. Decide the per-leg catastrophe flattens (keep as insurance, or remove — they cost ~8 pp of months in 2010-19, none since).

## 6. To test (queue)
| priority | test | why |
|---|---|---|
| high | Multi-leg executor parity: replay the three legs through the new executor vs the three running dry books | the build must reproduce the tested P&L |
| high | Live order probe of netting on the Lucid account (outside RTH) | opposite-side legs on a netting account |
| medium | Book stacked with the flag — forward only: log imbalance at every flag break in the dry books, judge after ~100 flags | post-hoc finding, both periods same sign |
| medium | 3m flags on momentum-agree days — paper book from now | looked good, picked from 48 variants |
| low | CPI-day lean on next-day flags (size or skip against it) | era-dependent; only if it holds forward |
| needs data | Option walls / gamma (open interest by strike) | the one non-lagging source untested; founder declined the data for now |

## 7. Later the same day (added after the first version of this page)
| test | verdict | use |
|---|---|---|
| Launch with deployed limits + ETF real rules | PASS | combo 62 / 71 / 67 % months, +$21-22k/yr; ETF ≈ ⅓ of the sweep |
| Cost stress +2 ticks every entry/stop | PASS | 62 / 68 / 67 %, ~+$21k — plan survives real fills |
| Eval-bigger / funded-smaller, volatility sizing | FAIL | keep fixed 3/1/3 and 2/1/2 |
| Legs on one account: conflict rules + account-wide flatten | R0 best, no flatten | take every trade, net the legs (70 / 72 / 67 %); one-at-a-time (R4) 65 / 60 / 67 % |
| Order book at the flag break (1m) | FAIL as pre-registered (reversed) | book WITH the flag +0.49/+0.50 R vs +0.20/+0.16 against — forward-only log |
| ES leads NQ by seconds | FAIL | real but R² 0.0002, loses after cost |
| Web ideas round 3 (crypto weekend, LETF close, 0DTE reversal, quarter-hour) | FAIL 0/4 | — |
| VIX-expiry Wednesday; NQ/ES spread reversion | FAIL | — |
| Index-rebalance close (quarterly third Fridays) | NOT TESTABLE | caches lack those RTH sessions (NQ.c.0 roll); needs NQ.c.1 / ES.c.1 data |
| Phase 0 executor fixes (lock on the broker account, fresh-start stop deferral, partial-fill net check, unwind filled qty) | DONE in source, tests green (build-exp) | build/ rebuild + restart after hours |
| Large aggressive prints (≥ 15 / ≥ 36 NQ) and icebergs (refilled best level), MBO 2023-03 → 2026-03 | FAIL | following big prints LOSES (−0.6 to −1.8 pts net, both periods, worse than momentum); icebergs hold LESS than ordinary levels; break trades lose |

## 8. CORRECTION (late 2026-11-10) — the launch numbers above are SUPERSEDED
An independent re-implementation (research/programs/independent_account_sim.py) and the corrected run
(research/programs/abk_corrected_launch.py → out/launch_corrected.txt, pre-registered) show sections 3 and 7's account figures were inflated:
- "today's ATR" was 680 (one-day snapshot across the 2026 data hole); the 20-session median on filled bars is **470** → scaled dollars ~45 % too large.
- Lucid moves an account live after **5 payouts** (official) — the old sim let one account pay for ever (58 % → 24 % of months in 2020-26).
- Unscaled cost against ~10× scaled P&L hid the cost in the 2010s.
Corrected, both accounts (Lucid 3/1/3 + ETF 2/1/2, $2.50 per MNQ): 2020-26 **37-40 % of months, +$8.8-8.9k/yr**; 2025-26 **48-52 %, +$13.2k/yr**
(real unscaled dollars: 34 % / +$9.0k and 26 % / +$4.4k); 2010-19 negative to +$10k depending on the frame. The pre-registered "plan holds" test FAILS.
First payout from a fresh start: median ~141-219 sessions (6-10 months); ~15 evaluations a year. Bigger sizes do not raise months paid (blowups triple).
Live-account income after the 5th payout is not modelled (understates). The trading rules and arm F's per-flag edge are unaffected.

## 9. FINAL ACCOUNT VIEW (distributions over start dates; research/programs/account_distributions.py → out/account_distributions.txt)
Pre-registered "prop is worth it" (first-year median net > 0 AND ≥ 60 % of starts positive, 2020-26 and recent): **FAIL** (both accounts 54.7 %;
Lucid alone on the line at 60.1 %, below it in real dollars / with a higher fee).
- Lucid rules (official): default evaluation = 40 % consistency / ≥ 3 days (50 % / 2 days is a paid add-on); after payout 5 the trader is moved
  live and sim accounts close; MNQ commission $0.50 a side.
- First year from a fresh start, Lucid 3/1/3 (frame scaled to ATR 470, $2.50/MNQ): 2020-26 median **+$1.1k** (−$1.2k … +$10.1k), 60 % positive,
  40 % no payout, ~10 evaluations, first payout median 212 sessions; 2024-26 +$6.4k, all positive (thin: ~2 independent years).
- Steady state (bootstrap): Lucid 18-25 % of months, +$4-6k/yr; both accounts 38-45 %, +$9.6-12.5k/yr.
- Decisions on paired start dates: size 5/2/5 LOSES; everything else — one-position-at-a-time vs independent legs, account flatten levels,
  per-leg flattens, +2 ticks, smaller sizes, adding ETF — **no detectable difference** (one-at-a-time has the higher net if anything).
  → the 3-4 week independent-legs executor is NOT justified by the data; the existing `multi` (one position at a time) + the flags leg is enough.
- OWN ACCOUNT, same legs 3/1/3 MNQ, no prop rules, $2.50/MNQ: real dollars 2020-26 **+$18.5k/yr, max drawdown $8.5k**; 2025-26 +$27.1k/yr, DD $8.1k
  (scaled to ATR 470: +$26-30k/yr, DD $8-18k). Worst single day ≈ −$2.2k = the whole Lucid drawdown. The prop wrapper keeps ~5-30 % of what the
  same trades earn on own capital. (Old "+$33k, DD $11.9k" superseded.)

