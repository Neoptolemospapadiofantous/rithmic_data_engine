#!/usr/bin/env python3
"""flag_battery6.py — research/preregistered/2026-11-06_flag_battery6.md. Read-only.
Z1 size tilt on falling-then-rising-volume flags, Z2 every chart its own instance at half risk, Z3 flags + the Globex hold in one account
— on the audited Lucid Flex 50K model, flags-only and in M · M · C · F."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
import weakness_hold as WH
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out'
NQ = G.load('NQ'); AN = G.atr_series(NQ)
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
def mins(hhmm): h, m = map(int, hhmm.split(':')); return h * 60 + m - 570
def w2(a):   # falling-then-rising volume (flag_web_ideas.py W2) from a FEAT row
    d = int(a[0]); rth = NQ.get((d, 'RTH'))
    if rth is None: return False
    tf, mm, pb, fb = int(a[12]), int(a[13]), int(a[14]), int(a[15]); end = mm + 1; fs = end - fb * tf; v = rth['v']
    vpm = lambda x0, x1: float(np.nansum(v[x0:x1])) / (x1 - x0) if 0 <= x0 < x1 <= len(v) else np.nan
    half = fs + (end - fs) // 2; flag, wick, first, second = vpm(fs, end), vpm(end - tf, end), vpm(fs, half), vpm(half, end)
    return bool(all(x == x for x in (flag, wick, first, second)) and first > second and wick > flag)
def trades(path, feat=False):
    out = []
    for a in csv.reader(open(path)):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d in AN and sp > 0: out.append(dict(d=d, g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop', w2=w2(a) if feat else False))
    return out
def flags_fn(T, risk_of, cap=10):
    F, by = {}, {}
    for t in T:
        n = min(cap, max(1, round(risk_of(t) / (t['s'] * 2.0))))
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
BASE = trades(f'{P}/flag_battery2/base_feat.csv', feat=True)
CHARTS = [t for k in range(1, 6) for t in trades(f'{P}/flag_battery4/chart{k}.csv')]
print(f'base {len(BASE)} trades ({sum(t["w2"] for t in BASE)} W2); every-chart {len(CHARTS)} trades')
F130 = flags_fn(BASE, lambda t: 130); FTILT = flags_fn(BASE, lambda t: 260 if t['w2'] else 130, cap=20); FCH = flags_fn(CHARTS, lambda t: 65)
HT, _ = WH.trades(NQ, AN); HD, byh = {}, {}
for t in HT:
    k = FA.ATR_NOW / t['atr'] * FA.USD; net = (t['pts'] - FA.COST) * k; worst = min(t['mae'] * k - FA.COST * k, net)
    HD[t['d']] = (net, worst); byh.setdefault(t['d'] // 10000, []).append(net)
HYM = {y: st.mean(v) for y, v in byh.items()}
def hold1(d, keep):
    x = HD.get(d)
    if x is None: return None
    sh = (1 - keep) * HYM[d // 10000]; return (x[0] - sh, x[1] - sh)
def combo(*fns):
    def f(d, keep):
        parts = [x for x in (g(d, keep) for g in fns) if x]
        if not parts: return None
        return sum(p[0] for p in parts), sum(p[1] for p in parts)
    return f
FH = combo(F130, hold1)
Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
VAR = [('flags $130 (base)', F130), ('Z1 tilt W2 $260', FTILT), ('Z2 every chart $65', FCH), ('Z3 flags + hold 1 MNQ', FH)]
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
                print(f'  {plan:8} {nm:24} paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  '
                      f'median net ${st.median(v for _, v in res):+6.0f}')
