#!/usr/bin/env python3
"""volume_with_setup.py — research/preregistered/2026-11-20_volume_with_setup.md. Read-only. → out/volume_with_setup.txt"""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
COST = {'NQ': 0.25, 'ES': 0.10}; P = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}
MK = {}
for mk in COST:
    B = pd.read_csv(f'{CACHE}/{mk}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute
    R = B[(B.m >= 570) & (B.m < 960) & (dt.dt.weekday < 5)]; g = R.groupby('d'); rng = (g.h.max() - g.l.min())[g.size() >= 350]
    MK[mk] = (B.t.values, B.v.values.astype(float), np.sign(B.c.values - B.o.values), rng.rolling(14).mean().shift(1)); del B, R
def read(mk, epoch, side):
    t, v, sg, atr = MK[mk]; e = int(np.searchsorted(t, epoch))
    if e >= len(t) or t[e] != epoch or e < 21 or t[e - 20] != epoch - 20 * 60: return None
    ts = pd.Timestamp(epoch, unit='s'); d = int(ts.strftime('%Y%m%d')); m = ts.hour * 60 + ts.minute; A = atr.get(d, np.nan)
    w, s = v[e - 20:e], sg[e - 20:e]; tot = w[s != 0].sum()
    if not (590 <= m <= 930) or not A > 0 or tot <= 0: return None
    return dict(d=d, atr=A, share=w[s == side].sum() / tot)
SETS = [('strong-open cascade', 'NQ', 'so_cascade'), ('cascade + noon', 'NQ', 'cascade_noon'), ('strong open', 'NQ', 'strong_open'), ('gap or retest', 'NQ', 'gap_or_retest'), ('gap breakout', 'NQ', 'gap_breakout'),
        ('ORB best-of (bdh_opt)', 'NQ', 'bdh_opt'), ('5m flag, trend day', 'NQ', 'flag5_trend'), ('ES cascade', 'ES', 'es_cascade'), ('ES gap or retest', 'ES', 'es_gap_or_retest')]
L = []
def say(s=''): L.append(s); print(s, flush=True)
say(__doc__.strip().splitlines()[0]); say('net after $5 in % of ATR14 [points] n · 2010-19 | 2020-24 | 2025-26 · SHARE = volume of the last 20 minutes that closed in the trade\'s direction'); say('')
nt = ns = 0
for name, mk, idn in SETS:
    T = pd.read_csv(f'{ROOT}/data/readiness/reports/{idn}__full.trades.csv'); rows = []
    for ep, sd, pts in zip(T.entry_epoch.astype(int), T.dir.astype(int), T.gross_pts.astype(float)):
        r = read(mk, ep, sd)
        if r: rows.append(dict(r, pts=pts - COST[mk], R=100 * (pts - COST[mk]) / r['atr']))
    X = pd.DataFrame(rows); yrs = X.d.max() // 10000 - X.d.min() // 10000 + 1; W, A_ = X.share >= 0.55, X.share <= 0.45
    say(f'{name} ({mk}) — {len(T)} trades, {len(X)} readable · WITH {100*W.mean():.0f} % ({W.sum()/yrs:.0f}/yr) · AGAINST {100*A_.mean():.0f} % ({A_.sum()/yrs:.0f}/yr)')
    per = lambda S: ' | '.join(f'{S[(S.d>=lo)&(S.d<=hi)].R.mean():+6.2f} [{S[(S.d>=lo)&(S.d<=hi)].pts.mean():+6.2f}] n {((S.d>=lo)&(S.d<=hi)).sum():4d}' for lo, hi in P.values())
    for lab, mask in (('all readable', W | True), ('WITH (>= 0.55)', W), ('MIXED', ~W & ~A_), ('AGAINST (<= 0.45)', A_)): say(f'    {lab:20s} {per(X[mask])}')
    mp = lambda S, lo, hi: S[(S.d >= lo) & (S.d <= hi)].R.mean()
    def welch(a, b): a, b = a[a.d >= 20200101].R, b[b.d >= 20200101].R; return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)) if len(a) > 2 and len(b) > 2 else 0.0
    a, b = X[W], X[~W]; tw = welch(a, b)
    take = all(mp(a, lo, hi) > 0 for lo, hi in P.values()) and mp(a, 20100101, 20191231) > mp(b, 20100101, 20191231) and mp(a, 20200101, 20261231) > mp(b, 20200101, 20261231) and tw >= 2 and W.sum() / yrs >= 10
    k, r = X[A_], X[~A_]; ta = welch(k, r)
    skip = mp(k, 20100101, 20191231) < 0 and mp(k, 20200101, 20261231) < 0 and mp(k, 20250101, 20261231) <= mp(r, 20250101, 20261231) and A_.sum() / yrs >= 10
    nt += bool(take); ns += bool(skip)
    say(f'    2020-26: WITH {mp(a,20200101,20261231):+.2f} vs rest {mp(b,20200101,20261231):+.2f} (t {tw:+.2f}) → TAKE {"PASS" if take else "FAIL"} · AGAINST {mp(k,20200101,20261231):+.2f} vs rest {mp(r,20200101,20261231):+.2f} (t {ta:+.2f}) → SKIP {"PASS" if skip else "FAIL"}'); say('')
say(f'{nt} of 9 TAKE and {ns} of 9 SKIP cells pass (≈ 0.5 expected by chance over the 18)')
open(f'{OUT}/volume_with_setup.txt', 'w').write('\n'.join(L) + '\n')
