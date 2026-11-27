#!/usr/bin/env python3
"""flag_battery4.py — research/preregistered/2026-11-06_flag_battery4.md. Read-only.
X1 second chance (out/flag_battery4/second.csv) and X2 every chart's flags as its own instance (chart1-5.csv summed) vs arm D's base."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
SESS = [d for d in sorted(AN) if d >= 20100701 and (d, 'RTH') in NQ]
def sess_r(paths):
    s = dict.fromkeys(SESS, 0.0); n = 0; n2 = 0; r2 = []
    for p in paths:
        for a in csv.reader(open(p)):
            d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
            if d not in s or R <= 0: continue
            r = float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d]); s[d] += r; n += 1
            if a[1].endswith('_2nd'): n2 += 1; r2.append((d, r))
    return s, n, n2, r2
B, nb, _, _ = sess_r([f'{ROOT}/research/programs/out/flag_pullback/nq_break.csv'])
X1, n1, n2, r2 = sess_r([f'{ROOT}/research/programs/out/flag_battery4/second.csv'])
X2, nx, _, _ = sess_r([f'{ROOT}/research/programs/out/flag_battery4/chart{t}.csv' for t in range(1, 6)])
print(f'base {nb} trades; X1 second chance {n1} trades ({n2} second chances: R per 2nd-chance trade ' +
      '  '.join(f'{g} {st.mean([r for d, r in r2 if lo <= d <= hi] or [float("nan")]):+.3f}' for g, lo, hi in ERAS) + f'); X2 all charts {nx} trades')
for nm, X in (('X1 second chance', X1), ('X2 every chart own instance', X2)):
    per = [st.mean([X[d] - B[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    dd = np.array([X[d] - B[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean()); ok = per[1] > 0 and per[2] > 0 and p <= 0.025
    worst_x = min(X[d] for d in SESS if d >= 20190101); worst_b = min(B[d] for d in SESS if d >= 20190101)
    sdx = np.std([X[d] for d in SESS if d >= 20190101]); sdb = np.std([B[d] for d in SESS if d >= 20190101])
    print(f'{nm:28} per session vs base: ' + '  '.join(f'{g} {v:+.4f}' for (g, _, _), v in zip(ERAS, per)) +
          f' | 2019-26 {dd.mean():+.4f} p {p:.4f} → {"PASS" if ok else "FAIL"}  | worst day 2019-26 {worst_x:+.2f} R vs base {worst_b:+.2f}, day sd {sdx:.2f} vs {sdb:.2f}')
print('\nrisk-adjusted (per session, 2019-26): mean / sd and mean / |worst day|')
for nm, X in (('base', B), ('X1 second chance', X1), ('X2 every chart', X2)):
    v = np.array([X[d] for d in SESS if d >= 20190101])
    print(f'  {nm:18} mean {v.mean():+.4f} R  sd {v.std():.3f}  mean/sd {v.mean() / v.std():.4f}  worst {v.min():+.2f}  '
          f'max drawdown {float(np.max(np.maximum.accumulate(np.cumsum(v)) - np.cumsum(v))):.1f} R  total {v.sum():+.0f} R')
