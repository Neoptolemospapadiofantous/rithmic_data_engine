#!/usr/bin/env python3
"""flag_trail_variants.py — research/preregistered/2026-11-08_flag_trail_variants.md. Read-only."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; O = f'{ROOT}/research/programs/out'; rng = np.random.default_rng(20261108); ALPHA = 0.0167
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
SESS = [d for d in sorted(AN) if (d, 'RTH') in NQ]
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
def load(path):
    T = []
    for a in csv.reader(open(path)):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d in AN and sp > 0: T.append(dict(d=d, why=a[11], r=float(a[9]) / sp - (1.36 + (0.5 if a[11] in ('stop', 'trail') else 0.0)) / (sp * NOW / AN[d])))
    return T
def sess(T):
    s = dict.fromkeys(SESS, 0.0)
    for t in T:
        if t['d'] in s: s[t['d']] += t['r']
    return s
B = load(f'{O}/flag_pullback/nq_break.csv'); SB = sess(B); SP = sess(load(f'{O}/flag_battery2/split.csv'))
print('note: trail exits are charged the stop slippage (0.5 pt) here — they are stop orders')
for nm, f in (('base measured move', None), ('T0 old trail (+1 R, chart bar)', 'T0'), ('T1 trail from the entry', 'T1'),
              ('T2 trail the previous 1-minute bar', 'T2'), ('T3 measured move, then trail', 'T3')):
    X = B if f is None else load(f'{O}/flag_trail_variants/{f}.csv'); SX = sess(X)
    line = f'{nm:36} n {len(X):4} R/trade ' + ' '.join(f'{st.mean([t["r"] for t in X if lo <= t["d"] <= hi]):+.3f}' for _, lo, hi in ERAS)
    line += f' | exits: ' + ', '.join(f'{w} {100 * st.mean(t["why"] == w for t in X):.0f}%' for w in ('stop', 'trail', 'target', 'eod') if any(t['why'] == w for t in X))
    if f:
        per = [st.mean([SX[d] - SB[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
        dd = np.array([SX[d] - SB[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
        p = float((boot <= 0).mean()); vs = [st.mean([SX[d] - SP[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
        verdict = '' if f == 'T0' else (' → PASS' if per[1] > 0 and per[2] > 0 and p <= ALPHA else ' → FAIL')
        line += f'\n{"":36} per session vs base ' + ' / '.join(f'{v:+.4f}' for v in per) + f'  p {p:.4f}{verdict} | vs split ' + ' / '.join(f'{v:+.4f}' for v in vs)
    print(line)
