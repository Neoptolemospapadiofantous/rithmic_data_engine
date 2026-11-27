#!/usr/bin/env python3
"""m10_wick_grade.py — 2026-11-19, research/preregistered/2026-11-19_m10_wick_grade.md. Read-only. Output out/m10_wick_grade.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
t_ = pd.to_datetime(B.t, unit='s'); B['d'] = t_.dt.strftime('%Y%m%d').astype(int); B['m'] = t_.dt.hour * 60 + t_.dt.minute - 570; B['wd'] = t_.dt.weekday; Call = B.c.values
R_ = B[(B.m >= 0) & (B.m < 390) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]
def unit(i0, p, d, R, m, h, l, c):
    ps = d * p; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 384: break
        last = i; a = min(d * h[i], d * l[i]); f = max(d * h[i], d * l[i])
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
        if f >= ps + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = d * c[last] - ps
    return ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2
def ema(x, n):
    a = 2 / (n + 1); e = x[0]
    for v in x[1:]: e = a * v + (1 - a) * e
    return e
rows = []
for n in range(14, len(days)):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv')
    if m[0] != 0 or any(k not in m for k in (29, 30, 31, 32, 33)): continue
    pos = {mm: i for i, mm in enumerate(m)}; i59 = pos[29]; i10 = pos[30]; G = g.index[0] + i59
    sg = Call[G - 45:G + 1]; mv = sg[-1] - sg[0]; path = np.abs(np.diff(sg)).sum(); d = int(np.sign(mv))
    tp = (h + l + c) / 3; w = v[:i59 + 1]; vw = (tp[:i59 + 1] * w).sum() / max(w.sum(), 1); sd = np.sqrt((w * (tp[:i59 + 1] - vw) ** 2).sum() / max(w.sum(), 1))
    if d == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw) * d <= 0 or (c[i59] - o[0]) * d <= 0: continue
    R = 0.15 * float(np.mean(rng[n - 14:n])); hist = Call[G - 300:G + 1]; e9, e20 = ema(hist, 9), ema(hist, 20)
    o10 = o[i10]; EL = [e9, e20]; VL = [vw, vw - sd, vw + sd, vw - 2 * sd, vw + 2 * sd]
    rec = dict(d=day, R10=(unit(i10, o10, d, R, m, h, l, c) - COST) / R)
    for k in (1, 3):
        win = slice(i10, i10 + k); adv = (l[win].min() if d > 0 else h[win].max()); lastc = c[i10 + k - 1]
        alive = d * (adv - o10) > -R                                             # the 1 R stop (from the 10:00 open) not touched in the window
        off = lambda L: d * (L - o10) <= 0 and d * (adv - L) <= 0 and d * (lastc - L) > 0
        E = alive and any(off(L) for L in EL); Vv = alive and any(off(L) for L in VL)
        ie = i10 + k; rec.update({f'E{k}': E, f'V{k}': Vv, f'alive{k}': alive, f'R{k}': (unit(ie, o[ie], d, R, m, h, l, c) - COST) / R})
    rows.append(rec)
M = pd.DataFrame(rows)
P3 = (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231))
L = [__doc__.strip().splitlines()[0], f'{len(M)} signal days · net R per trade (n): 2010-19 / 2020-24 / 2025-26 · class | the rest, same entry minute', '']
def line(name, ins, col, T, judge=True):
    cells = [(T[ins & (T.d >= a) & (T.d <= z)][col], T[~ins & (T.d >= a) & (T.d <= z)][col]) for _, a, z in P3]
    x, y = T[ins][col], T[~ins][col]; t = (x.mean() - y.mean()) / np.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)) if len(x) > 2 and len(y) > 2 else 0.0
    ok = all(len(i_) >= 15 and i_.mean() > o_.mean() for i_, o_ in cells) and t >= 2
    return f'  {name:34s} ' + ' / '.join(f'{i_.mean():+.3f} ({len(i_)})' if len(i_) else '  —  (0)' for i_, _ in cells) + '  | rest ' + ' / '.join(f'{o_.mean():+.3f} ({len(o_)})' for _, o_ in cells) + f'  | t {t:+.2f}' + (('  PASS' if ok else '  FAIL') if judge else '')
for k, when in ((1, 'the 10:00 candle alone → enter at the 10:01 open'), (3, 'the first three candles → enter at the 10:03 open')):
    T = M[M[f'alive{k}']]; E, V = T[f'E{k}'], T[f'V{k}']
    L.append(f'WINDOW: {when}   (days still alive: {len(T)} of {len(M)}; all alive days: ' + ' / '.join(f'{T[(T.d >= a) & (T.d <= z)][f"R{k}"].mean():+.3f}' for _, a, z in P3) + ')')
    for name, ins in (('E   wick off EMA 9 / 20', E), ('V   wick off VWAP / a band', V), ('EV  both (A+)', E & V), ('ANY either', E | V)):
        L.append(line(name, ins, f'R{k}', T))
    L.append('  LOOK-AHEAD (the normal 10:00:00 entry, class known only later — not judged):')
    for name, ins in (('EV  both (A+)', M[f'E{k}'] & M[f'V{k}']), ('ANY either', M[f'E{k}'] | M[f'V{k}'])):
        L.append('  ' + line(name, ins, 'R10', M, judge=False))
    L.append('')
r = M[M.d == 20261105]
if len(r): L.append('2026-11-05: ' + ', '.join(f'{k} {r.iloc[0][k]}' for k in ('E1', 'V1', 'E3', 'V3')) + f' · R from 10:00 {r.iloc[0].R10:+.2f} · from 10:01 {r.iloc[0].R1:+.2f}')
open(f'{OUT}/m10_wick_grade.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
