#!/usr/bin/env python3
"""rotation_lineups.py — research/preregistered/2026-11-04_rotation_lineups.md. Read-only.
Five Lucid Flex 50K accounts, each with its OWN evaluation strategy (R1 of lottery_accounts.py), at the plan's sizes
(eval 3 MNQ / funded gap retest 2 MNQ; MES accounts 6 / 4 MES). Account model = lottery_accounts.py."""
import statistics as st
import lottery_accounts as LA
RR = f'{LA.ROOT}/data/readiness/reports'
for k, f in (('es_casc', 'es_cascade'), ('es_weak', 'es_weak_day'), ('es_gor', 'es_gap_or_retest')):
    LA.L[k] = LA.load(f'{RR}/{f}__full.wf_trades.csv', 5.0, 57.0, 0.5, 0.25)
    LA.YM[k] = {y: st.mean(v['net'] for d, v in LA.L[k].items() if d // 10000 == y) for y in {d // 10000 for d in LA.L[k]}}
mk = LA.make
NQF = mk(['gor075'], 2); ESF = mk(['es_gor'], 4)
E = {'M (first of pair/cascade/weak)': mk(LA.M, 3), 'pair 10:00': mk(['pair'], 3), 'cascade': mk(['cascade'], 3),
     'weak-day long': mk(['weak'], 3), 'gap retest 2R (model take)': mk(['gor'], 3), 'high-PF pair': mk(['pairH'], 3),
     'MES first of cascade/weak': mk(['es_casc', 'es_weak'], 6)}
def nq(name): return (E[name], NQF)
LINEUPS = {
    'PLAN  5 × M': [nq('M (first of pair/cascade/weak)')] * 5,
    'L1  pair / cascade / weak / gap-retest / high-PF pair': [nq('pair 10:00'), nq('cascade'), nq('weak-day long'), nq('gap retest 2R (model take)'), nq('high-PF pair')],
    'L2  M / M / pair / cascade / gap-retest': [nq('M (first of pair/cascade/weak)')] * 2 + [nq('pair 10:00'), nq('cascade'), nq('gap retest 2R (model take)')],
    'L3  M / pair / cascade / gap-retest / MES': [nq('M (first of pair/cascade/weak)'), nq('pair 10:00'), nq('cascade'), nq('gap retest 2R (model take)'), (E['MES first of cascade/weak'], ESF)],
    'L4  M / M / M / MES / MES': [nq('M (first of pair/cascade/weak)')] * 3 + [(E['MES first of cascade/weak'], ESF)] * 2,
    'L5  pair / cascade / weak / MES / MES': [nq('pair 10:00'), nq('cascade'), nq('weak-day long')] + [(E['MES first of cascade/weak'], ESF)] * 2,
}
if __name__ == '__main__':
    print('trades per year 2019-24 by evaluation strategy:')
    for nm, b in E.items():
        n = sum(1 for d in LA.SES if 20190101 <= d <= 20241231 and b(d, (0, 0)))
        print(f'  {nm:32} {n/6:5.0f}/yr')
    for keep in (0.5, 0.0):
        LA.KEEP[0] = keep; print(f'\n######## edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, H, step in LA.PER:
            S = LA.starts(lo, hi, H, step); print(f'== {g} ({len(S)} starts)')
            for nm, books in LINEUPS.items():
                print(f'  {nm:52} {LA.fmt(LA.summ([LA.port(i, H, books) for i in S]))}', flush=True)
