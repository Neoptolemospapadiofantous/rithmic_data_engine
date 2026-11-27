#!/usr/bin/env python3
"""m10_grid.py — 2026-11-19, research/preregistered/2026-11-19_param_grid_faster_trigger.md part A. Read-only. Output out/m10_grid.txt."""
import itertools, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute; B['wd'] = dt.dt.weekday
Call = B.c.values
R_ = B[(B.m >= 570) & (B.m < 960) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]
TS = [580, 585, 590, 595, 600]; LBS = [15, 30, 45]; ERS = [0.20, 0.30, 0.40, 0.50]; STOPS = [0.10, 0.15, 0.20]
def unit(i0, p, d, R, m, h, l, c):
    ps = d * p; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 954: break
        last = i; a = min(d * h[i], d * l[i]); f = max(d * h[i], d * l[i])
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
        if f >= ps + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = d * c[last] - ps
    return ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2
N = len(days); dates = np.array([k for k, _ in days])
er = np.full((N, 5, 3), np.nan); sgn = np.zeros((N, 5, 3)); gate = np.zeros((N, 5, 3), bool); zz = np.full((N, 5, 3), np.nan); res = np.full((N, 5, 3, 3), np.nan)
for n in range(14, N):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv'); gi0 = g.index[0]
    if m[0] != 570: continue
    ATR = float(np.mean(rng[n - 14:n])); tp = (h + l + c) / 3; cv = np.maximum(np.cumsum(v), 1); vw = np.cumsum(tp * v) / cv; sd = np.sqrt(np.maximum(0, np.cumsum(tp * tp * v) / cv - vw * vw))
    pos = {mm: i for i, mm in enumerate(m)}; cache = {}
    for ti, T in enumerate(TS):
        if T not in pos or T - 1 not in pos: continue
        ie = pos[T]; ip = pos[T - 1]; G = gi0 + ip
        for li, LB in enumerate(LBS):
            if G < LB: continue
            seg = Call[G - LB:G + 1]; mv = seg[-1] - seg[0]; path = np.abs(np.diff(seg)).sum(); d = int(np.sign(mv))
            if d == 0 or path <= 0: continue
            er[n, ti, li] = abs(mv) / path; sgn[n, ti, li] = d; gate[n, ti, li] = (c[ip] - vw[ip]) * d > 0 and (c[ip] - o[0]) * d > 0
            zz[n, ti, li] = d * (c[ip] - vw[ip]) / sd[ip] if sd[ip] > 0 else 0.0
            for si, sm in enumerate(STOPS):
                k = (ti, d, si)
                if k not in cache: R = sm * ATR; cache[k] = (unit(ie, o[ie], d, R, m, h, l, c) - COST) / R
                res[n, ti, li, si] = cache[k]
cells = list(itertools.product(range(5), range(3), range(4), (True, False), (False, True), range(3)))
def series(cell):
    ti, li, ei, g_, zs, si = cell
    ok = (er[:, ti, li] >= ERS[ei]) & (gate[:, ti, li] if g_ else True) & ((zz[:, ti, li] <= 2) if zs else True) & ~np.isnan(res[:, ti, li, si])
    return np.where(ok, res[:, ti, li, si], np.nan)
S = np.array([series(c) for c in cells]); yr = dates // 10000
name = lambda c: f'{TS[c[0]] // 60:02d}:{TS[c[0]] % 60:02d} · {LBS[c[1]]}m · ER≥{ERS[c[2]]:.2f} · gates {"on" if c[3] else "off"} · 2SD skip {"on" if c[4] else "off"} · stop {STOPS[c[5]]:.2f}'
base = cells.index((4, 2, 1, True, False, 1))
P = {'2010-19': (2010, 2019), '2020-24': (2020, 2024), '2025-26': (2025, 2026)}
def desc(x, lo, hi):
    a = x[(yr >= lo) & (yr <= hi)]; a = a[~np.isnan(a)]; ny = hi - lo + 1 - (0.15 if hi == 2026 else 0) - (0.5 if lo == 2010 else 0)
    return f'{a.mean() if len(a) else float("nan"):+.3f} R/trade · {len(a) / ny:.0f}/yr · {a.sum() / ny:+.1f} R/yr'
