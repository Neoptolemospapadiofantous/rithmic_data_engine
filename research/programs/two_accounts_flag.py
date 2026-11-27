#!/usr/bin/env python3
"""two_accounts_flag.py — research/preregistered/2026-11-04_two_accounts_flag_first_hour.md. Read-only."""
import statistics as st, numpy as np
import lottery_accounts as LA
F = f'{LA.A}/flag5_trend__full.wf_trades.csv'
LA.L['flag'] = LA.load(F)
LA.L['flag1h'] = {d: v for d, v in LA.L['flag'].items() if (v['ent'] % 86400) // 60 <= 630}
for k in ('flag', 'flag1h'):
    LA.YM[k] = {y: st.mean(v['net'] for d, v in LA.L[k].items() if d // 10000 == y) for y in {d // 10000 for d in LA.L[k]}}
print('trade level, $ per MNQ at today\'s ATR (net of cost):')
for k in ('flag', 'flag1h', 'pair', 'cascade', 'gor075'):
    T = LA.L[k]
    for g, lo, hi in (('2011-18', 20110101, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20261231)):
        x = np.array([v['net'] for d, v in T.items() if lo <= d <= hi]); yrs = {'2011-18': 8, '2019-24': 6, '2025-26': 1.2}[g]
        if len(x): print(f'  {k:8} {g}: {len(x)/yrs:5.0f}/yr  mean ${x.mean():+6.1f}  PF {x[x>0].sum()/max(-x[x<0].sum(),1e-9):4.2f}  n {len(x)}')
mk = LA.make; G2 = mk(['gor075'], 2); FL2 = mk(['flag1h'], 2)
PAIRS = {'2 × M (plan)': [(mk(LA.M, 3), G2)] * 2,
         '2 × flag all day, funded gap retest': [(mk(['flag'], 3), G2)] * 2,
         '2 × flag first hour, funded gap retest': [(mk(['flag1h'], 3), G2)] * 2,
         '2 × flag first hour, funded flag 1st hour': [(mk(['flag1h'], 3), FL2)] * 2,
         'M + flag first hour': [(mk(LA.M, 3), G2), (mk(['flag1h'], 3), G2)]}
for keep in (0.5, 0.0):
    LA.KEEP[0] = keep; print(f'\n######## edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
    for g, lo, hi, H, step in LA.PER:
        S = LA.starts(lo, hi, H, step); print(f'== {g} ({len(S)} starts)')
        for nm, b in PAIRS.items(): print(f'  {nm:44} {LA.fmt(LA.summ([LA.port(i, H, b) for i in S]))}', flush=True)
