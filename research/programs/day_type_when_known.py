#!/usr/bin/env python3
"""day_type_when_known.py — DESCRIPTION (no rule, no P&L). Founder 2026-11-11: "which of these can we determine for sure".
Apply the session_stories day-type rules to the session SO FAR at each clock time and compare with the final label:
P(final type | type so far) per time, NQ 1m 2020-26. → out/day_type_when_known.txt"""
import sys, numpy as np
from collections import Counter, defaultdict
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V, session_stories as S
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/day_type_when_known.txt'
def label(o, h, l, c, mm, upto):
    hi, lo = h[:upto + 1].max(), l[:upto + 1].min(); rng = hi - lo; net = c[upto] - o[0]
    k60 = min(upto, 59); f60 = c[k60] - o[0]; cl = (c[upto] - lo) / rng if rng > 0 else .5
    return S.day_type(0, f60, rng, net, cl, 0)
D = [d for d in V.days_of(f'{V.FILLED}/NQ.csv', 'NQ') if d['day'] >= 20200101]
T = [(30, '10:00'), (60, '10:30'), (90, '11:00'), (150, '12:00'), (210, '13:00'), (270, '14:00'), (330, '15:00'), (360, '15:30')]
L = ['Day type applied to the session SO FAR vs the final 16:00 label — NQ 2020-26 (%d sessions). Cell = of the days that look like X at that'
     ' time, %% that END as X (n in brackets). "any" = share of all days whose label at that time equals the final one.' % len(D), '']
fin = {}
for d in D:
    E = len(d['mm']) - 1; fin[d['day']] = label(d['o'], d['h'], d['l'], d['c'], d['mm'], E)
types = ['TREND UP', 'TREND DOWN', 'DRIFT UP', 'DRIFT DOWN', 'RANGE', 'REVERSAL UP', 'REVERSAL DOWN']
L.append('time   ' + ''.join(f'{t:>16s}' for t in types) + '      any')
for m, lab in T:
    agree = Counter(); seen = Counter(); same = 0; n = 0
    for d in D:
        k = np.flatnonzero(d['mm'] == m)
        if not len(k): continue
        now = label(d['o'], d['h'], d['l'], d['c'], d['mm'], int(k[0])); f = fin[d['day']]
        seen[now] += 1; agree[now] += now == f; same += now == f; n += 1
    L.append(f'{lab}  ' + ''.join(f'{(100 * agree[t] / seen[t]) if seen[t] else 0:9.0f}% ({seen[t]:4d})' for t in types) + f'   {100 * same / n:5.0f}%')
L += ['', 'Base rates (final): ' + ' · '.join(f'{t} {100 * v / len(D):.0f}%' for t, v in Counter(fin.values()).most_common())]
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

# looser question: will the day CLOSE on the same side of the 09:30 open as it is now? by size of the move so far (in ATR)
L2 = ['', 'Same side of the 09:30 open at 16:00 as now — % of days (n), by move so far in ATR (the last 14 NY ranges)', '',
      'time      all          < 0.1        0.1-0.25     0.25-0.5     0.5-1.0      >= 1.0']
for m, lab in T:
    b = defaultdict(lambda: [0, 0])
    for d in D:
        k = np.flatnonzero(d['mm'] == m)
        if not len(k): continue
        mv = d['c'][int(k[0])] - d['o'][0]; fe = d['c'][-1] - d['o'][0]; a = abs(mv) / d['atr']
        g = '<0.1' if a < .1 else '0.1' if a < .25 else '0.25' if a < .5 else '0.5' if a < 1 else '1'
        for key in ('all', g): b[key][0] += np.sign(mv) == np.sign(fe); b[key][1] += 1
    L2.append(f'{lab}  ' + ''.join(f'{100 * b[k][0] / max(b[k][1], 1):5.0f}% ({b[k][1]:4d}) ' for k in ('all', '<0.1', '0.1', '0.25', '0.5', '1')))
open(OUT, 'a').write('\n'.join(L2) + '\n'); print('\n'.join(L2))
