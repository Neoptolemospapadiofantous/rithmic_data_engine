#!/usr/bin/env python3
"""volume_patterns_hand.py — 2026-11-19, research/preregistered/2026-11-19_volume_patterns_hand.md. Read-only. Output out/volume_patterns_hand.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5, 6], names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'])
dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute - 570; B['wd'] = dt.dt.weekday
Call = B.c.values; B['bv'] = B.bv.fillna(0)
R_ = B[(B.m >= 0) & (B.m < 390) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]
N = len(days); idx = {k: n for n, (k, _) in enumerate(days)}
V = np.zeros((N, 390)); BV = np.zeros((N, 390)); UP = np.zeros((N, 390))        # per minute: volume, aggressor buys, sign of the minute's close-to-close move
for n, (k, g) in enumerate(days):
    m = g.m.values; V[n, m] = g.v.values; BV[n, m] = g.bv.values; UP[n, m] = np.sign(g.c.values - g.o.values)
CUM = np.cumsum(V, 1)
def feats(n, p, d):
    """p = minute index (from 09:30) of the last closed minute before entry; d = trade side"""
    if n < 20 or p < 9: return None
    base = CUM[n - 20:n, p].mean(); rvol = CUM[n, p] / base if base > 0 else np.nan
    last3 = V[n, p - 2:p + 1].mean(); prev6 = V[n, p - 8:p - 2].mean()
    pre20 = V[n, max(0, p - 22):p - 2].mean(); climax = pre20 > 0 and V[n, p - 2:p + 1].max() >= 2.5 * pre20
    a = max(0, p - 14); w = V[n, a:p + 1]; u = UP[n, a:p + 1]; dirv = w[u != 0].sum(); withv = w[u == d].sum()
    bv = BV[n, a:p + 1].sum(); tot = w.sum(); agg = (bv / tot if d > 0 else 1 - bv / tot) if (bv > 0 and tot > 0) else np.nan
    return dict(rvol=rvol, v1=rvol < 0.8, v2=rvol > 1.3, v3=bool(prev6 > 0 and last3 >= prev6), v4=bool(climax), v5=bool(dirv > 0 and withv / dirv < 0.5), agg=agg, v6=(agg < 0.5) if not np.isnan(agg) else np.nan)
F = pd.read_csv(f'{OUT}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']; fr = []
for r in F.itertuples():
    n = idx.get(r.date); R = abs(r.entry - r.stop); em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]) - 570
    if n is None or R <= 0: continue
    f = feats(n, em - 1, 1 if r.side == 'LONG' else -1)
    if f: fr.append(dict(d=r.date, R=(r.pts - COST) / R, **f))
FL = pd.DataFrame(fr)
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
mr = []
for n in range(20, N):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv')
    if m[0] != 0 or 29 not in m or 30 not in m: continue
    i59 = int(np.where(m == 29)[0][0]); i10 = int(np.where(m == 30)[0][0]); G = g.index[0] + i59
    seg = Call[G - 45:G + 1]; mv = seg[-1] - seg[0]; path = np.abs(np.diff(seg)).sum(); d = int(np.sign(mv))
    tp = (h + l + c) / 3; cv = np.maximum(np.cumsum(v), 1); vw = np.cumsum(tp * v) / cv
    if d == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw[i59]) * d <= 0 or (c[i59] - o[0]) * d <= 0: continue
    R = 0.15 * float(np.mean(rng[n - 14:n])); f = feats(n, 29, d)
    if f: mr.append(dict(d=day, R=(unit(i10, o[i10], d, R, m, h, l, c) - COST) / R, **f))
M = pd.DataFrame(mr)
RULES = (('v1', 'V1 quiet day (RVOL < 0.8)'), ('v2', 'V2 busy day (RVOL > 1.3)'), ('v3', 'V3 volume not drying up'), ('v4', 'V4 climax bar'), ('v5', 'V5 volume against (proxy)'), ('v6', 'V6 aggressors against (2023-03 →)'))
L = [__doc__.strip().splitlines()[0], f'flags {len(FL)} trades · 10:00 momentum {len(M)} signal days · net R at {COST} pt · skip = the trades the rule would not take', '']
for tname, T in (('FLAGS', FL), ('10:00 MOMENTUM', M)):
    L.append(tname)
    for k, name in RULES:
        PP = {'2023-24': (20230301, 20241231), '2025-26': (20250101, 20261231)} if k == 'v6' else {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
        X = T[T[k].notna()] if k == 'v6' else T; sk_all = X[k].astype(bool); ok = True; parts = []; judged = list(PP)[:2]
        for p, (lo, hi) in PP.items():
            s = (X.d >= lo) & (X.d <= hi); a = X[s]; sk = a[sk_all[s]]; kp = a[~sk_all[s]]
            parts.append(f'{p}: all {len(a)} {a.R.mean():+.3f} (tot {a.R.sum():+.0f}) | skipped {len(sk)} {sk.R.mean():+.3f} | kept {len(kp)} {kp.R.mean():+.3f} (tot {kp.R.sum():+.0f})')
            if p in judged: ok &= bool(len(sk) and len(kp) and sk.R.mean() < 0 and kp.R.mean() > a.R.mean())
            if p == '2025-26': ok &= bool(len(kp) and kp.R.mean() >= a.R.mean())
            if p == judged[1]: ok &= bool(kp.R.sum() >= 0.9 * a.R.sum())
        L.append(f'  {name}: {"PASS" if ok else "FAIL"}'); L += ['      ' + x for x in parts]
    L.append('  description — net R by RVOL fifth (cuts on all years), 2010-19 / 2020-26:')
    q = T.rvol.quantile([0.2, 0.4, 0.6, 0.8]).values; edges = [-np.inf, *q, np.inf]
    for i in range(5):
        b = (T.rvol > edges[i]) & (T.rvol <= edges[i + 1])
        L.append(f'      RVOL {edges[i]:5.2f} … {edges[i + 1]:5.2f}: ' + ' / '.join(f'{T[b & (T.d >= lo) & (T.d <= hi)].R.mean():+.3f} (n {int((b & (T.d >= lo) & (T.d <= hi)).sum())})' for lo, hi in ((20100101, 20191231), (20200101, 20261231))))
    L.append('')
open(f'{OUT}/volume_patterns_hand.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
