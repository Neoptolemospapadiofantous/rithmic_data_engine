#!/usr/bin/env python3
"""flag_battery2.py — research/preregistered/2026-11-06_flag_battery2.md. Read-only.
Eight entry filters (F6-F10, F15, F17, F18) and two split-exit follow-ups (E12 trail, E13 break-even) on arm D's gap-side wick flags."""
import csv, math, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; O = f'{ROOT}/research/programs/out/flag_battery2'; rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); ES = G.load('ES'); AE = G.atr_series(ES); NOW = AN[max(AN)]
def rth(D, d):
    a = D.get((d, 'RTH')); return a if a is not None and not np.isnan(a['o'][0]) else None
def mins(hhmm): h, m = map(int, hhmm.split(':')); return h * 60 + m - 570
def load(path, feat=False):
    out = []
    for a in csv.reader(open(path)):
        d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
        if d not in AN or R <= 0: continue
        r = dict(d=d, dir=1 if a[2] == 'LONG' else -1, k=mins(a[3]), ent=float(a[4]), R=R, why=a[11],
                 r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d]), tf=int(a[1].split('_')[-1][:-1]))
        if feat: r.update(mm=int(a[13]), pole_bars=int(a[14]), flag_bars=int(a[15]))
        out.append(r)
    return out
T = load(f'{O}/base_feat.csv', feat=True)
ESF = {}
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_pullback/es_break.csv')):
    ESF.setdefault(int(a[0]), []).append((1 if a[2] == 'LONG' else -1, mins(a[3])))
G12, G345 = {}, {}
for path, store in ((f'{O}/tf12.csv', G12), (f'{O}/tf345.csv', G345)):
    for a in csv.reader(open(path)): store.setdefault(int(a[0]), []).append((1 if a[2] == 'LONG' else -1, mins(a[3])))
days = sorted(d for d in AN if (d, 'RTH') in NQ)
prev = {days[i]: days[i - 1] for i in range(1, len(days))}

def lab(t, fk):
    d, di, k = t['d'], t['dir'], t['k']; a = rth(NQ, d)
    if a is None: return None
    if fk == 'F6': return any(x == di and abs(m - k) <= 10 for x, m in ESF.get(d, []))
    if fk == 'F7':
        e = rth(ES, d)
        if e is None or d not in AE or k >= len(e['c']) or np.isnan(e['c'][k]): return None
        return di * ((t['ent'] - a['o'][0]) / AN[d] - (e['c'][k] - e['o'][0]) / AE[d]) > 0
    if fk == 'F8': return any(x == di and abs(m - k) <= 15 for x, m in (G345 if t['tf'] <= 2 else G12).get(d, []))
    if fk == 'F9':
        pe = t['mm'] - t['flag_bars'] * t['tf']; ps = pe - t['pole_bars'] * t['tf']
        if ps <= 5 or pe <= ps: return None
        v = a['v']; pv = np.nansum(v[ps:pe]) / (pe - ps); bv = np.nansum(v[:ps]) / ps
        return pv / bv if bv > 0 else None
    if fk == 'F10': return not (28 <= k <= 32)
    if fk == 'F15': return abs(t['ent'] - a['o'][0]) <= AN[d]
    if fk == 'F17': return di * (a['c'][14] - a['o'][0]) > 0
    if fk == 'F18':
        p = rth(NQ, prev.get(d, 0)) if d in prev else None
        if p is None: return None
        c = p['c'][~np.isnan(p['c'])][-1]; return di * (c - p['o'][0]) > 0
NAMES = dict(F6='ES confirms', F7='NQ leads ES', F8='two chart groups agree', F9='pole volume ≥ median', F10='not 09:58-10:02',
             F15='not extended (≤ 1 ATR from open)', F17='first 15 min agree', F18='yesterday agrees')
print(f'base: {len(T)} trades; per trade ' + '  '.join(f'{g} {st.mean([t["r"] for t in T if lo <= t["d"] <= hi]):+.3f}' for g, lo, hi in ERAS) + '\n')
for fk in NAMES:
    L = [(t, lab(t, fk)) for t in T]; L = [(t, v) for t, v in L if v is not None]
    if fk == 'F9':
        med = st.median(v for t, v in L if t['d'] <= 20181231); L = [(t, v >= med) for t, v in L]
    res = {}; line = f'{fk} {NAMES[fk]:34}'
    for g, lo, hi in ERAS:
        a = [t['r'] for t, v in L if lo <= t['d'] <= hi and v]; b = [t['r'] for t, v in L if lo <= t['d'] <= hi and not v]
        res[g] = st.mean(a) - st.mean(b) if a and b else float('nan')
        line += f'  {g} kept {st.mean(a) if a else float("nan"):+.3f} (n {len(a)}) drop {st.mean(b) if b else float("nan"):+.3f} (n {len(b)})'
    test = [(t, v) for t, v in L if t['d'] >= 20190101]
    labv = np.array([v for _, v in test]); rr = np.array([t['r'] for t, _ in test]); yrs = np.array([t['d'] // 10000 for t, _ in test])
    obs = rr[labv].mean() - rr[~labv].mean(); null = []
    for _ in range(5000):
        l2 = labv.copy()
        for y in np.unique(yrs): idx = np.nonzero(yrs == y)[0]; l2[idx] = rng.permutation(labv[idx])
        null.append(rr[l2].mean() - rr[~l2].mean())
    p = float((np.array(null) >= obs).mean()); dropped_total = float(rr[~labv].sum())
    ok = res['2019-22'] >= 0.15 and res['2023-26'] >= 0.15 and res['2010-18'] > 0 and p <= 0.005 and dropped_total <= 0
    print(line + f'\n      2019-26 kept − dropped {obs:+.3f}, p {p:.4f}, dropped trades total {dropped_total:+.1f} R → {"PASS" if ok else "FAIL"}')

print('\nEXITS (same entries; per trade vs plain split)')
S0 = load(f'{O}/split.csv'); base = T
for nm, path in (('E12 split + trail', 'split_trail.csv'), ('E13 split + break-even', 'split_be.csv')):
    S1 = load(f'{O}/{path}')
    assert len(S1) == len(S0) and all(a['d'] == b['d'] and a['k'] == b['k'] for a, b in zip(S0, S1)), 'entries differ'
    line = f'{nm:24}'; per = {}
    for g, lo, hi in ERAS:
        dd = [b['r'] - a['r'] for a, b in zip(S0, S1) if lo <= a['d'] <= hi]; per[g] = st.mean(dd)
        line += f'  {g} {st.mean([b["r"] for b in S1 if lo <= b["d"] <= hi]):+.3f} (vs split {st.mean([a["r"] for a in S0 if lo <= a["d"] <= hi]):+.3f})'
    dd = np.array([b['r'] - a['r'] for a, b in zip(S0, S1) if a['d'] >= 20190101])
    boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)]); p = float((boot <= 0).mean())
    ok = per['2019-22'] >= 0.03 and per['2023-26'] >= 0.03 and p <= 0.005
    print(line + f'\n      2019-26 diff {dd.mean():+.3f}, bootstrap p {p:.4f} → {"PASS" if ok else "FAIL"}')
print('reference: plain split vs the measured move, per trade ' + '  '.join(
    f'{g} {st.mean([a["r"] for a in S0 if lo <= a["d"] <= hi]) - st.mean([t["r"] for t in base if lo <= t["d"] <= hi]):+.3f}' for g, lo, hi in ERAS))
