#!/usr/bin/env python3
"""prerelease_drift.py — 2026-11-03, research/preregistered/2026-11-03_prerelease_drift.md. Read-only."""
import numpy as np, collections, math, statistics as st, datetime as dt, bisect
ROOT = '/home/theone/Desktop/rithmic_engine'; rng = np.random.default_rng(20261103)
a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
t = a[:, 0].astype(np.int64); O, H, L, C, V = a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5]
day = t // 86400; mod = (t % 86400) // 60; ANOW, COST = 307.0, 1.5
rth = (mod >= 570) & (mod < 960)
rh = collections.defaultdict(lambda: -1e18); rl = collections.defaultdict(lambda: 1e18); rn = collections.Counter()
for d, h, l in zip(day[rth], H[rth], L[rth]):
    d = int(d); rn[d] += 1; rh[d] = max(rh[d], h); rl[d] = min(rl[d], l)
rd = sorted(d for d in rn if rn[d] >= 300); atr = {}
for i in range(14, len(rd)): atr[rd[i]] = sum(rh[x] - rl[x] for x in rd[i - 14:i]) / 14   # known before day rd[i]
ak = sorted(atr)
want = {480: 'o0800', 508: 'c0828', 509: 'o0829', 515: 'o0835', 570: 'o0930', 600: 'o1000'}
P = collections.defaultdict(dict); vol = collections.defaultdict(dict)
sel = (mod >= 480) & (mod <= 600)
for d, m, o, c, v in zip(day[sel], mod[sel], O[sel], C[sel], V[sel]):
    d = int(d); m = int(m); vol[d][m] = v
    if m in want: P[d][want[m]] = c if m == 508 else o
rows = []
for d, p in P.items():
    if len(p) < 6: continue
    j = bisect.bisect_right(ak, d) - 1
    if j < 0 or d - ak[j] > 5: continue
    A = atr[ak[j]]; date = dt.date(1970, 1, 1) + dt.timedelta(days=d)
    if date.year < 2011 or date.weekday() > 4: continue
    pre = [vol[d].get(m, 0) for m in range(500, 510)]; post = vol[d].get(510, 0) + vol[d].get(511, 0)
    spike = post / 2 > 4 * max(1.0, np.mean(pre))
    st_ = 'CLAIMS' if date.weekday() == 3 else 'NFP' if (date.weekday() == 4 and date.day <= 7) else 'ALL'
    rows.append((int(date.strftime('%Y%m%d')), st_, spike, A, p))
era = lambda y: 'e1' if y <= 20181231 else 'e2' if y <= 20241231 else 'ho'
def tstat(v): v = np.asarray(v); return v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 else float('nan')
print(f'{len(rows)} weekdays; today-points after honest cost (1.5 pt at that day\'s price; +1 pt on the 08:35 exit)')
print(f"{'set':7} {'thr':4} {'exit':5} | {'n/yr':>5} {'win%':>5} {'11-18':>6} {'19-24':>6} {'t fit':>6} {'ho 25-26':>8} {'n ho':>4} {'gross fit':>9} {'ctrl%':>5}  verdict")
res = {}
for sname in ('CLAIMS', 'NFP', 'ALL', 'SPIKE*'):
    for thr in (0.0, 0.02, 0.05):
        for ex in ('o0835', 'o0930', 'o1000'):
            out = []
            for y, s_, sp, A, p in rows:
                if (sname == 'SPIKE*' and not sp) or (sname != 'SPIKE*' and s_ != sname): continue
                sig = p['c0828'] - p['o0800']
                if sig == 0 or abs(sig) < thr * A: continue
                side = 1 if sig > 0 else -1; k = ANOW / A
                g = side * (p[ex] - p['o0829']) * k; c = (COST + (1.0 if ex == 'o0835' else 0)) * k
                out.append((y, g - c, -g - c, g))
            fit = [x for x in out if x[0] <= 20241231]; ho = [x[1] for x in out if x[0] >= 20250101]
            if len(fit) < 30: print(f'{sname:7} {thr:4.2f} {ex:5} | too few'); continue
            R = np.array([x[1] for x in fit]); Oo = np.array([x[2] for x in fit])
            e1 = [x[1] for x in fit if era(x[0]) == 'e1']; e2 = [x[1] for x in fit if era(x[0]) == 'e2']
            ctrl = 100 * np.mean([np.where(rng.random(len(R)) < 0.5, R, Oo).mean() < R.mean() for _ in range(400)])
            nyr = len(fit) / 14.0; tt = tstat(R); mh = np.mean(ho) if ho else float('nan')
            res[(sname, thr, ex)] = R.mean()
            ok = (tt >= 3 and np.mean(e1) > 0 and np.mean(e2) > 0 and mh > 0 and nyr >= (30 if sname == 'CLAIMS' else 8) and ctrl >= 95
                  and sname in ('CLAIMS', 'NFP'))
            print(f'{sname:7} {thr:4.2f} {ex:5} | {nyr:5.0f} {100*np.mean(R > 0):5.1f} {np.mean(e1):+6.1f} {np.mean(e2):+6.1f} {tt:+6.2f} '
                  f'{mh:+8.1f} {len(ho):4d} {np.mean([x[3] for x in fit]):+9.1f} {ctrl:5.0f}  {"CANDIDATE?" if ok else "fail"}', flush=True)
print('\nset minus ALL control (fit mean, same thr/exit):')
for k, v in res.items():
    if k[0] in ('CLAIMS', 'NFP') and ('ALL',) + k[1:] in res: print(f'  {k}: {v - res[("ALL",) + k[1:]]:+.1f}')
