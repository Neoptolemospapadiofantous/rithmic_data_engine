#!/usr/bin/env python3
"""m10_wick_reentry.py — 2026-11-19, research/preregistered/2026-11-19_m10_wick_reentry.md. Read-only. Output out/m10_wick_reentry.txt."""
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
    return ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2, last
LEV = ('E9', 'E20', 'VB', 'E20+VB'); STOPS = ('WICK', 'ATR'); WINS = (('to 11:30', 120), ('to 14:00', 270))
rows = []
for n in range(14, len(days)):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv')
    if m[0] != 0 or len(m) < 380 or not np.array_equal(m[:300], np.arange(300)): continue          # a clean minute grid to 14:30
    G0 = g.index[0]; i59 = 29; G = G0 + i59
    if G0 < 400: continue
    sg = Call[G - 45:G + 1]; mv = sg[-1] - sg[0]; path = np.abs(np.diff(sg)).sum(); d0 = int(np.sign(mv))
    if d0 == 0 or path <= 0: continue
    tp = (h + l + c) / 3; cv = np.maximum(np.cumsum(v), 1); vw = np.cumsum(tp * v) / cv; sd = np.sqrt(np.maximum(np.cumsum(v * tp * tp) / cv - vw * vw, 0))
    sig = abs(mv) / path >= 0.30 and (c[i59] - vw[i59]) * d0 > 0 and (c[i59] - o[0]) * d0 > 0
    hist = Call[G0 - 300:G0]; e9 = np.empty(len(c)); e20 = np.empty(len(c)); a9, a20 = 2 / 10, 2 / 21
    x9 = x20 = hist[0]
    for z in hist[1:]: x9 = a9 * z + (1 - a9) * x9; x20 = a20 * z + (1 - a20) * x20
    for i, z in enumerate(c): x9 = a9 * z + (1 - a9) * x9; x20 = a20 * z + (1 - a20) * x20; e9[i] = x9; e20[i] = x20
    atrR = 0.15 * float(np.mean(rng[n - 14:n]))
    for kind, d in ((('S' if sig else 'N'), d0),) + ((('O', -d0),) if sig else ()):
        for lev in LEV:
            for stp in STOPS:
                busy = -1; k = 0
                for i in range(33, 270):
                    if i <= busy or k >= 3: continue
                    def off(L): return d * (o[i] - L) > 0 and d * ((l[i] if d > 0 else h[i]) - L) <= 0 and d * (c[i] - L) > 0
                    vb = [L for L in (vw[i - 1], vw[i - 1] - sd[i - 1], vw[i - 1] + sd[i - 1]) if d * (o[i] - L) > 0]
                    vbn = [min(vb, key=lambda L: abs(o[i] - L))] if vb else []
                    hit = off(e9[i - 1]) if lev == 'E9' else off(e20[i - 1]) if lev == 'E20' else any(off(L) for L in vbn) if lev == 'VB' else (off(e20[i - 1]) and any(off(L) for L in vbn))
                    if not hit or d * (c[i] - (h[i] + l[i]) / 2) < 0: continue
                    ent = o[i + 1]; ext = l[i] if d > 0 else h[i]
                    R = atrR if stp == 'ATR' else d * (ent - ext) + 0.25
                    if stp == 'WICK' and R < 3: continue
                    pts, last = unit(i + 1, ent, d, R, m, h, l, c); busy = last; k += 1
                    rows.append((day, kind, lev, stp, k, i, (pts - COST) / R, R))
T = pd.DataFrame(rows, columns=['d', 'kind', 'lev', 'stp', 'k', 'i', 'R', 'risk'])
P3 = (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231))
def st(x): return (len(x), x.mean() if len(x) else np.nan, x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else 0.0)
L = [__doc__.strip().splitlines()[0], 'net R per trade (n) 2010-19 / 2020-24 / 2025-26 · first wick-off of the day · controls: N = days without the signal, O = against the signal (2020-26 mean)', '']
npass = 0
for wn, wend in WINS:
    L.append(f'WINDOW 10:03 {wn}')
    for lev in LEV:
        for stp in STOPS:
            X = T[(T.lev == lev) & (T.stp == stp) & (T.i < wend)]; F = X[(X.kind == 'S') & (X.k == 1)]
            cells = [st(F[(F.d >= a) & (F.d <= z)].R) for _, a, z in P3]; late = F[F.d >= 20200101].R; nl, ml, tl = st(late)
            cN = X[(X.kind == 'N') & (X.k == 1) & (X.d >= 20200101)].R.mean(); cO = X[(X.kind == 'O') & (X.k == 1) & (X.d >= 20200101)].R.mean()
            ok = all(cc[1] > 0 for cc in cells) and nl >= 30 and tl >= 2 and ml > cN and ml > cO; npass += ok
            A3 = X[(X.kind == 'S')]; a3 = ' / '.join(f'{A3[(A3.d >= a) & (A3.d <= z)].R.mean():+.3f} ({((A3.d >= a) & (A3.d <= z)).sum()})' for _, a, z in P3)
            L.append(f'  {lev:7s} stop {stp:4s}  ' + ' / '.join(f'{cc[1]:+.3f} ({cc[0]})' for cc in cells) + f'  t 2020-26 {tl:+.2f}  | N {cN:+.3f}  O {cO:+.3f}  | median risk {F.risk.median():.1f} pts  {"PASS" if ok else "FAIL"}   · up to 3 a day: {a3}')
    L.append('')
L.append(f'PASS cells: {npass} of 16')
F = T[(T.kind == 'S') & (T.k == 1) & (T.lev == 'E20') & (T.stp == 'ATR') & (T.i < 120)]
L.append('when does the first EMA 20 wick-off come (signal days, to 11:30)? ' + ' · '.join(f'{lab} {((F.i >= a) & (F.i < z)).sum()}' for lab, a, z in (('10:03-10:15', 33, 45), ('10:15-10:30', 45, 60), ('10:30-11:00', 60, 90), ('11:00-11:30', 90, 120))) + f' · days with one {F.d.nunique()} of {T[T.kind == "S"].d.nunique()} signal days seen')
r = T[(T.d == 20261105) & (T.kind == 'S') & (T.k == 1)]
L.append('2026-11-05 first wick-offs: ' + ' · '.join(f'{x.lev}/{x.stp} at 10:{x.i - 30:02d} {x.R:+.2f} R' if x.i < 90 else f'{x.lev}/{x.stp} bar {x.i} {x.R:+.2f} R' for x in r.itertuples()))
open(f'{OUT}/m10_wick_reentry.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
