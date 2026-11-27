#!/usr/bin/env python3
"""small_boxes.py — research/preregistered/2026-11-20_small_boxes.md. Read-only. → out/small_boxes.txt"""
import numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; COST = 0.25; TICK = 0.25
B = pd.read_csv('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
days = [(d, g[['m', 'o', 'h', 'l', 'c', 'v']].values.astype(float)) for d, g in B.groupby('d') if len(g) >= 350]; del B
SIZES = {'S': (0.10, 10), 'M': (0.20, 20)}
P = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}
yrs = lambda lo, hi: (hi // 10000 - lo // 10000 + 1) - (0.15 if hi // 10000 == 2026 else 0) - (0.5 if lo // 10000 == 2010 else 0)
def ages(h, l, w):
    n = len(h); age = np.zeros(n, int); j = 0
    for i in range(n):
        while j < i and h[j:i + 1].max() - l[j:i + 1].min() > w: j += 1
        age[i] = i - j + 1
    return age
def unit(i0, side, stop, floor, m, o, h, l, c):
    """the /flags bracket from the open of bar i0 → (net R, last bar index)"""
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
CELLS = ['BASE', 'T1', 'TWIN', 'T2', 'T2c', 'T3', 'NOSTACK']
T = {(s, k): [] for s in SIZES for k in CELLS}; rs = np.random.RandomState(7); rng = []; pc = None
for d, g in days:
    m, o, h, l, c, v = g.T; A = np.mean(rng[-14:]) if len(rng) >= 14 else None; rng.append(h.max() - l.min()); prev_close, pc = pc, c[-1]
    if not A or prev_close is None or m[0] != 570: continue
    n = len(m); gap = int(np.sign(o[0] - prev_close)); hi_s = np.maximum.accumulate(h); lo_s = np.minimum.accumulate(l)
    vw = np.cumsum((h + l + c) / 3 * v) / np.maximum(np.cumsum(v), 1); floor = 0.05 * A
    def ctx(i):                                                   # the side CONTEXT allows at the close of bar i (0 = none)
        s = gap; r = hi_s[i] - lo_s[i]
        return s if s != 0 and r > 0 and (c[i] - o[0]) * s > 0 and abs(c[i] - o[0]) / r >= 0.30 and (c[i] - vw[i]) * s > 0 else 0
    ok = lambda i: i < n and 585 <= m[i] <= 900                    # entry bar inside 09:45-15:00
    rand_i = rs.randint(1, n - 1, 4)
    for sz, (W, LMIN) in SIZES.items():
        a = ages(h, l, W * A); busy = {k: -1 for k in CELLS}; boxes = []
        def take(k, i0, side, stop):
            if not ok(i0) or i0 <= busy[k]: return
            r, last = unit(i0, side, stop, floor, m, o, h, l, c); busy[k] = last; T[(sz, k)].append((d, r, side))
        for i in rand_i:                                           # context twin (independent samples, not one-at-a-time)
            s = ctx(i)
            if s and ok(i + 1): T[(sz, 'TWIN')].append((d, unit(i + 1, s, o[i + 1] - s * W * A, floor, m, o, h, l, c)[0], s))
        for i in range(1, n - 1):
            if not (a[i - 1] >= LMIN and a[i] < a[i - 1]): continue  # the box of bar i-1 ended at bar i
            j0 = i - a[i - 1]; hi, lo = h[j0:i].max(), l[j0:i].min(); prev = next((b for b in reversed(boxes) if b[2] < j0), None); boxes.append((hi, lo, i - 1))
            if not (c[i] > hi or c[i] < lo): continue
            s = 1 if c[i] > hi else -1; edge = lo if s == 1 else hi
            take('BASE', i + 1, s, edge)
            if ctx(i) == s: take('T1', i + 1, s, edge)
            stacked = bool(prev and j0 - prev[2] <= 60 and ((s == 1 and lo >= (prev[0] + prev[1]) / 2 and hi > prev[0]) or (s == -1 and hi <= (prev[0] + prev[1]) / 2 and lo < prev[1])))
            take('T3' if stacked else 'NOSTACK', i + 1, s, edge)
            for k in range(i + 1, min(i + 6, n - 1)):              # failed break: first close back inside within 5 minutes
                if lo <= c[k] <= hi:
                    ext = h[i:k + 1].max() + TICK if s == 1 else l[i:k + 1].min() - TICK
                    take('T2', k + 1, -s, ext)
                    if ctx(k) == -s: take('T2c', k + 1, -s, ext)
                    break
L = []
def say(s=''): L.append(s); print(s, flush=True)
def st(x): x = np.asarray(x, float); return (len(x), x.mean() if len(x) else np.nan, x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else 0.0)
def cell(sz, k):
    X = pd.DataFrame(T[(sz, k)], columns=['d', 'R', 'side']); per = [X[(X.d >= lo) & (X.d <= hi)] for lo, hi in P.values()]; late = X[X.d >= 20200101]
    return X, per, late
def line(sz, k, name, comp=None, verdict=True):
    X, per, late = cell(sz, k); s = [st(x.R) for x in per]; n_yr = [len(x) / yrs(*P[p]) for x, p in zip(per, P)]; tl = st(late.R)
    txt = f'  {sz} {name:26s} ' + ' | '.join(f'{a[1]:+.3f} (n {a[0]}, {y:.0f}/yr, win {100*(x.R>0).mean() if len(x) else 0:.0f} %)' for a, y, x in zip(s, n_yr, per)) + f' · 2020-26 {tl[1]:+.3f} t {tl[2]:+.2f}'
    txt += f' · long {X[X.side==1].R.mean():+.3f} short {X[X.side==-1].R.mean():+.3f}'
    if not verdict: return say(txt + '   (no verdict)')
    okp = all(a[1] > 0 for a in s) and tl[2] >= 2 and min(n_yr) >= 20
    if comp:
        cm = cell(sz, comp)[2].R.mean(); txt += f' · {comp} 2020-26 {cm:+.3f}'; okp = okp and tl[1] > cm
    say(txt + f'   {"PASS" if okp else "FAIL"}'); return okp
say(__doc__.strip().splitlines()[0]); say('net R per trade (trades, per year, winners) in 2010-19 | 2020-24 | 2025-26 · S = ≤ 0.10 ATR for 10+ min · M = ≤ 0.20 ATR for 20+ min'); say('')
npass = 0
for sz in SIZES:
    line(sz, 'BASE', 'every break, its direction', verdict=False); line(sz, 'TWIN', 'context twin (random min)', verdict=False); line(sz, 'NOSTACK', 'breaks not stacked', verdict=False)
    npass += bool(line(sz, 'T1', 'T1 break with the day', 'TWIN')); npass += bool(line(sz, 'T2', 'T2 failed break'))
    npass += bool(line(sz, 'T2c', 'T2c failed break + day', 'TWIN')); npass += bool(line(sz, 'T3', 'T3 stacked boxes', 'NOSTACK')); say('')
say(f'{npass} of 8 cells pass (≈ 0.3 expected by chance)')
open(f'{ROOTP}/out/small_boxes.txt', 'w').write('\n'.join(L) + '\n')
