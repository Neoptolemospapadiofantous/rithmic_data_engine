#!/usr/bin/env python3
"""volume_pattern_working.py — research/preregistered/2026-11-20_volume_pattern_working.md. Read-only. → out/volume_pattern_working.txt"""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
COST = {'NQ': 0.25, 'ES': 0.10}; P = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}
class Mkt:
    def __init__(s, mk):
        B = pd.read_csv(f'{CACHE}/{mk}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
        dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute
        s.t = B.t.values; s.v = B.v.values.astype(float); s.B = B
        R = B[(B.m >= 570) & (B.m < 960) & (dt.dt.weekday < 5)]; g = R.groupby('d'); ok = g.size() >= 350
        rng = (g.h.max() - g.l.min())[ok]; s.atr = rng.rolling(14).mean().shift(1)                      # ATR14 known before the day
        D = B[B.d.isin(rng.index) & (B.m >= 540) & (B.m < 960)]; M = D.pivot_table(index='d', columns='m', values='v', aggfunc='sum').reindex(columns=range(540, 960))
        s.ev = M.rolling(20, min_periods=20).mean().shift(1)                                               # clock expectation per minute
    def read(s, epoch):
        e = int(np.searchsorted(s.t, epoch))
        if e >= len(s.t) or s.t[e] != epoch or e < 22 or s.t[e - 21] != epoch - 21 * 60: return None
        ts = pd.Timestamp(epoch, unit='s'); d = int(ts.strftime('%Y%m%d')); m = ts.hour * 60 + ts.minute
        if not (585 <= m <= 930) or d not in s.ev.index: return None
        A = s.atr.get(d, np.nan); x = s.ev.loc[d].values[m - 21 - 540:m - 540]; w = s.v[e - 21:e]                 # 21 values: window (20) + trigger
        if not A > 0 or np.isnan(x).any() or x[:10].mean() <= 0 or w[:10].mean() <= 0 or w[:20].mean() <= 0: return None
        q = w[10:20].mean() / w[:10].mean(); qe = x[10:20].mean() / x[:10].mean(); l = w[20] / w[:20].mean(); le = x[20] / x[:20].mean()
        return dict(d=d, atr=A, quiet=q / qe <= 0.8, loud=l / le >= 1.5, raw=(q <= 0.8) and (l >= 1.5))
MK = {k: Mkt(k) for k in COST}
def m10():
    """the 10:00 momentum trade, as volume_patterns_hand.py (signal 09:59, entry 10:00, half off +1R, rest to entry, flat 15:54; 1R = 0.15 ATR14)"""
    B = MK['NQ'].B; out = []; allc = B.c.values
    for d, g in B[(B.m >= 570) & (B.m < 960)].groupby('d'):
        A = MK['NQ'].atr.get(d, np.nan); m = g.m.values
        if not A > 0 or m[0] != 570 or len(g) < 350 or m[29] != 599 or m[30] != 600: continue
        o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv'); G = g.index[0] + 29; seg = allc[G - 45:G + 1]; mv = seg[-1] - seg[0]; path = np.abs(np.diff(seg)).sum(); s = int(np.sign(mv))
        vw = np.cumsum((h + l + c) / 3 * v) / np.maximum(np.cumsum(v), 1)
        if s == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[29] - vw[29]) * s <= 0 or (c[29] - o[0]) * s <= 0: continue
        R = 0.15 * A; ps = s * o[30]; r1 = r2 = None; be = False; last = 30
        for i in range(30, len(m)):
            if m[i] > 954: break
            last = i; a = min(s * h[i], s * l[i]); f = max(s * h[i], s * l[i])
            if r1 is None and a <= ps - R: r1 = -R
            if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
            if f >= ps + R:
                if r1 is None: r1 = R
                be = True
            if r1 is not None and r2 is not None: break
        e = s * c[last] - ps; out.append((int(g.t.values[30]), ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2))
    return out
