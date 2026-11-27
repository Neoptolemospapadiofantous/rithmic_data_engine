#!/usr/bin/env python3
"""vp_vwap_filter.py — research/preregistered/2026-11-06_vp_vwap_filter.md. Read-only.
For every trade of PAIR / CASCADE / WEAK / GOR / FLAGS: is the entry beyond the prior value area on the trade's side AND on the trade's side
of the session VWAP ("WITH VALUE")? R per trade WITH VALUE vs the rest, by era; within-year label permutation."""
import csv, statistics as st, sys, time
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
ROOT = '/home/theone/Desktop/rithmic_engine'; TICK = 0.25; NPERM = 5000; PCRIT = 0.01
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231), ('2019-26', 20190101, 20261231))

B = {}
for line in open(f'{ROOT}/data/edge_lab/cache/NQ.csv'):
    p = line.split(','); ep = int(p[0]); m = (ep % 86400) // 60
    if not 570 <= m < 960: continue
    g = time.gmtime(ep); d = g.tm_year * 10000 + g.tm_mon * 100 + g.tm_mday
    B.setdefault(d, []).append((m, float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
DAYS = sorted(B)

def va(bars):
    lo = min(b[3] for b in bars); hi = max(b[2] for b in bars); t0 = int(round(lo / TICK)); v = np.zeros(int(round(hi / TICK)) - t0 + 1)
    for _, o, h, l, c, vol in bars:
        a, b = int(round(l / TICK)) - t0, int(round(h / TICK)) - t0
        if vol > 0: v[a:b + 1] += vol / (b - a + 1)
    if v.sum() <= 0: return None
    poc = int(np.argmax(v)); lo_i = hi_i = poc; tot = v.sum(); acc = v[poc]; n = len(v)
    while acc < 0.7 * tot and (lo_i > 0 or hi_i < n - 1):
        up = v[hi_i + 1] if hi_i < n - 1 else -1; dn = v[lo_i - 1] if lo_i > 0 else -1
        if up >= dn: hi_i += 1; acc += up
        else: lo_i -= 1; acc += dn
    return (t0 + poc) * TICK, (t0 + lo_i) * TICK, (t0 + hi_i) * TICK
PRIOR, last = {}, None
for d in DAYS:
    if last is not None: PRIOR[d] = last
    if B[d][-1][0] >= 930:
        x = va(B[d])
        if x: last = x

def at_entry(d, minute):   # (price at the entry minute's close, VWAP up to the bar before)
    bs = B.get(d)
    if not bs: return None
    pv = vv = 0.0; px = None
    for m, o, h, l, c, v in bs:
        if m < minute: pv += (h + l + c) / 3 * v; vv += v
        elif m == minute: px = c; break
    if px is None: return None
    return px, (pv / vv if vv > 0 else px)   # an entry at 09:30 (WEAK): no bar before it — price is the VWAP, the VWAP part is neutral

A_, R_ = f'{ROOT}/data/readiness/all/reports', f'{ROOT}/data/readiness/reports'
def legs(paths, one_r=False, weak=False):
    out = []
    for p in paths:
        for r in csv.DictReader(open(p)):
            d = int(r['date']); sp, g, mfe, atr = float(r['stop_pts']), float(r['gross_pts']), float(r['mfe']), float(r['atr'])
            net = float(r['net_pts'])
            if one_r and sp > 0 and mfe >= sp: net = sp - (g - net)
            unit = 0.2 * atr if weak else sp
            ep = int(float(r['entry_epoch'])); m = (ep % 86400) // 60
            if unit > 0: out.append((d, m, int(float(r['dir'])), None, net / unit))
    return out
STR = {'PAIR': legs([f'{A_}/pdm_mom__full.wf_trades.csv', f'{A_}/pdm_gap__full.wf_trades.csv'], one_r=True),
       'CASCADE': legs([f'{R_}/so_cascade__full.wf_trades.csv']),
       'WEAK': legs([f'{R_}/weak_day_long__full.wf_trades.csv'], weak=True),
       'GOR': legs([f'{A_}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv'])}
fl = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_tf_series/tf_12345.csv')):
    d = int(a[0]); s_ = abs(float(a[4]) - float(a[5]))
    if d in ATR and s_ > 0:
        hh, mm = map(int, a[3].split(':'))
        fl.append((d, hh * 60 + mm, 1 if a[2] == 'LONG' else -1, float(a[4]),
                   float(a[9]) / s_ - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (s_ * 307.0 / ATR[d])))
STR['FLAGS'] = fl
rng = np.random.default_rng(20261106)
for name, T in STR.items():
    rows = []
    for d, m, di, px0, r in T:
        if d not in PRIOR: continue
        e = at_entry(d, m)
        if e is None: continue
        px, vw = e; px = px0 or px; poc, val, vah = PRIOR[d]
        beyond = (px > vah) if di > 0 else (px < val); against = (px < val) if di > 0 else (px > vah)
        vside = (px - vw) * di > 0 or px == vw
        rows.append((d, r, beyond and vside, (val <= px <= vah), against, vside))
    print(f'== {name}: {len(rows)} trades with a prior profile and an entry bar (of {len(T)})')
    res = {}
    for g, lo, hi in ERAS:
        rs = [x for x in rows if lo <= x[0] <= hi]
        w = [x[1] for x in rs if x[2]]; o = [x[1] for x in rs if not x[2]]
        ins = [x[1] for x in rs if x[3]]; ag = [x[1] for x in rs if x[4]]; vs = [x[1] for x in rs if x[5]]; nv = [x[1] for x in rs if not x[5]]
        mean = lambda v: st.mean(v) if v else float('nan')
        res[g] = mean(w) - mean(o)
        print(f'  {g}: WITH VALUE {mean(w):+.3f} (n {len(w)})  rest {mean(o):+.3f} (n {len(o)})  diff {res[g]:+.3f} | inside {mean(ins):+.3f} (n {len(ins)})'
              f'  against {mean(ag):+.3f} (n {len(ag)}) | VWAP side {mean(vs):+.3f} (n {len(vs)}) vs not {mean(nv):+.3f} (n {len(nv)})')
    test = [x for x in rows if x[0] >= 20190101]; by_y = {}
    for i, x in enumerate(test): by_y.setdefault(x[0] // 10000, []).append(i)
    lab = np.array([x[2] for x in test]); rr = np.array([x[1] for x in test]); null = []
    for _ in range(NPERM):
        l2 = lab.copy()
        for idx in by_y.values(): l2[idx] = rng.permutation(lab[idx])
        if l2.any() and (~l2).any(): null.append(rr[l2].mean() - rr[~l2].mean())
    p = float((np.array(null) >= res['2019-26']).mean())
    ok = res['2019-22'] >= 0.15 and res['2023-26'] >= 0.15 and p <= PCRIT
    print(f'  permutation 2019-26 (label shuffled within year, {NPERM}): one-sided p {p:.4f} → {"PASS" if ok else "FAIL"}')
