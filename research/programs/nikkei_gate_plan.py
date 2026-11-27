#!/usr/bin/env python3
"""nikkei_gate_plan.py — research/preregistered/2026-11-03_nikkei_gate_plan.md. Read-only."""
import sys, io, contextlib, csv, math, statistics as st, numpy as np, collections
ROOT = '/home/theone/Desktop/rithmic_engine'
H = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/hist/raw'
sys.argv = ['x', H, '/nonexistent']
src = open(f'{ROOT}/research/programs/cross_market_eu_asia.py').read().split('# NQ day trades')[0]
src = src.replace("EU = feature(load('grxeur'), 180, 565); FT = feature(load('ukxgbp'), 180, 565)", "")
g = {}; exec(src, g); NKf = g['NKf']
print(f'Nikkei session features: {len(NKf)} NY dates {min(NKf)}..{max(NKf)}')
p = open(f'{ROOT}/research/programs/plan_tests_20261103.py').read().split("L50 = PRODUCTS['LFlex50']")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(p)
L50 = PRODUCTS['LFlex50']
def dirs(path):
    return {int(r['date']): int(r['dir']) for r in csv.DictReader(open(path))}
gdir = dirs(f'{ROOT}/data/readiness/reports/gap_or_retest__full.wf_trades.csv'); pgdir = dirs(f'{R}/pdm_gap__full.wf_trades.csv')
dis = lambda d, s: NKf.get(d) is not None and abs(NKf[d]) >= 0.2 and s * NKf[d] < 0
agr = lambda d, s: NKf.get(d) is not None and abs(NKf[d]) >= 0.2 and s * NKf[d] > 0
def t2(a, b):
    if len(a) < 3 or len(b) < 3: return float('nan')
    return (st.mean(a) - st.mean(b)) / math.sqrt(st.variance(a) / len(a) + st.variance(b) / len(b))
print('\nleg R/trade by Nikkei agreement (walk-forward trades, R = net/stop as written):')
for lab, path in (('gap_or_retest', f'{ROOT}/data/readiness/reports/gap_or_retest__full.wf_trades.csv'), ('pdm_gap', f'{R}/pdm_gap__full.wf_trades.csv'),
                  ('hw_gap_or_retest_rr075_s1', f'{ROOT}/data/readiness/all/reports/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')):
    T = [(int(r['date']), int(r['dir']), float(r['net_pts']) / float(r['stop_pts'])) for r in csv.DictReader(open(path))]
    for pl, lo, hi in (('2011-24', 20110101, 20241231), ('2025-26', 20250101, 20271231)):
        A = [x for d, s, x in T if lo <= d <= hi and agr(d, s)]; D = [x for d, s, x in T if lo <= d <= hi and dis(d, s)]
        Fm = [x for d, s, x in T if lo <= d <= hi and not agr(d, s) and not dis(d, s)]
        f = lambda v: f'{st.mean(v):+.3f} (n {len(v)})' if v else '—'
        print(f'  {lab:27} {pl}: agree {f(A):16} disagree {f(D):16} rest {f(Fm):16} agree−disagree t {t2(A, D):+.2f}')
base = report('plan, no gate', P=L50, qe=4, qf=1)
G = {d: v for d, v in LEGS['gor'].items() if not dis(d, gdir.get(d, 0))}
Pm = collections.defaultdict(list)
for d in set(mom) | set(gap):
    if d in gap and not dis(d, pgdir.get(d, 0)): Pm[d] = gap[d]
    elif d in mom: Pm[d] = mom[d]
LEGS['gor'] = G; LEGS['pair'] = Pm
report('plan, gap legs skip Nikkei-disagree days', P=L50, qe=4, qf=1)
