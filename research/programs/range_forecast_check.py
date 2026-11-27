#!/usr/bin/env python3
"""range_forecast_check.py — addendum of research/preregistered/2026-11-11_implied_vol_forecast.md. Read-only.
The /flags range forecast: log(RTH range / open) on its HAR terms + log VIX9D (prior close), against HAR alone and against ATR14."""
import sys, numpy as np, pandas as pd
DB = '/media/theone/381C48C51C48803C/databento_20261110'; IV = sys.argv[1]
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/range_forecast_check.txt'
L = [__doc__.strip().splitlines()[0], '']
c = pd.read_csv(f'{DB}/cache_filled/NQ.csv', header=None, usecols=[0, 1, 2, 3], names=['t', 'o', 'h', 'l'])
c['day'] = pd.to_datetime(c.t // 86400, unit='D'); c['m'] = (c.t % 86400) // 60; c = c[(c.m >= 570) & (c.m <= 959)]; g = c.groupby('day')
s = pd.DataFrame({'o': g.o.first(), 'rng': g.h.max() - g.l.min(), 'n': g.size()}); s = s[(s.n >= 350) & (s.rng > 0)]
y = np.log(s.rng / s.o)
d = pd.DataFrame({'y': y, 'h1': y.shift(1), 'h5': y.rolling(5).mean().shift(1), 'h22': y.rolling(22).mean().shift(1),
                  'atr': np.log(s.rng.rolling(14).mean().shift(1) / s.o), 'o': s.o, 'rng': s.rng})
v = pd.read_csv(f'{IV}/VIX9D_History.csv'); v['day'] = pd.to_datetime(v.DATE, format='%m/%d/%Y'); iv = np.log(v.set_index('day').CLOSE.astype(float))
d['v9'] = iv.reindex(d.index.union(iv.index)).ffill(limit=3).shift(1).reindex(d.index)
d = d.dropna(); d = d[d.index >= '2011-02-01']
B = ['h1', 'h5', 'h22']; F = B + ['v9']
def ols(x, cols):
    X = np.column_stack([np.ones(len(x))] + [x[k].values for k in cols]); b, *_ = np.linalg.lstsq(X, x.y.values, rcond=None); return b
def pr(x, cols, b): return np.column_stack([np.ones(len(x))] + [x[k].values for k in cols]) @ b
def nw_t(x, lags=5):
    x = np.asarray(x, float); n = len(x); u = x - x.mean(); vv = u @ u / n
    for k in range(1, lags + 1): vv += 2 * (1 - k / (lags + 1)) * (u[k:] @ u[:-k]) / n
    return x.mean() / np.sqrt(vv / n)
P0, P1, IN50, IN80, rows = [], [], [], [], []
for yr in range(2019, 2027):
    tr = d[d.index.year < yr]; te = d[d.index.year == yr]
    if len(te) == 0: continue
    b0 = ols(tr, B); b1 = ols(tr, F); res = tr.y.values - pr(tr, F, b1); q = np.percentile(res, [10, 25, 75, 90])
    p0 = pr(te, B, b0); p1 = pr(te, F, b1); e = te.y.values - p1
    P0.append(p0); P1.append(p1); IN50.append((e >= q[1]) & (e <= q[2])); IN80.append((e >= q[0]) & (e <= q[3])); rows.append(te)
te = pd.concat(rows); p0 = np.concatenate(P0); p1 = np.concatenate(P1); in50 = np.concatenate(IN50); in80 = np.concatenate(IN80)
yt = te.y.values; a = te.atr.values; sst = ((yt - yt.mean()) ** 2).sum()
r2 = lambda p: 1 - ((yt - p) ** 2).sum() / sst
mae = lambda p: np.abs(np.exp(p) * te.o.values - te.rng.values).mean()
L.append(f'judge 2019-01 → 2026-11, {len(te)} sessions, yearly refit; mean range {te.rng.mean():.0f} pts')
L.append(f'  ATR14 yardstick        : R² {r2(a):.3f} | mean absolute error {mae(a):6.1f} pts | median forecast/actual {np.median(np.exp(a - yt)):.2f}')
L.append(f'  HAR on range           : R² {r2(p0):.3f} | mean absolute error {mae(p0):6.1f} pts | median forecast/actual {np.median(np.exp(p0 - yt)):.2f}')
L.append(f'  HAR on range + VIX9D   : R² {r2(p1):.3f} | mean absolute error {mae(p1):6.1f} pts | median forecast/actual {np.median(np.exp(p1 - yt)):.2f}')
da = np.abs(np.exp(a) * te.o.values - te.rng.values) - np.abs(np.exp(p1) * te.o.values - te.rng.values)
dh = np.abs(np.exp(p0) * te.o.values - te.rng.values) - np.abs(np.exp(p1) * te.o.values - te.rng.values)
L.append(f'  error saved vs ATR14: {da.mean():+.1f} pts per session (t {nw_t(da):+.2f}) | vs HAR alone: {dh.mean():+.1f} pts (t {nw_t(dh):+.2f})')
L.append(f'  bands: 25-75 % band holds {100 * in50.mean():.0f}% of sessions (target 50) | 10-90 % band holds {100 * in80.mean():.0f}% (target 80)')
for nm, m in (('2019-22', te.index.year <= 2022), ('2023-26', te.index.year >= 2023), ('2025-26', te.index.year >= 2025)):
    L.append(f'  {nm}: error saved vs ATR14 {da[m].mean():+.1f} pts (t {nw_t(da[m]):+.2f}); 50 % band holds {100 * in50[m].mean():.0f}%, 80 % band {100 * in80[m].mean():.0f}%')
bf = ols(d, F); res = d.y.values - pr(d, F, bf); q = np.percentile(res, [10, 25, 75, 90])
L.append(f'  full-sample fit (for reference): const {bf[0]:+.4f} h1 {bf[1]:+.4f} h5 {bf[2]:+.4f} h22 {bf[3]:+.4f} log VIX9D {bf[4]:+.4f} | residual quantiles 10/25/75/90: {q[0]:+.3f} {q[1]:+.3f} {q[2]:+.3f} {q[3]:+.3f}')
ok = nw_t(da) >= 2.5 and da.mean() > 0 and abs(100 * in50.mean() - 50) <= 5 and abs(100 * in80.mean() - 80) <= 5
L.append(f'VERDICT: {"SHOW IT on /flags" if ok else "do NOT show it"}')
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
