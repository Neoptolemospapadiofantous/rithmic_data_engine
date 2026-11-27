#!/usr/bin/env python3
"""flag_battery5.py — research/preregistered/2026-11-06_flag_battery5.md. Read-only.
Y1 target capped by the day's remaining range, Y2 window from 09:35 (per session vs base); Y3 pole launched from VWAP, Y5 5-day trend
agrees (filters); Y4 VIX bands."""
import bisect, csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
SESS = [d for d in sorted(AN) if d >= 20100701 and (d, 'RTH') in NQ]
def rows(path, feat=False):
    out = []
    for a in csv.reader(open(path)):
        d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
        if d not in AN or R <= 0: continue
        r = dict(d=d, dir=1 if a[2] == 'LONG' else -1, r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d]))
        if feat: r.update(tf=int(a[12]), mm=int(a[13]), pb=int(a[14]), fb=int(a[15]))
        out.append(r)
    return out
def per_session(T):
    s = dict.fromkeys(SESS, 0.0)
    for t in T:
        if t['d'] in s: s[t['d']] += t['r']
    return s
BASE = rows(f'{ROOT}/research/programs/out/flag_battery2/base_feat.csv', feat=True); B = per_session(BASE)
print(f'base {len(BASE)} trades\n')
for nm, path in (('Y1 target capped by remaining range', 'tgtcap.csv'), ('Y2 window from 09:35', 'from0935.csv')):
    T = rows(f'{ROOT}/research/programs/out/flag_battery5/{path}'); X = per_session(T)
    per = [st.mean([X[d] - B[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    dd = np.array([X[d] - B[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean()); ok = per[1] > 0 and per[2] > 0 and p <= 0.01
    print(f'{nm:38} {len(T)} trades; per trade ' + '  '.join(f'{g} {st.mean([t["r"] for t in T if lo <= t["d"] <= hi]):+.3f}' for g, lo, hi in ERAS) +
          '\n      per session vs base: ' + '  '.join(f'{g} {v:+.4f}' for (g, _, _), v in zip(ERAS, per)) + f' | 2019-26 {dd.mean():+.4f} p {p:.4f} → {"PASS" if ok else "FAIL"}')

def perm(labv, rr, yrs, obs):
    null = []
    for _ in range(5000):
        l2 = labv.copy()
        for y in np.unique(yrs): idx = np.nonzero(yrs == y)[0]; l2[idx] = rng.permutation(labv[idx])
        if l2.any() and (~l2).any(): null.append(rr[l2].mean() - rr[~l2].mean())
    return np.array(null)
def filt(nm, fn):
    L = [(t, fn(t)) for t in BASE]; L = [(t, v) for t, v in L if v is not None]; res = {}; line = f'{nm:34}'
    for g, lo, hi in ERAS:
        a = [t['r'] for t, v in L if lo <= t['d'] <= hi and v]; b = [t['r'] for t, v in L if lo <= t['d'] <= hi and not v]
        res[g] = st.mean(a) - st.mean(b) if a and b else float('nan')
        line += f'  {g} kept {st.mean(a) if a else float("nan"):+.3f} (n {len(a)}) drop {st.mean(b) if b else float("nan"):+.3f} (n {len(b)})'
    test = [(t, v) for t, v in L if t['d'] >= 20190101]
    labv = np.array([bool(v) for _, v in test]); rr = np.array([t['r'] for t, _ in test]); yrs = np.array([t['d'] // 10000 for t, _ in test])
    obs = rr[labv].mean() - rr[~labv].mean(); p = float((perm(labv, rr, yrs, obs) >= obs).mean()); dropped = float(rr[~labv].sum())
    ok = res['2019-22'] >= 0.15 and res['2023-26'] >= 0.15 and res['2010-18'] > 0 and p <= 0.01 and dropped <= 0
    print(line + f'\n      2019-26 kept − dropped {obs:+.3f}, p {p:.4f}, dropped total {dropped:+.1f} R → {"PASS" if ok else "FAIL"}')
def vwap_launch(t):
    a = NQ.get((t['d'], 'RTH'))
    if a is None: return None
    end = t['mm'] + 1; fs = end - t['fb'] * t['tf']; ps = fs - t['pb'] * t['tf']
    if ps < 3: return None
    tp = (a['h'][:ps] + a['l'][:ps] + a['c'][:ps]) / 3; v = a['v'][:ps]
    if np.nansum(v) <= 0: return None
    vw = float(np.nansum(tp * v) / np.nansum(v)); return abs(a['o'][ps] - vw) <= 0.1 * AN[t['d']]
print('\nFILTERS')
filt('Y3 pole launched from VWAP', vwap_launch)
days = sorted(d for d in AN if (d, 'RTH') in NQ); idx = {d: i for i, d in enumerate(days)}
def close(d):
    a = NQ.get((d, 'RTH')); c = a['c'][~np.isnan(a['c'])]; return c[-1] if len(c) else None
def trend5(t):
    i = idx.get(t['d'])
    if i is None or i < 6: return None
    c1, c6 = close(days[i - 1]), close(days[i - 6])
    return None if c1 is None or c6 is None else t['dir'] * (c1 - c6) > 0
filt('Y5 5-day trend agrees', trend5)
print('\nY4 VIX (prior close) — R per trade')
VIX = {}
for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    try: m_, d_, y_ = r[0].split('/'); VIX[int(y_) * 10000 + int(m_) * 100 + int(d_)] = float(r[4])
    except (ValueError, IndexError): pass
VD = sorted(VIX)
def pv(d):
    i = bisect.bisect_left(VD, d) - 1; return VIX[VD[i]] if i >= 0 else None
for nm, lo_v, hi_v in (('VIX < 15', 0, 15), ('VIX 15-20', 15, 20), ('VIX ≥ 20', 20, 999)):
    f = lambda t, lo_v=lo_v, hi_v=hi_v: pv(t['d']) is not None and lo_v <= pv(t['d']) < hi_v
    vals = [st.mean([t['r'] for t in BASE if lo <= t['d'] <= hi and f(t)] or [float('nan')]) for _, lo, hi in ERAS]
    oth = [st.mean([t['r'] for t in BASE if lo <= t['d'] <= hi and not f(t)] or [float('nan')]) for _, lo, hi in ERAS]
    test = [t for t in BASE if t['d'] >= 20190101]; labv = np.array([f(t) for t in test]); rr = np.array([t['r'] for t in test])
    yrs = np.array([t['d'] // 10000 for t in test]); obs = rr[labv].mean() - rr[~labv].mean(); p = float((perm(labv, rr, yrs, obs) <= obs).mean())
    drop = all(v <= 0 for v in vals) and p <= 0.01
    print(f'  {nm:10} ' + '  '.join(f'{g} {v:+.3f}' for (g, _, _), v in zip(ERAS, vals)) + f'  (n {sum(1 for t in BASE if f(t))}; others ' +
          '/'.join(f'{v:+.2f}' for v in oth) + f')  worse p {p:.3f} → {"DROP" if drop else "keep"}')
