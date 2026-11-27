# 2026-11-03 — pasted 100-hypothesis list, lane 2: session levels (hypotheses 21-40)

Written BEFORE any run. Founder pasted 100 NQ intraday hypotheses ("add to do and test these as well"); five lanes split them.
This lane = 21-40 (overnight / prior-day / weekly / monthly / round-number / gap / midnight / London / first-bar / prior VWAP).
RTH 09:30-16:00 ET, 1-minute NQ, one contract. Read-only; no builds, no replays, no live services.

## Step 1 — triage (prior work read: research/README.md ledger, research/catalogue/*, preregistered/*, data/edge_lab/reports/)

| # | hypothesis (short) | status | source / reason |
|---|---|---|---|
| 21 | buy first touch of ON low when price > VWAP, 10-pt stop | TESTABLE NOW | ON low touches: `level_probability_map` (11-03, bounce 50 %, any context incl. trend day) and `onbox_sweep_price` (FAIL WF) cover it in kind; the exact rule (first touch + VWAP side + 10-pt stop) was never run → `h100_21_onl_touch_long` |
| 22 | sell first touch of ON high when price < VWAP | TESTABLE NOW | mirror of 21 → `h100_22_onh_touch_short` |
| 23 | ON-high breakout with retest, flat at close | TESTABLE NOW | break-and-retest exists for the prior-day level only (`ps_pd_retest` FAIL R2-R4, `pc_pd_retest`); `onbox_break_price` (one close, FAIL WF) and `ps_on_accept` (FAIL controls) are acceptance, not retest → `h100_23_on_brk_retest` (both sides) |
| 24 | sweep-and-reclaim of ON low → long on first close back above | ALREADY TESTED | `onbox_sweep_price` (5m close back inside, FAIL WALK-FORWARD), `onbox_sweep_of` (FAIL CONTROLS), `2026-11-02_sweep_confluence` (onh/onl incl., 11 confluence variants, all NOT READY), reversal plan R2/R3 (sweep-reclaim −0.05 R). Not re-run |
| 25 | sweep-and-reclaim of ON high → short | ALREADY TESTED | same as 24 |
| 26 | PDH breakout with 15-min close confirmation | TESTABLE NOW (variant of tested) | `pdbox_break_price` (5m close, FAIL WF), `pd_hold` (30-min hold, FAIL CONTROLS), behaviour_part3 #4 (a first break is a coin flip). The 15-min-close version sits between the two failures; one cheap run, long side only → `h100_26_pdh_brk15` |
| 27 | PDL breakdown with 15-min close confirmation | TESTABLE NOW | mirror, short only → `h100_27_pdl_brk15` |
| 28 | prior close as target on gap days, enter after first pullback | ALREADY TESTED | `ps_gap_pctgt` (partial fill → trade toward pc, target exactly pc; FAIL R2 R5 R9), `ce_gap_fill` (gap not filled by 10:00 → toward pc), `biggap_fill` (FAIL SCREEN), `gap_fade_m2` (PASSed gates, FAILED its one-look holdout −7.91), `gap_fade_m1`/`gap_fade_open` (FAIL CONTROLS). Not re-run |
| 29 | PDH/PDL rejection: fade first touch when the touch bar closes back inside | ALREADY TESTED | `pdbox_sweep_price` (FAIL SCREEN), `pdx_fade` (FAIL SCREEN), `hw_fade_pd_*` (16 variants), `level_entries` PD level, `level_probability_map` PD high/low (coin flip). Not re-run |
| 30 | weekly open: Monday 09:30 above/below the week's open with VWAP agreement | TESTABLE NOW | never run (closest: `monday_fade` FAIL CONTROLS, overnight-direction studies, all failed) → `h100_30_week_open` |
| 31 | monthly high/low breakouts on the daily close | TESTABLE NOW (intraday form) | `mobox_break_price` (intraday 5m close beyond last month's high/low, FAIL CONTROLS). Daily-close form: a daily close beyond last month's high/low → trade the NEXT RTH session with it (prop rules forbid the overnight hold) → `h100_31_month_brk_daily` |
| 32 | round numbers 500 / 1,000 as fade and breakout references | ALREADY TESTED (+ small descriptive addendum) | behaviour_part3 #5 (x00 vs x50 vs x25 first-touch break rate within 1-3 pts → "round numbers do not matter"), `rnbox_break_price` (FAIL WF), `rnbox_sweep_price` (FAIL SCREEN). The 500/1,000 subset was not split out → descriptive D32 only |
| 33 | gap-fill probability by gap-size bucket (% of price) | DESCRIPTIVE | behaviour_part3 #3 answered it in ATR buckets; re-cut in the pasted % buckets → D33 |
| 34 | gap-fill timing (by 10:30 / noon / close) | DESCRIPTIVE | behaviour_part3 #3 gave medians and "by 10:00"; re-cut → D34 |
| 35 | gap not filled by 11:00 → go with the gap to the close | TESTABLE NOW | never run at 11:00 (closest: `biggap_go` 09:35 FAIL WF, `gap_trend60` FAIL CONTROLS, `gap_market` FAIL CONTROLS; the gap retest family PASSes) → `h100_35_gap_unfilled_1100` |
| 36 | ON range ÷ 20-day ADR: does a small ON range predict a large RTH range? | DESCRIPTIVE | ledger: session size is forecastable (corr +0.42-0.52) but R/trade does not depend on it; the ON-range ratio itself was not reported → D36 |
| 37 | midnight open vs prior RTH range as the day's bias | TESTABLE NOW | `2026-11-02_practitioner_round` P3 tested the midnight open as a TARGET (touched 66-74 %, fade to it loses, t −2.4); as a directional bias vs the prior range it was never run → `h100_37_midnight_bias` |
| 38 | London open (03:00) high/low as RTH reaction levels | ALREADY TESTED | `ldnbox_break_price` / `ldnbox_sweep_price` (London range 03:00-08:30, both FAIL SCREEN), `ldnbox_*_of`, `2026-11-02_sweep_confluence` (London high/low), `level_probability_map` (15 level types — every level a coin flip). Not re-run |
| 39 | first 1-min RTH bar direction vs the day's direction | DESCRIPTIVE | `oc_fade` (2026-11-02_opening_cross_fade) only fades the first minute on 10-15 min; same-direction rate vs the day never reported → D39 |
| 40 | prior day's VWAP as next-day support/resistance | NEEDS DSL → Python | edge_lab has no prior-day VWAP variable (adding one = C++ change, not allowed in RTH). Tested in Python like `level_probability_map` (which had PD POC/VA, not PD VWAP) → D40 with a placebo-level control |

## Step 2 — new edge_lab specs (NQ, confirm ES, `"to": "2024-12-31"`; holdout 2025-01 → 2026-10 looked at once, only for a PASS)

Built-in cost 1.0 pt RT; live measured ≈ 1.5 pt — any result that only survives at 1.0 is flagged. Entries are at the open of the
bar AFTER the trigger (edge_lab convention; not a resting limit at the level).

| id | rule | grid (variants) |
|---|---|---|
| `h100_21_onl_touch_long` | scan 1m 09:31-15:00: open > onl, the previous bar is the first RTH bar to reach onl (`lag(1,lod) > onl && lod <= onl`), uptrend → long. Stop sp=0: 10 pts / sp=1: 0.1 ATR; 2R; flat 15:55 | tr ∈ {0: px > vwap (as written), 1: VWAP rising over 30 min} × sp ∈ {0, 1} = 4 |
| `h100_22_onh_touch_short` | mirror at onh, downtrend | 4 |
| `h100_23_on_brk_retest` | open inside the ON range; RTH traded ≥ 0.1 ATR beyond onh (onl) before the last 5m bar; that 5m bar trades back to the level and closes on the break side → follow. 5m scan 09:40-13:00, stop 0.3 ATR | rr ∈ {2, 0 = hold to 15:55} = 2 |
| `h100_26_pdh_brk15` | open ≤ ph; first 15-min close > ph (previous 15m close ≤ ph) → long, 09:45-12:00, stop 0.25 ATR, !rollwin | rr ∈ {2, 0} = 2 |
| `h100_27_pdl_brk15` | mirror short | 2 |
| `h100_30_week_open` | Monday only; price vs the week's open (Sunday 18:00, `at(18,0)`) AND vs VWAP agree → that side; stop 0.35 ATR | entry et ∈ {09:31, 10:00} × rr ∈ {2, 0} = 4 |
| `h100_31_month_brk_daily` | 09:31: yesterday's close > last month's high (< low) → long (short) to 15:55, stop 0.5 ATR, !rollwin | fst ∈ {1: first such close (pc2 inside), 0: any} = 2 |
| `h100_35_gap_unfilled_1100` | 11:00: \|gap\| ≥ g ATR and the gap is not filled (gap up: RTH low so far > pc) → with the gap to 15:55 | g ∈ {0.1, 0.3} × stopk ∈ {0.35, 0 = none} = 4 |
| `h100_37_midnight_bias` | 09:31: md=0: 00:00 open above ph → long, below pl → short; md=1: 00:00 open vs prior RTH mid; stop 0.35 ATR, !rollwin | md ∈ {0, 1} × rr ∈ {2, 0} = 4 |

28 variants over 9 specs. **Pass rule = the unchanged edge_lab gates 0-5** (screen, walk-forward, controls, robustness, prop fit).
A PASS then gets one look at the holdout (same spec without `to`, scratch output) and is reported, never sent to paper from here.

## Step 2b — descriptive / Python items (`research/programs/h100_session_levels.py` → `research/programs/out/h100_session_levels.txt`)
NQ 1m cache, RTH 09:30-15:59 bars, prior close = last RTH bar close of the previous session; roll-window days excluded from
gap items (roll Thursday = 8 days before the 3rd Friday of Mar/Jun/Sep/Dec, −5…+9 calendar days). Eras 2010-18 / 2019-24 / 2025-26.
- **D33** fill rate by |gap| % of prior close: 0-0.25 / 0.25-0.5 / 0.5-1 / > 1 %, up and down. Fill = RTH trades back to pc.
- **D34** share of each bucket filled by 10:30, by 12:00, by close. What would matter: a bucket/time cell far from 50 % that is stable
  across eras (it would inform 28 / 35-type rules — not itself a trade).
- **D36** ON range (18:00-09:29) ÷ ADR20 (mean of 20 prior RTH ranges) vs RTH range ÷ ADR20: Spearman corr and quintile means.
  What would matter: a NEGATIVE relation (small night → big day) stable in all eras. A positive one = volatility clustering.
- **D39** sign of the 09:30 bar (close − open) vs sign of the day (15:59 close − 09:30 open) and of the rest of the day
  (15:55 open − 09:31 open, the tradeable part); same-sign rate overall and by |first bar| quintile; the follow trade's net pts at
  1.5 RT. What would matter: rest-of-day agreement > 53 % with t ≥ 3 net and both eras (otherwise the overlap with the day is
  mechanical, the first bar is part of the day).
- **D32** first RTH touch of x000 / x500 / other x00 levels per day (bar range contains the level, previous close on one side):
  share that moves 0.1 ATR THROUGH before 0.1 ATR back. What would matter: x000/x500 differing from other x00 by ≥ 3 points of
  rate in all eras.
- **D40** prior-day RTH VWAP (Σ typical × volume). First touch per day 10:00-15:00 (bar range contains it, previous close on one
  side), entry next bar open, symmetric barrier ± k ATR (k ∈ {0.1, 0.2}), else exit at the 60th bar's close; bounce side and break
  side. Placebo = the same rule at pdVWAP ± 0.25 ATR (sign drawn per day, seed 20261103). Trading bar (same as web_ideas_3):
  on 2011-24 at REAL cost 1.5 pts: t ≥ 3, PF ≥ 1.2, mean > 0 in 2011-18 and 2019-24, bounce (break) rate beats the placebo by
  ≥ 2 SE, holdout 2025-26 mean > 0. 2 k × 2 sides = 4 reads.

## Result
(appended after the run)
Run 2026-11-03 as written (`build-exp/edge_lab`, 3 threads; NQ 2010-07 → 2024-12 for the gates, built-in cost 1.0 pt RT).
Reports `data/edge_lab/reports/h100_*.md`; descriptive output `research/programs/out/h100_session_levels.txt`.

**No usable edge. 1 of 9 specs passed the five gates (#35) and it FAILED its one-look holdout; it is the gap-retest family again.**

| # | id | verdict (first failing gate) | WF n · /yr | WF net pts/trade (1.0 RT) | note |
|---|---|---|---|---|---|
| 21 | `h100_21_onl_touch_long` | FAIL at SCREEN | 83 · 5 | −1.77 | the VWAP condition as written almost never coincides with a touch of the ON low; controls 24-34 % |
| 22 | `h100_22_onh_touch_short` | FAIL at WALK-FORWARD | 81 · 5 | −0.59 | same; controls 46-85 % |
| 23 | `h100_23_on_brk_retest` | FAIL at WALK-FORWARD | 807 · 49 | +1.11 (PF 1.04, t 0.4) | random direction 51 % |
| 26 | `h100_26_pdh_brk15` | FAIL at CONTROLS | 434 · 26 | +1.23 (t 0.45) | random direction 46 % — a 15-min close adds nothing over the 5-min one |
| 27 | `h100_27_pdl_brk15` | FAIL at WALK-FORWARD | 221 · 13 | −3.13 | |
| 30 | `h100_30_week_open` | FAIL at CONTROLS | 315 · 19 | +3.76 (t 0.9) | random time 40 %, latest era negative |
| 31 | `h100_31_month_brk_daily` | FAIL at WALK-FORWARD | 425 · 26 | −4.80 | random day 0 % |
| 35 | `h100_35_gap_unfilled_1100` | **PASS** gates 1-5 → **FAIL holdout** | 1158 · 70 | +6.08 (PF 1.28, t 2.76; ≈ +5.6 at 1.5 RT) | 2010-18 era +0.06 only; holdout 2025-26 (full-history run, scratch): WF 65 trades −30.0 pts/trade (t −1.9, the WF picked no-stop variants into the 2025 crash), fixed best variant g 0.1 / stop 0.35 ATR 139 trades −3.4 pts/trade. Shares 845 of 1,223 days with `gap_or_retest` (same direction on all, net corr 0.59) — not a new edge |
| 37 | `h100_37_midnight_bias` | FAIL at WALK-FORWARD | 1600 · 97 | +0.63 | random day 2 % |

Descriptive (D items; eras 2010-18 / 2019-24 / 2025-26):
- **D33 gap fill by % of price** (roll window excluded): 0-0.25 % up 85 % / down 88 %; 0.25-0.5 % 57 / 66 %; 0.5-1 % 43 / 48 %;
  > 1 % 21 / 25 %. Stable across eras (2025-26 small down gaps 68 %, n 38). Same picture as behaviour_part3's ATR buckets.
- **D34 timing, share of ALL gaps in the bucket**: 0-0.25 % filled by 10:30 77-80 %, by noon 81-86 %; 0.25-0.5 % 38-46 % / 48-56 %;
  0.5-1 % 21-23 % / 34-36 %; > 1 % ≈ 4 % / 11-13 %. Most fills that happen at all happen by noon. Not a trade: fading small gaps
  was tested (`gap_fade_m2` failed its holdout), and #35 above is the "not filled" side.
- **D36**: ON range ÷ ADR20 vs RTH range ÷ ADR20 Spearman +0.37 (+0.34 to +0.40 every era); smallest-ON quintile → RTH 0.80 ADR,
  largest → 1.31. **A small night predicts a SMALL day, not a large one** (volatility clustering) — the hypothesis is reversed.
- **D39**: first 1-min bar same sign as the day 55.6 % (mechanical: the bar is part of the day); as the rest of the day (09:31 →
  15:55) 52.0 %, follow net +3.90 pts t +1.98 at 1.5 RT, 2010-18 −0.12 → fails the pre-registered bar (> 53 %, t ≥ 3, both eras).
  Exploratory, NOT pre-registered: the largest-bar quintile (|bar| ≥ ~0.1 ATR) follows +12.5 pts t 3.0 (2010-18 +2.4 t 1.0,
  2019-24 +24.8 t 3.2, 2025-26 +9.5 t 0.5) — the opening-drive family the plan already trades (so_cascade / pair); a quintile
  chosen after looking, so at most a hypothesis to put through edge_lab.
- **D32**: first-touch break-through rate x000 52.9 % (n 408), x500 51.1 % (380), other x00 52.9 % (3,296); by era the ordering
  flips (x500 60 / 46 / 57 %) on small n. 500/1,000 levels do not behave differently from any 100-point level — "round numbers do
  not matter" holds.
- **D40 prior-day VWAP**: first touch 10:00-15:00, bounce hit-first 51.7 % (k 0.1) / 49.6 % (k 0.2) vs placebo 49.8 / 50.8 %
  (+1.05 / −0.67 SE); every read negative at 1.5 RT (−1.4 to −1.6 pts, t −2 to −4, PF 0.76-0.87, both eras). **FAIL 0/4** —
  yesterday's VWAP is a coin flip like every other level in the ledger.

Not run (ALREADY TESTED, cited above): 24, 25, 28, 29, 38. Nothing here goes to paper.

