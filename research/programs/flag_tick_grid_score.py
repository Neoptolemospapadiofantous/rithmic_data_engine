#!/usr/bin/env python3
"""flag_tick_grid_score.py — preregistered/2026-11-08_flag_tick_grid.md: TRAIN 2023-03..2024-09 selection, TEST 2024-10..2026-03."""
import glob, math, sys, numpy as np, pandas as pd
import os
O = os.environ.get('GRID_OUT', '/home/theone/Desktop/rithmic_engine/research/programs/out/flag_tick_grid')
cols = ['cell', 'sess', 'dir', 'date', 'reg', 'fill_us', 'ei', 'er', 'stop', 't', 'kind', 'xr']
D = pd.concat([pd.read_csv(f, names=cols) for f in sorted(glob.glob(f'{O}/20*.csv'))], ignore_index=True)
D['risk'] = (D.ei - D.stop).abs(); D['R'] = (D.dir * (D.xr - D.er) - 0.20) / D.risk
D['test'] = D.date >= 20241001
NS = [f'N{x}' for x in os.environ.get('GRID_NS', '300,500,750,1000,1500,2000,3000').split(',') if x] + [f'T{int(x)//60}m' for x in os.environ.get('GRID_SECS', '').split(',') if x]; KS = [3, 4, 5, 6]; PH = ['15-50', '15-35']; FL = ['strict', 'loose', 'none']; TG = ['MM', '1R', '1.5R', '2R']
def name(c):
    t = c % 4; c //= 4; f = c % 3; c //= 3; p = c % 2; c //= 2; k = c % 4; n = c // 4
    return f'{NS[n]} pole{KS[k]}x pb{PH[p]} {FL[f]} tgt {TG[t]}'
days_tr = D[~D.test].date.nunique(); days_te = D[D.test].date.nunique()
SN = {0: 'NY', 1: 'ASIA', 2: 'LONDON'}
def tstat(x): return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
g = D.groupby(['sess', 'cell', 'test']).R.agg(['mean', 'count']).unstack('test')
g.columns = ['tr_mean', 'te_mean', 'tr_n', 'te_n']; g = g.fillna({'tr_n': 0, 'te_n': 0}).reset_index()
print(f'{len(D)} trades in {D.cell.nunique()} cells; TRAIN days {days_tr}, TEST days {days_te}. R = real fills, 0.20-pt commission.')
chosen = {}
for s in (0, 1, 2):
    G = g[g.sess == s].copy(); G['tr_day'] = G.tr_n / days_tr; G['te_day'] = G.te_n / days_te
    ok = G[(G.tr_n >= 150) & (G.tr_day >= 0.5)]
    print(f'\n######## {SN[s]}  — cells {len(G)}, eligible (≥150 train trades, ≥0.5/day) {len(ok)}')
    if len(ok) == 0: continue
    v = G.dropna(subset=['tr_mean', 'te_mean'])
    print(f'   grid health: TEST R > 0 in {100 * (v.te_mean > 0).mean():.0f}% of cells; rank corr TRAIN vs TEST {v.tr_mean.rank().corr(v.te_mean.rank()):+.2f} '
          f'(eligible only {ok.dropna().tr_mean.rank().corr(ok.dropna().te_mean.rank()):+.2f}); mean TEST R over all cells {v.te_mean.mean():+.3f}')
    top = ok.sort_values('tr_mean', ascending=False)
    for i, r in enumerate(top.head(10).itertuples()):
        x = D[(D.sess == s) & (D.cell == r.cell) & D.test].R
        print(f'   {"CHOSEN" if i == 0 else f"top{i+1:2d} "} {name(r.cell):42s} TRAIN {r.tr_mean:+.3f} ({r.tr_day:.2f}/day) → TEST {x.mean():+.3f} t{tstat(x):+.1f} n{len(x)} ({len(x)/days_te:.2f}/day)')
    t10 = D[(D.sess == s) & D.cell.isin(top.head(10).cell) & D.test].groupby('cell').R.mean()
    print(f'   top-10 group TEST mean {t10.mean():+.3f}; {int((t10 > 0).sum())}/10 positive')
    chosen[s] = int(top.iloc[0].cell)
    c = chosen[s]; x = D[(D.sess == s) & (D.cell == c) & D.test].sort_values('fill_us')
    f2 = x.groupby('date').head(2).R
    print(f'   chosen, first 2 a day on TEST: {f2.mean():+.3f} t{tstat(f2):+.1f} n{len(f2)}')
pd.Series(chosen).to_csv(f'{O}/chosen.csv', header=False)
# best-in-hindsight for reference (what a peek would give)
for s in (0, 1, 2):
    G = g[(g.sess == s) & (g.te_n >= 100)]
    if len(G): r = G.sort_values('te_mean', ascending=False).iloc[0]; print(f'   (hindsight best TEST cell {SN[s]}: {name(int(r.cell))} {r.te_mean:+.3f} — selection bias reference, not a result)')
