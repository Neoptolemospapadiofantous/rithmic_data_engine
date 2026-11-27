#!/usr/bin/env python3
"""book_search.py — research/preregistered/2026-11-03_book_search.md. Greedy book selection on P(first payout ≤ 3 months), Lucid Flex 50K.
Read-only. Selection on starts 2016-01 … 2021-09 (sim cut at 2021-12-31), judged on starts 2022-2025, edge kept 50 %, zero-edge control."""
import sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from prop_book_common import *
M_EVAL = ['M_pair', 'M_cascade', 'M_weak']; M_FUND = ['M_gor075']
TR = (20160101, 20210930); CAP = 20220101; TE = (20220101, 20251231)

def score(Lg, SES, sidx, evl, ful, cap):
    ev = tolists(Lg.book(evl)); fu = tolists(Lg.book(ful))
    o = outcomes(SES, sidx, ev, fu, cap_date=cap, eq=3, fq=2); a, b, c = summ(o); return a, b, c, o

def greedy(Lg, SES, sidx, fixed_other, which, maxlegs, cand):
    cur = []; base = None
    while len(cur) < maxlegs:
        best = None
        for c in cand:
            if c in cur: continue
            legs = cur + [c]
            s = score(Lg, SES, sidx, legs, fixed_other, CAP) if which == 'eval' else score(Lg, SES, sidx, fixed_other, legs, CAP)
            key = (s[0], -s[1])
            if best is None or key > best[0]: best = (key, c, s)
        gain = best[2][0] - (base[0] if base else 0.0)
        print(f'   step {len(cur)+1}: + {best[1]:34} train ≤3mo {best[2][0]:5.1f} never {best[2][1]:5.1f} (gain {gain:+.1f})', flush=True)
        if base is not None and gain < 1.0: break
        cur.append(best[1]); base = best[2]
    return cur

def judge(Lg, SES, name, evl, ful, ref=None):
    sidx = starts(SES, *TE); res = {}
    for keep in (0.5, 0.0, 1.0):
        Lg.shrink(keep); o = score(Lg, SES, sidx, evl, ful, None)[3]; res[keep] = o
    return res

def row(lbl, o, oM=None):
    a, b, c = summ(o); (l3, nv) = boot(o)
    s = f'  {lbl:44} ≤3mo {a:5.1f} [{l3[0]:4.1f},{l3[1]:4.1f}] never {b:5.1f} [{nv[0]:4.1f},{nv[1]:4.1f}] EV {c:+6.0f}'
    if oM is not None:
        (d3, dn) = boot(o, oM); s += f' | vs M Δ≤3mo {a - summ(oM)[0]:+5.1f} [{d3[0]:+5.1f},{d3[1]:+5.1f}] Δnever {b - summ(oM)[1]:+5.1f} [{dn[0]:+5.1f},{dn[1]:+5.1f}]'
    return s

for cost in ('edge', 'today'):
    pool = load_pool(cost); Lg = Legs(pool); SES = Lg.SES
    print(f'\n######## cost view: {cost}  ({len(Lg.names)} legs, {len(SES)} sessions {SES[0]}–{SES[-1]})', flush=True)
    Lg.shrink(0.5); trs = starts(SES, *TR)
    m = score(Lg, SES, trs, M_EVAL, M_FUND, CAP); print(f'  book M on training starts ({len(trs)}): ≤3mo {m[0]:.1f} never {m[1]:.1f}')
    if cost == 'edge':
        print(' -- eval greedy (funded = M_gor075 @2)'); EV = greedy(Lg, SES, trs, M_FUND, 'eval', 5, Lg.names)
        print(' -- funded greedy (eval = selected)'); FU = greedy(Lg, SES, trs, EV, 'fund', 2, Lg.names)
        print(' -- funded greedy (eval = M)'); FU_M = greedy(Lg, SES, trs, M_EVAL, 'fund', 2, Lg.names)
        SEL = (EV, FU, FU_M)
    EV, FU, FU_M = SEL
    print(f'  selected eval {EV} / funded {FU}; M eval + funded {FU_M}')
    books = {'M': (M_EVAL, M_FUND), 'S (eval+funded searched)': (EV, FU), 'S_eval + M funded': (EV, M_FUND), 'M eval + searched funded': (M_EVAL, FU_M)}
    R = {k: judge(Lg, SES, k, *v) for k, v in books.items()}
    for g, lo, hi in (('2022-25', 20220101, 20251231), ('2025 only', 20250101, 20251231)):
        for keep, kl in ((0.5, 'edge 50 %'), (0.0, 'ZERO edge'), (1.0, 'edge 100 %')):
            print(f' == test {g}, {kl}')
            sel = lambda o: [x for x, i in zip(o, starts(SES, *TE)) if lo <= SES[i] <= hi]
            for k in books:
                o = sel(R[k][keep]); oM = sel(R['M'][keep])
                print(row(k, o, None if k == 'M' else oM), flush=True)
