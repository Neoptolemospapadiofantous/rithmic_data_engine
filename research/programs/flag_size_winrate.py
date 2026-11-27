#!/usr/bin/env python3
"""flag_size_winrate.py — research/preregistered/2026-11-06_flag_size_winrate.md. Read-only. Size by the recent win rate."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out'; rng = np.random.default_rng(20261106)
NQ = G.load('NQ'); AN = G.atr_series(NQ)
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
SESS = [d for d in sorted(AN) if (d, 'RTH') in NQ]
T = []
for a in csv.reader(open(f'{P}/flag_battery2/base_feat.csv')):
    d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
    if d in AN and sp > 0: T.append(dict(d=d, k=a[3], g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop', win=a[11] == 'target'))
T.sort(key=lambda t: (t['d'], t['k']))
hist, rates = [], []
for t in T:
    prev = [u['win'] for u in hist if u['d'] < t['d']][-20:]
    if len(hist) >= 60 and len(prev) == 20:
        r = st.mean(map(float, prev)); t['hot'] = bool(rates and r >= st.median(rates)); rates.append(r)
    else: t['hot'] = None
    hist.append(t)
def usd(t, risk):
    n = min(20, max(1, round(risk / (t['s'] * 2.0)))); return (t['g'] * t['s'] - 1.36 - (0.5 if t['stop'] else 0.0)) * 2.0 * n, (-t['s'] - 1.36) * 2.0 * n
RULES = {'W1 hot $260': lambda t: 260 if t['hot'] else 130, 'W2 cold $260': lambda t: 260 if t['hot'] is False else 130,
         'W3 flat $195': lambda t: 195 if t['hot'] is not None else 130, 'current $130': lambda t: 130}
SD = {}
for nm, f in RULES.items():
    s = dict.fromkeys(SESS, 0.0)
    for t in T:
        if t['d'] in s: s[t['d']] += usd(t, f(t))[0]
    SD[nm] = s
for g, lo, hi in (('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231)):
    hot = [t for t in T if lo <= t['d'] <= hi and t['hot']]; cold = [t for t in T if lo <= t['d'] <= hi and t['hot'] is False]
    rr = lambda L: st.mean(t['g'] - (1.36 + (0.5 if t['stop'] else 0)) / t['s'] for t in L)
    print(f'{g}: hot flags {len(hot)} R/trade {rr(hot):+.3f} win {100 * st.mean(t["win"] for t in hot):.0f} % | cold {len(cold)} R/trade {rr(cold):+.3f} win {100 * st.mean(t["win"] for t in cold):.0f} %')
for nm in ('W1 hot $260', 'W2 cold $260'):
    per = [st.mean([SD[nm][d] - SD['W3 flat $195'][d] for d in SESS if lo <= d <= hi]) for lo, hi in ((20190101, 20221231), (20230101, 20261231))]
    dd = np.array([SD[nm][d] - SD['W3 flat $195'][d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    print(f'{nm:14} $ per session vs flat $195: 2019-22 {per[0]:+.2f}  2023-26 {per[1]:+.2f}  p {float((boot <= 0).mean()):.4f}')
def fn(rule):
    F, by = {}, {}
    for t in T:
        net, worst = usd(t, rule(t)); F.setdefault(t['d'], []).append((net, worst)); by.setdefault(t['d'] // 10000, []).append(net)
    M = {y: st.mean(v) for y, v in by.items()}
    def f(d, keep):
        L = F.get(d)
        if not L: return None
        run = worst = 0.0
        for n_, w in L:
            sh = (1 - keep) * M[d // 10000]; worst = min(worst, run + w - sh); run += n_ - sh
        return run, min(worst, run)
    return f
Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
for keep in (0.5, 0.0):
    for g, lo, hi, H_, step in (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5)):
        print(f'\nedge {int(keep * 100)} % {g}')
        for plan in ('alone', 'M·M·C·F'):
            for nm, rule in RULES.items():
                f_ = fn(rule); L = [(f_, f_)] if plan == 'alone' else [(Mx, GOR), (Mx, GOR), (C, GOR), (f_, GOR)]
                starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H_ <= len(A.CAL)]
                res = []
                for i0 in starts:
                    out = [A.account(i0 + 5 * k, i0 + H_, keep, ev, fu) for k, (ev, fu) in enumerate(L)]
                    res.append(([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)], sum(a for ev, _ in out for _, a in ev)))
                le = lambda mo: 100 * st.mean(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res)
                print(f'  {plan:8} {nm:14} paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  '
                      f'median net ${st.median(v for _, v in res):+6.0f}')
