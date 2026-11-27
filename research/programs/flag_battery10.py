#!/usr/bin/env python3
"""flag_battery10.py — research/preregistered/2026-11-06_flag_battery10.md. Read-only. Equity-curve gates on arm D's flags."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; rng = np.random.default_rng(20261106); ALPHA = 0.0167
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
SESS = [d for d in sorted(AN) if d >= 20100701 and (d, 'RTH') in NQ]
TR = {}
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_pullback/nq_break.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if d in AN and R > 0: TR.setdefault(d, []).append(float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d]))
B = {d: sum(TR.get(d, [])) for d in SESS}
def gate(kind):
    out = {}; flags = []; days = []; streak = 0
    for d in SESS:
        if kind == 'Q1': on = len(flags) < 20 or sum(flags[-20:]) > 0
        elif kind == 'Q2': on = len(days) < 60 or sum(days[-60:]) > 0
        else: on = streak < 3
        out[d] = B[d] if on else 0.0
        flags += TR.get(d, []); days.append(B[d])
        if d in TR: streak = streak + 1 if B[d] < 0 else 0
    return out
def maxdd(v): c = np.cumsum(v); return float(np.max(np.maximum.accumulate(c) - c))
print(f'base: ' + '  '.join(f'{g} {st.mean([B[d] for d in SESS if lo <= d <= hi]):+.4f} R/session' for g, lo, hi in ERAS) +
      f'  max drawdown 2019-26 {maxdd([B[d] for d in SESS if d >= 20190101]):.1f} R')
for k, nm in (('Q1', 'last 20 flags > 0'), ('Q2', 'last 60 sessions > 0'), ('Q3', 'skip after 3 losing days')):
    X = gate(k); off = [d for d in SESS if d in TR and X[d] == 0.0 and B[d] != 0.0]
    per = [st.mean([X[d] - B[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    dd = np.array([X[d] - B[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean()); ok = per[1] > 0 and per[2] > 0 and p <= ALPHA
    print(f'{k} {nm:26} gated flag-days {len(off)} of {len(TR)} | vs base ' + '  '.join(f'{g} {v:+.4f}' for (g, _, _), v in zip(ERAS, per)) +
          f'  p {p:.4f} | max drawdown 2019-26 {maxdd([X[d] for d in SESS if d >= 20190101]):.1f} R → {"PASS" if ok else "FAIL"}')
