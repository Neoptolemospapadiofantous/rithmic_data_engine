#!/usr/bin/env python3
"""flag_level_overfit.py — overfitting checks on the 2026-11-05 level optimization (amendment to preregistered/2026-11-05_flag_level_opt.md).
Neighbours (plateau), years beating base, paired t vs base, random-drop control for filters, PBO already in flag_level_opt.txt."""
import os, io, math, runpy, contextlib, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flag_level_opt.py'))
T, sim, D, INFO, PC = G['T'], G['sim'], G['D'], G['INFO'], G['G']['PC']
ERAS = ('2010-18', '2019-24', '2025-26'); rng = np.random.default_rng(20261105)
base = np.array([sim(t)[0] for t in T]); era = np.array([t['era'] for t in T]); yr = np.array([t['y'] for t in T])
YRS = sorted(set(yr))
out = []
def P(s=''): print(s); out.append(s)
def streak(r):
    L = c = 0
    for x in r: c = c + 1 if x <= 0 else 0; L = max(L, c)
    return L
def paired(name, v):   # same trades, different rule
    d = v - base; row = [f'  {name:30}']
    for E in ERAS:
        m = era == E; x = d[m]; row.append(f'{E}: Δ{x.mean():+.3f} (t{x.mean() / (x.std(ddof=1) / math.sqrt(len(x))):+.1f}) mean {v[m].mean():+.3f} win {(v[m] > 0).mean() * 100:.0f}% streak {streak(v[m])}')
    yb = sum(v[yr == y].mean() > base[yr == y].mean() for y in YRS)
    P(' | '.join(row) + f' | years better {yb}/{len(YRS)}')
def filt(name, keep):
    keep = np.asarray(keep); row = [f'  {name:30}']
    for E in ERAS:
        m = era == E; k, dd = base[m & keep], base[m & ~keep]
        # random-drop control: drop the same number of trades per year at random, 500 draws
        ctrl = []
        for _ in range(500):
            kk = np.zeros(len(T), bool)
            for y in set(yr[m]):
                idx = np.nonzero((yr == y) & m)[0]; nk = int((keep[idx]).sum()); kk[rng.choice(idx, nk, replace=False)] = True
            ctrl.append(base[kk].mean() if kk.any() else np.nan)
        pct = np.nanmean(np.array(ctrl) < k.mean()) * 100 if len(k) else np.nan
        tdiff = (k.mean() - dd.mean()) / math.sqrt(k.var(ddof=1) / len(k) + dd.var(ddof=1) / len(dd)) if len(k) > 2 and len(dd) > 2 else np.nan
        row.append(f'{E}: kept {k.mean():+.3f} n{len(k)} dropped {dd.mean() if len(dd) else np.nan:+.3f} (t{tdiff:+.1f}) beats random {pct:3.0f}%')
    yb = sum(base[(yr == y) & keep].mean() > base[yr == y].mean() for y in YRS if ((yr == y) & keep).any())
    P(' | '.join(row) + f' | years better {yb}/{len(YRS)}')
P('L4 EXIT — paired vs the measured move (same trades); neighbours = the target ladder')
for k in (1.25, 1.5, 2.0, 3.0, 0):
    paired(f'target {k}× pole' if k else 'no target (15:55)', np.array([sim(t, k=k)[0] for t in T]))
for sp in ((1.0, 0), (1.0, 2.0), (1.0, 1.5)):
    paired(f'split {sp[0]} / {sp[1] or "15:55"}', np.array([sim(t, split=sp)[0] for t in T]))
P('\nL3 STOP FLOOR — paired; neighbours 0.05 … 0.15 ATR')
for f in (0.05, 0.07, 0.10, 0.13, 0.15):
    paired(f'max(wick, {f:.2f} ATR)', np.array([sim(t, s=max(t['s'], f * t['atr']))[0] for t in T]))
P('\nL1 FILTERS — kept vs dropped trades, and kept vs randomly dropping the same number per year')
# straightness at 10:00 for each day
STR = {}
for d in {t['d'] for t in T}:
    O, H, L, C = D[d]; o = O[0]; STR[d] = (abs(C[30] - o) / max(H[:31].max() - L[:31].min(), 1e-9), INFO[d]['gd'] * (C[30] - o) > 0)
for th in (0.45, 0.55, 0.65):
    filt(f'drop non-A after 10:00 (str {th})', [not (t['i'] >= 30 and not (STR[t['d']][0] >= th and STR[t['d']][1])) for t in T])
for g in (0.4, 0.5, 0.6, 0.75):
    filt(f'|gap| < {g} ATR', [t['gap'] < g for t in T])
filt('skip earnings sessions', [not t['earn'] for t in T])
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/flag_level_overfit.txt'), 'w').write('\n'.join(out) + '\n')
