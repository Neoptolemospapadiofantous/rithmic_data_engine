#!/usr/bin/env python3
"""quant_r3_pairs.py — round 3 T2: NQ/ES spread with a Kalman hedge ratio (and a 20-day rolling-OLS baseline). 5m RTH bars,
|z| ≥ 2 entry, exit at z crossing 0 or 15:55, one position at a time, NQ 1 contract vs β-weighted ES (fractional), $5 a contract.
δ / Ve chosen on 2010-14 only. Read-only. Output out/quant_r3_pairs.txt."""
import math, sys, numpy as np, pandas as pd
from numba import njit
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
sys.path.insert(0, f'{ROOT}/research/programs'); from bias_features import load
NQ = load('NQ'); ES = load('ES')
common = np.intersect1d(NQ['dates'], ES['dates']); ni = np.searchsorted(NQ['dates'], common); ei = np.searchsorted(ES['dates'], common)
bars = np.arange(4, 385, 5)                       # 5m closes 09:34 … 15:54
PN = NQ['M']['c'][ni][:, bars]; PE = ES['M']['c'][ei][:, bars]; dates = common; yr = dates // 10000; nd, nb = PN.shape
Y_ = np.log(PN); X_ = np.log(PE) - 8.0          # centred for conditioning (β unchanged)

@njit(cache=True)
def kalman_z(y, x, delta, ve):
    nd, nb = y.shape; z = np.full((nd, nb), np.nan); beta = np.full((nd, nb), np.nan)
    th0 = 0.0; th1 = 1.0; P00 = 1.0; P01 = 0.0; P11 = 1.0; q = delta / (1 - delta)
    for d in range(nd):
        for b in range(nb):
            P00 += q; P11 += q
            if not (np.isfinite(y[d, b]) and np.isfinite(x[d, b])): continue
            yh = th0 + th1 * x[d, b]; e = y[d, b] - yh
            S = P00 + 2 * x[d, b] * P01 + x[d, b] * x[d, b] * P11 + ve
            z[d, b] = e / math.sqrt(S); beta[d, b] = th1
            K0 = (P00 + P01 * x[d, b]) / S; K1 = (P01 + P11 * x[d, b]) / S
            th0 += K0 * e; th1 += K1 * e
            a = P00 + P01 * x[d, b]; bb = P01 + P11 * x[d, b]
            P00 -= K0 * a; P01 -= K0 * bb; P11 -= K1 * bb
    return z, beta

@njit(cache=True)
def trade(z, beta, pn, pe, ent, cost):
    nd, nb = z.shape; pnl = np.zeros(nd); ntr = np.zeros(nd)
    for d in range(nd):
        pos = 0; q = 0.0; en = 0.0; ee = 0.0
        for b in range(nb):
            if np.isnan(z[d, b]): continue
            if pos == 0:
                if b < nb - 1 and abs(z[d, b]) >= ent:
                    pos = -1 if z[d, b] > 0 else 1; q = beta[d, b] * 20 * pn[d, b] / (50 * pe[d, b]); en = pn[d, b]; ee = pe[d, b]
            else:
                if (pos == -1 and z[d, b] <= 0) or (pos == 1 and z[d, b] >= 0) or b == nb - 1:
                    pnl[d] += pos * (pn[d, b] - en) * 20 - pos * q * (pe[d, b] - ee) * 50 - cost * (1 + q); ntr[d] += 1; pos = 0
    return pnl, ntr

def stats(p, n, m):
    x = p[m]; t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if x.std() > 0 else 0
    return f'$/day {x.mean():7.1f}  trades/day {n[m].mean():4.2f}  $/trade {x.sum() / max(n[m].sum(), 1):7.1f}  t {t:5.2f}'
L = [__doc__.strip().splitlines()[0], '']
tr = yr < 2015; best = None
L.append('grid on 2010-14 (choose by t):')
for delta in (1e-12, 1e-11, 1e-10, 1e-9, 1e-8, 1e-7):
    for ve in (1e-7, 1e-6, 1e-5):
        z, be = kalman_z(Y_, X_, delta, ve); p, n = trade(z, be, PN, PE, 2.0, 5.0)
        x = p[tr]; t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))
        L.append(f'  δ={delta:g} Ve={ve:g}: {stats(p, n, tr)}')
        if best is None or t > best[0]: best = (t, delta, ve)
_, delta, ve = best; z, be = kalman_z(Y_, X_, delta, ve)
L += ['', f'chosen δ={delta:g} Ve={ve:g}; median β {np.nanmedian(be):.3f}']
for ent in (2.0, 2.5, 3.0):
    p, n = trade(z, be, PN, PE, ent, 5.0); pg, _ = trade(z, be, PN, PE, ent, 0.0)
    L.append(f' Kalman |z|≥{ent}:')
    for a, b in ((2010, 2014), (2015, 2019), (2020, 2026), (2015, 2026)):
        m = (yr >= a) & (yr <= b); L.append(f'   {a}-{b % 100:02d}  net {stats(p, n, m)}   | gross $/day {pg[m].mean():6.1f}')
# rolling OLS baseline: α, β, residual σ from the previous 20 sessions' 5m log prices
zo = np.full((nd, nb), np.nan); bo = np.full((nd, nb), np.nan)
for d in range(20, nd):
    xs = X_[d - 20:d].ravel(); ys = Y_[d - 20:d].ravel(); A = np.vstack([np.ones_like(xs), xs]).T
    (a0, b1), *_ = np.linalg.lstsq(A, ys, rcond=None); sd = np.std(ys - a0 - b1 * xs)
    zo[d] = (Y_[d] - a0 - b1 * X_[d]) / sd; bo[d] = b1
p, n = trade(zo, bo, PN, PE, 2.0, 5.0); pg, _ = trade(zo, bo, PN, PE, 2.0, 0.0)
L.append(' BASELINE rolling-OLS 20d |z|≥2:')
for a, b in ((2010, 2014), (2015, 2019), (2020, 2026), (2015, 2026)):
    m = (yr >= a) & (yr <= b); L.append(f'   {a}-{b % 100:02d}  net {stats(p, n, m)}   | gross $/day {pg[m].mean():6.1f}')
open(f'{OUT}/quant_r3_pairs.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
