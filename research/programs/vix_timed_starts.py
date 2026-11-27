#!/usr/bin/env python3
"""vix_timed_starts.py — research/preregistered/2026-11-03_vix_timed_starts.md. Read-only."""
import io, contextlib, statistics as st, numpy as np, bisect
src = open('/home/theone/Desktop/rithmic_engine/research/programs/plan_tests_20261103.py').read().split("L50 = PRODUCTS['LFlex50']")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
L50 = PRODUCTS['LFlex50']
def vix_prev(d, k=1):
    i = bisect.bisect_left(vd, d) - 1
    return VIX[vd[i]], (VIX[vd[i]] / VIX[vd[i - k]] - 1 if i >= k else 0.0)
starts = [i for i in range(20, len(SES), 2) if 20120101 <= SES[i] <= 20251031]
R = {i: window(i, P=L50, qe=4, qf=1) for i in starts}
CONDS = {'all': lambda d: True, 'VIX>=20': lambda d: vix_prev(d)[0] >= 20, 'VIX>=25': lambda d: vix_prev(d)[0] >= 25,
         'VIX<15': lambda d: vix_prev(d)[0] < 15, 'VIX up 1d': lambda d: vix_prev(d)[1] > 0, 'VIX +10% 5d': lambda d: vix_prev(d, 5)[1] > 0.10}
print('Lucid Flex 50K plan (eval 4 / funded 1, 4 attempts), starts every 2nd session; ≤3mo = first payout within 63 sessions')
for c, f in CONDS.items():
    line = []
    for g, lo, hi in (('2012-18', 20120101, 20181231), ('2019-24', 20190101, 20241231), ('2025', 20250101, 20251031)):
        S = [i for i in starts if lo <= SES[i] <= hi and f(SES[i])]
        if not S: line.append(f'{g}: n 0'); continue
        fx = [R[i][0] for i in S]
        line.append(f'{g}: n {len(S):3} ≤3mo {100*np.mean([x is not None and x <= 63 for x in fx]):3.0f} % nothing {100*np.mean([R[i][1] == 0 for i in S]):3.0f} % EV {st.mean(R[i][1]-R[i][2] for i in S):+5.0f}')
    allq = [i for i in range(len(SES)) if SES[i] >= 20120101 and f(SES[i])]
    gaps = [b - a for a, b in zip(allq, allq[1:])]
    print(f'{c:12} ' + ' | '.join(line) + f' | qualifying days {100*len(allq)/max(1,sum(SES[i] >= 20120101 for i in range(len(SES)))):.0f} %')