def edge(idn): X = pd.read_csv(f'{ROOT}/data/readiness/reports/{idn}__full.trades.csv'); return list(zip(X.entry_epoch.astype(int), X.gross_pts.astype(float)))
def flags():
    F = pd.read_csv(f'{OUT}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    ep = (pd.to_datetime(F.date.astype(str) + ' ' + F.hhmm.str[:5]).astype('int64') // 10**9).astype(int); return list(zip(ep, F.pts.astype(float)))
SETS = [('arm F flags (1m, gap side)', 'NQ', flags), ('10:00 momentum', 'NQ', m10)] + [(n, 'NQ', (lambda i=i: edge(i))) for n, i in (('strong-open cascade', 'so_cascade'), ('cascade + noon', 'cascade_noon'),
        ('strong open', 'strong_open'), ('gap or retest', 'gap_or_retest'), ('gap breakout', 'gap_breakout'), ('ORB best-of (bdh_opt)', 'bdh_opt'), ('5m flag, trend day', 'flag5_trend'))] + \
       [(n, 'ES', (lambda i=i: edge(i))) for n, i in (('ES cascade', 'es_cascade'), ('ES gap or retest', 'es_gap_or_retest'))]
L = []
def say(s=''): L.append(s); print(s, flush=True)
say(__doc__.strip().splitlines()[0]); say('net after $5, in % of ATR14 (points in brackets) · 2010-19 | 2020-24 | 2025-26 · PATTERN = quiet 20 minutes then a loud trigger bar, both clock-adjusted'); say('')
npass = 0
for name, mk, fn in SETS:
    tr = fn(); rows = []
    for ep, pts in tr:
        r = MK[mk].read(ep)
        if r: rows.append(dict(r, pts=pts - COST[mk], R=100 * (pts - COST[mk]) / r['atr']))
    X = pd.DataFrame(rows); X['pat'] = X.quiet & X.loud; yrs = max((X.d.max() // 10000 - X.d.min() // 10000 + 1), 1)
    say(f'{name} ({mk}) — {len(tr)} trades, {len(X)} readable ({100*len(X)/len(tr):.0f} %), pattern on {100*X.pat.mean():.0f} % = {X.pat.sum()/yrs:.0f} a year')
    def per(S): return ' | '.join(f'{S[(S.d>=lo)&(S.d<=hi)].R.mean():+6.2f} [{S[(S.d>=lo)&(S.d<=hi)].pts.mean():+6.2f}] n {((S.d>=lo)&(S.d<=hi)).sum():4d}' for lo, hi in P.values())
    for lab, mask in (('all readable', X.pat | True), ('PATTERN', X.pat), ('  the rest', ~X.pat), ('quiet only (any trigger)', X.quiet), ('loud only (any window)', X.loud), ('pattern, not clock-adjusted', X.raw)):
        say(f'    {lab:28s} {per(X[mask])}')
    a, b = X[X.pat], X[~X.pat]; mp = lambda S, lo, hi: S[(S.d >= lo) & (S.d <= hi)].R.mean(); la, lb = a[a.d >= 20200101].R, b[b.d >= 20200101].R
    t = (la.mean() - lb.mean()) / np.sqrt(la.var(ddof=1) / len(la) + lb.var(ddof=1) / len(lb)) if len(la) > 2 and len(lb) > 2 else 0.0
    ok = all(mp(a, lo, hi) > 0 for lo, hi in P.values()) and mp(a, 20100101, 20191231) > mp(b, 20100101, 20191231) and la.mean() > lb.mean() and t >= 2 and X.pat.sum() / yrs >= 10
    npass += bool(ok); say(f'    2020-26 pattern {la.mean():+.2f} vs rest {lb.mean():+.2f}, t {t:+.2f} · rest still positive in both halves: {"yes" if mp(b,20100101,20191231) > 0 and lb.mean() > 0 else "no"}   {"PASS" if ok else "FAIL"}'); say('')
say(f'{npass} of {len(SETS)} strategies pass (≈ 0.3 expected by chance)')
open(f'{OUT}/volume_pattern_working.txt', 'w').write('\n'.join(L) + '\n')
