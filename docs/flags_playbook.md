# Flags playbook: the 1-5 minute wick-break flag (manual + bot dry run)

Founder 2026-11-04: "we will run the flags" → "Both" (manual now, bot dry run built after the close). Research:
`research/preregistered/2026-11-04_flags_green_stop.md` (+ amendments), generator `research/programs/flag_wickentry.cpp` (entry W2,
exit "measured move"), trade file `research/programs/inputs_20261019/flag_wickentry_full.csv`.

**Status: NOT proven.** The bot (trend mode `wick_flag`) reproduces 96-99 % of the research generator's trades at the same entry price
(`research/programs/wick_flag_parity.cpp`, out/wick_flag_parity.txt). The parity run also found a research bias: the generator never
entered a flag whose trigger and stop traded in the SAME minute (it assumed the stop came first), and those are losers (1m: 238 extra
trades at −4.8 pts each). Counting them (the bot's tick order, a 50/50 guess inside a bar), 09:45-11:00 all 1-5m flags at 3 MNQ:
**+$33 per flag-day, t 2.7** (research list: +$53, t 4.1); with stop-once-green + the −$300 day stop **+$35, t 3.0, 2025-26 +$28**.
2-5m only: +$52 but 2025-26 −$22; 1m alone +$13 (t 1.2). Truth lies between the two counts. Controls (2026-11-04, research/preregistered/2026-11-04_wick_flag_controls.md): direction 99.8 %, post-signal timing 99.8 %,
other day 100 % — real in 2010-24 — but 2025-26 −$4 per trade: FAILS the holdout. Experiment only; no account money on it. On a Lucid Flex evaluation flags alone FAILED the account sims (20-27 % winning days vs the
50 % consistency rule); planned use = the second account next to the plan (book M).

## The rule (one chart at a time, 1, 2, 3, 4 or 5 minutes)
1. **Window.** NY session from 09:30 ET. Entries only 09:45-11:00 ET. A trade already open keeps running to its target / stop
   (or 15:55 ET).
2. **Day direction (context).** Long only if price is ABOVE the 09:30 open AND above the session VWAP AND the path is straight:
   |price − 09:30 open| ÷ (session high − session low) ≥ 0.55. Short = the mirror. No context → no trade.
3. **Pole.** An impulse leg in that direction, 3-15 bars from its start to its top (bull: from the lowest low L to the pole top H),
   no bar breaking L or H in between, length M = H − L at least 4 × the session's average bar range on that chart, and at least 60 %
   of the pole's bars closing in the trade's direction.
4. **Flag.** 2-12 bars after the pole top, none making a new high above H (bull). Pullback from H 15-50 % of M; the flag's own
   range at most half of M.
5. **Wick candle.** The latest flag bar: wick AGAINST the trade at least half of its range (bull: long lower wick) and the close
   in the trade-side half (bull: upper half).
6. **Entry.** Stop order 1 tick beyond the wick candle (bull: buy stop 1 tick above its high). Valid for the next 2 bars; cancel it
   if the wick candle's low (bull) trades first.
7. **Stop.** 1 tick beyond the wick candle's wick (bull: 1 tick below its low).
8. **Target.** The measured move: entry + M (bull) / entry − M (bear). No trailing.
9. **One position at a time** (all charts together). A flag forming while you are in a trade is skipped.
10. **Day rules.** Stop for the day as soon as the day's closed P&L is green. Stop for the day at −$300 (at 3 MNQ). At most 5 flags.
11. **Size.** 3 MNQ on the evaluation, 2 MNQ funded. Never more — size up was tested and loses.

## Expect
About 1.4 flags on a flag-day, ~100 flag-days a year in 09:45-11:00. Most days are small losers: green ~25 % of flag-days, the money
comes from a few measured moves (about +$3.5k a year at 3 MNQ on average, worst years negative). A run of 10+ red flag-days is normal.
**1-minute flags often trigger and stop out inside the same minute** — those quick losses are real; the research list left them out.

## Bot
Trend engine mode `wick_flag` (src/execution/trend_strategy.hpp, tests in tests/execution/test_trend_strategy.cpp), dry run only:
`config/lucid50flex_flags_config.json` (label lucid50flex_flags, tag WICK_FLAG_LUCID50F, 3 MNQ, `--check-config OK` on build-exp).
Live/dry the target goes to the order manager as R (pole ÷ stop distance) from the actual fill. To start (founder, after `build/` is
rebuilt after the close): create `.env.lucid50flex_flags` and `.env.lucid50flex_flags_risk` as copies of `.env.prop25k_multi` (they
carry the Postgres feed setting), then `systemctl --user enable --now nq-executor-local@lucid50flex_flags nq-executor-local@lucid50flex_flags_risk`.
Side by side: A = fixed 3 MNQ, B = $130 risk per flag at its own stop (1-10 MNQ), C = A + book-fade gate `imbalance_max 0.45`
(`config/lucid50flex_flags_book_config.json`, `.env.lucid50flex_flags_book`, unit `nq-executor-local@lucid50flex_flags_book`); judged after 60 flag-days (~7 months) by
research/preregistered/2026-11-04_wick_flag_forward.md.

## Which setup to run, and why (2026-11-04 evening)
**Run all five charts (1-5 m) together, with RISK SIZING (arm B: $130 per flag at its own stop, 1-10 MNQ).** Replayed through the
bot as configured (research/programs/wick_flag_replay.cpp, green stop, one position at a time, real tick path), gross R per trade:
all charts +0.17 (2010-18, t 2.5) / +0.26 (2019-24, t 2.9) / +0.17 (2025-26, t 0.9); today's cost ≈ 0.085 R → ≈ +0.09 R net in
2025-26. Single charts flip between eras (3m: +0.44 / +0.16 / −0.48; 5m: +0.35 / −0.25 / +0.51), so choosing one is fitting noise;
the five together are the most stable. Fixed size is unsafe: on 2026-11-04 the bot's 09:58 2-minute flag had an 86-pt stop — −$523
at 3 MNQ (over the −$300 day stop and the −$400 forward bar), −$174 risk-sized. Every parameter is the research rule's, fixed before
the forward test; none is to be tuned (2025-26 is seen and the family has been searched ~250 times). Realistic size of the edge at
today's prices: ~+0.1 R a flag ≈ $13 a flag at $130 risk, ~1.5 flags a flag-day, ~105 flag-days a year → ~$2k a year. Not a prop
plan on its own.

## Keeping it running (as long as it lasts)
- Every weekday 16:40 ET `scripts/flags_daily.sh` (deploy/flags-daily.timer — founder installs): replays the session through every
  arm's config, compares the entries with the arm's log, KPIs since the start (net R at today's cost, target-hit %, 1-minute
  stop-outs) and where the path sits in the 2019-24 band (data/flags_forward/band.csv; research/programs/wick_flag_band.py). Report
  data/flags_forward/report.md; Telegram only on a mismatch or a path below the band's 5th percentile.
- Paper variants (wf_base, wf_book, wf_2to5, wf_first_pb, wf_one_day, wf_be1r) run in the paper fleet every day for free;
  research/preregistered/2026-11-04_wick_flag_variants.md decides at 60 flag-days.
- Watch the TARGET-HIT RATE: the 2025-26 slump was targets hit 12 % → 5 % with a normal win rate.
- The band is wide (after 60 flag-days p05 −29.5 R … p95 +64 R) — 60 flag-days separates "dead" from "alive", not "+0.1 R" from 0.
- Retire (dry arms off, ledger line): below the band's 5th percentile at any check after 30 flag-days, OR every arm fails the 60-day
  rule. Promote: an arm passes the 60-day rule → one prop account at arm B's sizing, 40 more forward trades judged the same way.
- Updates: a change is a NEW arm or paper variant with its own pre-registration, never an edit of a running one. After any change to
  trend_strategy.hpp: build-exp tests, wick_flag_parity (NQ engine trades must stay identical), then rebuild build/ after 16:05 ET.

## Update 2026-11-04 late — the gap confluence (arm D)
Of 13 flag-shape measurements (815 + 8,000 combinations, walk-forward, shuffles) NOTHING predicts which flags pay
(2026-11-04_flag_clusters.md). Of 10 market confluences ONE passed: take the flag only on the side of the morning gap (09:30 open vs
the prior RTH close) — 2023-26 +0.29 R vs −0.26 R against the gap, walk-forward picked it every year, 20/20 shuffles; bot replay
+0.23 / +0.42 / +0.13 R per trade (2010-18 / 2019-24 / 2025-26) vs +0.09 / +0.18 / +0.08 for all flags, about half as many flags.
Dry arm D = arm B ($130 risk) + `wf_gap` (`config/lucid50flex_flags_gap_config.json`, `.env.lucid50flex_flags_gap`); paper `wf_gap`.
Manual rule: **only take a flag on the side of the morning gap** (gap up → bull flags only; gap down → bear flags only).

## Screens and alerts (2026-11-05)
- Dashboard **/flags** — today's gap and which side to trade, the context checks, every flag the rule finds (TAKE = on the gap side)
  with entry / stop / target / risk / R:R / MNQ at $130 and its result, the 1-5 m charts with the flags and the bot's entries, and the
  dry arms' fills. It runs the engine's own code (ui/routers/wickflags.py → wick_flag_replay), refreshing every 30 s. The old desk is
  /flags/research.
- **Telegram + Signals page**: `sig_wick_flag_gap` (paper fleet) sends the entry with its bracket and the exit for every gap-side flag.
- **Automatic**: dry arm D trades the same rule; the evening check (deploy/flags-daily.timer, founder installs) compares it with the
  replay and tracks the target-hit rate and the expectation band.

## The 2-week discretionary test (2026-11-05, founder: "validate idea and lets see how we can trade now")
Validation first: the RULE's flags cannot pass a Lucid Flex 50K evaluation in 1-2 weeks (real flag sequences, Lucid rules: pass ≤ 10
sessions 0-4 %, blown first 75-96 % at $300-600 risk — research/programs/out/flag_fast_pass.txt). A 1-2 week payout needs a
discretionary edge of roughly +0.5 R per trade at ~50 % winners (≈ 80-90 % pass, median 3-8 sessions in simulation). The test:
- Before 09:30: /flags → the gap card says the side (gap up = bull flags only). Telegram (sig_wick_flag_gap) alerts the rule's flags.
- 09:45-11:00 ET (13:00 at most), 1-5 m charts, gap side only. Your call on which flag; entry, stop and exit are yours too.
- Risk $300 per trade: MNQ = 300 ÷ (stop pts × 2) — 20-pt stop → 7 MNQ, 40 → 4, 86 → 1 (then $172). Max 2 trades a day; stop the day at
  −$600 or after a winner that makes the day ≥ +$600 (consistency: no single day > half of $3,000).
- Every trade → /flags "I took this" (or the form) → the journal computes win rate, avg R, total R and $. Decide after ~30 trades:
  ≥ +0.5 R/trade → the fast plan (1-2 Lucid accounts at $300); +0.2-0.5 R → the 3-month plan (Book M); below → stop discretion.
- On a Lucid evaluation ($45) or a simulator — the founder's choice; the journal works for both.
