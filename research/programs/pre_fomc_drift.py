#!/usr/bin/env python3
"""pre_fomc_drift.py — 2026-11-01, research/preregistered/2026-11-01_pre_fomc_drift.md. Read-only on data/edge_lab/cache/NQ.csv + fomc.txt."""
import numpy as np, collections, statistics as st, math
ROOT = '/home/theone/Desktop/rithmic_engine'
a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
fomc = {int(np.datetime64(l.strip(), 'D').astype(int)) for l in open(f'{ROOT}/data/edge_lab/cache/fomc.txt') if l.strip()}
def ymd(d): return str(np.datetime64(int(d), 'D'))
def year(d): return int(ymd(d)[:4])
D = collections.defaultdict(dict)
for i in np.where((mod >= 570) & (mod < 960))[0]: D[int(day[i])][int(mod[i])] = i
days = [d for d in sorted(D) if 570 in D[d] and len(D[d]) >= 350]
rng = {d: float(a[[D[d][m] for m in D[d]], 2].max() - a[[D[d][m] for m in D[d]], 3].min()) for d in days}
def px(d, m):                      # open of the first bar at/after minute m (same RTH day), else None
    for q in range(m, m + 6):
        if q in D[d]: return a[D[d][q], 1]
    return None
def close(d): return a[D[d][max(D[d])], 4]
W = {'W1 14:00 D-1 → 14:00 D (overnight)': lambda p, d: (px(p, 840), px(d, 840)),
     'W2 09:30 → 13:55 D (legal)':         lambda p, d: (px(d, 570), px(d, 835)),
     'W3 14:00 → 15:55 D-1':               lambda p, d: (px(p, 840), px(p, 955)),
     'W4 14:05 → 15:55 D (statement)':     lambda p, d: (px(d, 845), px(d, 955))}
def era(y): return '2010-15' if y <= 2015 else '2016-19' if y <= 2019 else '2020-24' if y <= 2024 else '2025-26'
def tstat(x): return st.mean(x) / (st.pstdev(x) / math.sqrt(len(x))) if len(x) > 2 and st.pstdev(x) > 0 else float('nan')
res = {k: {'f': collections.defaultdict(list), 'n': collections.defaultdict(list)} for k in W}
for i in range(15, len(days)):
    d, p = days[i], days[i - 1]
    if (d - p) > 5: continue
    atr = st.mean(rng[x] for x in days[i - 14:i]); cost = 1.0 * atr / 441.0
    for k, f in W.items():
        e, x = f(p, d)
        if e is None or x is None: continue
        r = (x - e - cost) / atr
        (res[k]['f'] if d in fomc else res[k]['n'])[era(year(d))].append(r)
print('NQ, long, in ATR units (14 prior RTH ranges), cost 1 pt scaled; FOMC days vs all other days, same window')
print(f"{'window':38} {'era':8} {'FOMC n':>6} {'mean':>7} {'t':>5} | {'other n':>7} {'mean':>7} | {'diff':>6}")
verdict = {}
for k in W:
    allf = []; eras_pos = True; diffs = {}
    for e in ('2010-15', '2016-19', '2020-24', '2025-26'):
        F = res[k]['f'][e]; N = res[k]['n'][e]
        if not F: continue
        allf += F if e != '2025-26' else []
        diffs[e] = st.mean(F) - st.mean(N)
        eras_pos &= st.mean(F) > 0
        print(f"{k:38} {e:8} {len(F):6} {st.mean(F):+7.3f} {tstat(F):5.2f} | {len(N):7} {st.mean(N):+7.3f} | {diffs[e]:+6.3f}")
    F2 = res[k]['f']['2010-15'] + res[k]['f']['2016-19'] + res[k]['f']['2020-24']; N2 = res[k]['n']['2010-15'] + res[k]['n']['2016-19'] + res[k]['n']['2020-24']
    F3 = res[k]['f']['2020-24'] + res[k]['f']['2025-26']; N3 = res[k]['n']['2020-24'] + res[k]['n']['2025-26']
    d1 = st.mean(F2) - st.mean(N2); d2 = st.mean(F3) - st.mean(N3)
    ok = eras_pos and tstat(F2) >= 2 and d1 >= 0.10 and d2 >= 0.10
    print(f"{k:38} {'2010-24':8} {len(F2):6} {st.mean(F2):+7.3f} {tstat(F2):5.2f} | {len(N2):7} {st.mean(N2):+7.3f} | {d1:+6.3f}   2020-26 diff {d2:+.3f}  → {'PASS' if ok else 'FAIL'}")
