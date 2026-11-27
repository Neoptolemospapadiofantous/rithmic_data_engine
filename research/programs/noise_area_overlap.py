#!/usr/bin/env python3
"""noise_area_overlap.py — research/preregistered/2026-11-11_noise_area_overlap.md. Read-only.
Noise Area daily P&L (NQ, points) against the book's cascade, flags and weak-day legs."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
_ad = open(f'{ROOT}/research/programs/account_distributions.py').read().split('# ── per-trade rebuild')[0]
exec(_ad)                                                   # D (build), idx, n, OUT …
_na = open(f'{ROOT}/research/programs/noise_area_momentum.py').read().split("RES = {}")[0]
exec(_na.split('import numpy as np, pandas as pd')[1].replace("OUT = ", "OUT_NA = "))
L[:] = [__doc__.strip().splitlines()[0], '']
R = run('NQ'); T = R['T']; C = R['C']; days = pd.to_datetime(R['days']).strftime('%Y%m%d').astype(int).values
e = C[T.j.values, T.ei.values]; x = C[T.j.values, T.xi.values]; pts = T.side.values * (x - e) - 0.25
na = pd.Series(0.0, index=days); np.add.at(na.values, T.j.values, pts)
K = pd.Series(np.where(np.array(D.Kn) > 0, np.array(D.Kg, float) - 0.25, 0.0), index=idx)
W = pd.Series(np.where(np.array(D.Wn) > 0, np.array(D.Wg, float) - 0.25, 0.0), index=idx)
F = (D.F.assign(p=D.F.pts - 0.25).groupby('date').p.sum()).reindex(idx).fillna(0.0)
X = pd.DataFrame({'NA': na.reindex(idx), 'K': K, 'F': F, 'W': W}).dropna(); X['yr'] = X.index // 10000
def nw(y, Xm, lags=5):
    Xm = np.column_stack([np.ones(len(y))] + Xm); b, *_ = np.linalg.lstsq(Xm, y, rcond=None); u = y - Xm @ b; n_ = len(y)
    S = (Xm * u[:, None]).T @ (Xm * u[:, None])
    for k in range(1, lags + 1):
        G = (Xm[k:] * u[k:, None]).T @ (Xm[:-k] * u[:-k, None]); S += (1 - k / (lags + 1)) * (G + G.T)
    Vi = np.linalg.inv(Xm.T @ Xm); V = Vi @ S @ Vi; return b, b / np.sqrt(np.diag(V))
def t_(x): return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
ER = (('2010-19', 2010, 2019), ('2020-26', 2020, 2026), ('2010-26', 2010, 2026))
L.append(f'sessions {len(X)}; per session, points per 1 NQ: NA {X.NA.mean():+.2f}, cascade {X.K.mean():+.2f}, flags {X.F.mean():+.2f}, weak-day {X.W.mean():+.2f}')
res = {}
for nm, a, b in ER:
    x_ = X[(X.yr >= a) & (X.yr <= b)]; kf = x_.K + x_.F
    bb, tt = nw(x_.NA.values, [x_.K.values, x_.F.values])
    none = x_[(x_.K == 0) & (x_.F == 0)]; some = x_[(x_.K != 0) | (x_.F != 0)]
    bk = x_.K + x_.F + x_.W; bk2 = bk + x_.NA
    res[nm] = (bb[0], tt[0], none.NA.mean())
    L.append(f'== {nm} ({len(x_)} sessions)')
    L.append(f'   1 correlation of NA with: cascade {x_.NA.corr(x_.K):+.2f}, flags {x_.NA.corr(x_.F):+.2f}, weak-day {x_.NA.corr(x_.W):+.2f}, cascade + flags {x_.NA.corr(kf):+.2f}')
    L.append(f'   2 NA = a + b·cascade + c·flags: a {bb[0]:+.2f} pts/session (t {tt[0]:+.2f}), b {bb[1]:+.2f} (t {tt[1]:+.1f}), c {bb[2]:+.2f} (t {tt[2]:+.1f}); NA alone {x_.NA.mean():+.2f} (t {t_(x_.NA):+.2f})')
    L.append(f'   3 NA when neither cascade nor flags traded: {len(none)} sessions {none.NA.mean():+.2f} (t {t_(none.NA):+.2f}) | when one did: {len(some)} sessions {some.NA.mean():+.2f} (t {t_(some.NA):+.2f})')
    L.append(f'   4 book K+F+W: {bk.mean():+.2f} pts/session (t {t_(bk):+.2f}), worst 252 sessions {bk.rolling(252).sum().min():+.0f} | with NA: {bk2.mean():+.2f} (t {t_(bk2):+.2f}), worst 252 sessions {bk2.rolling(252).sum().min():+.0f}')
ok = res['2010-19'][0] > 0 and res['2020-26'][0] > 0 and res['2010-26'][1] >= 2.5 and res['2010-19'][2] > 0 and res['2020-26'][2] > 0
L.append('')
L.append(f'VERDICT (pre-registered): {"ADDS SOMETHING — paper candidate, needs its own account-level test" if ok else "the same bet — nothing to add"}'
         f' (intercept {res["2010-19"][0]:+.2f} / {res["2020-26"][0]:+.2f} pts per session, t over 2010-26 {res["2010-26"][1]:+.2f}; on no-trade sessions {res["2010-19"][2]:+.2f} / {res["2020-26"][2]:+.2f})')
open(f'{ROOT}/research/programs/out/noise_area_overlap.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
