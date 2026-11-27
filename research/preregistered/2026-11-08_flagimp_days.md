# Pre-registration — which days for the 1m gap-side wick flag (flagimp_days), 2026-11-08

Written BEFORE any result was computed. Founder ask (relayed): "what can we do to improve the flag on the tick or 1m … can we do
more research". Family: WHICH DAYS, using only information known before the first registration (09:45 ET).

## Baseline (frozen)
Arm D on the 1-minute chart only: `config/lucid50flex_flags_gap_config.json` with `wf_tfs "1"` (scratch copy cft1.json: wf_from 15,
wf_to 90 → registrations 09:45-11:00 ET), gap side only, stop 1 tick past the wick, target = pole, flat 15:55, ≤ 5/day, green stop,
replayed by `data/flags_forward/wick_flag_replay` over `data/edge_lab/cache` 2010-07-01 → 2026-11-07 →
`research/programs/out/flagimp_days/base_trades.csv` (generated before any feature was computed). Accounting: 1 NQ, net points =
pts − 0.25 (NQ $5 a trade), $ = net pts × 20, net R = net pts ÷ |entry − stop|.

## Periods
Discovery 2010-07 → 2019-12; confirmation 2020-01 → 2026-11. Definitions and thresholds frozen here; thresholds that are terciles are
computed ONCE on discovery-period trading days (all sessions, not just flag days) and reused unchanged in confirmation.

## Day measurements (all known by 09:45 ET on the trade day)
- ATR = the last value in `research/programs/inputs_20261106/nq_atr_edge_lab.csv` dated strictly BEFORE the trade day.
- prior session = the previous date with RTH bars; its RTH high/low = 09:30-15:59 bars, close = the 15:59 bar close.
- gap = 09:30 bar open − prior close; gap side = sign(gap) (the replay only trades that side, so it equals the trade side).
- overnight range ONR = high − low of bars from 18:00 ET the prior evening to 09:29 ET.
- OR15 = high − low of the 09:30-09:44 bars; drive15 = (09:44 close − 09:30 open) × gap side.
- prior IBS = (prior close − prior low) ÷ (prior high − prior low).

## Variants (5; each is a SKIP rule for the whole day — all of that day's flags are dropped)
- V1 overnight range: skip if ONR ÷ ATR is in the TOP discovery tercile (expansion already spent overnight). Hypothesis: tight
  overnight → expansion day → flags better.
- V2 early gap fill: skip if by 09:45 the move went against the gap by ≥ half the gap: −drive15 ≥ 0.5 × |gap|.
- V3 prior close location: skip if the prior IBS disagrees with the gap (gap up and prior IBS < 0.5, or gap down and IBS > 0.5).
- V4 after a big day: skip if the prior RTH range > 1.5 × ATR.
- V5 opening 15-min range: skip if OR15 ÷ ATR is in the BOTTOM discovery tercile (quiet open → no expansion).
- (e) 08:30 economic-release days is NOT run: it duplicates research/preregistered/2026-11-05_flag_news_days.md (CPI/NFP/PPI/FOMC,
  FAIL), and `data/edge_lab/cache/events.csv` holds only earnings days.

## Statistics
Per variant and period: base trades / win % / $ / net R per trade, kept trades / win % / $ / net R per trade, and the
difference Δ$ = kept − base on the same days (= −net $ of the skipped flags). Test series: one value per base-trade session,
Δ = −(that day's net $) if skipped, else 0; t = mean ÷ (sd ÷ √n). Holm across the 5 variants on the confirmation one-sided p.

## Control (range selection)
For every base flag, a direction-free control trade at the same entry minute and price: both a long AND a short with the base
flag's stop distance and target distance, simulated on the following 1-minute bars (path open → low/high → high/low → close by bar
colour, stop first if both in one bar), flat 15:55, cost 0.25 pts each; control P&L = the average of the two. The same skip rule is
applied to the control; a filter that only selects big-range days improves the control as well.

## Pass rule
PASS only if: Δ$ > 0 in BOTH periods; confirmation t ≥ 2 OR Holm-adjusted p < 0.05; $/year with the filter ≥ $/year base in both
periods (equivalent to Δ$ > 0 because whole days are skipped); AND the confirmation control Δ is less than half the real Δ (otherwise
reported as "range selection, not a direction edge"). Everything else FAIL. Nothing is promoted on this test alone — a PASS earns a
paper variant and a forward test.

Program: `research/programs/flagimp_days.py`; outputs `research/programs/out/flagimp_days/`.
