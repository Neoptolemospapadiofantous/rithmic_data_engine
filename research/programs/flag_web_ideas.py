#!/usr/bin/env python3
"""flag_web_ideas.py — research/preregistered/2026-11-06_flag_web_ideas.md. Read-only.
Published flag guidance (volume in the flag, falling-then-rising volume, shallow pullback, short flag, shallow pre-pole rise, pole RVOL)
as filters on arm D's gap-side wick flags."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; O = f'{ROOT}/research/programs/out/flag_battery2'; rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
def mins(hhmm): h, m = map(int, hhmm.split(':')); return h * 60 + m - 570
T = []
for a in csv.reader(open(f'{O}/base_feat.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5])); rth = NQ.get((d, 'RTH'))
    if d not in AN or R <= 0 or rth is None or np.isnan(rth['o'][0]): continue
    tf, mm, pb, fb, pull = int(a[12]), int(a[13]), int(a[14]), int(a[15]), float(a[17])
    end = mm + 1; fs = end - fb * tf; ps = fs - pb * tf; v = rth['v']
    vpm = lambda x0, x1: float(np.nansum(v[x0:x1])) / (x1 - x0) if 0 <= x0 < x1 <= len(v) else np.nan
    pole, flag, wick = vpm(ps, fs), vpm(fs, end), vpm(end - tf, end)
    half = fs + (end - fs) // 2
    first, second = vpm(fs, half), vpm(half, end) if half < end else np.nan
    pre = vpm(0, ps) if ps > 5 else np.nan
    di = 1 if a[2] == 'LONG' else -1
    pre_rise = di * (rth['o'][ps] - rth['o'][0]) / AN[d] if 0 <= ps < len(rth['o']) else np.nan
    T.append(dict(d=d, r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d]),
                  W1=(flag < pole) if pole == pole and flag == flag else None,
                  W2=(first > second and wick > flag) if all(x == x for x in (first, second, wick, flag)) else None,
                  W3=pull <= 0.34, fb=fb, pre_rise=pre_rise,
                  W6=(pole >= 1.5 * pre) if pre == pre and pre > 0 and pole == pole else None))
med_fb = st.median(t['fb'] for t in T if t['d'] <= 20181231)
med_pr = st.median(t['pre_rise'] for t in T if t['d'] <= 20181231 and t['pre_rise'] == t['pre_rise'])
for t in T:
    t['W4'] = t['fb'] <= med_fb; t['W5'] = (t['pre_rise'] <= med_pr) if t['pre_rise'] == t['pre_rise'] else None
NAMES = dict(W1='flag volume below pole volume', W2='volume falls then rises', W3='shallow pullback ≤ 34 %', W4='short flag ≤ median bars',
             W5='shallow rise before the pole', W6='pole RVOL ≥ 1.5×')
print(f'{len(T)} trades\n')
for k, nm in NAMES.items():
    L = [(t, t[k]) for t in T if t[k] is not None]; res = {}; line = f'{k} {nm:32}'
    for g, lo, hi in ERAS:
        a = [t['r'] for t, v in L if lo <= t['d'] <= hi and v]; b = [t['r'] for t, v in L if lo <= t['d'] <= hi and not v]
        res[g] = st.mean(a) - st.mean(b) if a and b else float('nan')
        line += f'  {g} kept {st.mean(a) if a else float("nan"):+.3f} (n {len(a)}) drop {st.mean(b) if b else float("nan"):+.3f} (n {len(b)})'
    test = [(t, v) for t, v in L if t['d'] >= 20190101]
    lab = np.array([bool(v) for _, v in test]); rr = np.array([t['r'] for t, _ in test]); yrs = np.array([t['d'] // 10000 for t, _ in test])
    obs = rr[lab].mean() - rr[~lab].mean(); null = []
    for _ in range(5000):
        l2 = lab.copy()
        for y in np.unique(yrs): idx = np.nonzero(yrs == y)[0]; l2[idx] = rng.permutation(lab[idx])
        if l2.any() and (~l2).any(): null.append(rr[l2].mean() - rr[~l2].mean())
    p = float((np.array(null) >= obs).mean()); dropped = float(rr[~lab].sum())
    ok = res['2019-22'] >= 0.15 and res['2023-26'] >= 0.15 and res['2010-18'] > 0 and p <= 0.0083 and dropped <= 0
    print(line + f'\n      2019-26 kept − dropped {obs:+.3f}, p {p:.4f}, dropped total {dropped:+.1f} R → {"PASS" if ok else "FAIL"}')
