#!/usr/bin/env python3
"""impulse_grid_cell_detail.py — descriptive detail of ONE grid cell (research/preregistered/2026-12-08_impulse_grid.md, run after the grid):
5m, N 5, efficiency ≥ 0.75, move ≥ 0.10 ATR, base off, long (and short), the 09:55 bar → entry 10:00, exit under EMA 20. → out/impulse_grid_cell_detail.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/impulse_grid.py').read()
exec(src[:src.index("cells = []")])
OUT = f'{ROOT}/research/programs/out/impulse_grid_cell_detail.txt'; LN.clear()
X = frame(5); X = X[X.day.isin(ATR.index)].reset_index(drop=True); X['atr'] = X.day.map(ATR).values
X['pos'] = X.groupby('day').cumcount(); X['left'] = X.groupby('day').cumcount(ascending=False)
c, o, e9, e20, atr = (X[k] for k in ('c', 'o', 'e9', 'e20', 'atr')); N = 5
I = np.where((X.pos.values == 5) & (X.left.values >= 1))[0]                 # the 09:55 bar of every session
path = c.diff().abs().rolling(N).sum(); mv = c - c.shift(N); eff = (mv.abs() / path.replace(0, np.nan)).fillna(0)
def cond(s):
    sl = (s * (e9 - e20) > 0) & (s * (e9 - e9.shift(5)) > 0) & (s * (e20 - e20.shift(5)) > 0)
    ab = (s * (c - e9)).rolling(N).min() > 0; up = (s * (c - o) > 0).astype(float).rolling(N).sum() >= 4
    return (sl & ab & up & (s * mv > 0) & (eff >= 0.75) & (mv.abs() / atr >= 0.10)).values
def trades(idx, s):
    r = outcomes(X, idx, np.full(len(idx), s), 5); T = pd.DataFrame({'day': X.day.values[idx], 'pts': r[:, 1], 'e9': r[:, 0], 'r2': r[:, 2], 'risk': s * (o.values[idx + 1] - e20.values[idx])})
    T = T.dropna(subset=['pts']); T['yr'] = (pd.Timestamp('1970-01-01') + pd.to_timedelta(T.day, unit='D')).dt.year; return T
def desc(lab, T, cost=2.25):
    x = T.pts - cost
    if len(x) < 5: say(f'  {lab}: n {len(x)}'); return
    t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))); eq = x.cumsum(); dd = (eq.cummax() - eq).max(); w = x[x > 0]; l = x[x <= 0]
    say(f'  {lab}: n {len(x)} ({len(x)/max(1,T.yr.nunique()):.0f} a year) · mean {x.mean():+.2f} pts · t {t:+.2f} · win {100*(x>0).mean():.0f}% · avg win {w.mean():+.1f} / avg loss {l.mean():+.1f} · '
        f'profit factor {w.sum()/max(1e-9,-l.sum()):.2f} · worst {x.min():+.0f} · max drawdown {dd:.0f} pts · mean stop {T.risk.mean():.0f} pts')
say('# One grid cell in detail: straight first 25 minutes, enter at 10:00, exit under the 5-minute EMA 20 — descriptive, net at 4 ticks a side (2.25 pts)')
L = trades(I[cond(1)[I]], 1); S = trades(I[cond(-1)[I]], -1); ALL = trades(I, 1); ALLS = trades(I, -1)
say('\n## The setup'); desc('LONG  all years', L); desc('LONG  2010-19', L[L.yr <= 2019]); desc('LONG  2020-26', L[L.yr >= 2020]); desc('SHORT all years', S); desc('SHORT 2020-26', S[S.yr >= 2020])
say('\n## Controls: the same entry and exit WITHOUT the setup'); desc('every session long at 10:00 ', ALL); desc('  … 2020-26', ALL[ALL.yr >= 2020]); desc('every session short at 10:00', ALLS)
NOT = ALL[~ALL.day.isin(L.day)]; desc('long at 10:00 on days WITHOUT the setup', NOT); desc('  … 2020-26', NOT[NOT.yr >= 2020])
say('\n## LONG by year (net at 4 ticks)')
for y, D in L.groupby('yr'): x = D.pts - 2.25; say(f'  {y}: n {len(x):3d} · sum {x.sum():+7.1f} pts · mean {x.mean():+6.2f} · win {100*(x>0).mean():3.0f}%')
x = L.pts - 2.25; yrs = L.yr.nunique(); say(f'\n## In dollars, LONG, all years: {x.sum()/yrs:+.0f} pts a year → 1 MNQ ${2*x.sum()/yrs:+,.0f} a year · 1 NQ ${20*x.sum()/yrs:+,.0f} a year · since 2020: {(L[L.yr>=2020].pts-2.25).sum()/L[L.yr>=2020].yr.nunique():+.0f} pts a year')
say(f'other exits on the same LONG entries (4 ticks): under EMA 9 {(L.e9-2.25).mean():+.2f} pts · 2 R target {(L.r2-2.25).mean():+.2f} pts')
open(OUT, 'w').write('\n'.join(LN) + '\n')
