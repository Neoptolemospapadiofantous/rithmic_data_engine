#!/usr/bin/env python3
"""m10_pullback_entry.py — 2026-11-19, research/preregistered/2026-11-19_m10_pullback_entry.md. Read-only. Output out/m10_pullback_entry.txt."""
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
VAR = [(k, w) for k in ('A1 EMA 9', 'A2 EMA 20', 'A3 VWAP', 'A4 VWAP+1SD', 'A5 VWAP-1SD') for w in (630, 690)]
rows = []
for n in range(14, len(days)):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values for x in 'ohlcv'); gi0 = g.index[0]
    if m[0] != 570 or 599 not in m or 600 not in m: continue
    i59 = int(np.where(m == 599)[0][0]); i10 = int(np.where(m == 600)[0][0]); G = gi0 + i59
    if G < 45: continue
    seg = Call[G - 45:G + 1]; mv = seg[-1] - seg[0]; path = np.abs(np.diff(seg)).sum(); d = int(np.sign(mv))
    tp = (h + l + c) / 3; cv = np.cumsum(v); vw = np.cumsum(tp * v) / np.maximum(cv, 1); sd = np.sqrt(np.maximum(0, np.cumsum(tp * tp * v) / np.maximum(cv, 1) - vw * vw))
    if d == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw[i59]) * d <= 0 or (c[i59] - o[0]) * d <= 0: continue
    R = 0.15 * float(np.mean(rng[n - 14:n])); e9 = g.e9.values; e20 = g.e20.values
    lev = {'A1 EMA 9': e9, 'A2 EMA 20': e20, 'A3 VWAP': vw, 'A4 VWAP+1SD': vw + d * sd, 'A5 VWAP-1SD': vw - d * sd}
    base = unit(i10, o[i10], d, R, m, h, l, c, True) - COST
    rec = {'d': day, 'A0 market 10:00': base}
    for k, w in VAR:
        L = lev[k]; res = 0.0; fill = False
        for i in range(i10, len(m)):
            if m[i] >= w: break
            lv = L[i - 1]
            if d * o[i] <= d * lv: res = unit(i, o[i], d, R, m, h, l, c, True) - COST; fill = True; break
            if min(d * h[i], d * l[i]) <= d * lv: res = unit(i, lv, d, R, m, h, l, c, False) - COST; fill = True; break
        key = f'{k} to {w // 60}:{w % 60:02d}'; rec[key] = res; rec['f|' + key] = fill
    rec['S1 half market + half EMA 9 (10:30)'] = (base + rec['A1 EMA 9 to 10:30']) / 2
    rec['S2 half market + half VWAP (11:30)'] = (base + rec['A3 VWAP to 11:30']) / 2
    rows.append(rec)
X = pd.DataFrame(rows); P = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}
per = lambda p: (X.d >= P[p][0]) & (X.d <= P[p][1]); late = X.d >= 20200101; b0 = 'A0 market 10:00'
L = [__doc__.strip().splitlines()[0], f'{len(X)} signal days ({", ".join(f"{p} {int(per(p).sum())}" for p in P)}); net pts per contract per SIGNAL DAY (unfilled = 0), cost {COST} pt', '']
L.append(f'{"entry":38s} ' + ' '.join(f'{p:>9s}' for p in P) + '   t vs A0 20-26   fill %   pts/filled trade (2020-26)   unfilled days at market (2020-26)')
for k in [x for x in X.columns if x != 'd' and not x.startswith('f|')]:
    vals = [X[per(p)][k].mean() for p in P]; base = [X[per(p)][b0].mean() for p in P]
    if k == b0: L.append(f'{k:38s} ' + ' '.join(f'{x:+9.2f}' for x in vals)); continue
    df = (X[k] - X[b0])[late]; t = df.mean() / (df.std(ddof=1) / np.sqrt(len(df))) if df.std() > 0 else 0.0
    ok = vals[0] >= base[0] and vals[1] > base[1] and vals[2] > base[2] and t >= 2
    extra = ''
    if 'f|' + k in X:
        f = X['f|' + k]; a = X[late]
        extra = f'   {100 * f[late].mean():5.0f}   {a[f[late]][k].mean():+8.2f}                    {a[~f[late]][b0].mean():+8.2f} (n {int((~f[late]).sum())})'
    L.append(f'{k:38s} ' + ' '.join(f'{x:+9.2f}' for x in vals) + f'   {t:+6.2f}  {"PASS" if ok else "FAIL"}' + extra)
open(f'{OUT}/m10_pullback_entry.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
