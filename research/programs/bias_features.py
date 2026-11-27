"""bias_features.py — shared inputs for bias_target.py / orb_target.py (2026-11-09). load(sym) builds per-day RTH minute matrices
(09:30-15:59, offset k = minute - 570); features(NQ, ES, day, k) gives the 15 bias/target inputs known at offset k (bars < k only) plus
labels for the given horizons. Arrays day/k are paired row by row, so any decision minute works (grid or a trade's entry minute)."""
import numpy as np, pandas as pd
from numba import njit
ROOT = '/home/theone/Desktop/rithmic_engine'
NM = 390
FEATS = ['mv_open', 'mv15', 'mv60', 'vwap_d', 'vwap_sl', 'gap', 'eff', 'pos', 'pdh', 'pdl', 'onh', 'onl', 'tod', 'volr', 'es_rel']

def load(sym):
    A = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    dt = pd.to_datetime(A.t, unit='s'); A['date'] = dt.dt.strftime('%Y%m%d').astype(int); A['m'] = dt.dt.hour * 60 + dt.dt.minute
    # overnight high / low: session = t + 6 h (18:00 → next calendar day), bars outside RTH
    sd = (dt + pd.Timedelta(hours=6)).dt.strftime('%Y%m%d').astype(int)
    on = A[(A.m < 570) | (A.m >= 1080)].assign(sd=sd)
    onh = on.groupby('sd').h.max(); onl = on.groupby('sd').l.min()
    R = A[(A.m >= 570) & (A.m < 960)]
    dates = np.array(sorted(R.date.unique())); di = np.searchsorted(dates, R.date.values); mi = R.m.values - 570
    M = {k: np.full((len(dates), NM), np.nan) for k in 'ohlcv'}
    for k in 'ohlcv': M[k][di, mi] = R[k].values
    cnt = (~np.isnan(M['c'])).sum(1)
    c = pd.DataFrame(M['c']).ffill(axis=1).values
    for k in 'ohl': M[k] = np.where(np.isnan(M[k]), c, M[k])
    M['c'] = c; M['v'] = np.nan_to_num(M['v'])
    ok = (cnt >= 300) & ~np.isnan(M['o'][:, 0])
    for k in 'ohlcv': M[k] = M[k][ok]
    dates = dates[ok]
    hi = M['h'].max(1); lo = M['l'].min(1); cl = M['c'][:, -1]
    prevc = np.r_[np.nan, cl[:-1]]
    tr = np.maximum(hi, np.nan_to_num(prevc, nan=-1e18)) - np.minimum(lo, np.nan_to_num(prevc, nan=1e18))
    atr = pd.Series(tr).rolling(14).mean().shift(1).values
    tp = (M['h'] + M['l'] + M['c']) / 3; cv = np.cumsum(M['v'], 1)
    vwap = np.where(cv > 0, np.cumsum(tp * M['v'], 1) / np.maximum(cv, 1e-9), M['c'])
    avgcv = pd.DataFrame(cv).rolling(20).mean().shift(1).values
    return dict(dates=dates, M=M, prevc=prevc, pdh=np.r_[np.nan, hi[:-1]], pdl=np.r_[np.nan, lo[:-1]], atr=atr, vwap=vwap, cv=cv, avgcv=avgcv,
                onh=pd.Series(dates).map(onh).values, onl=pd.Series(dates).map(onl).values,
                hmax=np.maximum.accumulate(M['h'], 1), lmin=np.minimum.accumulate(M['l'], 1))

@njit(cache=True)
def _window(h, l, day, a, b):
    n = len(day); up = np.empty(n); dn = np.empty(n)
    for r in range(n):
        up[r] = h[day[r], a[r]:b[r] + 1].max(); dn[r] = l[day[r], a[r]:b[r] + 1].min()
    return up, dn

def features(NQ, ES, day, k, horizons=()):
    """day, k: int arrays (paired). horizons: iterable of (name, minutes or None = to 15:55). Rows with missing inputs keep NaN."""
    M = NQ['M']; o, h, l, c = M['o'], M['h'], M['l'], M['c']; A = NQ['atr'][day]
    day = np.asarray(day, dtype=np.int64); k = np.asarray(k, dtype=np.int64)
    P = c[day, k - 1]; o0 = o[day, 0]
    hk = NQ['hmax'][day, k - 1]; lk = NQ['lmin'][day, k - 1]
    f = dict(day=day, k=k, P=P, atr=A,
             mv_open=(P - o0) / A,
             mv15=(P - np.where(k >= 16, c[day, np.maximum(k - 16, 0)], o0)) / A,      # never c[:, -1] (today's close) at k = 15
             mv60=(P - np.where(k > 60, c[day, np.maximum(k - 61, 0)], o0)) / A,
             vwap_d=(P - NQ['vwap'][day, k - 1]) / A, vwap_sl=(NQ['vwap'][day, k - 1] - NQ['vwap'][day, np.maximum(k - 31, 0)]) / A,
             gap=(o0 - NQ['prevc'][day]) / A, eff=np.abs(P - o0) / np.maximum(hk - lk, 0.25), pos=(P - lk) / np.maximum(hk - lk, 0.25),
             pdh=(P - NQ['pdh'][day]) / A, pdl=(P - NQ['pdl'][day]) / A, onh=(P - NQ['onh'][day]) / A, onl=(P - NQ['onl'][day]) / A,
             tod=k.astype(float), volr=NQ['cv'][day, k - 1] / NQ['avgcv'][day, k - 1])
    esi = pd.Series(np.arange(len(ES['dates'])), index=ES['dates']).reindex(NQ['dates'][day]).values
    good = ~np.isnan(esi); es_mv = np.full(len(day), np.nan); gi = esi[good].astype(int)
    es_mv[good] = (ES['M']['c'][gi, k[good] - 1] - ES['M']['o'][gi, 0]) / ES['atr'][gi]
    f['es_rel'] = es_mv - f['mv_open']
    for hn, H in horizons:
        e = np.minimum(k + H - 1, NM - 1) if H else np.full(len(day), 384)
        up, dn = _window(h, l, day, k, e)
        f[f'fwd_{hn}'] = c[day, e] - P; f[f'up_{hn}'] = up - P; f[f'dn_{hn}'] = P - dn; f[f'e_{hn}'] = e
    D = pd.DataFrame(f); D['date'] = NQ['dates'][day]; D['year'] = D.date // 10000
    return D.replace([np.inf, -np.inf], np.nan)
