#!/usr/bin/env python3
"""flag_battery8.py — research/preregistered/2026-11-06_flag_battery8.md. Read-only.
The flag target (k × pole) chosen per regime bucket on 2010-18: T1 ATR regime, T2 forecast session size, T3 continuation so far, T4 time."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out'; ALPHA = 0.0125
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
src = open(f'{ROOT}/research/programs/range_forecast_gate.py').read().split('# trades')[0]   # the M_OPEN forecast, as fitted there
ns = {'__name__': 'rfg'}; exec(compile(src, 'range_forecast_gate.py', 'exec'), ns); PO = ns['PO']
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]; rng = np.random.default_rng(20261106)
SESS = [d for d in sorted(AN) if d >= 20100701 and (d, 'RTH') in NQ]; AD = sorted(AN)
ATRREL = {}
for i, d in enumerate(AD):
    if i >= 250: ATRREL[d] = AN[d] / float(np.median([AN[x] for x in AD[i - 250:i]]))
KS = ('0.75', '1', '1.25', '1.5', '2')
def rows(path):
    out = {}
    for a in csv.reader(open(path)):
        d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
        if d not in AN or R <= 0: continue
        out[(d, a[3], a[1])] = dict(d=d, hhmm=a[3], dir=1 if a[2] == 'LONG' else -1, ent=float(a[4]),
                                    r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d]))
    return out
T = {k: rows(f'{P}/flag_battery8/k{k}.csv') for k in KS}; BASE = T['1']
def cont(t):
    rth = NQ.get((t['d'], 'RTH')); m = int(t['hhmm'][:2]) * 60 + int(t['hhmm'][3:]) - 570
    if rth is None or m < 2: return np.nan
    h, l, c = np.nanmax(rth['h'][:m]), np.nanmin(rth['l'][:m]), rth['c'][m - 1]
    return t['dir'] * (c - rth['o'][0]) / (h - l) if h > l and c == c else np.nan
def tmin(t): return int(t['hhmm'][:2]) * 60 + int(t['hhmm'][3:])
VAL = {'T1 ATR regime': lambda t: ATRREL.get(t['d'], np.nan), 'T2 forecast session size': lambda t: PO.get(t['d'], np.nan),
       'T3 continuation so far': cont, 'T4 session time': tmin}
def sess(get):
    s = dict.fromkeys(SESS, 0.0)
    for key, t in BASE.items():
        x = get(key, t)
        if x is not None and t['d'] in s: s[t['d']] += x
    return s
SB = sess(lambda key, t: t['r'])
def era_r(k, keys, lo, hi):
    v = [T[k][x]['r'] for x in keys if x in T[k] and lo <= x[0] <= hi]; return st.mean(v) if v else float('nan')
# best single k on 2010-18
allk = list(BASE)
best1 = max(KS, key=lambda k: era_r(k, allk, 20100701, 20181231))
print('R per trade by k (all trades): ' + '  '.join(f'k {k}: ' + '/'.join(f'{era_r(k, allk, lo, hi):+.3f}' for _, lo, hi in ERAS) for k in KS))
print(f'best single k on 2010-18: {best1}')
SBEST = sess(lambda key, t: T[best1][key]['r'] if key in T[best1] else 0.0)
for nm, f in VAL.items():
    vals = {key: f(t) for key, t in BASE.items()}
    if nm == 'T4 session time': cuts = (10 * 60 + 15, 10 * 60 + 45)
    else:
        tr = [v for key, v in vals.items() if key[0] <= 20181231 and v == v]; cuts = tuple(np.percentile(tr, [100 / 3, 200 / 3]))
    def bucket(v): return None if v != v else (0 if v < cuts[0] else 1 if v < cuts[1] else 2)
    print(f'\n{nm}  (cuts {cuts[0]:.3f} / {cuts[1]:.3f})')
    pick = {}
    for b in range(3):
        keys = [key for key, v in vals.items() if bucket(v) == b]
        pick[b] = max(KS, key=lambda k: era_r(k, keys, 20100701, 20181231))
        print(f'  bucket {b} (n {len(keys)}): ' + '  '.join(f'k {k} ' + '/'.join(f'{era_r(k, keys, lo, hi):+.2f}' for _, lo, hi in ERAS) for k in KS) + f'  → pick k {pick[b]}')
    def rr(key, t):
        b = bucket(vals[key])
        if b is None: return t['r']   # no regime value → the base trade
        return T[pick[b]][key]['r'] if key in T[pick[b]] else 0.0
    SX = sess(rr)
    per = [st.mean([SX[d] - SB[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    per2 = [st.mean([SX[d] - SBEST[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    dd = np.array([SX[d] - SB[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean()); ok = per[1] > 0 and per[2] > 0 and p <= ALPHA and per2[1] > 0 and per2[2] > 0
    print(f'  per session vs base ' + '  '.join(f'{g} {v:+.4f}' for (g, _, _), v in zip(ERAS, per)) + f'  p {p:.4f}'
          f' | vs best single k {best1}: ' + '  '.join(f'{v:+.4f}' for v in per2) + f'  → {"PASS" if ok else "FAIL"}')
