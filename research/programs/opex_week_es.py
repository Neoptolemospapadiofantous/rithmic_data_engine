#!/usr/bin/env python3
"""opex_week_es.py — research/preregistered/2026-11-06_opex_week_es.md. Read-only. ES replication of battery 9 N2 + NQ quarterly/monthly split."""
import csv, datetime as dt, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; OUT = f'{ROOT}/research/programs/out/flag_pullback'; rng = np.random.default_rng(20261106)
def opex(d):
    x = dt.date(d // 10000, d // 100 % 100, d % 100); f = dt.date(x.year, x.month, 15); f += dt.timedelta(days=(4 - f.weekday()) % 7)
    return 0 <= (f - x).days <= 4
def rows(sym):
    D = G.load(sym); A = G.atr_series(D); now = A[max(A)]; out = []
    for a in csv.reader(open(f'{OUT}/{sym.lower()}_break.csv')):
        d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
        if d in A and R > 0: out.append((d, float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * now / A[d])))
    return out
E = rows('ES')
def diff(L, lo, hi):
    a = [r for d, r in L if lo <= d <= hi and not opex(d)]; b = [r for d, r in L if lo <= d <= hi and opex(d)]
    return st.mean(a), len(a), st.mean(b), len(b)
for g, lo, hi in (('2010-18', 20100701, 20181231), ('2019-26', 20190101, 20261231)):
    a, na, b, nb = diff(E, lo, hi); print(f'ES {g}: not OPEX week {a:+.3f} (n {na})  OPEX week {b:+.3f} (n {nb})  diff {a - b:+.3f}')
lab = np.array([opex(d) for d, _ in E]); rr = np.array([r for _, r in E]); yr = np.array([d // 10000 for d, _ in E])
obs = rr[~lab].mean() - rr[lab].mean(); null = []
for _ in range(5000):
    l2 = lab.copy()
    for y in np.unique(yr): i = np.nonzero(yr == y)[0]; l2[i] = rng.permutation(lab[i])
    null.append(rr[~l2].mean() - rr[l2].mean())
p = float((np.array(null) >= obs).mean())
d1 = diff(E, 20100701, 20181231); d2 = diff(E, 20190101, 20261231)
print(f'ES 2010-26 diff {obs:+.3f}, p {p:.4f} → {"PASS" if d1[0] > d1[2] and d2[0] > d2[2] and p <= 0.05 else "FAIL"}')
N = rows('NQ')
for nm, f in (('quarterly OPEX week', lambda d: opex(d) and (d // 100 % 100) % 3 == 0), ('monthly OPEX week', lambda d: opex(d) and (d // 100 % 100) % 3 != 0)):
    for g, lo, hi in (('2010-18', 20100701, 20181231), ('2019-26', 20190101, 20261231)):
        v = [r for d, r in N if lo <= d <= hi and f(d)]; print(f'NQ {nm} {g}: {st.mean(v):+.3f} R (n {len(v)})')
