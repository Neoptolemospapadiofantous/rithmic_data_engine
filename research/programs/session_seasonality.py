#!/usr/bin/env python3
"""session_seasonality.py — 2026-11-19, research/preregistered/2026-11-19_session_seasonality.md. Read-only. Output out/session_seasonality.txt."""
import sys, datetime as dt, numpy as np, pandas as pd
from scipy.stats import chi2_contingency, kruskal
ROOT = '/home/theone/Desktop/rithmic_engine'; sys.path.insert(0, f'{ROOT}/research/programs')
import session_stories as S
OUT = f'{ROOT}/research/programs/out'; COST = 0.25
T4 = ['TREND', 'DRIFT', 'RANGE', 'REVERSAL']
def seg(O, H, Lo, C, ii):
    if len(ii) < 60: return None
    o, h, l, c = O[ii], H[ii], Lo[ii], C[ii]; hi, lo = h.max(), l.min(); rng = hi - lo; net = c[-1] - o[0]
    f60 = c[min(59, len(c) - 1)] - o[0]; cl = (c[-1] - lo) / rng if rng > 0 else .5
    return S.day_type(0, f60, rng, net, cl, 0).split()[0], rng, net > 0
mod, key, O, H, Lo, C, V = S.load()
rth = np.flatnonzero((mod >= 570) & (mod < 960)); b = np.flatnonzero(np.diff(key[rth])) + 1; st = np.r_[0, b]; en = np.r_[b, len(rth)]
rows = []; prev = None
for s, e in zip(st, en):
    a, z = rth[s], rth[e - 1]
    if e - s < 200 or mod[a] != 570: continue
    if prev is not None:
        on = np.arange(prev + 1, a); tm = mod[on]
        rows.append((int(key[a]), seg(O, H, Lo, C, on[(tm >= 1080) | (tm < 120)]), seg(O, H, Lo, C, on[(tm >= 120) & (tm < 570)]), seg(O, H, Lo, C, np.arange(a, z + 1))))
    prev = z
D = pd.DataFrame({'d': [r[0] for r in rows]}); date = pd.to_datetime(D.d.astype(str))
D['wd'] = date.dt.weekday; D['mo'] = date.dt.month; ym = D.d // 100
D['k'] = D.groupby(ym).cumcount(); D['kr'] = D.groupby(ym).cumcount(ascending=False)       # trading-day number in the month, from each end
D['part'] = np.where(D.k < 3, 'first 3', np.where(D.kr < 3, 'last 3', 'middle'))
def third_fri(y, m):
    d = dt.date(y, m, 15)
    while d.weekday() != 4: d += dt.timedelta(1)
    return d
tf = [third_fri(x.year, x.month) for x in date]; D['opex'] = [('opex week' if 0 <= (f - x.date()).days <= 4 else 'other') for x, f in zip(date, tf)]
WD = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']; MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
D['wdn'] = D.wd.map(lambda i: WD[i] if i < 5 else 'x'); D['mon'] = D.mo.map(lambda i: MO[i - 1])
FAM = (('WEEKDAY', 'wdn', WD), ('MONTH', 'mon', MO), ('PART OF MONTH', 'part', ['first 3', 'middle', 'last 3']), ('OPEX WEEK', 'opex', ['opex week', 'other']))
for si, nm in ((1, 'asia'), (2, 'ldn'), (3, 'ny')):
    D[f'{nm}_t'] = [r[si][0] if r[si] else None for r in rows]; rg = pd.Series([r[si][1] if r[si] else np.nan for r in rows])
    D[f'{nm}_rr'] = rg / rg.rolling(20, min_periods=10).median().shift(1); D[f'{nm}_up'] = [float(r[si][2]) if r[si] else np.nan for r in rows]
FIT = D.d <= 20191231; JUD = D.d >= 20200101
def chi(tab):
    tab = tab.loc[tab.sum(1) > 0, tab.sum(0) > 0]
    return chi2_contingency(tab.values)[1] if tab.shape[0] > 1 and tab.shape[1] > 1 else 1.0
