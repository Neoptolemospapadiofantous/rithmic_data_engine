#!/usr/bin/env python3
"""macro_hand.py — 2026-11-19, research/preregistered/2026-11-19_macro_hand.md. Read-only. Output out/macro_hand.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
t_ = pd.to_datetime(B.t, unit='s'); B['d'] = t_.dt.strftime('%Y%m%d').astype(int); B['m'] = t_.dt.hour * 60 + t_.dt.minute - 570; B['wd'] = t_.dt.weekday; Call = B.c.values
R_ = B[(B.m >= 0) & (B.m < 390) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]
DY = pd.DataFrame({'d': [k for k, _ in days], 'c': [g.c.values[-1] for _, g in days], 'h': [g.h.max() for _, g in days], 'l': [g.l.min() for _, g in days]})
DY['ibs'] = (DY.c - DY.l) / (DY.h - DY.l); DY['s200'] = np.sign(DY.c - DY.c.rolling(200).mean()); DY['s50'] = np.sign(DY.c - DY.c.rolling(50).mean()); DY['m20'] = np.sign(DY.c - DY.c.shift(20))
def cboe(f):
    x = pd.read_csv(f'{ROOT}/data/regime/{f}'); x['d'] = pd.to_datetime(x.DATE).dt.strftime('%Y%m%d').astype(int); return x.set_index('d').CLOSE.sort_index()
vix = cboe('VIX_History.csv'); v3 = cboe('VIX3M_History.csv')
mc = pd.read_csv(f'{ROOT}/data/edge_lab/cache/macro.csv', header=None, names=['d', 'y10', 'y2', 'usd', 'vvix', 'skew']).set_index('d').sort_index()
V = pd.DataFrame({'vix': vix}); V['chg'] = V.vix.pct_change(); V['v3'] = v3.reindex(V.index)
y10 = mc.y10.dropna(); Y = pd.DataFrame({'y10c': y10.diff() * 100}); vv = mc.vvix.dropna()
def prior(S, d):                      # last row strictly before trade date d
    i = S.index.searchsorted(d) - 1
    return S.iloc[i] if i >= 0 else None
DYi = DY.set_index('d')
def cond(d, side):
    a = prior(V, d); y = prior(Y, d); w = prior(vv, d); p = prior(DYi, d); nan = np.nan
    ok = a is not None and p is not None
    return dict(C1=(a.chg <= -.03) if ok and a.chg == a.chg else nan, C2=(a.chg >= .03) if ok and a.chg == a.chg else nan, C3=(a.vix >= 20) if ok else nan, C4=(a.vix < 15) if ok else nan,
                C5=(a.vix > a.v3) if ok and a.v3 == a.v3 else nan, C6=(p.s200 == side) if ok and p.s200 == p.s200 else nan, C7=(p.s50 == side) if ok and p.s50 == p.s50 else nan,
                C8=(p.m20 == side) if ok and p.m20 == p.m20 else nan, C9=(abs(y.y10c) >= 5) if y is not None and y.y10c == y.y10c else nan, C10=(w >= 100) if w is not None else nan,
                C11=((p.ibs >= .8) if side > 0 else (p.ibs <= .2)) if ok else nan)
NAMES = dict(C1='VIX fell ≥ 3 % yesterday', C2='VIX rose ≥ 3 % yesterday', C3='VIX ≥ 20', C4='VIX < 15', C5='VIX above 3-month VIX', C6='trade on the side of the 200-day average', C7='trade on the side of the 50-day average',
             C8='last 20 sessions with the trade', C9='10-year yield moved ≥ 5 bp yesterday', C10='VVIX ≥ 100', C11='yesterday closed strong on the trade\'s side')
F = pd.read_csv(f'{OUT}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
FL = pd.DataFrame([dict(d=r.date, R=(r.pts - COST) / abs(r.entry - r.stop), **cond(r.date, 1 if r.side == 'LONG' else -1)) for r in F.itertuples() if abs(r.entry - r.stop) > 0])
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
for n in range(14, len(days)):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv')
    if m[0] != 0 or 29 not in m or 30 not in m: continue
    i59 = int(np.where(m == 29)[0][0]); i10 = int(np.where(m == 30)[0][0]); G = g.index[0] + i59
    sg = Call[G - 45:G + 1]; mv = sg[-1] - sg[0]; path = np.abs(np.diff(sg)).sum(); d = int(np.sign(mv))
    tp = (h + l + c) / 3; vw = np.cumsum(tp * v) / np.maximum(np.cumsum(v), 1)
    if d == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw[i59]) * d <= 0 or (c[i59] - o[0]) * d <= 0: continue
    R = 0.15 * float(np.mean(rng[n - 14:n])); mr.append(dict(d=day, R=(unit(i10, o[i10], d, R, m, h, l, c) - COST) / R, **cond(day, d)))
M10 = pd.DataFrame(mr)
P3 = (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231))
L = [__doc__.strip().splitlines()[0], f'flags {len(FL)} · 10:00 momentum {len(M10)} · net R per trade (n) inside the condition | outside, by period 2010-19 / 2020-24 / 2025-26', '']
for tname, T0 in (('FLAGS', FL), ('10:00 MOMENTUM', M10)):
    L.append(f'{tname} — all: ' + ' / '.join(f'{T0[(T0.d >= a) & (T0.d <= z)].R.mean():+.3f} ({((T0.d >= a) & (T0.d <= z)).sum()})' for _, a, z in P3))
    for k, name in NAMES.items():
        T = T0[T0[k].notna()]; ins = T[k].astype(bool)
        cells = [(T[ins & (T.d >= a) & (T.d <= z)].R, T[~ins & (T.d >= a) & (T.d <= z)].R, T[(T.d >= a) & (T.d <= z)].R) for _, a, z in P3]
        x, y = T[ins].R, T[~ins].R; t = (x.mean() - y.mean()) / np.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)) if len(x) > 2 and len(y) > 2 else 0.0
        up = all(len(i_) >= 20 and i_.mean() > al.mean() for i_, _, al in cells) and t >= 2
        e, lt, r25 = T.d <= 20191231, T.d >= 20200101, T.d >= 20250101
        skip = bool(ins[e].sum() and ins[lt].sum() and T[ins & e].R.mean() < 0 and T[ins & lt].R.mean() < 0 and T[~ins & e].R.mean() > T[e].R.mean() and T[~ins & lt].R.mean() > T[lt].R.mean()
                    and T[~ins & r25].R.mean() >= T[r25].R.mean() and T[~ins & lt].R.sum() >= 0.9 * T[lt].R.sum())
        L.append(f'  {k:3s} {name:44s} in ' + ' / '.join(f'{i_.mean():+.3f} ({len(i_)})' if len(i_) else '  —  (0)' for i_, _, _ in cells) + '  | out ' + ' / '.join(f'{o_.mean():+.3f}' if len(o_) else '  —  ' for _, o_, _ in cells)
                 + f'  | t {t:+.2f}' + ('  SIZE-UP PASS' if up else '') + ('  SKIP PASS' if skip else ''))
    L.append('')
open(f'{OUT}/macro_hand.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
