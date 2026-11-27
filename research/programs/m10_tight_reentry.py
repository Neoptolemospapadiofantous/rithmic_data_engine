#!/usr/bin/env python3
"""m10_tight_reentry.py — 2026-11-19, research/preregistered/2026-11-19_m10_tight_reentry.md. Read-only. Output out/m10_tight_reentry.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25; ATR_NOW = 614.0
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
t_ = pd.to_datetime(B.t, unit='s'); B['d'] = t_.dt.strftime('%Y%m%d').astype(int); B['m'] = t_.dt.hour * 60 + t_.dt.minute - 570; B['wd'] = t_.dt.weekday; Call = B.c.values
R_ = B[(B.m >= 0) & (B.m < 390) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]
def one(i0, fill, d, S, T, m, h, l, c, same_bar_stop):
    """one entry at bar i0 at `fill`: stop S, part off at +T, the rest stop to its entry, 15:54 → (avg points per contract, index where it ended, stopped at a full loss?)"""
    ps = d * fill; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 384: break
        last = i; a = min(d * h[i], d * l[i]); f = max(d * h[i], d * l[i])
        if i == i0 and not same_bar_stop: a = max(a, ps - S + 1e-9) if False else a
        if r1 is None and a <= ps - S: r1 = -S
        if r2 is None and a <= (ps if be else ps - S): r2 = 0.0 if be else -S
        if f >= ps + T:
            if r1 is None: r1 = T
            be = True
        if r1 is not None and r2 is not None: break
    e = d * c[last] - ps; p1 = e if r1 is None else r1; p2 = e if r2 is None else r2
    return (p1 + p2) / 2, last, (r1 == -S and r2 == -S)
def day_run(i10, d, S, T, m, o, h, l, c, nmax, cut):
    """→ (sum of points × contracts-ratio handled by the caller: list of per-entry average points)"""
    E0 = o[i10]; pts = []; i = i10; fill = E0
    for k in range(nmax):
        p, last, full = one(i, fill, d, S, T, m, h, l, c, True); pts.append(p)
        if not full or k == nmax - 1: break
        nxt = None
        for j in range(last + 1, len(m)):                          # price has to come back through the original entry
            if m[j] >= cut: break
            if d * (h[j] if d > 0 else l[j]) >= d * E0: nxt = j; break
        if nxt is None: break
        i = nxt; fill = E0 if d * o[nxt] <= d * E0 else o[nxt]
    return pts
CELLS = [('base 0.15 ATR, one entry', None, 1, 0)] + [(f'stop {s} pts, {n} entr{"y" if n == 1 else "ies"}' + (f', re-entry to {cut // 60 + 9}:{(cut + 30) % 60:02d}' if n > 1 else ''), s, n, cut)
         for s in (20, 30, 40) for n, cut in ((1, 0), (2, 60), (2, 120), (3, 60), (3, 120))]
rows = []
for n in range(14, len(days)):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv')
    if m[0] != 0 or 29 not in m or 30 not in m: continue
    i59 = int(np.where(m == 29)[0][0]); i10 = int(np.where(m == 30)[0][0]); G = g.index[0] + i59
    sg = Call[G - 45:G + 1]; mv = sg[-1] - sg[0]; path = np.abs(np.diff(sg)).sum(); d = int(np.sign(mv))
    tp = (h + l + c) / 3; vw = np.cumsum(tp * v) / np.maximum(np.cumsum(v), 1)
    if d == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw[i59]) * d <= 0 or (c[i59] - o[0]) * d <= 0: continue
    atr = float(np.mean(rng[n - 14:n])); T = 0.15 * atr; rec = dict(d=day)
    for name, s, nmax, cut in CELLS:
        S = T if s is None else s / ATR_NOW * atr
        pts = day_run(i10, d, S, T, m, o, h, l, c, nmax, cut)
        rec[name] = sum((p - COST) / S for p in pts); rec[name + '|n'] = len(pts)          # each entry risks 1 U: (points − cost) ÷ its stop
        if s is not None and day >= 20250101:
            pf = day_run(i10, d, float(s), T, m, o, h, l, c, nmax, cut); rec[name + '|fix'] = sum((p - COST) / s for p in pf)
    rows.append(rec)
M = pd.DataFrame(rows); P3 = (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231))
L = [__doc__.strip().splitlines()[0], f'{len(M)} signal days · net U per signal day (1 U = the risk of one entry = today\'s risk) 2010-19 / 2020-24 / 2025-26 · stops are the points shown at ATR {ATR_NOW:.0f}, scaled with ATR in other years', '']
base = M['base 0.15 ATR, one entry']
for name, s, nmax, cut in CELLS:
    x = M[name]; cells = [M[(M.d >= a) & (M.d <= z)][name].mean() for _, a, z in P3]; bcells = [M[(M.d >= a) & (M.d <= z)]['base 0.15 ATR, one entry'].mean() for _, a, z in P3]
    dd = x - base; t = dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if dd.std() > 0 else 0.0
    ok = s is not None and all(c_ > b_ for c_, b_ in zip(cells, bcells)) and t >= 2; g = x > 0
    fx = M[M.d >= 20250101][name + '|fix'].mean() if s is not None else np.nan
    L.append(f'  {name:42s} ' + ' / '.join(f'{c_:+.3f}' for c_ in cells) + f'   t vs base {t:+.2f}   green {100 * g.mean():3.0f} %   entries/day {M[name + "|n"].mean():.2f}   worst day {x.min():+.1f} U   avg green {x[g].mean():+.2f}  avg red {x[~g].mean():+.2f}'
             + (f'   fixed points 2025-26 {fx:+.3f}' if s is not None else '') + ('' if s is None else '   PASS' if ok else '   FAIL'))
st = M['stop 20 pts, 1 entry']; L.append(''); L.append(f'first entry stopped at a full loss: base {100 * (base <= -0.99).mean():.0f} % of signal days · 20-pt stop {100 * (st <= -0.99).mean():.0f} % · 30-pt {100 * (M["stop 30 pts, 1 entry"] <= -0.99).mean():.0f} % · 40-pt {100 * (M["stop 40 pts, 1 entry"] <= -0.99).mean():.0f} %')
open(f'{OUT}/m10_tight_reentry.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
