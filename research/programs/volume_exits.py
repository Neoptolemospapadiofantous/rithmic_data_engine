#!/usr/bin/env python3
"""volume_exits.py — research/preregistered/2026-11-20_volume_exits.md. Read-only. → out/volume_exits.txt"""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
COST = {'NQ': 0.25, 'ES': 0.10}; P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
MK = {}
for mk in COST:
    B = pd.read_csv(f'{CACHE}/{mk}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute
    rth = ((B.m >= 570) & (B.m < 960) & (dt.dt.weekday < 5)).values; R = B[rth]; g = R.groupby('d'); rng = (g.h.max() - g.l.min())[g.size() >= 350]
    M = R[R.d.isin(rng.index)].pivot_table(index='d', columns='m', values='v', aggfunc='sum').reindex(columns=range(570, 960)); EV = M.rolling(20, min_periods=20).mean().shift(1)
    code = pd.Series(np.arange(len(EV)), index=EV.index).reindex(B.d).values; ev = np.full(len(B), np.nan); ok = rth & ~np.isnan(code)
    ev[ok] = EV.values[code[ok].astype(int), (B.m.values[ok] - 570)]
    v = B.v.values.astype(float); vr = np.where(rth, v, 0.0); er = np.where(rth & ~np.isnan(ev), ev, 0.0)
    first = np.r_[True, B.d.values[1:] != B.d.values[:-1]]; grp = np.cumsum(first) - 1; cs = lambda x: np.cumsum(x) - np.maximum.accumulate(np.where(first, np.cumsum(x) - x, 0))
    MK[mk] = dict(t=B.t.values, o=B.o.values, c=B.c.values, v=v, ev=ev, m=B.m.values, cv=cs(vr), ce=cs(er), atr=rng.rolling(14).mean().shift(1)); del B, R, M
def fire(K, e, x, sd, A):
    """first minute index j (e ≤ j ≤ x-2) at which each rule fires, else -1"""
    j = np.arange(e, x - 1); out = {'X1': -1, 'X2': -1, 'X3': -1}
    if len(j) == 0: return out
    rel = K['v'][j] / K['ev'][j]; okm = (K['m'][j] >= 570) & (K['m'][j] <= 954) & ~np.isnan(rel); bar = np.sign(K['c'][j] - K['o'][j]); prof = sd * (K['c'][j] - K['o'][e])
    def first(mask): w = np.where(mask & okm)[0]; return int(j[w[0]]) if len(w) else -1
    out['X1'] = first((rel >= 3) & (bar == sd) & (prof >= 0.10 * A)); out['X2'] = first((rel >= 3) & (bar == -sd))
    day_rel = K['cv'][e - 1] / K['ce'][e - 1] if K['ce'][e - 1] > 0 and K['m'][e - 1] >= 570 else np.nan
    if day_rel > 0 and len(j) > 30:
        r15 = np.array([K['v'][q - 14:q + 1].sum() / K['ev'][q - 14:q + 1].sum() if not np.isnan(K['ev'][q - 14:q + 1]).any() else np.nan for q in j])
        out['X3'] = first((j >= e + 30) & (r15 <= 0.6 * day_rel) & (prof < 0.10 * A))
    return out
SETS = [('strong-open cascade', 'NQ', 'so_cascade'), ('cascade + noon', 'NQ', 'cascade_noon'), ('strong open', 'NQ', 'strong_open'), ('gap or retest', 'NQ', 'gap_or_retest'), ('gap breakout', 'NQ', 'gap_breakout'),
        ('ORB best-of (bdh_opt)', 'NQ', 'bdh_opt'), ('5m flag, trend day', 'NQ', 'flag5_trend'), ('ES cascade', 'ES', 'es_cascade'), ('ES gap or retest', 'ES', 'es_gap_or_retest')]
NAME = {'X1': 'X1 climax WITH → take profit', 'X2': 'X2 climax AGAINST → out', 'X3': 'X3 dry stall → out'}
L = []
def say(s=''): L.append(s); print(s, flush=True)
def dd(x): c = np.cumsum(x); return float((np.maximum.accumulate(c) - c).max()) if len(c) else 0.0
say(__doc__.strip().splitlines()[0]); say('mean net per trade in % of ATR14 [points], 2010-19 | 2020-26 | 2025-26 · total and max drawdown in ATR units · twin = share of 200 random-timing twins the rule beats on total'); say('')
rs = np.random.RandomState(20); npass = 0
for name, mk, idn in SETS:
    K = MK[mk]; T = pd.read_csv(f'{ROOT}/data/readiness/reports/{idn}__full.trades.csv'); rows = []
    for d, ee, xe, sd, g in zip(T.date, T.entry_epoch.astype(int), T.exit_epoch.astype(int), T.dir.astype(int), T.gross_pts.astype(float)):
        e, x = int(np.searchsorted(K['t'], ee)), int(np.searchsorted(K['t'], xe)); A = K['atr'].get(int(d), np.nan)
        if not A > 0 or K['t'][e] != ee or K['t'][x] != xe or x - e < 3: continue
        rows.append(dict(d=int(d), e=e, x=x, sd=sd, A=A, base=g - COST[mk], **fire(K, e, x, sd, A)))
    X = pd.DataFrame(rows).sort_values('d').reset_index(drop=True); early = lambda j, r: r.sd * (K['o'][j + 1] - K['o'][r.e]) - COST[mk]
    pm = lambda pts, lo, hi: (100 * pts / X.A)[(X.d >= lo) & (X.d <= hi)].mean()
    line = lambda lab, pts, extra='': say(f'    {lab:30s} ' + ' | '.join(f'{pm(pts,lo,hi):+6.2f} [{pts[(X.d>=lo)&(X.d<=hi)].mean():+6.2f}]' for lo, hi in P.values()) + f' · total {(pts/X.A).sum():+7.1f} ATR · maxDD {dd((pts/X.A).values):5.1f} · win {100*(pts>0).mean():.0f} %{extra}')
    say(f'{name} ({mk}) — {len(X)} trades'); line('unchanged', X.base)
    for k in ('X1', 'X2', 'X3'):
        f = X[k].values >= 0; pts = X.base.copy(); pts[f] = [early(int(getattr(r, k)), r) for r in X[f].itertuples()]; tau = (X[k].values - X.e.values)[f]; tot = (pts / X.A).sum(); beat = np.nan
        if f.sum() >= 5:
            tw = []; dur = (X.x - X.e).values; Xe = X.e.values; Xs = X.sd.values
            for _ in range(200):
                tp = X.base.values.copy(); used = set()
                for q in rs.choice(tau, f.sum()):
                    cand = np.where(dur > q + 1)[0]; i = int(rs.choice(cand))
                    if i in used: continue
                    used.add(i); e0 = int(Xe[i]); tp[i] = Xs[i] * (K['o'][e0 + int(q) + 1] - K['o'][e0]) - COST[mk]
                tw.append((tp / X.A.values).sum())
            beat = float(np.mean(tot > np.array(tw)))
        ok = all(pm(pts, *P[p]) > pm(X.base, *P[p]) for p in ('2010-19', '2020-26')) and pm(pts, *P['2025-26']) >= pm(X.base, *P['2025-26']) and beat >= 0.95 and f.mean() >= 0.05
        npass += bool(ok); line(NAME[k], pts, f' · fires {100*f.mean():.0f} % (median {np.median(tau) if f.sum() else 0:.0f} min in) · twin {100*beat:.0f} %   {"PASS" if ok else "FAIL"}')
    say('')
say(f'{npass} of 27 cells pass (≈ 1.4 would beat the twin bar alone by chance)')
open(f'{OUT}/volume_exits.txt', 'w').write('\n'.join(L) + '\n')
