#!/usr/bin/env python3
"""flag_grid.py — research/preregistered/2026-11-06_flag_grid.md. Read-only. Grid entries on arm D's gap-side wick flags."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out/flag_pullback'; rng = np.random.default_rng(20261106); ALPHA = 0.0167
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
SESS = [d for d in sorted(AN) if (d, 'RTH') in NQ]
def legs(name):
    T = []
    for a in csv.reader(open(f'{P}/nq_{name}.csv')):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d in AN and sp > 0:
            T.append(dict(d=d, g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop',
                          r=float(a[9]) / sp - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (sp * NOW / AN[d])))
    return T
L = {k: legs(k) for k in ('break', 'wickmid', 'flagmid')}
def sess(T, w):
    s = dict.fromkeys(SESS, 0.0)
    for t in T:
        if t['d'] in s: s[t['d']] += w * t['r']
    return s
GRIDS = {'break alone': {'break': 1.0}, 'G1 three-level grid': {'break': 1 / 3, 'wickmid': 1 / 3, 'flagmid': 1 / 3},
         'G2 two limits': {'wickmid': 0.5, 'flagmid': 0.5}, 'G3 break + wickmid': {'break': 0.5, 'wickmid': 0.5}}
S = {}
for nm, W in GRIDS.items():
    S[nm] = dict.fromkeys(SESS, 0.0)
    for k, w in W.items():
        for d, v in sess(L[k], w).items(): S[nm][d] += v
print('R per session (units of the full $130 risk)')
for nm in GRIDS:
    line = f'  {nm:22}' + ''.join(f' | {g} {st.mean([S[nm][d] for d in SESS if lo <= d <= hi]):+.4f}' for g, lo, hi in
                                 (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231)))
    if nm != 'break alone':
        per = [st.mean([S[nm][d] - S['break alone'][d] for d in SESS if lo <= d <= hi]) for lo, hi in ((20190101, 20221231), (20230101, 20261231))]
        dd = np.array([S[nm][d] - S['break alone'][d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
        p = float((boot <= 0).mean()); line += f'\n  {"":22} vs break {per[0]:+.4f} / {per[1]:+.4f}  p {p:.4f} → {"PASS" if per[0] > 0 and per[1] > 0 and p <= ALPHA else "FAIL"}'
    v = np.array([S[nm][d] for d in SESS if d >= 20190101]); c = np.cumsum(v)
    line += f'  | 2019-26 day sd {v.std():.2f} R, worst day {v.min():+.2f} R, max drawdown {float(np.max(np.maximum.accumulate(c) - c)):.1f} R'
    print(line)
def fn(W):
    F, by = {}, {}
    for k, w in W.items():
        for t in L[k]:
            n = min(10, max(1, round(130 * w / (t['s'] * 2.0))))
            net = (t['g'] * t['s'] - 1.36 - (0.5 if t['stop'] else 0.0)) * 2.0 * n; worst = (-t['s'] - 1.36) * 2.0 * n
            x = F.get(t['d'], (0.0, 0.0)); F[t['d']] = (x[0] + net, x[1] + worst)
    for d, (n_, _) in F.items(): by.setdefault(d // 10000, []).append(n_)
    M = {y: st.mean(v) for y, v in by.items()}
    return lambda d, keep: None if d not in F else (F[d][0] - (1 - keep) * M[d // 10000], min(F[d][1], F[d][0]) - (1 - keep) * M[d // 10000])
Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
for keep in (0.5, 0.0):
    for g, lo, hi, H_, step in (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5)):
        print(f'\nLucid Flex 50K, edge {int(keep * 100)} % {g}')
        for nm, W in GRIDS.items():
            f_ = fn(W)
            for plan in ('alone', 'M·M·C·F'):
                Ls = [(f_, f_)] if plan == 'alone' else [(Mx, GOR), (Mx, GOR), (C, GOR), (f_, GOR)]
                starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H_ <= len(A.CAL)]
                res = []
                for i0 in starts:
                    out = [A.account(i0 + 5 * k, i0 + H_, keep, ev, fu) for k, (ev, fu) in enumerate(Ls)]
                    res.append(([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)], sum(a for ev, _ in out for _, a in ev)))
                le = lambda mo: 100 * st.mean(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res)
                print(f'  {plan:8} {nm:22} paid ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  median net ${st.median(v for _, v in res):+6.0f}')
