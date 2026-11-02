# Pre-registration — session-structure setups from the founder's pasted list, NQ (written 2026-11-02, BEFORE any run)

Founder pasted a list of setups to test; this file covers the SESSION STRUCTURE group: opening-range breakout, overnight
high/low, prior-day high/low/close, gap fill, initial-balance extension. NQ only.

## Already tested (v2 scorecard, data/readiness/all/scorecard.csv) — not re-run
- ORB: `orb` (5/15/30, 1-minute touch), `orb5`, `orb15`, `orbx5_base`, `orbx15_base`, `orb15_break_price` (one 5m close),
  `orb15_sweep_price`, `orb5_sweep_price` (wick fades), `orb5_zar`, `bdh_orb5`, `bdh_orb_retest`, the `orbx*` feature
  filters, `gor_or5/gor_or30` (gap-side retest of the 5/30-min range).
- Overnight high/low: `onbox_break_price` (one 5m close), `onbox_sweep_price`, `onbox_*_of`, `cascade_on_break`.
- Prior day: `pdbox_break_price`, `pdbox_sweep_price`, `pd_hold` (break held 30 min, open inside yesterday's range).
- Gap: `biggap_fill`, `biggap_go`, `ce_gap_fill`, `gap_fade_*`, `gap_fail`, `gap_go_early`, `gap_or_retest` family.
- IB: `ib_break`, `ib_fade`, `ib_narrow`.

## What is new here (7 specs, 34 variants in total)
1. `ps_orb_hold` (8) — ORB 15 / 30: the first time TWO consecutive 5-minute closes sit beyond the range (the bar before
   them inside) → follow at the next open. Stop at the range's other side (≥ 0.1 ATR) or 0.3 ATR; target 2R or hold to
   15:55. Decisions from range end + 10 min to 11:30. Hypothesis: a break that holds two bars is acceptance, not a probe;
   the single-close and 1-minute versions failed R2/R9.
2. `ps_orb_failfade` (4) — ORB 15 / 30 FAILED break: a 5m close beyond the range followed by a 5m close back inside it →
   fade toward the range's OTHER side (that side is the target). Stop beyond the day's extreme on the break side +0.05 ATR
   (≥ 0.1 ATR) or 0.3 ATR. Decisions to 12:00. Hypothesis: trapped breakout traders exit; close-based failure (not a wick
   sweep, which failed).
3. `ps_on_accept` (4) — opening INSIDE the overnight range, acceptance beyond onh/onl: two 5m closes beyond (bar before
   inside) or the last 30 one-minute bars all beyond → follow. Stop 0.3 ATR, 2R or hold. 09:40–12:00.
4. `ps_pd_retest` (2) — opening inside yesterday's range, price first trades ≥ 0.1 ATR beyond ph/pl, then a 5m bar
   retests the level and closes on the break side → follow. Stop 0.3 ATR, 2R or hold. 09:40–13:00.
5. `ps_gap_pctgt` (4) — prior close as the TARGET: gap ≥ 0.2 ATR, at 09:45 / 10:00 the gap is filled by ≥ 25 % / 50 % but
   not fully → trade toward the prior close, target exactly the prior close, stop 0.25 ATR.
6. `ps_fill_cont` (8) — gap ≥ 0.2 ATR filled ≥ 50 % / 100 % in the first hour while the low (gap up) stays ≥ pc − 0.15 ATR
   (the fill holds), then a 5m close beyond the prior 5m bar's high in the gap direction → follow the gap. Stop beyond the
   day's extreme on the fill side + 0.05 ATR (≥ 0.1 ATR) or 0.3 ATR; 2R or hold. 09:40–10:30.
7. `ps_ib_mm` (4) — `ib_break` (first 5m close beyond the 09:30–10:30 range, 0.25 ATR stop) with a MEASURED-MOVE target:
   the break level + 0.5 / 1.0 × the IB size; all breaks or gap side only.

## Method and pass bar
edge_lab on NQ 2010-07 → 2024-12 (specs carry `"to": "2024-12-31"`), then the full-history run with `.to` removed and ES as
the second market, exactly as `scripts/readiness.sh --all` does, scored by research/programs/readiness.cpp (standard v2).
PASS = RESEARCH-READY = no FAIL in R1-R9. No re-tuning after the run; a failure is recorded as such. Any RESEARCH-READY
setup (new or existing in this group) then goes through the 25K account test (eval 4 / funded 2 alone, added to the plan's
eval on its empty days, and as the funded strategy) against the baselines: plan + funded pair 2 = median first payout
2.1 months; plan + funded gap retest 0.75R = 1.6 months, 83 % ≤ 3 months, $2,655/yr.

## Results
(appended after the run)

Run 2026-11-02 (scratchpad paste_session/: edge_lab.log, reports/, score/scorecard.md, acct.py). v2 numbers, walk-forward
2011-07 → 2024-12; holdout 2025-01 → 2026-10 is sealed for all seven.

| spec | v2 level | WF n (/yr) | WR | today-cost net/trade | PF (ATR-scaled) | t | years + | holdout | first FAIL |
|---|---|---|---|---|---|---|---|---|---|
| `ps_orb_hold` | NOT READY | 1,789 (133) | 42 % | +1.6 pts | 1.06 | 1.0 | 7/13 | 279, PF 1.24, +0.05 R | R2 R4 R5 R9 (2011-20 negative) |
| `ps_orb_failfade` | NOT READY | 1,548 (115) | 48 % | −0.5 | 1.05 | 0.8 | 6/14 | none (WF stood aside) | R1 screen |
| `ps_on_accept` | NOT READY | 1,719 (127) | 43 % | +5.6 | 1.17 | 2.8 | 10/14 | 146, PF 0.99 | R3 controls (random time 42 %) |
| `ps_pd_retest` | NOT READY | 320 (24) | 40 % | −1.2 | 1.02 | 0.2 | 4/10 | 41, PF 1.65 | R2 R3 R4 |
| `ps_gap_pctgt` | NOT READY | 311 (23) | 62 % | +1.8 | 1.13 | 0.9 | 8/13 | 39, PF 1.54 | R2 R5 R9 |
| `ps_fill_cont` | NOT READY | 234 (17) | 30 % | −13.2 | 0.81 | −1.3 | 4/12 | none | R1 screen |
| **`ps_ib_mm`** | **RESEARCH-READY** | 1,332 (99) | 55 % | +7.8 | 1.32 | 4.5 | 13/14 | 132, PF 1.12, +0.05 R, t 0.6 | — |

`ps_ib_mm` is the gap-side IB break (the walk-forward picks gs = 1, ext 0.5 / 1) — the same family as `ib_break`/`ib_narrow`,
with the measured-move target instead of hold. 25K account test (scratchpad faster2 model): alone eval 4 / funded 2 = median
6.0 months; added to the plan's eval (2 or 4 MNQ, empty days) with funded gap retest 0.75R = 1.6 months, 81-83 % ≤ 3 months,
$2,362-2,451/yr (baseline 1.6 / 84 % / $2,558 in the same run); as the funded strategy 5.1 months, with the gap retest on
other days 1.7 months / 76 %. No improvement over the baseline. Existing RESEARCH-READY setups of this group (orbx*, gor_or5/30,
gap_breakout, ib_break, ib_narrow, cascade_on_break / orb*_beyond / pd_compl) likewise land at 1.5-1.8 months when added to the
eval and ≥ 1.6 months as funded strategies — none beats the funded gap retest 0.75R.
