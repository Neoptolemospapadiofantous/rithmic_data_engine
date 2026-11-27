# 2026-11-08 — Cammy volume-profile method: parameter grid + walk-forward (written before the base run's results were seen)

Founder, while 2026-11-08_cammy_vp.md was running: "if the results are not promising which I think they will, try grid variations of the
strategy to see where it should stand for profitability". Run regardless of the base result. Program research/programs/cammy_grid.py
(same profiles, zones, touch and fill rules as cammy_vp.py), read-only. ES and NQ each, sessions NY / LONDON / ASIA each.

## Grid (576 cells per session × market)
zone tolerance {0.02, 0.03, 0.05} ATR · minimum grade {2, 3} · context {none, K1 price vs DEV POC, K2 DEV POC vs PD POC} · shelf rule {on, off}
· stop beyond the zone {0.03, 0.05, 0.10, 0.20} ATR · target {1R, 1.5R, 2R, T2 (half at 1R, stop to entry, runner to the next level ≥ 1.5R)}.
One position at a time, ≤ 3 trades per window, costs as the base file.

## How a cell is chosen (no look-ahead)
WALK-FORWARD: each year Y from 2016 trades the ONE cell with the best mean net R over Y-5 … Y-1 (≥ 40 trades in that span; stand aside
if its mean ≤ 0). Only those out-of-sample years count. Also shown, as information only: the full grid's in-sample map 2010-18 (share of
cells > 0, the best 10 and what each did in 2019-26), and how net R moves with each parameter (mean over all cells holding it).

## Bar (per session × market; a session passes only if BOTH markets pass)
Walk-forward 2016-26: t ≥ 3, PF ≥ 1.2, mean > 0 in 2016-20, 2021-24 AND 2025-26, ≥ 20 trades/year, and a random-direction control ≥ 95 %
(the walk-forward trades' entries kept, direction flipped at random with stop/target mirrored, 200 draws). The base file's shifted-level
control is not repeated here.

## Results
(appended after the run)

### Run 2026-11-08 (research/programs/cammy_grid.py → out/cammy_grid_{ny,london,asia}_{es,nq}.txt; WF trades out/cammy_grid_wf_*.csv).
**All six session × market walk-forwards FAIL.** In-sample 2010-18: 0 of 576 cells > 0 in five of six (NQ LONDON: 1, +0.02 R, then −0.17
in 2019-26). Walk-forward 2016-26 (net R/trade, trades/yr, random-direction control): ES NY −0.08 (8/yr, 28 %) · NQ NY +0.14 (7/yr,
t 0.95, PF 1.26, control 98 %, 2021-24 +0.03 / 2025-26 +0.49) · ES LONDON +0.21 (4/yr, t 1.0, 86 %) · NQ LONDON −0.10 (12/yr) ·
ES ASIA −0.04 (11/yr) · NQ ASIA −0.15 (1/yr). The rolling choice stood aside in most years before 2021 (nothing was positive).
WHERE IT STANDS (mean net R over all cells holding a value, 2010-26): the STOP decides it — 0.03 ATR −0.48 … −0.80, 0.05 −0.36 … −0.57,
0.10 −0.22 … −0.37, 0.20 −0.12 … −0.22 in every session and market, monotonic and still negative at the grid's widest; wider zone tolerance
(0.05) and grade A help a little; context, shelf rule and target barely matter. Best region everywhere: tolerance 0.05, grade 3, stop
0.20 ATR. NQ NY in that region turned positive in 2019-26 (+0.09 … +0.24 R on 35-172 trades) after being negative in 2010-18.
