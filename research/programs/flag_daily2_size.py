#!/usr/bin/env python3
"""flag_daily2_size.py — research/preregistered/2026-11-06_flag_daily2_size.md. Read-only. flag_daily2's picks with size tilts."""
import statistics as st, numpy as np
src = open('/home/theone/Desktop/rithmic_engine/research/programs/flag_daily2.py').read().split('\nVAR = [')[0].replace("print('trade level')", "if False: print()")
src = src.replace("for nm, T in SETS.items():", "for nm, T in ():")
ns = {'__name__': 'fd2'}; exec(compile(src, 'flag_daily2.py', 'exec'), ns)
U, pick, BASE, A = ns['U'], ns['pick'], ns['BASE'], ns['A']
cut = {}
for Y in range(2015, 2027):
    prior = [t['score'] for t in U if t['y'] < Y and t['y'] >= 2015] or [t['score'] for t in U if t['y'] < Y]
    cut[Y] = float(np.percentile(prior, 80))
for t in U: t['top'] = bool(t['y'] >= 2015 and t['score'] > 0 and t['score'] >= cut.get(t['y'], 1e9))
def fn(T, size):
    F, by = {}, {}
    for t in T:
        n = size(t)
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
risk = lambda r: (lambda t: min(20, max(1, round(r / (t['s'] * 2.0)))))
D3, D2 = pick('D3'), pick('D2')
print(f"TOP share of D3 picks 2019-26: {100 * st.mean(t['top'] for t in D3 if t['d'] >= 20190101):.0f} %; of D2: {100 * st.mean(t['top'] for t in D2 if t['d'] >= 20190101):.0f} %")
for g, lo, hi in (('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231)):
    a = [t['r'] for t in D3 if lo <= t['d'] <= hi and t['top']]; b = [t['r'] for t in D3 if lo <= t['d'] <= hi and not t['top']]
    print(f'  D3 {g}: TOP R/trade {st.mean(a) if a else float("nan"):+.3f} (n {len(a)})  rest {st.mean(b):+.3f} (n {len(b)})')
VAR = [('current best $130', fn(BASE, risk(130))),
       ('S1 D3 $260', fn(D3, risk(260))),
       ('S2 D3 TOP $260 / $130', fn(D3, lambda t: risk(260 if t['top'] else 130)(t))),
       ('S3 D3 TOP $390 / $130', fn(D3, lambda t: risk(390 if t['top'] else 130)(t))),
       ('S4 D2 by side', fn(D2, lambda t: (risk(260 if t['top'] else 130)(t) if t['withgap'] else 1)))]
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
                print(f'  {plan:8} {nm:24} paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  '
                      f'median net ${st.median(v for _, v in res):+6.0f}')
