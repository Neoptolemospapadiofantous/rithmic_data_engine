#!/usr/bin/env python3
"""flag_addon_halfsize.py — 2026-11-07_flag_ladder_addon.md amendment B3: add-on at the same starting risk ($65 + $65) vs base $130."""
import statistics as st, sys
src = open('/home/theone/Desktop/rithmic_engine/research/programs/flag_ladder_addon.py').read().split("Mx, C, GOR = ")[0].replace("print(", "(lambda *a, **k: None)(")
ns = {'__name__': 'fla'}; exec(compile(src, 'flag_ladder_addon.py', 'exec'), ns)
A, FA, BASE, VAR = ns['A'], ns['FA'], ns['BASE'], ns['VAR']
def fn(T, risk):
    F, by = {}, {}
    for t in T.values():
        n = min(10, max(1, round(risk / (t['s'] * 2.0)))); u = 2 if t['add'] else 1
        net = (t['g'] * t['s'] - u * (1.36 + (0.5 if t['stop'] else 0.0))) * 2.0 * n; worst = u * (-t['s'] - 1.36) * 2.0 * n
        x = F.get(t['d'], (0.0, 0.0)); F[t['d']] = (x[0] + net, min(x[1], x[0] + worst))
    for d, (n_, _) in F.items(): by.setdefault(d // 10000, []).append(n_)
    M = {y: st.mean(v) for y, v in by.items()}
    return lambda d, keep: None if d not in F else (F[d][0] - (1 - keep) * M[d // 10000], min(F[d][1], F[d][0]) - (1 - keep) * M[d // 10000])
X1, X2 = VAR['B1 add on strength (+0.5 R stop order)'], VAR['B2 add on the retest of the entry']
ACC = [('base $130', fn(BASE, 130)), ('B3a strength $65+$65', fn(X1, 65)), ('B3b retest $65+$65', fn(X2, 65))]
Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
for keep in (0.5, 0.0):
    for g, lo, hi, H_, step in (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5)):
        print(f'\nLucid Flex, edge {int(keep * 100)} % {g}')
        for plan in ('alone', 'M·M·C·F'):
            for nm, f_ in ACC:
                Ls = [(f_, f_)] if plan == 'alone' else [(Mx, GOR), (Mx, GOR), (C, GOR), (f_, GOR)]
                starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H_ <= len(A.CAL)]
                res = []
                for i0 in starts:
                    out = [A.account(i0 + 5 * k, i0 + H_, keep, ev, fu) for k, (ev, fu) in enumerate(Ls)]
                    res.append(([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)], sum(a for ev, _ in out for _, a in ev)))
                le = lambda mo: 100 * st.mean(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res)
                print(f'  {plan:8} {nm:22} paid ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  median net ${st.median(v for _, v in res):+6.0f}')
def funded(f, i0, H, keep):
    bal = 52100.0; floor = 50100.0; cyc = 0.0; best = 0.0; paid = []; npay = 0
    for k in range(H):
        if i0 + k >= len(A.CAL): break
        x = f(A.CAL[i0 + k], keep)
        if x is None: continue
        net, br = FA.day(x, bal, floor, 1200.0)
        if br: return True, paid
        bal += net; cyc += net; best = max(best, net); w = bal - 52100.0
        if w >= 500.0 and cyc > 0 and best <= 0.40 * cyc:
            amt = min(2000.0 if npay == 0 else 2500.0, w); bal -= amt; paid.append(0.9 * amt); npay += 1; cyc = 0.0; best = 0.0
    return False, paid
for keep in (0.5, 0.0):
    for g, lo, hi in (('2019-24', 20190101, 20240630), ('2025-26', 20250101, 20260315)):
        starts = [i for i in range(0, len(A.CAL), 5) if lo <= A.CAL[i] <= hi]
        print(f'\nLucid Pro funded past the buffer, edge {int(keep * 100)} % {g}')
        for nm, f_ in ACC:
            R = [funded(f_, i0, 126, keep) for i0 in starts]; cash = [sum(p) for _, p in R]
            print(f'  {nm:22} blown {100 * st.mean(b for b, _ in R):3.0f}% | ≥1 payout {100 * st.mean(len(p) > 0 for _, p in R):3.0f}% | cash 6 mo median ${st.median(cash):5.0f}')
