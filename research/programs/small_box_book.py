#!/usr/bin/env python3
"""small_box_book.py — research/preregistered/2026-11-20_small_box_book.md. Read-only. → out/small_box_book.txt"""
import numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'; COST = 0.25
B = pd.read_csv(f'{CACHE}/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5, 6], names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'])
K = pd.read_csv(f'{CACHE}/NQ.book.csv', header=None, usecols=[0, 1], names=['t', 'q']); B = B.merge(K, on='t', how='left'); del K
t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5) & (B.d >= 20230101)]
days = [(d, g[['m', 'o', 'h', 'l', 'c', 'v', 'bv', 'q']].values.astype(float)) for d, g in B.groupby('d') if len(g) >= 350]; del B
SIZES = {'S': (0.10, 10), 'M': (0.20, 20)}; P = {'2023-24': (20230301, 20241231), '2025-26': (20250101, 20260318)}
def ages(h, l, w):
    n = len(h); age = np.zeros(n, int); j = 0
    for i in range(n):
        while j < i and h[j:i + 1].max() - l[j:i + 1].min() > w: j += 1
        age[i] = i - j + 1
    return age
def unit(i0, side, stop, floor, m, o, h, l, c):
    p = o[i0]; R = max(side * (p - stop), floor); ps = side * p; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 954: break
        last = i; a = min(side * h[i], side * l[i]); f = max(side * h[i], side * l[i])
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
        if f >= ps + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = side * c[last] - ps
    return (((e if r1 is None else r1) + (e if r2 is None else r2)) / 2 - COST) / R, last
T = {}; rng = []; pc = None
for d, g in days:
    m, o, h, l, c, v, bv, q = g.T; A = np.mean(rng[-14:]) if len(rng) >= 14 else None; rng.append(h.max() - l.min()); prev_close, pc = pc, c[-1]
    if not A or prev_close is None or m[0] != 570 or not (20230301 <= d <= 20260318) or bv.sum() <= 0 or np.isnan(q).mean() > 0.2: continue
    n = len(m); gap = int(np.sign(o[0] - prev_close)); hi_s = np.maximum.accumulate(h); lo_s = np.minimum.accumulate(l)
    vw = np.cumsum((h + l + c) / 3 * v) / np.maximum(np.cumsum(v), 1); floor = 0.05 * A
    def ctx(i):
        s = gap; r = hi_s[i] - lo_s[i]
        return s if s != 0 and r > 0 and (c[i] - o[0]) * s > 0 and abs(c[i] - o[0]) / r >= 0.30 and (c[i] - vw[i]) * s > 0 else 0
    for sz, (W, LMIN) in SIZES.items():
        a = ages(h, l, W * A); busy = {}
        def take(k, i0, side, stop):
            if not (i0 < n and 585 <= m[i0] <= 900) or i0 <= busy.get(k, -1): return
            r, last = unit(i0, side, stop, floor, m, o, h, l, c); busy[k] = last; T.setdefault((sz, k), []).append((d, r, side))
        for i in range(1, n - 1):
            if not (a[i - 1] >= LMIN and a[i] < a[i - 1]): continue
            j0 = i - a[i - 1]; hi, lo = h[j0:i].max(), l[j0:i].min()
            if not (c[i] > hi or c[i] < lo): continue
            s = 1 if c[i] > hi else -1; edge = lo if s == 1 else hi
            if ctx(i) != s: continue
            share = lambda x, y: (x / y if s == 1 else 1 - x / y) if y > 0 else np.nan
            qm = np.nanmean(q[i - 5:i]) * s if not np.isnan(q[i - 5:i]).all() else np.nan; b2 = share(bv[j0:i].sum(), v[j0:i].sum()); b3 = share(bv[i], v[i])
            take('T1', i + 1, s, edge)
            for k, val, on in (('B1', qm, qm > 0), ('B2', b2, b2 > 0.5), ('B3', b3, b3 >= 0.6)):
                if not np.isnan(val): take(k + ('' if on else 'c'), i + 1, s, edge)
L = []
def say(s=''): L.append(s); print(s, flush=True)
def fr(sz, k): return pd.DataFrame(T.get((sz, k), []), columns=['d', 'R', 'side'])
def desc(X): return ' | '.join(f'{X[(X.d>=lo)&(X.d<=hi)].R.mean():+.3f} (n {((X.d>=lo)&(X.d<=hi)).sum()}, win {100*(X[(X.d>=lo)&(X.d<=hi)].R>0).mean():.0f} %)' for lo, hi in P.values()) + f' · all {X.R.mean():+.3f} · long {X[X.side==1].R.mean():+.3f} short {X[X.side==-1].R.mean():+.3f}'
NM = {'B1': 'book on our side (last 5 min of box)', 'B2': 'aggressors on our side in the box', 'B3': 'aggressive break bar (>= 0.60)'}
say(__doc__.strip().splitlines()[0]); say('net R per trade, break WITH THE DAY, 2023-24 | 2025-26 (to 2026-03-18) · S = 0.10 ATR 10+ min · M = 0.20 ATR 20+ min'); say(''); npass = 0
for sz in SIZES:
    say(f'  {sz} break with the day                         {desc(fr(sz, "T1"))}')
    for k in ('B1', 'B2', 'B3'):
        a, b = fr(sz, k), fr(sz, k + 'c'); t = (a.R.mean() - b.R.mean()) / np.sqrt(a.R.var(ddof=1) / len(a) + b.R.var(ddof=1) / len(b)); mp = lambda X, p: X[(X.d >= P[p][0]) & (X.d <= P[p][1])].R.mean()
        def ok(w, o_, tt): return all(mp(w, p) > 0 and mp(w, p) > mp(o_, p) for p in P) and tt >= 2 and len(w) / 3.05 >= 20
        v = 'PASS (read)' if ok(a, b, t) else 'PASS (complement)' if ok(b, a, -t) else 'FAIL'; npass += v != 'FAIL'
        say(f'  {sz} {NM[k]:42s} {desc(a)}'); say(f'  {sz}    the other side                           {desc(b)} · t {t:+.2f}   {v}')
    say('')
say(f'{npass} of 6 reads pass (≈ 0.3 expected by chance, either direction)')
open(f'{ROOTP}/out/small_box_book.txt', 'w').write('\n'.join(L) + '\n')
