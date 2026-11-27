#!/usr/bin/env python3
"""flag_daily2.py — research/preregistered/2026-11-06_flag_daily2.md. Read-only. At most two flags a day from every chart, both sides,
09:45-15:00: D1 cell-scored, D2 first two, D3 first two with the gap — trade level + Lucid Flex 50K account."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out'
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]; AD = sorted(AN)
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
days = sorted(d for (d, s) in NQ if s == 'RTH'); ix = {d: i for i, d in enumerate(days)}
ATRREL = {d: AN[d] / float(np.median([AN[x] for x in AD[i - 250:i]])) for i, d in enumerate(AD) if i >= 250}
def lastc(d):
    c = NQ[(d, 'RTH')]['c']; c = c[~np.isnan(c)]; return c[-1] if len(c) else np.nan
GAP = {}
for i, d in enumerate(days):
    if i and d in AN:
        o = NQ[(d, 'RTH')]['o'][0]; pc = lastc(days[i - 1])
        if not (np.isnan(o) or np.isnan(pc)): GAP[d] = (o - pc) / AN[d]
def mins(h): a, b = map(int, h.split(':')); return a * 60 + b - 570
U = []
for tf in range(1, 6):
    for a in csv.reader(open(f'{P}/flag_daily2/all_tf{tf}.csv')):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d not in AN or sp <= 0 or d not in GAP or d not in ATRREL: continue
        di = 1 if a[2] == 'LONG' else -1; k = mins(a[3])
        U.append(dict(d=d, y=d // 10000, tf=tf, k=k, dir=di, withgap=di * GAP[d] > 0, gap=abs(GAP[d]), ar=ATRREL[d],
                      g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop',
                      r=float(a[9]) / sp - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (sp * NOW / AN[d])))
U.sort(key=lambda t: (t['d'], t['k'], t['tf']))
early = [t for t in U if t['y'] <= 2014]
ca = np.percentile([t['ar'] for t in early], [100 / 3, 200 / 3]); cg = np.percentile([t['gap'] for t in early], [100 / 3, 200 / 3])
TB = (45, 75, 120, 210)
def cell(t):
    return ('1m' if t['tf'] == 1 else '2m' if t['tf'] == 2 else '3-5m', t['withgap'], int(np.searchsorted(TB, t['k'], side='right')),
            int(np.searchsorted(ca, t['ar'])), int(np.searchsorted(cg, t['gap'])))
hist = {}; cur_y = None; pend = []
for t in U:   # expanding window by year: a year's flags see only earlier years' cell history
    if t['y'] != cur_y:
        for u in pend: h = hist.setdefault(cell(u), [0.0, 0]); h[0] += u['r']; h[1] += 1
        pend = []; cur_y = t['y']
    h = hist.get(cell(t), [0.0, 0]); t['score'] = h[0] / (h[1] + 20); pend.append(t)
def pick(rule):
    out, n = [], {}
    for t in U:
        if t['y'] < 2015 or n.get(t['d'], 0) >= 2: continue
        if rule == 'D1' and t['score'] <= 0: continue
        if rule == 'D3' and not t['withgap']: continue
        out.append(t); n[t['d']] = n.get(t['d'], 0) + 1
    return out
BASE = []
for a in csv.reader(open(f'{P}/flag_battery2/base_feat.csv')):
    d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
    if d in AN and sp > 0: BASE.append(dict(d=d, g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop',
                                            r=float(a[9]) / sp - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (sp * NOW / AN[d])))
SESS = [d for d in sorted(AN) if (d, 'RTH') in NQ]
SETS = {'current best (arm D)': BASE, 'D1 scored ≤2/day': pick('D1'), 'D2 first two': pick('D2'), 'D3 first two with gap': pick('D3')}
print('trade level')
for nm, T in SETS.items():
    line = f'  {nm:24}'
    for g, lo, hi in (('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231)):
        ss = [d for d in SESS if lo <= d <= hi]; v = [t['r'] for t in T if lo <= t['d'] <= hi]; dd = {t['d'] for t in T if lo <= t['d'] <= hi}
        line += f' | {g} {len(v) / len(ss):.2f}/day, days traded {100 * len(dd) / len(ss):.0f} %, R/trade {st.mean(v):+.3f}, R/session {sum(v) / len(ss):+.4f}'
    print(line)
def flags_fn(T, risk=130, cap=10, fixed=None):
    F, by = {}, {}
    for t in T:
        n = fixed if fixed else min(cap, max(1, round(risk / (t['s'] * 2.0))))
        net = (t['g'] * t['s'] - 1.36 - (0.5 if t['stop'] else 0.0)) * 2.0 * n; worst = (-t['s'] - 1.36) * 2.0 * n
        F.setdefault(t['d'], []).append((net, worst)); by.setdefault(t['d'] // 10000, []).append(net)
    M = {y: st.mean(v) for y, v in by.items()}
    def f(d, keep):
        L = F.get(d)
        if not L: return None
        run = worst = 0.0
        for n_, w in L:
            sh = (1 - keep) * M[d // 10000]; worst = min(worst, run + w - sh); run += n_ - sh
        return run, min(worst, run)
    return f
VAR = [('current best $130', flags_fn(BASE))]
for nm in ('D1', 'D2', 'D3'):
    T = pick(nm); VAR += [(f'{nm} $130', flags_fn(T)), (f'{nm} 1 NQ', flags_fn(T, fixed=10))]
Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
for keep in (0.5, 0.0):
    for g, lo, hi, H_, step in (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5)):
        print(f'\nedge {int(keep * 100)} % {g}')
        for plan in ('alone', 'M·M·C·F'):
            for nm, fn in VAR:
                L = [(fn, fn)] if plan == 'alone' else [(Mx, GOR), (Mx, GOR), (C, GOR), (fn, GOR)]
                starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H_ <= len(A.CAL)]
                res = []
                for i0 in starts:
                    out = [A.account(i0 + 5 * k, i0 + H_, keep, ev, fu) for k, (ev, fu) in enumerate(L)]
                    res.append(([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)], sum(a for ev, _ in out for _, a in ev)))
                le = lambda mo: 100 * st.mean(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res)
                print(f'  {plan:8} {nm:20} paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  '
                      f'median net ${st.median(v for _, v in res):+6.0f}')
