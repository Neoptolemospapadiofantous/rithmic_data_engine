#!/usr/bin/env python3
"""flag_aplus_1nq.py — research/preregistered/2026-11-06_flag_aplus_1nq.md. Read-only. A+ flags (top 20 % by the M2 ridge grade or the
M1 cell score, fitted on earlier years only) at 1 NQ, trade level and on the Lucid Flex 50K account."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out'
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
ROWS = [(int(r[0]), r[1], r[2], r[4], float(r[5])) for r in csv.reader(open(f'{P}/flag_matrix_m1_kept.csv'))]
P1 = {(d, h, w) for d, h, w, g, _ in ROWS if g == 'A'}
P2 = set()
for Y in range(2016, 2027):
    prior = [s for d, *_, s in ROWS if d // 10000 < Y]; cut = float(np.percentile(prior, 80))
    P2 |= {(d, h, w) for d, h, w, _, s in ROWS if d // 10000 == Y and s >= cut and s > 0}
def trades(sel=None):
    out = []
    for a in csv.reader(open(f'{P}/flag_battery2/base_feat.csv')):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5])); key = (d, a[3], a[1])
        if d not in AN or sp <= 0 or (sel is not None and key not in sel): continue
        out.append(dict(d=d, g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop', key=key,
                        r=float(a[9]) / sp - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (sp * NOW / AN[d])))
    return out
ALL = trades()
for nm, S in (('P1 ridge grade A', P1), ('P2 best matrix cells', P2)):
    line = f'{nm:22}'
    for g, lo, hi in (('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231)):
        a = [t['r'] for t in ALL if lo <= t['d'] <= hi and t['key'] in S]; b = [t['r'] for t in ALL if lo <= t['d'] <= hi and t['key'] not in S]
        line += f' | {g} A+ {st.mean(a):+.3f} (n {len(a)}) others {st.mean(b):+.3f} (n {len(b)})'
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
VAR = [('every flag $130 risk', flags_fn(ALL)), ('every flag 1 NQ', flags_fn(ALL, fixed=10)),
       ('P1 A+ ridge 1 NQ', flags_fn(trades(P1), fixed=10)), ('P2 A+ cells 1 NQ', flags_fn(trades(P2), fixed=10))]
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
print(f'\nA+ trades per year 2019-26: P1 {sum(1 for t in trades(P1) if t["d"] >= 20190101) / 7.8:.0f}, P2 {sum(1 for t in trades(P2) if t["d"] >= 20190101) / 7.8:.0f}, every flag {sum(1 for t in ALL if t["d"] >= 20190101) / 7.8:.0f}')
