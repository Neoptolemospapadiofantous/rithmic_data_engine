#!/usr/bin/env python3
"""flag_ladder_addon.py — research/preregistered/2026-11-07_flag_ladder_addon.md. Read-only.
A: ladders of targets vs the split (paired per trade). B: add-on after +0.5 R (strength / retest) vs base, per session + Lucid lineup."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; O = f'{ROOT}/research/programs/out/flag_ladder_addon'; rng = np.random.default_rng(20261107)
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
SESS = [d for d in sorted(AN) if (d, 'RTH') in NQ]
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
def load(path):
    T = {}
    for a in csv.reader(open(path)):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d not in AN or sp <= 0: continue
        add = len(a) > 12 and a[12] == '1'; u = 2 if add else 1
        T[(d, a[3], a[1])] = dict(d=d, add=add, g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop', win=a[11] == 'target',
                                  r=float(a[9]) / sp - u * (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (sp * NOW / AN[d]))
    return T
print('== A: ladders vs the split (paired per trade)')
SP = load(f'{O}/split.csv')
for nm, f in (('L1 quarters 1/1.25/1.5/2', 'L1'), ('L2 thirds 1/1.5/2', 'L2'), ('L3 halves 1/2', 'L3')):
    X = load(f'{O}/{f}.csv'); keys = [k for k in SP if k in X]
    per = [st.mean([X[k]['r'] - SP[k]['r'] for k in keys if lo <= k[0] <= hi]) for _, lo, hi in ERAS]
    dd = np.array([X[k]['r'] - SP[k]['r'] for k in keys if k[0] >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean()); ok = per[1] >= 0.03 and per[2] >= 0.03 and p <= 0.0167
    rr = '  '.join(f'{g} {st.mean([X[k]["r"] for k in keys if lo <= k[0] <= hi]):+.3f}' for g, lo, hi in ERAS)
    print(f'  {nm:26} R/trade {rr} | vs split {per[0]:+.3f} / {per[1]:+.3f} / {per[2]:+.3f}  p {p:.4f} → {"PASS" if ok else "FAIL"}')
print('  split reference R/trade ' + '  '.join(f'{g} {st.mean([t["r"] for t in SP.values() if lo <= t["d"] <= hi]):+.3f}' for g, lo, hi in ERAS))
print('\n== B: add-on after +0.5 R vs base (per session, units of one base unit)')
BASE = load(f'{ROOT}/research/programs/out/flag_pullback/nq_break.csv')
def sess(T):
    s = dict.fromkeys(SESS, 0.0)
    for t in T.values():
        if t['d'] in s: s[t['d']] += t['r']
    return s
SB = sess(BASE); VAR = {}
for nm, f in (('B1 add on strength (+0.5 R stop order)', 'B1'), ('B2 add on the retest of the entry', 'B2')):
    X = load(f'{O}/{f}.csv'); VAR[nm] = X; SX = sess(X)
    per = [st.mean([SX[d] - SB[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    dd = np.array([SX[d] - SB[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean())
    ad = [t for t in X.values() if t['add'] and t['d'] >= 20190101]
    print(f'  {nm:40} adds on {100 * len(ad) / max(1, sum(1 for t in X.values() if t["d"] >= 20190101)):.0f} % of trades (2019-26) | '
          f'R/session vs base {per[0]:+.4f} / {per[1]:+.4f} / {per[2]:+.4f}  p {p:.4f} → trade level {"PASS" if per[1] > 0 and per[2] > 0 and p <= 0.025 else "FAIL"}')
def fn(T):
    F, by = {}, {}
    for t in T.values():
        n = min(10, max(1, round(130 / (t['s'] * 2.0)))); u = 2 if t['add'] else 1
        net = (t['g'] * t['s'] - u * (1.36 + (0.5 if t['stop'] else 0.0))) * 2.0 * n; worst = u * (-t['s'] - 1.36) * 2.0 * n
        x = F.get(t['d'], (0.0, 0.0)); F[t['d']] = (x[0] + net, min(x[1], x[0] + worst))
    for d, (n_, _) in F.items(): by.setdefault(d // 10000, []).append(n_)
    M = {y: st.mean(v) for y, v in by.items()}
    return lambda d, keep: None if d not in F else (F[d][0] - (1 - keep) * M[d // 10000], min(F[d][1], F[d][0]) - (1 - keep) * M[d // 10000])
Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
ACC = [('base (measured move)', fn(BASE))] + [(nm.split(' ')[0], fn(X)) for nm, X in VAR.items()]
for keep in (0.5, 0.0):
    for g, lo, hi, H_, step in (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5)):
        print(f'\n  Lucid Flex lineup M · M · C · F, edge {int(keep * 100)} % {g}')
        for nm, f_ in ACC:
            Ls = [(Mx, GOR), (Mx, GOR), (C, GOR), (f_, GOR)]
            starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H_ <= len(A.CAL)]
            res = []
            for i0 in starts:
                out = [A.account(i0 + 5 * k, i0 + H_, keep, ev, fu) for k, (ev, fu) in enumerate(Ls)]
                res.append(([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)], sum(a for ev, _ in out for _, a in ev)))
            le = lambda mo: 100 * st.mean(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res)
            print(f'    {nm:22} paid ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  median net ${st.median(v for _, v in res):+6.0f}')
