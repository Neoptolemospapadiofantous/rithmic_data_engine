#!/usr/bin/env python3
"""tick_flag_forward.py — forward / out-of-sample read of the tick-bar flag ladder from data/tick_flags/trades.csv
(src/paper/tick_flag_paper.cpp). WATCH = the NY top-10 TRAIN cells of preregistered/2026-11-08_flag_tick_grid.md (fixed before any
collector data was read). R = (points − 0.20 commission) / risk. Usage: tick_flag_forward.py [label]  (default: every label)."""
import sys, math, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
WATCH = ['N3000,pole4x,pb15-50,strict,MM', 'N3000,pole3x,pb15-50,strict,MM', 'N3000,pole4x,pb15-50,strict,2R', 'N3000,pole3x,pb15-35,strict,MM',
         'N3000,pole3x,pb15-50,none,MM', 'N2000,pole5x,pb15-35,loose,MM', 'N2000,pole4x,pb15-50,strict,MM', 'N3000,pole4x,pb15-50,strict,1.5R',
         'N3000,pole4x,pb15-50,none,MM', 'N2000,pole3x,pb15-35,strict,MM']
D = pd.read_csv(f'{ROOT}/data/tick_flags/trades.csv')
if len(sys.argv) > 1: D = D[D.label == sys.argv[1]]
D['cell'] = D.bar + ',' + D.pole + ',' + D.pullback + ',' + D['filter'] + ',' + D.target
D['R'] = (D.pts - 0.20) / (D.entry - D.stop).abs()
days = D.date.nunique()
def t(x): return x.mean() / (x.std() / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
print(f'{len(D)} trades, {days} sessions ({D.fill_et.min()} → {D.fill_et.max()}), labels {sorted(D.label.unique())}')
ny = D[D.sess == 0]
print('\nNY watchlist (fixed from TRAIN 2023-03..2024-09):')
for c in WATCH:
    x = ny[ny.cell == c]
    if len(x) == 0: print(f'  {c:36s} no trades'); continue
    print(f'  {c:36s} {x.R.mean():+.3f} t{t(x.R):+.1f} n{len(x):3d} ({len(x)/days:.2f}/day) win {100*(x.R>0).mean():.0f}% · {x.pts.mean() - 0.20:+.1f} pts/trade')
w = ny[ny.cell.isin(WATCH)]
print(f'  watchlist pooled: {w.R.mean():+.3f} R over {len(w)} trades; chosen cell alone: {ny[ny.cell == WATCH[0]].R.mean():+.3f}')
print('\nNY whole ladder by bar (mean over every cell of that bar):')
for b, x in ny.groupby('bar'):
    m = x.groupby('cell').R.mean()
    print(f'  {b:6s} cells {len(m):3d}  mean {m.mean():+.3f}  positive {100*(m>0).mean():.0f}%  trades/cell/day {len(x)/len(m)/days:.2f}')
for s, nm in ((1, 'ASIA'), (2, 'LONDON')):
    x = D[D.sess == s]; m = x.groupby('cell').R.mean()
    if len(m): print(f'{nm}: {len(m)} cells, mean {m.mean():+.3f}, positive {100*(m>0).mean():.0f}%')
