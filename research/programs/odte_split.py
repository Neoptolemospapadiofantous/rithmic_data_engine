#!/usr/bin/env python3
"""odte_split.py — research/preregistered/2026-11-03_0dte_split.md. Read-only."""
import csv, os, statistics as st, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
ready = [r['id'] for r in csv.DictReader(open(f'{ROOT}/data/readiness/all/scorecard.csv')) if r['level'] == 'RESEARCH-READY' and not r['id'].endswith('_pr')]
PLAN = ['weak_day_long', 'gap_or_retest', 'hw_gap_or_retest_rr075_s1', 'pdm_mom', 'pdm_gap', 'eu_close_cont', 'cascade_noon', 'monday_long']
def path(i):
    for d in ('data/readiness/all/reports', 'data/readiness/reports'):
        p = f'{ROOT}/{d}/{i}__full.wf_trades.csv'
        if os.path.exists(p): return p
def per(i):
    p = path(i)
    if not p: return None
    A, B, C = [], [], []
    for r in csv.DictReader(open(p)):
        d = int(r['date']); s = float(r['stop_pts'])
        if s <= 0: continue
        R = (float(r['gross_pts']) - 1.5 * float(r['atr']) / 307.0) / s
        (A if 20190101 <= d <= 20220510 else B if 20220511 <= d <= 20241231 else C if d >= 20250101 else []).append(R)
    if min(len(A), len(B)) < 20: return None
    return st.mean(A), st.mean(B), (st.mean(C) if len(C) >= 10 else float('nan')), len(A), len(B), len(C)
res = {i: per(i) for i in set(ready) | set(PLAN)}
rr = [res[i] for i in ready if res.get(i)]
print(f'{len(rr)} RESEARCH-READY setups with ≥ 20 trades in A and B')
print(f'  B < A: {100 * np.mean([x[1] < x[0] for x in rr]):.0f} %;  C < B: {100 * np.mean([x[2] < x[1] for x in rr if x[2] == x[2]]):.0f} %')
print(f'  median R/trade  A 2019-22/05 {np.median([x[0] for x in rr]):+.3f} | B 2022/05-24 {np.median([x[1] for x in rr]):+.3f} | C 2025-26 {np.nanmedian([x[2] for x in rr]):+.3f}')
print(f'  share positive  A {100*np.mean([x[0] > 0 for x in rr]):.0f} % | B {100*np.mean([x[1] > 0 for x in rr]):.0f} % | C {100*np.nanmean([x[2] > 0 for x in rr if x[2] == x[2]]):.0f} %')
print('\nplan legs (R/trade, n):')
for i in PLAN:
    x = res.get(i)
    print(f'  {i:28} ' + (f'A {x[0]:+.3f} ({x[3]})  B {x[1]:+.3f} ({x[4]})  C {x[2]:+.3f} ({x[5]})' if x else 'no file / too few'))
