#!/usr/bin/env python3
"""deep_fair_value.py — 2026-11-20, research/preregistered/2026-11-20_deep_fair_value.md. Read-only. Output out/deep_fair_value.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv'
B = pd.read_csv(CACHE, header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
T = B.t.values + 6 * 3600; B['D'] = T // 86400; B['M'] = (T % 86400) // 60          # trade day (18:00 start), minutes since 18:00
B['ymd'] = pd.to_datetime(B.D * 86400, unit='s').dt.strftime('%Y%m%d').astype(int)
SESS = {'RTH': (930, 1320), 'ASIA': (0, 480)}; MINBARS = {'RTH': 350, 'ASIA': 240}
def split(lo, hi, nmin):
    S = B[(B.M >= lo) & (B.M < hi)]; out = {}
    for d, g in S.groupby('D'):
        if len(g) >= nmin: out[d] = (g.ymd.values[-1], g.M.values - lo, *(g[x].values.astype(float) for x in 'ohlcv'))
    return out
DAYS = {s: split(*SESS[s], MINBARS[s]) for s in SESS}
rth_days = sorted(DAYS['RTH']); rth_rng = {d: DAYS['RTH'][d][3].max() - DAYS['RTH'][d][4].min() for d in rth_days}
def va(hist):
    tot = hist.sum()
    if tot <= 0: return None
    p = int(hist.argmax()); lo = hi = p; cum = hist[p]; n = len(hist)
    while cum < 0.7 * tot and (lo > 0 or hi < n - 1):
        up = hist[hi + 1] if hi < n - 1 else -1.0; dn = hist[lo - 1] if lo > 0 else -1.0
        if up >= dn: hi += 1; cum += up
        else: lo -= 1; cum += dn
    return lo, p, hi
def add(hist, base, bn, l, h, v):
    a = int((l - base) // bn); b = int((h - base) // bn); hist[a:b + 1] += v / (b - a + 1)
def levels(hist, base, bn):
    r = va(hist)
    if r is None: return None
    lo, p, hi = r; return base + lo * bn, base + (p + 0.5) * bn, base + (hi + 1) * bn          # VAL, POC, VAH
def profile(l, h, v, bn):
    base = np.floor(l.min() / bn) * bn; hist = np.zeros(int((h.max() - base) // bn) + 2)
    for i in range(len(l)): add(hist, base, bn, l[i], h[i], v[i])
    return levels(hist, base, bn)
def unit(i0, ps, d, R, m, h, l, c, mend):
    """entry price ps (signed frame applied inside), starting at bar i0 (the bar AFTER the entry bar)."""
    r1 = r2 = None; be = False; last = max(i0 - 1, 0); P = d * ps
    for i in range(i0, len(m)):
        if m[i] > mend: break
        last = i; a = min(d * h[i], d * l[i]); f = max(d * h[i], d * l[i])
        if r1 is None and a <= P - R: r1 = -R
        if r2 is None and a <= (P if be else P - R): r2 = 0.0 if be else -R
        if f >= P + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = d * c[last] - P
    return ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2
def run(sess, prof, lev, K, EXT, ctx=None, twin=False):
    lo_, hi_ = SESS[sess]; slen = hi_ - lo_; mend = slen - 6; mlast = slen - 60; rows = []; keys = sorted(DAYS[sess]); rngs = []
    for d in keys:
        ymd, m, o, h, l, c, v = DAYS[sess][d]
        k = np.searchsorted(rth_days, d); pr = rth_days[max(0, k - 14):k]                     # full RTH sessions strictly before d
        if len(pr) < 14 or len(rngs) < 14: rngs.append(h.max() - l.min()); continue
        atr = float(np.mean([rth_rng[x] for x in pr])); bn = max(0.25, round(0.02 * atr / 0.25) * 0.25)
        R = round(0.15 * float(np.mean(rngs[-14:])) / 0.25) * 0.25; rngs.append(h.max() - l.min())
        if R <= 0: continue
        pc = DAYS['RTH'][pr[-1]][5][-1]; vw = np.cumsum((h + l + c) / 3 * v) / np.maximum(np.cumsum(v), 1); hh = np.maximum.accumulate(h); ll = np.minimum.accumulate(l)
        def okc(s, j):                                                                  # context read with data through bar j
            if ctx is None: return True
            if j < 0: return False
            g_ = (o[0] - pc) * s > 0; rg = hh[j] - ll[j]; p_ = (c[j] - o[0]) * s > 0 and rg > 0 and abs(c[j] - o[0]) / rg >= 0.30; v_ = (c[j] - vw[j]) * s > 0
            return {'GAP': g_, 'PATH': p_, 'VWAP': v_, 'ALL': g_ and p_ and v_}[ctx]
        if prof == 'P':
            _, _, _, ph, pl, _, pv = DAYS['RTH'][pr[-1]]; L0 = profile(pl, ph, pv, bn)
            if L0 is None: continue
            fz = {-1: (L0[0], L0[1]), 1: (L0[2], L0[1])}                                    # side → (edge, poc)
        else:
            fz = {}; base = np.floor(l.min() / bn) * bn; hist = np.zeros(int((h.max() - base) // bn) + 2); cur = None
        cnt = {-1: 0, 1: 0}; ext = {-1: 0.0, 1: 0.0}; armed = {-1: False, 1: False}; done = False
        for i in range(len(m)):
            if m[i] > mlast: break
            for s in (-1, 1):                                                               # s = trade side: -1 short (below VAL), +1 long (above VAH)
                if s in fz and armed[s]:
                    edge, poc = fz[s]; L = edge if lev == 'E' else poc
                    hit = (h[i] >= L) if s < 0 else (l[i] <= L)
                    if hit and not twin and okc(s, i - 1):
                        px = max(o[i], L) if s < 0 else min(o[i], L)
                        if (s < 0 and h[i] >= px + R) or (s > 0 and l[i] <= px - R): g = -R
                        else: g = unit(i + 1, px, s, R, m, h, l, c, mend)
                        rows.append(dict(d=ymd, side=s, R=(g - COST) / R)); done = True; break
            if done: break
            if prof == 'D':
                if cur is not None and m[i] >= 60:
                    if -1 not in fz and c[i] < cur[0]: fz[-1] = (cur[0], cur[1])
                    if 1 not in fz and c[i] > cur[2]: fz[1] = (cur[2], cur[1])
                add(hist, base, bn, l[i], h[i], v[i])
                if (i + 1) % 5 == 0: cur = levels(hist, base, bn)
            for s in (-1, 1):
                if s in fz and not armed[s]:
                    edge = fz[s][0]
                    if (c[i] < edge) if s < 0 else (c[i] > edge): cnt[s] += 1
                    ext[s] = max(ext[s], (edge - l[i]) if s < 0 else (h[i] - edge))
                    if cnt[s] >= K and ext[s] >= EXT * R:
                        armed[s] = True
                        if twin and not done and okc(s, i):
                            rows.append(dict(d=ymd, side=s, m=int(m[i]) + 1, R=(unit(i + 1, c[i], s, R, m, h, l, c, mend) - COST) / R)); done = True
            if done: break
    return pd.DataFrame(rows)
P = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}
YRS = {'2010-19': 9.5, '2020-24': 5.0, '2025-26': 1.85}
def st(x):
    n = len(x); return (n, x.mean() if n else np.nan, x.mean() / (x.std(ddof=1) / np.sqrt(n)) if n > 2 and x.std() > 0 else 0.0)
L = [__doc__.strip().splitlines()[0], f'net R per trade at {COST} pt; exit = half at +1R, rest stop to entry, flat at session end; one trade per session', '']
npass = 0
for sess in ('RTH', 'ASIA'):
    for prof in ('P', 'D'):
        for lev in ('E', 'C'):
            X = run(sess, prof, lev, 15, 0.5); C = run(sess, prof, lev, 1, 0.0)
            name = f'{sess:4s} · profile {"prior RTH" if prof == "P" else "developing"} · return to {"edge" if lev == "E" else "POC"}'
            if not len(X): L.append(f'{name}: no trades'); continue
            parts = []; ok = True
            for p, (lo, hi) in P.items():
                a = X[(X.d >= lo) & (X.d <= hi)]; n, mu, t = st(a.R); parts.append(f'{p} {mu:+.3f} (n {n}, {n / YRS[p]:.0f}/yr, win {100 * (a.R > 0).mean():.0f} %)'); ok &= bool(n and mu > 0 and n / YRS[p] >= 20)
            x2 = X[X.d >= 20200101].R; c2 = C[C.d >= 20200101].R; t2 = st(x2)[2]; ok &= bool(t2 >= 2 and x2.mean() > c2.mean()); npass += ok
            L.append(f'{name}: {"PASS" if ok else "FAIL"}'); L.append('    ' + '   '.join(parts) + f'   t 2020-26 {t2:+.2f}')
            L.append(f'    control (no acceptance) 2010-19 {C[C.d <= 20191231].R.mean():+.3f} (n {int((C.d <= 20191231).sum())})   2020-26 {c2.mean():+.3f} (n {len(c2)})'
                     f'   |   short {X[X.side < 0].R.mean():+.3f} (n {int((X.side < 0).sum())})   long {X[X.side > 0].R.mean():+.3f} (n {int((X.side > 0).sum())})')
L += ['', f'{npass} of 8 cells pass', '', 'ROUND 2 — WITH CONTEXT (RTH; read at the close before the fill; twin = market entry when acceptance completes, same read)']
n2 = 0
for prof in ('P', 'D'):
    for lev in ('E', 'C'):
        for ctx in ('GAP', 'PATH', 'VWAP', 'ALL'):
            X = run('RTH', prof, lev, 15, 0.5, ctx); C = run('RTH', prof, 'E', 15, 0.5, ctx, True)
            name = f'{"prior RTH" if prof == "P" else "developing"} · return to {"edge" if lev == "E" else "POC"} · {ctx}'
            if not len(X): L.append(f'{name}: no trades'); continue
            parts = []; ok = True
            for p, (lo, hi) in P.items():
                a = X[(X.d >= lo) & (X.d <= hi)]; n, mu, t = st(a.R); parts.append(f'{p} {mu:+.3f} (n {n}, {n / YRS[p]:.0f}/yr, win {100 * (a.R > 0).mean():.0f} %)'); ok &= bool(n and mu > 0 and n / YRS[p] >= 10)
            x2 = X[X.d >= 20200101].R; c2 = C[C.d >= 20200101].R; t2 = st(x2)[2]; ok &= bool(t2 >= 2 and x2.mean() > c2.mean()); n2 += ok
            L.append(f'{name}: {"PASS" if ok else "FAIL"}'); L.append('    ' + '   '.join(parts) + f'   t 2020-26 {t2:+.2f}   |   twin 2010-19 {C[C.d <= 20191231].R.mean():+.3f} (n {int((C.d <= 20191231).sum())})  2020-26 {c2.mean():+.3f} (n {len(c2)}, t {st(c2)[2]:+.2f})')
L += ['', f'{n2} of 16 context cells pass']

# ROUND 3 — overlap with the 10:00 momentum trade
PRE = {d: g.c.values.astype(float) for d, g in B[(B.M >= 884) & (B.M < 930)].groupby('D')}
m10 = {}
for k, d in enumerate(rth_days):
    if k < 14: continue
    ymd, m, o, h, l, c, v = DAYS['RTH'][d]
    if m[0] != 0 or 29 not in m or 30 not in m: continue
    i59 = int(np.where(m == 29)[0][0]); i10 = int(np.where(m == 30)[0][0]); seg = np.concatenate([PRE.get(d, np.empty(0)), c[:i59 + 1]])[-46:]
    if len(seg) < 40: continue
    mv = seg[-1] - seg[0]; path = np.abs(np.diff(seg)).sum(); s_ = int(np.sign(mv)); vw = np.cumsum((h + l + c) / 3 * v) / np.maximum(np.cumsum(v), 1)
    if s_ == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw[i59]) * s_ <= 0 or (c[i59] - o[0]) * s_ <= 0: continue
    R = round(0.15 * float(np.mean([rth_rng[x] for x in rth_days[k - 14:k]])) / 0.25) * 0.25
    m10[ymd] = (s_, (unit(i10, o[i10], s_, R, m, h, l, c, 384) - COST) / R)
M10 = pd.DataFrame([dict(d=k, side=v[0], R=v[1]) for k, v in m10.items()])
def per(X): return '   '.join(f'{p} {st(X[(X.d >= lo) & (X.d <= hi)].R)[1]:+.3f} (n {int(((X.d >= lo) & (X.d <= hi)).sum())}, {((X.d >= lo) & (X.d <= hi)).sum() / YRS[p]:.0f}/yr, win {100 * (X[(X.d >= lo) & (X.d <= hi)].R > 0).mean():.0f} %)' for p, (lo, hi) in P.items())
def ryr(X): return ' / '.join(f'{X[(X.d >= lo) & (X.d <= hi)].R.sum() / YRS[p]:+.1f}' for p, (lo, hi) in P.items())
L += ['', 'ROUND 3 — THE CONTEXT TWIN vs THE 10:00 MOMENTUM TRADE', f'10:00 trade on this cache: {per(M10)}   t 2020-26 {st(M10[M10.d >= 20200101].R)[2]:+.2f}   R/yr {ryr(M10)}']
for prof in ('P', 'D'):
    X = run('RTH', prof, 'E', 15, 0.5, 'ALL', True); sig = X.d.map(lambda d: m10.get(d, (0, 0))[0])
    X['cls'] = np.where(sig == 0, 'D', np.where(sig != X.side, 'C', np.where(X.m < 30, 'A', 'B')))
    L.append(f'twin, {"prior RTH" if prof == "P" else "developing"} profile, all three reads: {per(X)}   median entry {int(X.m.median()) // 60 + 9}:{(int(X.m.median()) + 30) % 60:02d}')
    for k, nm in (('A', 'A signal day, same side, entry before 10:00'), ('B', 'B signal day, same side, entry 10:00 or later'), ('C', 'C signal day, opposite side'), ('D', 'D no 10:00 signal')):
        Y = X[X.cls == k]; t2 = st(Y[Y.d >= 20200101].R)[2]; tag = ''
        if k == 'D':
            ok = all(len(Y[(Y.d >= lo) & (Y.d <= hi)]) / YRS[p] >= 10 and Y[(Y.d >= lo) & (Y.d <= hi)].R.mean() > 0 for p, (lo, hi) in P.items()) and t2 >= 2; tag = '   → ' + ('NEW TRADE (PASS)' if ok else 'not a new trade (FAIL)')
        L.append(f'    {nm}: {per(Y)}   t 2020-26 {t2:+.2f}{tag}')
    bk = pd.concat([M10[['d', 'R']], X[X.cls == 'D'][['d', 'R']]]); L.append(f'    book 10:00 + class D, R/yr: {ryr(bk)}   (10:00 alone {ryr(M10)})')
open(f'{OUT}/deep_fair_value.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
