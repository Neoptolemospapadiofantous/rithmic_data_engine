#!/usr/bin/env python3
"""flag_matrix_account.py — research/preregistered/2026-11-06_flag_matrix_account.md. Read-only.
Every gap-side flag vs only the 162-cell matrix's kept flags (M1), on the audited Lucid Flex 50K model — alone and in M · M · C · F."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out'
NQ = G.load('NQ'); AN = G.atr_series(NQ)
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
KEEP = {(int(r[0]), r[1], r[2]) for r in csv.reader(open(f'{P}/flag_matrix_m1_kept.csv')) if r[3] == '1'}
GRADED = {(int(r[0]), r[1], r[2]) for r in csv.reader(open(f'{P}/flag_matrix_m1_kept.csv'))}
def trades(only_kept):
    out = []
    for a in csv.reader(open(f'{P}/flag_battery2/base_feat.csv')):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5])); key = (d, a[3], a[1])
        if d not in AN or sp <= 0: continue
        if only_kept and key in GRADED and key not in KEEP: continue
        out.append(dict(d=d, g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop'))
    return out
def flags_fn(T, risk=130, cap=10, fixed=None):   # = flag_battery6.flags_fn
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
import os
NQ1 = os.environ.get('NQ1') == '1'
VAR = ([('every flag 1 NQ', flags_fn(trades(False), fixed=10)), ('M1 kept 1 NQ', flags_fn(trades(True), fixed=10))] if NQ1 else
       [('every flag (base)', flags_fn(trades(False))), ('M1 matrix-kept only', flags_fn(trades(True)))])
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
                print(f'  {plan:8} {nm:22} paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  '
                      f'median net ${st.median(v for _, v in res):+6.0f}')