L = [__doc__.strip().splitlines()[0], 'FIT = 2010-19, JUDGE = 2020-26. Sessions dated by their NY session (Asia Mon = Sunday evening). Range = session range ÷ median of its previous 20.', '']
verd = []
for si, nm, title in ((1, 'asia', 'ASIA 18:00-02:00'), (2, 'ldn', 'LONDON 02:00-09:30'), (3, 'ny', 'NY 09:30-16:00')):
    L.append(f'== {title}')
    X = D[D[f'{nm}_t'].notna() & D[f'{nm}_rr'].notna() & (D.wd < 5)]
    for fam, col, order in FAM:
        res = {}
        for per, mask in (('FIT', FIT), ('JUDGE', JUD)):
            A = X[mask.reindex(X.index)]; tt = pd.crosstab(A[col], A[f'{nm}_t']).reindex(index=order, columns=T4, fill_value=0)
            share = tt.div(tt.sum(1), axis=0); base = tt.sum(0) / tt.values.sum()
            up = A.groupby(col)[f'{nm}_up'].mean().reindex(order); upb = A[f'{nm}_up'].mean()
            ut = pd.crosstab(A[col], A[f'{nm}_up']); med = A.groupby(col)[f'{nm}_rr'].median().reindex(order)
            kw = kruskal(*[A[A[col] == o_][f'{nm}_rr'].values for o_ in order if (A[col] == o_).sum() > 5])[1]
            res[per] = dict(n=tt.sum(1), share=share, base=base, p_t=chi(tt), up=up, upb=upb, p_u=chi(ut), med=med, p_r=kw)
        f, j = res['FIT'], res['JUDGE']
        hit_t = [(o_, t) for o_ in order for t in T4 if abs(f['share'].loc[o_, t] - f['base'][t]) >= .04 and abs(j['share'].loc[o_, t] - j['base'][t]) >= .04 and np.sign(f['share'].loc[o_, t] - f['base'][t]) == np.sign(j['share'].loc[o_, t] - j['base'][t])]
        s1 = f['p_t'] < .01 and j['p_t'] < .01 and bool(hit_t)
        s2 = f['p_r'] < .01 and j['p_r'] < .01 and (f['med'].idxmax() == j['med'].idxmax() or f['med'].idxmin() == j['med'].idxmin())
        hit_u = [o_ for o_ in order if abs(f['up'][o_] - f['upb']) >= .04 and abs(j['up'][o_] - j['upb']) >= .04 and np.sign(f['up'][o_] - f['upb']) == np.sign(j['up'][o_] - j['upb'])]
        s3 = f['p_u'] < .01 and j['p_u'] < .01 and bool(hit_u)
        L.append(f'  {fam}:  S1 type mix p {f["p_t"]:.3f} / {j["p_t"]:.3f} {"SEASONAL" if s1 else "no"}   S2 range p {f["p_r"]:.4f} / {j["p_r"]:.4f} {"SEASONAL" if s2 else "no"}   S3 direction p {f["p_u"]:.3f} / {j["p_u"]:.3f} {"SEASONAL" if s3 else "no"}')
        L.append(f'      base (fit / judge): trend {100 * f["base"]["TREND"]:.0f} / {100 * j["base"]["TREND"]:.0f} %  range {100 * f["base"]["RANGE"]:.0f} / {100 * j["base"]["RANGE"]:.0f} %  up {100 * f["upb"]:.0f} / {100 * j["upb"]:.0f} %')
        for o_ in order:
            L.append(f'      {o_:10s} n {f["n"][o_]:4d} / {j["n"][o_]:4d}   trend {100 * f["share"].loc[o_, "TREND"]:3.0f} / {100 * j["share"].loc[o_, "TREND"]:3.0f} %   range-type {100 * f["share"].loc[o_, "RANGE"]:3.0f} / {100 * j["share"].loc[o_, "RANGE"]:3.0f} %   up {100 * f["up"][o_]:3.0f} / {100 * j["up"][o_]:3.0f} %   range size {f["med"][o_]:.2f} / {j["med"][o_]:.2f}')
        if hit_t: L.append('      same-sign type shifts ≥ 4 pp in both: ' + ', '.join(f'{a} {t} {100 * (f["share"].loc[a, t] - f["base"][t]):+.0f} / {100 * (j["share"].loc[a, t] - j["base"][t]):+.0f}' for a, t in hit_t))
        for tag, ok in (('S1 type', s1), ('S2 range', s2), ('S3 direction', s3)):
            if ok: verd.append(f'{title.split()[0]} × {fam} × {tag}')
    L.append('')
L += ['SEASONAL cells (36 looks): ' + ('; '.join(verd) if verd else 'none'), '']
# S4 the hand trades
F = pd.read_csv(f'{OUT}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
FL = pd.DataFrame([dict(d=r.date, R=(r.pts - COST) / abs(r.entry - r.stop)) for r in F.itertuples() if abs(r.entry - r.stop) > 0])
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
t_ = pd.to_datetime(B.t, unit='s'); B['d'] = t_.dt.strftime('%Y%m%d').astype(int); B['m'] = t_.dt.hour * 60 + t_.dt.minute - 570; B['wd'] = t_.dt.weekday; Call = B.c.values
R_ = B[(B.m >= 0) & (B.m < 390) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]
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
    R = 0.15 * float(np.mean(rng[n - 14:n])); mr.append(dict(d=day, R=(unit(i10, o[i10], d, R, m, h, l, c) - COST) / R))
M10 = pd.DataFrame(mr); CALS = D[['d', 'wdn', 'mon', 'part', 'opex']]
P3 = (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231))
L.append('S4 THE HAND TRADES BY CALENDAR BUCKET — net R per trade (n): 2010-19 / 2020-24 / 2025-26')
for tname, T in (('FLAGS', FL), ('10:00 MOMENTUM', M10)):
    T = T.merge(CALS, on='d', how='inner'); L.append(f'  {tname} — all: ' + ' / '.join(f'{T[(T.d >= a) & (T.d <= z)].R.mean():+.3f} ({((T.d >= a) & (T.d <= z)).sum()})' for _, a, z in P3))
    for fam, col, order in FAM:
        L.append(f'    {fam}')
        for o_ in order:
            sk = T[col] == o_; cells = [(T[sk & (T.d >= a) & (T.d <= z)].R, T[(T.d >= a) & (T.d <= z)].R) for _, a, z in P3]
            up = all(len(x) >= 20 and x.mean() > al.mean() for x, al in cells)
            e, lt = T.d <= 20191231, T.d >= 20200101; r25 = T.d >= 20250101
            skip = (T[sk & e].R.mean() < 0 and T[sk & lt].R.mean() < 0 and T[~sk & e].R.mean() > T[e].R.mean() and T[~sk & lt].R.mean() > T[lt].R.mean()
                    and T[~sk & r25].R.mean() >= T[r25].R.mean() and T[~sk & lt].R.sum() >= 0.9 * T[lt].R.sum())
            L.append(f'      {o_:10s} ' + ' / '.join(f'{x.mean():+.3f} ({len(x)})' if len(x) else '   —   (0)' for x, _ in cells) + ('   SKIP PASS' if skip else '') + ('   size-up lead' if up else ''))
    L.append('')
open(f'{OUT}/session_seasonality.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
