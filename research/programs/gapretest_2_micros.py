#!/usr/bin/env python3
"""gapretest_2_micros.py — research/preregistered/2026-12-08_gapretest_2_micros.md. Read-only research.
The funded plan with the gap retest at 2 micros against the plan as it is. Shares funded_book_search.py's validated fast pipeline."""
import os, numpy as np
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/funded_book_search.py').read()
exec(src[:src.index('BOOKS = [w for w')].replace('funded_book_search.txt', 'gapretest_2_micros.txt'))
LN.clear(); OUT = f'{PO}/gapretest_2_micros.txt'
A, B, C = (1, 2, 1, 1, 1, 0, 0), (1, 2, 1, 1, 2, 0, 0), (1, 2, 1, 1, 3, 0, 0)
P23 = [d for d in sess if 20230101 <= d <= 20231231]; P24 = JU; P21 = CH; ALL = P23 + P24
EV2, LEG2 = prep(2)
def nets(starts, EV, leg, w): return np.array([fast(idx[s], EV, bk(w, leg))[0] for s in starts])
def firsts(starts, EV, leg, w): return [fast(idx[s], EV, bk(w, leg))[1] for s in starts]
def st(starts, EV, leg, w):
    n = nets(starts, EV, leg, w); f = firsts(starts, EV, leg, w)
    return dict(mean=n.mean(), med=np.median(n), p10=np.quantile(n, .1), p6=sum(1 for x in f if x is not None and x <= 6) / len(f))
say('# The funded plan with the gap retest at 2 micros — research/preregistered/2026-12-08_gapretest_2_micros.md')
say(f'starts: 2021-22 {len(P21)} · 2023 {len(P23)} · 2024-25 {len(P24)}; lists end {last}')
def row(lab, s): return f'  {lab:<28} mean ${s["mean"]:+7,.0f} · median ${s["med"]:+7,.0f} · 10th pct ${s["p10"]:+7,.0f} · cash ≤6 mo {100*s["p6"]:3.0f}%'
R = {}
for pl, ps in (('2021-22 (not judged)', P21), ('2023', P23), ('2024-25', P24)):
    say(f'\n## Starts {pl}')
    for lab, w in (('A plan', A), ('B gap retest 2', B), ('  gap retest 3 (not judged)', C)):
        R[(pl, lab)] = st(ps, EV1, LEG1, w); say(row(lab, R[(pl, lab)]))
    R[(pl, 'A2')] = st(ps, EV2, LEG2, A); R[(pl, 'B2')] = st(ps, EV2, LEG2, B)
    say(f'  2 ticks: A mean ${R[(pl,"A2")]["mean"]:+,.0f} · B mean ${R[(pl,"B2")]["mean"]:+,.0f}')
d = nets(ALL, EV1, LEG1, B) - nets(ALL, EV1, LEG1, A); rng = np.random.default_rng(7); n = len(d); nb = int(np.ceil(n / 60)); bs = []
for _ in range(2000):
    s0 = rng.integers(0, n - 60 + 1, nb); bs.append(np.concatenate([d[a:a + 60] for a in s0])[:n].mean())
q5, q50, q95 = np.quantile(bs, [.05, .5, .95])
say(f'\n## Paired difference B − A, all {n} starts 2023 → end: mean ${d.mean():+,.0f} · B better in {100*(d>0).mean():.0f}% · worse in {100*(d<0).mean():.0f}% · bootstrap 5 / 50 / 95 %: ${q5:+,.0f} / ${q50:+,.0f} / ${q95:+,.0f}')
g = L['gapretest'].copy(); g['y'] = g.date // 10000; g['net'] = g.pts - 0.75
say('gap retest alone, net points by year: ' + ' · '.join(f'{y} {v:+.0f} ({c})' for y, v, c in zip(*[g.groupby("y").net.sum().index[-7:], g.groupby("y").net.sum().values[-7:], g.groupby("y").net.size().values[-7:]])))
ch = []
p = [('2023',), ('2024-25',)]
a23, b23, a24, b24 = R[('2023', 'A plan')], R[('2023', 'B gap retest 2')], R[('2024-25', 'A plan')], R[('2024-25', 'B gap retest 2')]
ch.append(all(b['mean'] - a['mean'] >= 300 and b['med'] >= a['med'] for a, b in ((a23, b23), (a24, b24))))
ch.append(all(b['p10'] >= a['p10'] - 300 for a, b in ((a23, b23), (a24, b24))))
ch.append(all(b['p6'] >= a['p6'] - 0.02 for a, b in ((a23, b23), (a24, b24))))
ch.append(all(R[(k, 'B2')]['mean'] > R[(k, 'A2')]['mean'] for k in ('2023', '2024-25')))
ch.append(q5 > 0)
say(f'\nchecks [mean +$300 & median, both | 10th pct | cash ≤6 mo | 2 ticks | bootstrap 5th pct > 0]: {"".join("Y" if x else "n" for x in ch)}')
say(f'VERDICT: {"PASS" if all(ch) else "FAIL"} — gap retest at 2 micros in the funded plan')
open(OUT, 'w').write('\n'.join(LN) + '\n')
