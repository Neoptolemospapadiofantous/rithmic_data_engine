#!/usr/bin/env python3
"""flag_fast_ema.py — 2026-11-19, research/preregistered/2026-11-19_flag_fast_ema.md. Read-only. Output out/flag_fast_ema.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
B['e9'] = B.c.ewm(span=9, adjust=False).mean(); B['e20'] = B.c.ewm(span=20, adjust=False).mean()
dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute
T = B.t.values; H = B.h.values; Lo = B.l.values; C = B.c.values; E9 = B.e9.values; E20 = B.e20.values; M = B.m.values; D = B.d.values
F = pd.read_csv(f'{OUT}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
COST = 0.25; rows = []; miss = 0
def sim(i0, d, entry, stop, tgt, mode):
    """from bar i0 (the entry minute): stop first, then target, then the EMA close exit; flat at the 15:54 close. Returns pts."""
    R = abs(entry - stop); armed = mode != 'x3'; ema = E20 if mode == 'x2' else E9; day = D[i0]; i = i0
    while i < len(T) and D[i] == day and M[i] < 955:
        lo, hi = (Lo[i], H[i]) if d > 0 else (-H[i], -Lo[i])
        if lo <= d * stop: return d * (stop - entry)
        if hi >= d * tgt: return d * (tgt - entry)
        if not armed and hi >= d * entry + R: armed = True
        if mode != 'x0' and armed and d * (C[i] - ema[i]) < 0: return d * (C[i] - entry)
        if M[i] >= 954: break
        i += 1
    j = min(i, len(T) - 1)
    if D[j] != day: j -= 1
    return d * (C[j] - entry)
for r in F.itertuples():
    em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]); t = pd.Timestamp(str(r.date)).value // 10**9 + em * 60
    i = int(np.searchsorted(T, t))
    if i >= len(T) or T[i] != t or i < 30 or T[i - 1] != t - 60: miss += 1; continue
    d = 1 if r.side == 'LONG' else -1; R = abs(r.entry - r.stop); p = i - 1
    if R <= 0: continue
    touch = any(Lo[k] <= E9[k] <= H[k] for k in range(p - 4, p + 1))
    dist = d * (C[p] - E9[p]) / R
    x = {m: (sim(i, d, r.entry, r.stop, r.tgt, m) - COST) / R for m in ('x0', 'x1', 'x2', 'x3')}
    rows.append(dict(d=r.date, R=(r.pts - COST) / R, e1=d * (C[p] - E9[p]) <= 0, e2=d * (E9[p] - E9[p - 3]) <= 0, e3=d * (E9[p] - E20[p]) <= 0,
                     e4=dist > 1, e5=not touch, dist=dist, **x))
X = pd.DataFrame(rows)
P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
per = lambda p: (X.d >= P[p][0]) & (X.d <= P[p][1])
L = [__doc__.strip().splitlines()[0], f'{len(X)} of {len(F)} trades matched to bars ({miss} not in the bar cache); net R per trade at {COST} pt cost', '']
L.append('FILTERS (skip = the trades the rule would not take)')
for k, name in (('e1', 'E1 wrong side of EMA 9'), ('e2', 'E2 EMA 9 slope against'), ('e3', 'E3 EMA 9 not beyond EMA 20'), ('e4', 'E4 stretched > 1 R past EMA 9'), ('e5', 'E5 no touch of EMA 9 in 5 bars')):
    ok = True; parts = []
    for p in P:
        a = X[per(p)]; sk = a[a[k]]; kp = a[~a[k]]
        parts.append(f'{p}: all {len(a)} {a.R.mean():+.3f} (tot {a.R.sum():+.0f}) | skipped {len(sk)} {sk.R.mean():+.3f} | kept {len(kp)} {kp.R.mean():+.3f} (tot {kp.R.sum():+.0f})')
        if p != '2025-26': ok &= bool(len(sk) and len(kp) and sk.R.mean() < 0 and kp.R.mean() > a.R.mean())
        else: ok &= bool(len(kp) and kp.R.mean() >= a.R.mean())
        if p == '2020-26': ok &= bool(kp.R.sum() >= 0.9 * a.R.sum())
    L.append(f'{name}: {"PASS" if ok else "FAIL"}'); L += ['    ' + x for x in parts]
L += ['', 'EXITS (same entries; re-simulated on 1m bars)']
L.append('    check — replay pts vs X0 re-simulation, net R/trade: ' + ' · '.join(f'{p} {X[per(p)].R.mean():+.3f} vs {X[per(p)].x0.mean():+.3f}' for p in P) + f' · correlation {X.R.corr(X.x0):.3f}')
for k, name in (('x0', 'X0 base stop / target'), ('x1', 'X1 exit on close across EMA 9'), ('x2', 'X2 exit on close across EMA 20'), ('x3', 'X3 EMA 9 exit after +1 R')):
    parts = []; ok = True
    for p in P:
        a = X[per(p)]; w = a[a[k] > 0]
        parts.append(f'{p}: {a[k].mean():+.3f} R/trade (tot {a[k].sum():+.0f}), win {100 * (a[k] > 0).mean():.0f} %, median winner {w[k].median():+.2f} R, ≥ 3 R {100 * (a[k] >= 3).mean():.0f} %')
        if p != '2025-26': ok &= bool(a[k].mean() > a.x0.mean())
        else: ok &= bool(a[k].mean() >= a.x0.mean())
        if p == '2020-26': ok &= bool(a[k].sum() >= a.x0.sum())
    L.append(f'{name}' + ('' if k == 'x0' else f': {"PASS" if ok else "FAIL"}')); L += ['    ' + x for x in parts]
L += ['', 'description — net R/trade by distance of the last close from EMA 9, in R, on the trade\'s side (2010-19 / 2020-26):']
for lo_, hi_ in ((-np.inf, 0), (0, 0.25), (0.25, 0.5), (0.5, 1), (1, np.inf)):
    b = (X.dist > lo_) & (X.dist <= hi_)
    L.append(f'  {lo_:>5} … {hi_:<4} R: ' + ' / '.join(f'{X[b & per(p)].R.mean():+.3f} (n {int((b & per(p)).sum())})' for p in ('2010-19', '2020-26')))
open(f'{OUT}/flag_fast_ema.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
