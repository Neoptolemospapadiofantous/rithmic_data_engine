#!/usr/bin/env python3
"""flag_combo_veto.py — research/preregistered/2026-11-06_flag_combo_veto.md. Read-only. Gap-side flags on every chart, ≤ 2 a day, with a
veto of clearly negative cells and the earnings skip — dropped-trade check + Lucid Flex 50K account."""
import statistics as st
src = open('/home/theone/Desktop/rithmic_engine/research/programs/flag_daily2.py').read().split('\nVAR = [')[0]
src = src.replace("print('trade level')", "if False: print()").replace("for nm, T in SETS.items():", "for nm, T in ():")
ns = {'__name__': 'fd2'}; exec(compile(src, 'flag_daily2.py', 'exec'), ns)
U, BASE, A, ROOT, SESS = ns['U'], ns['BASE'], ns['A'], ns['ROOT'], ns['SESS']
EARN = {int(l) for l in open(f'{ROOT}/research/programs/inputs_earnings/earnings_sessions_engine_rule.txt') if l.strip()}
def pick(late=True, veto=False, earn=False):
    out, n, dropped = [], {}, []
    for t in U:
        if t['y'] < 2015 or not t['withgap'] or n.get(t['d'], 0) >= 2: continue
        if not late and t['k'] >= 90: continue
        if (veto and t['score'] < -0.10) or (earn and t['d'] in EARN): dropped.append(t); continue
        out.append(t); n[t['d']] = n.get(t['d'], 0) + 1
    return out, dropped
SETS = {'C0 gap, all charts, to 15:00': pick(), 'C1 to 11:00 + veto': pick(late=False, veto=True),
        'C2 to 15:00 + veto': pick(veto=True), 'C3 + veto + earnings skip': pick(veto=True, earn=True)}
print('trade level (current best arm D: R/session +0.169 / +0.137, 0.38 / 0.40 a day)')
for nm, (T, Dp) in SETS.items():
    line = f'  {nm:30}'
    for g, lo, hi in (('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231)):
        ss = [d for d in SESS if lo <= d <= hi]; v = [t['r'] for t in T if lo <= t['d'] <= hi]; dv = [t['r'] for t in Dp if lo <= t['d'] <= hi]
        line += (f' | {g} {len(v) / len(ss):.2f}/day R/trade {st.mean(v):+.3f} R/session {sum(v) / len(ss):+.4f}  dropped {len(dv)} '
                 f'({st.mean(dv) if dv else float("nan"):+.2f}/trade, total {sum(dv):+.1f} R)')
    print(line)
def fn(T, r=130):
    F, by = {}, {}
    for t in T:
        n = min(10, max(1, round(r / (t['s'] * 2.0))))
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
VAR = [('current best $130', fn(BASE))] + [(nm.split(' ')[0], fn(T)) for nm, (T, _) in SETS.items()]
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
                print(f'  {plan:8} {nm:20} paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  '
                      f'median net ${st.median(v for _, v in res):+6.0f}')
