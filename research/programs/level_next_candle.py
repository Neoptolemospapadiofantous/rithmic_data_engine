#!/usr/bin/env python3
"""level_next_candle.py — 2026-11-10 (founder: "guess next candle or short term direction based on levels" → "test ideas like that").
Pre-registered: research/preregistered/2026-11-10_level_next_candle.md (levels, events, outcome, control, PASS fixed before the run).
Read-only; 1m NQ + ES from data/edge_lab/cache. Output out/level_next_candle.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
NS = (1, 5, 15); FAM = ('TOUCH', 'REJECT', 'BREAK'); LV = ('PDH', 'PDL', 'PDC', 'ONH', 'ONL', 'OPEN', 'ORH', 'ORL', 'PHH', 'PHL', 'VWAP', 'RND')
def run(sym, tick, cost, rnd):
    B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int).values; B['m'] = (dt.dt.hour * 60 + dt.dt.minute).values
    B['wd'] = dt.dt.weekday.values
    o, h, l, c, v, d, m, wd = (B[k].values for k in ('o', 'h', 'l', 'c', 'v', 'd', 'm', 'wd'))
    rth = (m >= 570) & (m < 960) & (wd < 5)
    starts = np.flatnonzero(rth & ~np.r_[False, rth[:-1]])
    ev = []; ctl = {}
    prev = None; last_end = None
    for s in starts:
        e = s
        while e + 1 < len(m) and rth[e + 1] and d[e + 1] == d[s]: e += 1
        if e - s < 350: prev = None; last_end = e; continue
        H, L_, C, O, V, M = h[s:e + 1], l[s:e + 1], c[s:e + 1], o[s:e + 1], v[s:e + 1], m[s:e + 1]
        if prev is not None and last_end is not None:
            on = slice(last_end + 1, s); mo = m[on]; keep = (mo >= 1080) | (mo < 570)
            onh = h[on][keep].max() if keep.any() else np.nan; onl = l[on][keep].min() if keep.any() else np.nan
            pdh, pdl, pdc = prev; n = len(C)
            pv = np.cumsum((H + L_ + C) / 3 * np.maximum(V, 1)); vv = np.cumsum(np.maximum(V, 1)); vw = np.r_[np.nan, (pv / vv)[:-1]]
            orh = np.where(M >= 585, H[M < 585].max(), np.nan); orl = np.where(M >= 585, L_[M < 585].min(), np.nan)
            hr = M // 60; phh = np.full(n, np.nan); phl = np.full(n, np.nan)
            for hh in np.unique(hr):
                prv = (hr == hh - 1)
                if prv.sum() >= 20: phh[hr == hh] = H[prv].max(); phl[hr == hh] = L_[prv].min()
            win = ((M >= 571) & (M <= 690)) | ((M >= 900) & (M <= 950))
            const = lambda x: np.full(n, x, dtype=float)
            levels = {'PDH': const(pdh), 'PDL': const(pdl), 'PDC': const(pdc), 'ONH': const(onh), 'ONL': const(onl), 'OPEN': const(O[0]),
                      'ORH': orh, 'ORL': orl, 'PHH': phh, 'PHL': phl, 'VWAP': vw}
            fut = {N: np.r_[C[N:] - C[:-N], np.full(N, np.nan)] for N in NS}
            # control: every window bar, direction from its own last 5-bar move
            d5 = np.r_[np.full(5, np.nan), C[5:] - C[:-5]]
            for N in NS:
                ok = win & ~np.isnan(fut[N]) & ~np.isnan(d5) & (d5 != 0)
                sg = np.sign(d5[ok]); f = fut[N][ok]
                for hyp, x in (('B', -sg * f - cost), ('C', sg * f - cost)):
                    a = ctl.setdefault((d[s], hyp, N), [0, 0.0, 0.0]); a[0] += len(x); a[1] += x.sum(); a[2] += (x * x).sum()
            def touches(name, Lv, key):
                seen = set()
                for t in np.flatnonzero(win):
                    Lt = Lv[t]
                    if t == 0 or np.isnan(Lt) or C[t - 1] == Lt or not (L_[t] <= Lt <= H[t]): continue
                    k = key(t, Lt)
                    if k in seen: continue
                    seen.add(k); side = np.sign(C[t - 1] - Lt); rng = H[t] - L_[t]
                    wick = (Lt - L_[t]) if side > 0 else (H[t] - Lt)
                    back = np.sign(C[t] - Lt) == side; through = (C[t] - Lt) * side <= -tick
                    fams = [('TOUCH', 'B')]
                    if back and rng > 0 and wick >= 0.5 * rng: fams.append(('REJECT', 'B'))
                    if through: fams.append(('BREAK', 'C'))
                    for N in NS:
                        f = fut[N][t]
                        if np.isnan(f): continue
                        for fam, hyp in fams:
                            ev.append((name, fam, N, d[s], (side if hyp == 'B' else -side) * f - cost))
            for name, Lv in levels.items():
                touches(name, Lv, (lambda t, Lt, M=M: M[t] // 60) if name in ('PHH', 'PHL') else (lambda t, Lt: 0))
            # round numbers: every multiple of rnd inside the bar
            seen = set()
            for t in np.flatnonzero(win):
                if t == 0: continue
                for Lt in np.arange(np.ceil(L_[t] / rnd) * rnd, H[t] + 1e-9, rnd):
                    if Lt in seen or C[t - 1] == Lt: continue
                    seen.add(Lt); side = np.sign(C[t - 1] - Lt); rng = H[t] - L_[t]; wick = (Lt - L_[t]) if side > 0 else (H[t] - Lt)
                    fams = [('TOUCH', 'B')]
                    if np.sign(C[t] - Lt) == side and rng > 0 and wick >= 0.5 * rng: fams.append(('REJECT', 'B'))
                    if (C[t] - Lt) * side <= -tick: fams.append(('BREAK', 'C'))
                    for N in NS:
                        f = fut[N][t]
                        if np.isnan(f): continue
                        for fam, hyp in fams: ev.append(('RND', fam, N, d[s], (side if hyp == 'B' else -side) * f - cost))
        prev = (H.max(), L_.min(), C[-1]); last_end = e
    E = pd.DataFrame(ev, columns=['lv', 'fam', 'N', 'd', 'x'])
    K = pd.DataFrame([(k[0], k[1], k[2], *a) for k, a in ctl.items()], columns=['d', 'hyp', 'N', 'n', 's', 'ss'])
    return E, K
P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231), 'all': (20100101, 20261231)}
def cell(E, K, lv, fam, N, per):
    lo, hi = P[per]; x = E[(E.lv == lv) & (E.fam == fam) & (E.N == N) & (E.d >= lo) & (E.d <= hi)].x.values
    k = K[(K.hyp == ('C' if fam == 'BREAK' else 'B')) & (K.N == N) & (K.d >= lo) & (K.d <= hi)]
    n2 = k.n.sum(); m2 = k.s.sum() / n2; v2 = k.ss.sum() / n2 - m2 * m2
    if len(x) < 30: return len(x), np.nan, m2, np.nan
    m1 = x.mean(); t = (m1 - m2) / np.sqrt(x.var() / len(x) + v2 / n2)
    return len(x), m1, m2, t
NQ = run('NQ', 0.25, 0.25, 100.0); ES = run('ES', 0.25, 0.10, 25.0)
L = [__doc__.strip().splitlines()[0], 'net pts per trade after cost (NQ 0.25, ES 0.10); ctl = same idea on every bar in the same hours; t = (touch − ctl) 2010-19', '']
L.append(f'{"level":5s} {"family":6s} {"N":>2s} | ' + ' | '.join(f'{p}: {"n":>5s} {"net":>6s} {"ctl":>6s}' for p in ('2010-19', '2020-26', '2025-26')) + f' | {"t":>5s} | ES all: {"n":>5s} {"net":>6s} {"ctl":>6s} | verdict')
passes = []
for lv in LV:
    for fam in FAM:
        for N in NS:
            z = {p: cell(*NQ, lv, fam, N, p) for p in ('2010-19', '2020-26', '2025-26')}; es = cell(*ES, lv, fam, N, 'all')
            a, b, c3 = z['2010-19'], z['2020-26'], z['2025-26']
            ok = (a[1] > 0 and a[1] > a[2] and a[3] >= 3 and b[1] > 0 and b[1] > b[2] and c3[1] >= 0 and es[1] > 0 and es[1] > es[2])
            if ok: passes.append(f'{lv} {fam} N={N}')
            L.append(f'{lv:5s} {fam:6s} {N:2d} | ' + ' | '.join(f'{p}: {z[p][0]:5d} {z[p][1]:+6.2f} {z[p][2]:+6.2f}' for p in z) + f' | {a[3]:+5.1f} | ES all: {es[0]:5d} {es[1]:+6.2f} {es[2]:+6.2f} | {"PASS" if ok else ""}')
L += ['', f'PASS cells: {len(passes)} of {len(LV) * len(FAM) * len(NS)}: ' + (', '.join(passes) if passes else 'none')]
# descriptive: raw hit rate (before cost) for TOUCH N=1 / 5, all levels pooled, NQ
for N in (1, 5):
    x = NQ[0][(NQ[0].fam == 'TOUCH') & (NQ[0].N == N)].x.values + 0.25
    L.append(f'descriptive NQ all levels TOUCH N={N}: bounce share {100 * (x > 0).mean():.1f} %, flat {100 * (x == 0).mean():.1f} %, mean {x.mean():+.2f} pts before cost (n {len(x)})')
open(f'{OUT}/level_next_candle.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[-8:]))
