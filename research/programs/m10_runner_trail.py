#!/usr/bin/env python3
"""m10_runner_trail.py — 2026-11-19, research/preregistered/2026-11-19_m10_runner_trail.md. Read-only. Output out/m10_runner_trail.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
t_ = pd.to_datetime(B.t, unit='s'); B['d'] = t_.dt.strftime('%Y%m%d').astype(int); B['m'] = t_.dt.hour * 60 + t_.dt.minute - 570; B['wd'] = t_.dt.weekday; Call = B.c.values
R_ = B[(B.m >= 0) & (B.m < 390) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]
def sim(i0, p, d, R, m, h, l, c, mode, k):
    """→ average points per contract. mode base | A (half + R trail) | B (all trail) | C (half + previous 5m bar)"""
    ps = d * p; r1 = None if mode != 'B' else 'x'; r2 = None; be = False; best = ps; last = i0
    for i in range(i0, len(m)):
        if m[i] > 384: break
        last = i; a = min(d * h[i], d * l[i]); f = max(d * h[i], d * l[i])
        if mode == 'B': st = max(ps - R, best - k * R)
        elif not be: st = ps - R
        elif mode == 'base': st = ps
        elif mode == 'A': st = max(ps, best - k * R)
        else:
            j0 = i - (m[i] % 5) - 5                                    # the previous completed 5-minute bar (minutes from 09:30)
            st = max(ps, (min(d * h[j0:j0 + 5].min(), d * l[j0:j0 + 5].min()) - 0.25)) if j0 >= i0 else ps
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= st: r2 = st - ps
        if f >= ps + R:
            if r1 is None: r1 = R
            be = True
        best = max(best, f)
        if r1 is not None and r2 is not None: break
    e = d * c[last] - ps; p2 = e if r2 is None else r2
    return p2 if mode == 'B' else ((e if r1 is None else r1) + p2) / 2
VARS = [('base', 'base', 0)] + [(f'A  half + runner trails {k} R', 'A', k) for k in (0.5, 1, 1.5, 2)] + [(f'B  all trails {k} R, no scale-out', 'B', k) for k in (1, 1.5, 2)] + [('C  half + previous 5-minute bar', 'C', 0)]
rows = []
for n in range(14, len(days)):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv')
    if m[0] != 0 or 29 not in m or 30 not in m: continue
    i59 = int(np.where(m == 29)[0][0]); i10 = int(np.where(m == 30)[0][0]); G = g.index[0] + i59
    sg = Call[G - 45:G + 1]; mv = sg[-1] - sg[0]; path = np.abs(np.diff(sg)).sum(); d = int(np.sign(mv))
    tp = (h + l + c) / 3; vw = np.cumsum(tp * v) / np.maximum(np.cumsum(v), 1)
    if d == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw[i59]) * d <= 0 or (c[i59] - o[0]) * d <= 0: continue
    R = 0.15 * float(np.mean(rng[n - 14:n])); rec = dict(d=day)
    for name, mode, k in VARS: rec[name] = (sim(i10, o[i10], d, R, m, h, l, c, mode, k) - COST) / R
    rows.append(rec)
M = pd.DataFrame(rows); P3 = (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231))
def run(v):
    b = c = 0
    for x in v: c = c + 1 if x else 0; b = max(b, c)
    return b
L = [__doc__.strip().splitlines()[0], f'{len(M)} signal days · net R per signal day 2010-19 / 2020-24 / 2025-26 · green days, longest green / red run, average green / red day over 2010-26', '']
for name, _, _ in VARS:
    x = M[name]; cells = [M[(M.d >= a) & (M.d <= z)][name].mean() for _, a, z in P3]; base = [M[(M.d >= a) & (M.d <= z)]['base'].mean() for _, a, z in P3]
    dd = x - M['base']; t = dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if dd.std() > 0 else 0.0
    ok = name != 'base' and all(c_ > b_ for c_, b_ in zip(cells, base)) and t >= 2; g = x > 0
    L.append(f'  {name:36s} ' + ' / '.join(f'{c_:+.3f}' for c_ in cells) + f'   t vs base {t:+.2f}   green {100 * g.mean():3.0f} %  runs {run(g.values)} / {run((~g).values)}   avg green {x[g].mean():+.2f} R  avg red {x[~g].mean():+.2f} R   ' + ('' if name == 'base' else 'PASS' if ok else 'FAIL'))
open(f'{OUT}/m10_runner_trail.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
