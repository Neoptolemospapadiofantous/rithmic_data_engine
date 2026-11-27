#!/usr/bin/env python3
"""implied_vol_forecast.py — research/preregistered/2026-11-11_implied_vol_forecast.md. Read-only.
Does an implied-volatility index (VXN, VIX9D, VIX1D; prior close) improve the HAR forecast of NQ's day-session realised volatility?"""
import sys, numpy as np, pandas as pd
DB = '/media/theone/381C48C51C48803C/databento_20261110'; IV = sys.argv[1]
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/implied_vol_forecast.txt'
L = [__doc__.strip().splitlines()[0], '']
c = pd.read_csv(f'{DB}/cache_filled/NQ.csv', header=None, usecols=[0, 4], names=['t', 'c'])
c['day'] = pd.to_datetime(c.t // 86400, unit='D'); c['m'] = (c.t % 86400) // 60; c = c[(c.m >= 570) & (c.m <= 959)]
c['r2'] = np.log(c.c).groupby(c.day).diff() ** 2; g = c.groupby('day'); rv = np.sqrt(g.r2.sum())[g.size() >= 350]
y = np.log(rv[rv > 0]); d = pd.DataFrame({'y': y, 'h1': y.shift(1), 'h5': y.rolling(5).mean().shift(1), 'h22': y.rolling(22).mean().shift(1)})
for nm in ('VXN', 'VIX9D', 'VIX1D'):
    v = pd.read_csv(f'{IV}/{nm}_History.csv'); v['day'] = pd.to_datetime(v.DATE, format='%m/%d/%Y'); s = np.log(v.set_index('day').CLOSE.astype(float))
    d[nm] = s.reindex(d.index.union(s.index)).ffill(limit=3).shift(1).reindex(d.index)     # prior calendar-available close
    # shift(1) on the union index = the last index close strictly before day d
B = ['h1', 'h5', 'h22']
def ols(x, cols):
    X = np.column_stack([np.ones(len(x))] + [x[k].values for k in cols]); b, *_ = np.linalg.lstsq(X, x.y.values, rcond=None); e = x.y.values - X @ b
    return b, b / np.sqrt(np.diag(np.linalg.inv(X.T @ X) * (e @ e) / (len(x) - X.shape[1])))
def pr(x, cols, b): return np.column_stack([np.ones(len(x))] + [x[k].values for k in cols]) @ b
def nw_t(x, lags=5):
    x = np.asarray(x, float); n = len(x); u = x - x.mean(); v = u @ u / n
    for k in range(1, lags + 1): v += 2 * (1 - k / (lags + 1)) * (u[k:] @ u[:-k]) / n
    return x.mean() / np.sqrt(v / n)
def test(label, extra, f0, f1, j0, j1):
    x = d.dropna(subset=B + extra + ['y']); fit = x[(x.index >= f0) & (x.index <= f1)]; jd = x[(x.index >= j0) & (x.index <= j1)]
    b0, _ = ols(fit, B); b1, t1 = ols(fit, B + extra); b2, t2 = ols(jd, B + extra)
    e0 = jd.y.values - pr(jd, B, b0); e1 = jd.y.values - pr(jd, B + extra, b1); sst = ((jd.y.values - fit.y.mean()) ** 2).sum()
    r0, r1, tt = 1 - (e0 ** 2).sum() / sst, 1 - (e1 ** 2).sum() / sst, nw_t(e0 ** 2 - e1 ** 2)
    E0, E1 = [], []
    for yr in range(pd.Timestamp(j0).year, pd.Timestamp(j1).year + 1):
        tr = x[(x.index >= f0) & (x.index.year < yr)]; te = jd[jd.index.year == yr]
        if len(te) == 0 or len(tr) < 200: continue
        a0, _ = ols(tr, B); a1, _ = ols(tr, B + extra); E0.append(te.y.values - pr(te, B, a0)); E1.append(te.y.values - pr(te, B + extra, a1))
    xr = ''
    if E0:
        E0 = np.concatenate(E0); E1 = np.concatenate(E1); xr = f' | yearly refit gain {(E0 ** 2).sum() / sst - (E1 ** 2).sum() / sst:+.4f} (t {nw_t(E0 ** 2 - E1 ** 2):+.2f})'
    sign_ok = all(b1[4 + i] > 0 and b2[4 + i] > 0 for i in range(len(extra))) if len(extra) == 1 else (b1[4:] > 0).any()
    ok = (r1 - r0) >= 0.01 and tt >= 2.5 and sign_ok
    L.append(f'{label:16s} fit {len(fit)} / judge {len(jd)} sessions | coefficients fit ' + ', '.join(f'{k} {b1[4 + i]:+.3f} (t {t1[4 + i]:+.1f})' for i, k in enumerate(extra)) + ' ; judge refit ' + ', '.join(f'{k} {b2[4 + i]:+.3f} (t {t2[4 + i]:+.1f})' for i, k in enumerate(extra))
             + f' | out-of-sample R² HAR {r0:.4f} → {r1:.4f} (gain {r1 - r0:+.4f}, t {tt:+.2f}){xr} → {"PASS" if ok else "FAIL"}')
    return ok
res = [test('HAR + VXN', ['VXN'], '2011-02-01', '2018-12-31', '2019-01-01', '2026-11-30'),
       test('HAR + VIX9D', ['VIX9D'], '2011-02-01', '2018-12-31', '2019-01-01', '2026-11-30'),
       test('HAR + VXN+VIX9D', ['VXN', 'VIX9D'], '2011-02-01', '2018-12-31', '2019-01-01', '2026-11-30'),
       test('HAR + VIX1D', ['VIX1D'], '2022-06-01', '2024-06-30', '2024-07-01', '2026-11-30')]
L.append(''); L.append(f'VERDICT (pre-registered): {sum(res)}/4 models pass — ' + ('a better range forecast exists (not a trading rule)' if any(res) else 'HAR stays the forecast'))
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
