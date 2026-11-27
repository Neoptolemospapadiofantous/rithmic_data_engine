#!/usr/bin/env python3
"""flag_battery11.py — research/preregistered/2026-11-06_flag_battery11.md. Read-only.
L1 Arévalo et al. 2017 dual-EMA trend filter, L2 Zarattini-Aziz-Barbon noise area — on arm D's gap-side wick flags."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; rng = np.random.default_rng(20261106); ALPHA = 0.025
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
days = sorted(d for (d, s) in NQ if s == 'RTH'); ix = {d: i for i, d in enumerate(days)}
def mins(h): a, b = map(int, h.split(':')); return a * 60 + b - 570
T = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_battery2/base_feat.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if d in AN and R > 0:
        T.append(dict(d=d, dir=1 if a[2] == 'LONG' else -1, k=mins(a[3]), r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d])))
# 15-minute RTH closes across days and their EMA(50); daily RTH closes and EMA(10)
q_ts, q_c = [], []; dclose = {}
for d in days:
    c = NQ[(d, 'RTH')]['c']
    for j in range(15, 391, 15):
        x = c[j - 15:j]; x = x[~np.isnan(x)]
        if len(x): q_ts.append((d, j)); q_c.append(x[-1])
    cc = c[~np.isnan(c)]
    if len(cc): dclose[d] = cc[-1]
def ema(v, n):
    out = np.empty(len(v)); a = 2 / (n + 1); e = v[0]
    for i, x in enumerate(v): e = a * x + (1 - a) * e if i else x; out[i] = e
    return out
qe = ema(np.array(q_c), 50); QPOS = {k: i for i, k in enumerate(q_ts)}
dd_ = [d for d in days if d in dclose]; de = ema(np.array([dclose[d] for d in dd_]), 10); DE = {d: de[i] for i, d in enumerate(dd_)}
def L1(t):
    d, k = t['d'], t['k']; c = NQ[(d, 'RTH')]['c']
    if k < 1 or np.isnan(c[k - 1]): return None
    j = (k // 15) * 15                             # last COMPLETED 15-minute bar of today, else yesterday's last
    key = (d, j) if j >= 15 else None
    if key is None or key not in QPOS:
        i = ix[d] - 1
        if i < 0: return None
        key = (days[i], 390)
        if key not in QPOS: return None
    i = ix[d] - 1
    if i < 0 or days[i] not in DE: return None
    px = c[k - 1]; return t['dir'] * (px - qe[QPOS[key]]) > 0 and t['dir'] * (px - DE[days[i]]) > 0
def L2(t):
    d, k = t['d'], t['k']; i = ix[d]
    if i < 15 or k < 1: return None
    a = NQ[(d, 'RTH')]; o = a['o'][0]; px = a['c'][k - 1]; pc = dclose.get(days[i - 1])
    if np.isnan(o) or np.isnan(px) or pc is None: return None
    m = k - 1; s = []
    for j in range(i - 14, i):
        b = NQ[(days[j], 'RTH')]
        if not np.isnan(b['o'][0]) and m < len(b['c']) and not np.isnan(b['c'][m]): s.append(abs(b['c'][m] / b['o'][0] - 1))
    if len(s) < 10: return None
    sg = st.mean(s); up = max(o, pc) * (1 + sg); lo = min(o, pc) * (1 - sg)
    return px > up if t['dir'] > 0 else px < lo
for nm, f in (('L1 Arévalo dual EMA agrees', L1), ('L2 outside the noise area', L2)):
    L = [(t, f(t)) for t in T]; L = [(t, x) for t, x in L if x is not None]
    res = {}; line = f'{nm:28}'
    for g, lo, hi in ERAS:
        a = [t['r'] for t, x in L if lo <= t['d'] <= hi and x]; b = [t['r'] for t, x in L if lo <= t['d'] <= hi and not x]
        res[g] = st.mean(a) - st.mean(b) if a and b else float('nan')
        line += f' | {g} kept {st.mean(a) if a else float("nan"):+.3f} (n {len(a)}) drop {st.mean(b) if b else float("nan"):+.3f} (n {len(b)})'
    te = [(t, x) for t, x in L if t['d'] >= 20190101]
    lv = np.array([x for _, x in te]); rr = np.array([t['r'] for t, _ in te]); yr = np.array([t['d'] // 10000 for t, _ in te])
    obs = rr[lv].mean() - rr[~lv].mean(); null = []
    for _ in range(5000):
        l2 = lv.copy()
        for y in np.unique(yr): i_ = np.nonzero(yr == y)[0]; l2[i_] = rng.permutation(lv[i_])
        null.append(rr[l2].mean() - rr[~l2].mean())
    p = float((np.array(null) >= obs).mean()); dt_ = float(rr[~lv].sum())
    ok = res['2019-22'] >= 0.15 and res['2023-26'] >= 0.15 and res['2010-18'] > 0 and p <= ALPHA and dt_ <= 0
    print(line + f'\n{"":28} 2019-26 kept − dropped {obs:+.3f}, p {p:.4f}, dropped total {dt_:+.1f} R → {"PASS" if ok else "FAIL"}')