tot = lambda x, lo, hi: np.nansum(x[(yr >= lo) & (yr <= hi)]) / (hi - lo + 1 - (0.15 if hi == 2026 else 0))
wf = np.full(N, np.nan); picks = []
for Y in range(2015, 2027):
    prior = yr < Y; cnt = (~np.isnan(S[:, prior])).sum(1); sc = np.where(cnt >= 60, np.nansum(S[:, prior], 1), -1e9); b = int(np.argmax(sc))
    wf[yr == Y] = S[b, yr == Y]; picks.append((Y, name(cells[b])))
L = [__doc__.strip().splitlines()[0], f'{len(cells)} cells, {N} sessions; net R at {COST} pt; exit = ATR scale-out', '']
L.append('BASE (today\'s rule)   ' + ' | '.join(f'{p}: {desc(S[base], *r)}' for p, r in P.items()))
L.append('WALK-FORWARD          ' + ' | '.join(f'{p}: {desc(wf, *r)}' for p, r in list(P.items())[1:]))
ok = all(tot(wf, *P[p]) >= 1.1 * tot(S[base], *P[p]) and np.nanmean(wf[(yr >= P[p][0]) & (yr <= P[p][1])]) > 0 for p in ('2020-24', '2025-26'))
L.append(f'VERDICT: {"PASS" if ok else "FAIL"} (walk-forward total R/yr vs base: 2020-24 {tot(wf, 2020, 2024):+.1f} vs {tot(S[base], 2020, 2024):+.1f}; 2025-26 {tot(wf, 2025, 2026):+.1f} vs {tot(S[base], 2025, 2026):+.1f})')
L += ['', 'cell picked for each year (best total R on all earlier years):'] + [f'  {y}: {nm}' for y, nm in picks]
L += ['', 'what each parameter value does — average over all cells with that value, total net R per year (2010-19 / 2020-24 / 2025-26) and R/trade 2020-26:']
for label, idx, vals in (('decision time', 0, [f'{t // 60:02d}:{t % 60:02d}' for t in TS]), ('lookback min', 1, LBS), ('ER threshold', 2, ERS), ('side gates', 3, {True: 'on', False: 'off'}), ('2 SD skip', 4, {False: 'off', True: 'on'}), ('stop × ATR', 5, STOPS)):
    for key in (vals if isinstance(vals, dict) else range(len(vals))):
        rows = [i for i, c in enumerate(cells) if c[idx] == key]; lab = vals[key]
        late = S[rows][:, yr >= 2020]
        L.append(f'  {label:14s} {str(lab):>6s}: ' + ' / '.join(f'{np.mean([tot(S[i], *r) for i in rows]):+6.1f}' for r in P.values()) + f'   R/trade {np.nanmean(late):+.3f}   trades/yr {np.mean((~np.isnan(late)).sum(1)) / 6.85:.0f}')
t1 = np.array([np.nansum(S[i][yr <= 2019]) for i in range(len(cells))]); t2 = np.array([np.nansum(S[i][yr >= 2020]) for i in range(len(cells))])
rho = pd.Series(t1).corr(pd.Series(t2), method='spearman'); bi = int(np.argmax(t1))
L += ['', f'does the ranking carry forward? Spearman of cell totals 2010-19 vs 2020-26: {rho:+.2f}; cells beating the base on total R in 2020-26: {int((t2 > t2[base]).sum())} of {len(cells)}',
      f'in-sample best 2010-19 (selection-biased): {name(cells[bi])} → ' + ' | '.join(f'{p}: {desc(S[bi], *r)}' for p, r in P.items())]
bj = int(np.argmax(t2)); L.append(f'hindsight best 2020-26 (NOT usable, shown for scale): {name(cells[bj])} → ' + ' | '.join(f'{p}: {desc(S[bj], *r)}' for p, r in P.items()))
open(f'{OUT}/m10_grid.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
