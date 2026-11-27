#!/usr/bin/env python3
"""flag_scaleout.py — research/preregistered/2026-11-06_flag_scaleout.md. Read-only. Half off at 0.25 / 0.5 R, rest at break-even with the
measured move or trailed; trade level vs arm D + Lucid Flex 50K at $130 / $195 / $260."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out'; rng = np.random.default_rng(20261106); ALPHA = 0.0125
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
SESS = [d for d in sorted(AN) if (d, 'RTH') in NQ]
def load(path):
    T = []
    for a in csv.reader(open(path)):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d in AN and sp > 0:
            T.append(dict(d=d, g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop', win=float(a[10]) > 0,
                          r=float(a[9]) / sp - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (sp * NOW / AN[d])))
    return T
def sess(T):
    s = dict.fromkeys(SESS, 0.0)
    for t in T:
        if t['d'] in s: s[t['d']] += t['r']
    return s
B = load(f'{P}/flag_pullback/nq_break.csv'); SB = sess(B)
V = {'arm D (measured move)': B}
for x, nm in (('0.25', 'V1'), ('0.5', 'V3')):
    V[f'{nm} half at {x} R + be'] = load(f'{P}/flag_scaleout/x{x}_be.csv')
    V[f'{"V2" if x == "0.25" else "V4"} half at {x} R + betrail'] = load(f'{P}/flag_scaleout/x{x}_betrail.csv')
print('trade level')
for nm, T in V.items():
    line = f'  {nm:30}'
    for g, lo, hi in (('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231)):
        v = [t for t in T if lo <= t['d'] <= hi]; ns = len([d for d in SESS if lo <= d <= hi])
        line += f' | {g} {len(v) / ns:.2f}/day win {100 * st.mean(t["win"] for t in v):4.1f}% R/trade {st.mean(t["r"] for t in v):+.3f} R/session {sum(t["r"] for t in v) / ns:+.4f}'
    if nm != 'arm D (measured move)':
        X = sess(T); dd = np.array([X[d] - SB[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
        per = [st.mean([X[d] - SB[d] for d in SESS if lo <= d <= hi]) for lo, hi in ((20190101, 20221231), (20230101, 20261231))]
        line += f'\n  {"":30} vs arm D per session {per[0]:+.4f} / {per[1]:+.4f}  p {float((boot <= 0).mean()):.4f} → {"PASS" if per[0] > 0 and per[1] > 0 and float((boot <= 0).mean()) <= ALPHA else "FAIL"}'
    print(line)
def fn(T, risk):
    F, by = {}, {}
    for t in T:
        n = min(20, max(1, round(risk / (t['s'] * 2.0))))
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
VAR = [('current best $130', fn(B, 130))] + [(f'{nm.split(" ")[0]} ${r}', fn(T, r)) for nm, T in V.items() if not nm.startswith('arm') for r in (130, 195, 260)]
Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
for keep in (0.5, 0.0):
    for g, lo, hi, H_, step in (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5)):
        print(f'\nedge {int(keep * 100)} % {g}')
        for plan in ('alone', 'M·M·C·F'):
            for nm, f_ in VAR:
                L = [(f_, f_)] if plan == 'alone' else [(Mx, GOR), (Mx, GOR), (C, GOR), (f_, GOR)]
                starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H_ <= len(A.CAL)]
                res = []
                for i0 in starts:
                    out = [A.account(i0 + 5 * k, i0 + H_, keep, ev, fu) for k, (ev, fu) in enumerate(L)]
                    res.append(([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)], sum(a for ev, _ in out for _, a in ev)))
                le = lambda mo: 100 * st.mean(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res)
                print(f'  {plan:8} {nm:18} paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  '
                      f'median net ${st.median(v for _, v in res):+6.0f}')
