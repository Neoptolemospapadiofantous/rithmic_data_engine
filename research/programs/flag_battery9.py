#!/usr/bin/env python3
"""flag_battery9.py — research/preregistered/2026-11-06_flag_battery9.md. Read-only.
Six context filters on arm D's gap-side wick flags: relative volume, OPEX week, turn of month, 5-day momentum, Mon/Fri, big yesterday."""
import csv, datetime as dt, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; O = f'{ROOT}/research/programs/out'; rng = np.random.default_rng(20261106); ALPHA = 0.0083
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
def mins(hhmm): h, m = map(int, hhmm.split(':')); return h * 60 + m - 570
T = []
for a in csv.reader(open(f'{O}/flag_battery2/base_feat.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if d in AN and R > 0:
        T.append(dict(d=d, dir=1 if a[2] == 'LONG' else -1, k=mins(a[3]), ent=float(a[4]),
                      r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d])))
days = sorted(d for (d, s) in NQ if s == 'RTH'); ix = {d: i for i, d in enumerate(days)}
date = lambda d: dt.date(d // 10000, d // 100 % 100, d % 100)
def last_close(d):
    c = NQ[(d, 'RTH')]['c']; c = c[~np.isnan(c)]; return c[-1] if len(c) else np.nan
def third_friday(y, m):
    x = dt.date(y, m, 15); return x + dt.timedelta(days=(4 - x.weekday()) % 7)
def N1(t):
    i = ix.get(t['d'])
    if i is None or i < 20 or t['k'] < 1: return None
    vol = lambda d: float(np.nansum(NQ[(d, 'RTH')]['v'][:t['k']]))
    base = [vol(days[j]) for j in range(i - 20, i)]; b = st.mean(base)
    return vol(t['d']) / b if b > 0 else None
def N2(t):
    tf = third_friday(date(t['d']).year, date(t['d']).month); x = date(t['d']); return (tf - x).days in range(0, 5) and x.weekday() <= 4
def N3(t):
    i = ix.get(t['d'])
    if i is None or i < 4 or i + 1 >= len(days): return None
    x = date(t['d']); nxt = date(days[i + 1])
    if nxt.month != x.month: return True    # last trading day of the month
    firsts = [d for d in days[max(0, i - 3):i + 1] if date(d).month == x.month and date(d).year == x.year]
    prior = days[i - len(firsts)] if i - len(firsts) >= 0 else None
    return prior is not None and date(prior).month != x.month and len(firsts) <= 3
def N4(t):
    i = ix.get(t['d'])
    if i is None or i < 5: return None
    c = last_close(days[i - 5]); return None if c != c else t['dir'] * (t['ent'] - c) > 0
def N5(t): return date(t['d']).weekday() in (0, 4)
def N6(t):
    i = ix.get(t['d'])
    if i is None or i < 1 or t['d'] not in AN: return None
    p = NQ[(days[i - 1], 'RTH')]; return (np.nanmax(p['h']) - np.nanmin(p['l'])) >= AN[t['d']]
F = [('N1 relative volume high', N1, 'choose'), ('N2 OPEX week', N2, 'choose'), ('N3 turn of the month', N3, 'choose'),
     ('N4 5-day momentum agrees', N4, 'fixed'), ('N5 Monday or Friday', N5, 'choose'), ('N6 yesterday big (≥ ATR)', N6, 'choose')]
era = lambda L, lo, hi, v: [t['r'] for t, x in L if lo <= t['d'] <= hi and x == v]
print(f'base {len(T)} trades\n')
for nm, f, mode in F:
    L = [(t, f(t)) for t in T]; L = [(t, x) for t, x in L if x is not None]
    if nm.startswith('N1'):
        med = st.median(x for t, x in L if t['d'] <= 20181231); L = [(t, x >= med) for t, x in L]
    keep = True
    if mode == 'choose':
        a, b = era(L, 20100701, 20181231, True), era(L, 20100701, 20181231, False); keep = st.mean(a) >= st.mean(b)
    L = [(t, x == keep) for t, x in L]
    res = {}; line = f'{nm:28} kept = {"yes" if keep else "no "}'
    for g, lo, hi in ERAS:
        a, b = era(L, lo, hi, True), era(L, lo, hi, False); res[g] = st.mean(a) - st.mean(b) if a and b else float('nan')
        line += f' | {g} kept {st.mean(a):+.3f} (n {len(a)}) drop {st.mean(b):+.3f} (n {len(b)})'
    test = [(t, x) for t, x in L if t['d'] >= 20190101]
    lv = np.array([x for _, x in test]); rr = np.array([t['r'] for t, _ in test]); yr = np.array([t['d'] // 10000 for t, _ in test])
    obs = rr[lv].mean() - rr[~lv].mean(); null = []
    for _ in range(5000):
        l2 = lv.copy()
        for y in np.unique(yr): i_ = np.nonzero(yr == y)[0]; l2[i_] = rng.permutation(lv[i_])
        null.append(rr[l2].mean() - rr[~l2].mean())
    p = float((np.array(null) >= obs).mean()); dt_ = float(rr[~lv].sum())
    ok = res['2019-22'] >= 0.15 and res['2023-26'] >= 0.15 and res['2010-18'] > 0 and p <= ALPHA and dt_ <= 0
    print(line + f'\n{"":28} 2019-26 kept − dropped {obs:+.3f}, p {p:.4f}, dropped total {dt_:+.1f} R → {"PASS" if ok else "FAIL"}')
