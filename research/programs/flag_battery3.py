#!/usr/bin/env python3
"""flag_battery3.py — research/preregistered/2026-11-06_flag_battery3.md. Read-only.
B1 attempt cap, B2 window thirds, B3 weekday, B4 fast pole, B5 nested 1-2 m confirmation, B6 gap not half filled, B7 small yesterday."""
import csv, datetime as dt, math, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; O = f'{ROOT}/research/programs/out/flag_battery2'; rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
def rth(d):
    a = NQ.get((d, 'RTH')); return a if a is not None and not np.isnan(a['o'][0]) else None
def mins(hhmm): h, m = map(int, hhmm.split(':')); return h * 60 + m - 570
T = []
for a in csv.reader(open(f'{O}/base_feat.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if d not in AN or R <= 0: continue
    T.append(dict(d=d, dir=1 if a[2] == 'LONG' else -1, k=mins(a[3]), ent=float(a[4]), tf=int(a[1].split('_')[-1][:-1]),
                  mm=int(a[13]), pole_bars=int(a[14]), flag_bars=int(a[15]),
                  r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d])))
G12 = {}
for a in csv.reader(open(f'{O}/tf12.csv')): G12.setdefault(int(a[0]), []).append((1 if a[2] == 'LONG' else -1, mins(a[3])))
days = sorted(d for d in AN if (d, 'RTH') in NQ); prev = {days[i]: days[i - 1] for i in range(1, len(days))}
SESS = [d for d in days if d >= 20100701]
def perm_p(labv, rr, yrs, obs):
    null = []
    for _ in range(5000):
        l2 = labv.copy()
        for y in np.unique(yrs): idx = np.nonzero(yrs == y)[0]; l2[idx] = rng.permutation(labv[idx])
        if l2.any() and (~l2).any(): null.append(rr[l2].mean() - rr[~l2].mean())
    return np.array(null)
def era_mean(rows, f=lambda t: True):
    return [st.mean([t['r'] for t in rows if lo <= t['d'] <= hi and f(t)] or [float('nan')]) for _, lo, hi in ERAS]
print(f'base {len(T)} trades: ' + '  '.join(f'{g} {v:+.3f}' for (g, _, _), v in zip(ERAS, era_mean(T))) + '\n')

