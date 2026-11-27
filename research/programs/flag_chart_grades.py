#!/usr/bin/env python3
"""flag_chart_grades.py — research/preregistered/2026-11-06_flag_chart_grades.md. Read-only.
Per-chart A-E grades of arm D's gap-side wick flags (ridge on the 12 entry features, expanding window, quintile grades), discard D-E."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
SESS = [d for d in sorted(AN) if d >= 20100701 and (d, 'RTH') in NQ]
T = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_battery2/base_feat.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if d in AN and R > 0:
        tf = int(a[12]); T.append(dict(d=d, y=d // 10000, tf=tf, grp='1m' if tf == 1 else '2m' if tf == 2 else '3-5m',
                                      x=np.array([float(v) for v in a[13:25]]),
                                      r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d])))
def grade_all(groupby):
    for t in T: t.pop('g_' + groupby, None)
    for Y in range(2015, 2027):
        groups = {t['grp'] if groupby == 'chart' else 'all' for t in T}
        for g in groups:
            key = (lambda t: t['grp'] == g) if groupby == 'chart' else (lambda t: True)
            tr = [t for t in T if t['y'] < Y and key(t)]; te = [t for t in T if t['y'] == Y and key(t)]
            if len(tr) < 60 or not te: continue
            X = np.array([t['x'] for t in tr]); mu, sd = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sd
            y = np.array([t['r'] for t in tr]); lam = 10 * Z.shape[1]
            b = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
            cuts = np.percentile(Z @ b, [20, 40, 60, 80])
            for t in te:
                s = ((t['x'] - mu) / sd) @ b; t['g_' + groupby] = 'EDCBA'[int(np.searchsorted(cuts, s))]
def sess(keep):
    s = dict.fromkeys(SESS, 0.0)
    for t in T:
        if t['d'] in s and keep(t): s[t['d']] += t['r']
    return s
grade_all('chart'); grade_all('pooled')
B = sess(lambda t: True)
G1 = sess(lambda t: t.get('g_chart', 'A') in 'ABC'); G2 = sess(lambda t: t.get('g_pooled', 'A') in 'ABC')
print('R per trade by grade (graded years only)')
for grp in ('1m', '2m', '3-5m'):
    for g, lo, hi in ERAS[1:]:
        line = f'  {grp:5} {g}: '
        for gr in 'ABCDE':
            v = [t['r'] for t in T if t['grp'] == grp and lo <= t['d'] <= hi and t.get('g_chart') == gr]
            line += f'{gr} {st.mean(v) if v else float("nan"):+.2f} (n {len(v)})  '
        print(line)
for nm, X, ref in (('G1 per-chart grades, take A-C', G1, B), ('G2 pooled model, take A-C', G2, B), ('G1 vs G2', G1, G2)):
    per = [st.mean([X[d] - ref[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS[1:]]
    dd = np.array([X[d] - ref[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    print(f'{nm:30} per session: 2019-22 {per[0]:+.4f}  2023-26 {per[1]:+.4f}  p {float((boot <= 0).mean()):.4f}')
kept = sum(1 for t in T if t['d'] >= 20190101 and t.get('g_chart', 'A') in 'ABC'); tot = sum(1 for t in T if t['d'] >= 20190101)
print(f'G1 keeps {kept} of {tot} trades 2019-26')
