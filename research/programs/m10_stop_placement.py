#!/usr/bin/env python3
"""m10_stop_placement.py — 2026-11-19, research/preregistered/2026-11-19_m10_stop_placement.md. Read-only. Output out/m10_stop_placement.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
B['e9'] = B.c.ewm(span=9, adjust=False).mean(); B['e20'] = B.c.ewm(span=20, adjust=False).mean()
dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute; B['wd'] = dt.dt.weekday
Call = B.c.values
R_ = B[(B.m >= 570) & (B.m < 960) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]
rng = [g.h.max() - g.l.min() for _, g in days]
def unit(i0, p, d, R, m, h, l, c, full):
    """one fill → mean of the two exit legs (target leg, runner leg), points before cost"""
    ps = d * p; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 954: break
        last = i; a = min(d * h[i], d * l[i]); f = max(d * h[i], d * l[i])
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
        if (i > i0 or full) and f >= ps + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = d * c[last] - ps
    return ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2
rows = []
VARS = ['B0 market, 0.15 ATR', 'B1 market, 0.10 ATR', 'B2 market, 0.05 ATR', 'B3 market, beyond EMA 20', 'B4 market, beyond VWAP', 'B5 EMA 9 limit, 0.10 ATR', 'B6 EMA 9 limit, 0.05 ATR',
        'B7 EMA 9 limit, beyond EMA 20', 'B8 EMA 9 limit, beyond VWAP', 'B9 EMA 9 limit, beyond 5-min extreme', 'B10 EMA 20 limit, beyond VWAP', 'B11 VWAP+1SD limit, beyond VWAP']
for n in range(14, len(days)):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values for x in 'ohlcv'); gi0 = g.index[0]
    if m[0] != 570 or 599 not in m or 600 not in m: continue
    i59 = int(np.where(m == 599)[0][0]); i10 = int(np.where(m == 600)[0][0]); G = gi0 + i59
    if G < 45: continue
    seg = Call[G - 45:G + 1]; mv = seg[-1] - seg[0]; path = np.abs(np.diff(seg)).sum(); d = int(np.sign(mv))
    tp = (h + l + c) / 3; cv = np.cumsum(v); vw = np.cumsum(tp * v) / np.maximum(cv, 1); sd = np.sqrt(np.maximum(0, np.cumsum(tp * tp * v) / np.maximum(cv, 1) - vw * vw))
    if d == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw[i59]) * d <= 0 or (c[i59] - o[0]) * d <= 0: continue
    ATR = float(np.mean(rng[n - 14:n])); e9 = g.e9.values; e20 = g.e20.values
    def fill(L):   # → (bar, price, full bar?) or None; alive to 10:30
        if L is None: return i10, o[i10], True
        for i in range(i10, len(m)):
            if m[i] >= 630: return None
            lv = L[i - 1]
            if d * o[i] <= d * lv: return i, o[i], True
            if min(d * h[i], d * l[i]) <= d * lv: return i, lv, False
        return None
    def struct(i, p, lvl): return max(d * (p - lvl) + 0.02 * ATR, 0.03 * ATR)
    def run(L, stop):
        f = fill(L)
        if f is None: return 0.0, np.nan
        i, p, full = f; R = stop(i, p)
        return (unit(i, p, d, R, m, h, l, c, full) - COST) / R, R
    spec = [(None, lambda i, p: 0.15 * ATR), (None, lambda i, p: 0.10 * ATR), (None, lambda i, p: 0.05 * ATR), (None, lambda i, p: struct(i, p, e20[i - 1])), (None, lambda i, p: struct(i, p, vw[i - 1])),
            (e9, lambda i, p: 0.10 * ATR), (e9, lambda i, p: 0.05 * ATR), (e9, lambda i, p: struct(i, p, e20[i - 1])), (e9, lambda i, p: struct(i, p, vw[i - 1])),
            (e9, lambda i, p: struct(i, p, (l[max(0, i - 5):i].min() if d > 0 else h[max(0, i - 5):i].max()))), (e20, lambda i, p: struct(i, p, vw[i - 1])), (vw + d * sd, lambda i, p: struct(i, p, vw[i - 1]))]
    rec = {'d': day}
    for k, (L, st) in zip(VARS, spec): rec[k], rec['R|' + k] = run(L, st)
    rows.append(rec)
X = pd.DataFrame(rows); P = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}
per = lambda p: (X.d >= P[p][0]) & (X.d <= P[p][1]); late = X.d >= 20200101; b0 = VARS[0]
def streak(x):
    w = cur = 0
    for z in x:
        cur = cur + 1 if z < 0 else 0; w = max(w, cur)
    return w
L = [__doc__.strip().splitlines()[0], f'{len(X)} signal days ({", ".join(f"{p} {int(per(p).sum())}" for p in P)}); net R per SIGNAL DAY at equal dollar risk (unfilled = 0), cost {COST} pt per contract', '']
L.append(f'{"entry, stop":40s} ' + ' '.join(f'{p:>8s}' for p in P) + '   t vs B0   verdict   stop pts   days>0 %   worst losing run   best day R   total R 20-26 (without best day)')
for k in VARS:
    vals = [X[per(p)][k].mean() for p in P]; base = [X[per(p)][b0].mean() for p in P]; a = X[late]
    df = (X[k] - X[b0])[late]; t = df.mean() / (df.std(ddof=1) / np.sqrt(len(df))) if k != b0 else 0.0
    ok = k != b0 and vals[0] >= base[0] and vals[1] > base[1] and vals[2] > base[2] and t >= 2
    L.append(f'{k:40s} ' + ' '.join(f'{x:+8.3f}' for x in vals) + (f'   {t:+6.2f}    {"PASS" if ok else "FAIL"}' if k != b0 else '                  ')
             + f'   {a["R|" + k].median():8.1f}   {100 * (a[k] > 0).mean():6.0f}   {streak(a[k].values):10d}   {a[k].max():12.1f}   {a[k].sum():+8.0f} ({a[k].sum() - a[k].max():+.0f})')
open(f'{OUT}/m10_stop_placement.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