# B1
print('B1 ATTEMPT CAP — per SESSION R vs the base (≤ 5, stop once green)')
byd = {}
for t in sorted(T, key=lambda x: (x['d'], x['k'])): byd.setdefault(t['d'], []).append(t)
base_s = {d: sum(t['r'] for t in byd.get(d, [])) for d in SESS}
for N in (1, 2, 3):
    cap_s = {d: sum(t['r'] for t in byd.get(d, [])[:N]) for d in SESS}
    per = [st.mean([cap_s[d] - base_s[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    dd = np.array([cap_s[d] - base_s[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean()); ok = per[1] > 0 and per[2] > 0 and p <= 0.005
    print(f'  first {N}: ' + '  '.join(f'{g} {v:+.4f}' for (g, _, _), v in zip(ERAS, per)) + f'  | 2019-26 {dd.mean():+.4f} p {p:.4f} → {"PASS" if ok else "FAIL"}')
print('  trades per flag-day: ' + ', '.join(f'{n}: {sum(1 for v in byd.values() if len(v) == n)}' for n in range(1, 6)))

def group_test(name, groups):
    print(f'\n{name} — R per trade')
    for gname, f in groups:
        vals = era_mean(T, f); other = era_mean(T, lambda t, f=f: not f(t))
        test = [t for t in T if t['d'] >= 20190101]; labv = np.array([f(t) for t in test]); rr = np.array([t['r'] for t in test])
        yrs = np.array([t['d'] // 10000 for t in test]); obs = rr[labv].mean() - rr[~labv].mean(); null = perm_p(labv, rr, yrs, obs)
        p_worse = float((null <= obs).mean()); drop = all(v <= 0 for v in vals) and p_worse <= 0.005
        print(f'  {gname:14} ' + '  '.join(f'{g} {v:+.3f}' for (g, _, _), v in zip(ERAS, vals)) + f'  (n {sum(1 for t in T if f(t))}; others ' +
              '/'.join(f'{v:+.2f}' for v in other) + f')  worse-than-others p {p_worse:.3f} → {"DROP" if drop else "keep"}')
group_test('B2 WINDOW THIRDS', [('09:45-09:59', lambda t: t['k'] < 30), ('10:00-10:29', lambda t: 30 <= t['k'] < 60), ('10:30-11:00', lambda t: t['k'] >= 60)])
wd = lambda t: dt.date(t['d'] // 10000, t['d'] // 100 % 100, t['d'] % 100).weekday()
group_test('B3 WEEKDAY', [('Monday', lambda t: wd(t) == 0), ('Tue-Thu', lambda t: wd(t) in (1, 2, 3)), ('Friday', lambda t: wd(t) == 4)])

def filt(name, fn):
    L = [(t, fn(t)) for t in T]; L = [(t, v) for t, v in L if v is not None]
    res = {}; line = f'{name:36}'
    for g, lo, hi in ERAS:
        a = [t['r'] for t, v in L if lo <= t['d'] <= hi and v]; b = [t['r'] for t, v in L if lo <= t['d'] <= hi and not v]
        res[g] = st.mean(a) - st.mean(b) if a and b else float('nan')
        line += f'  {g} kept {st.mean(a) if a else float("nan"):+.3f} (n {len(a)}) drop {st.mean(b) if b else float("nan"):+.3f} (n {len(b)})'
    test = [(t, v) for t, v in L if t['d'] >= 20190101]
    labv = np.array([v for _, v in test]); rr = np.array([t['r'] for t, _ in test]); yrs = np.array([t['d'] // 10000 for t, _ in test])
    obs = rr[labv].mean() - rr[~labv].mean(); null = perm_p(labv, rr, yrs, obs); p = float((null >= obs).mean())
    dropped = float(rr[~labv].sum()); ok = res['2019-22'] >= 0.15 and res['2023-26'] >= 0.15 and res['2010-18'] > 0 and p <= 0.005 and dropped <= 0
    print(line + f'\n      2019-26 kept − dropped {obs:+.3f}, p {p:.4f}, dropped total {dropped:+.1f} R → {"PASS" if ok else "FAIL"}')
print('\nFILTERS (kept vs dropped)')
med_pb = st.median(t['pole_bars'] for t in T if t['d'] <= 20181231)
filt('B4 fast pole (≤ median bars)', lambda t: t['pole_bars'] <= med_pb)
def nested(t):
    if t['tf'] <= 2: return True
    pe = t['mm'] - t['flag_bars'] * t['tf']; ps = pe - t['pole_bars'] * t['tf']
    return any(x == t['dir'] and ps <= m <= pe for x, m in G12.get(t['d'], []))
filt('B5 nested 1-2 m flag in the pole', nested)
def gap_half(t):
    a = rth(t['d']); p = rth(prev.get(t['d'], 0)) if t['d'] in prev else None
    if a is None or p is None: return None
    pc = p['c'][~np.isnan(p['c'])][-1]; o = a['o'][0]; gap = o - pc
    if gap * t['dir'] <= 0: return None
    worst = np.nanmin(a['l'][:t['k'] + 1]) if t['dir'] > 0 else np.nanmax(a['h'][:t['k'] + 1])
    return (o - worst) / gap * (1 if t['dir'] > 0 else 1) < 0.5 if t['dir'] > 0 else (worst - o) / (-gap) < 0.5
filt('B6 gap not half filled before entry', gap_half)
pr = {}
for t in T:
    p = rth(prev.get(t['d'], 0)) if t['d'] in prev else None
    if p is not None: pr[t['d']] = (np.nanmax(p['h']) - np.nanmin(p['l'])) / AN[t['d']]
med_pr = st.median(v for d, v in pr.items() if d <= 20181231)
filt('B7 small yesterday (range < median)', lambda t: pr[t['d']] < med_pr if t['d'] in pr else None)
