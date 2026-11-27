#!/usr/bin/env python3
"""pf25_search.py — research/preregistered/2026-11-03_pf25_search.md. Read-only."""
import csv, math, bisect, datetime as dt, collections, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
F = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
A = f'{ROOT}/data/readiness/all/reports'
SRC = {'pdm_mom': F, 'pdm_gap': F, 'pdm_mom_hw': F, 'pdm_gap_hw': F, 'm1_10am_all': A, 'm1_10am_wide': A, 'pdm_mom_confirm': A, 'pdm_gap_confirm': A}
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    VIX[int(dt.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y%m%d'))] = float(r['CLOSE'])
vd = sorted(VIX)
def vix_fell(d):
    i = bisect.bisect_left(vd, d) - 1
    return i >= 1 and VIX[vd[i]] < VIX[vd[i - 1]]
# gap sign per day from the cache (ET wall-clock epochs)
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 4]).to_numpy(float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
op = {}; cl = {}
for i in np.nonzero(mod == 570)[0]: op[int(day[i])] = a[i, 1]
for i in np.nonzero((mod >= 950) & (mod <= 959))[0]: cl[int(day[i])] = a[i, 2]   # last RTH close kept (ascending)
cdays = sorted(cl); GAP = {}
for k, dd in enumerate(sorted(op)):
    j = bisect.bisect_left(cdays, dd) - 1
    if j >= 0: GAP[int((dt.date(1970, 1, 1) + dt.timedelta(days=dd)).strftime('%Y%m%d'))] = np.sign(op[dd] - cl[cdays[j]])
def load(leg, cost):
    out = []
    for r in csv.DictReader(open(f'{SRC[leg]}/{leg}__full.wf_trades.csv')):
        d = int(r['date']); k = 307.0 / float(r['atr']); g = float(r['gross_pts']); sp = float(r['stop_pts']); dr = int(r['dir'])
        stopped = g <= -0.98 * sp
        net = g * k - cost - (0.5 if stopped else 0)
        out.append((d, net, dr))
    return out
FILT = {'none': lambda d, dr: True, 'vixfall': lambda d, dr: vix_fell(d), 'gapagree': lambda d, dr: GAP.get(d, 0) == dr,
        'both': lambda d, dr: vix_fell(d) and GAP.get(d, 0) == dr}
def pf(x):
    x = np.asarray(x); l = -x[x < 0].sum(); return x[x > 0].sum() / l if l > 0 else float('inf')
def maxdd_usd(x):   # 1 MNQ = $2/pt
    c = np.cumsum(np.asarray(x) * 2.0); return float((np.maximum.accumulate(np.concatenate([[0], c]))[1:] - c).max()) if len(c) else 0.0
for cost_name, cost in (('measured 1.36', 1.36), ('model 4.43', 4.43)):
    cells = {(leg, fn): [x for x in load(leg, cost) if FILT[fn](x[0], x[2])] for leg in SRC for fn in FILT}
    print(f'\n===== cost {cost_name} pts per MNQ round trip (+0.5 on stops)')
    ins = sorted(((pf([x[1] for x in v if 2011 <= x[0] // 10000 <= 2024]), k, v) for k, v in cells.items()
                  if len([1 for x in v if 2011 <= x[0] // 10000 <= 2024]) >= 60), key=lambda z: -z[0])
    print('in-sample best cells 2011-24 (back-fit view): PF / n / trades per yr / max DD $ at 1 MNQ')
    for p_, k, v in ins[:6]:
        f = [x[1] for x in v if 2011 <= x[0] // 10000 <= 2024]
        print(f'  {k}: PF {p_:.2f} n {len(f)} ({len(f)/14:.0f}/yr) DD ${maxdd_usd(f):.0f}')
    wf = []
    for Y in range(2016, 2027):
        best = None
        for k, v in cells.items():
            past = [x[1] for x in v if Y - 5 <= x[0] // 10000 <= Y - 1]
            if len(past) >= 30 and (best is None or pf(past) > best[0]): best = (pf(past), k)
        tr = [x for x in cells[best[1]] if x[0] // 10000 == Y]; wf += tr
        print(f'  {Y}: {best[1]} (past PF {best[0]:.2f}) → {len(tr)} trades PF {pf([x[1] for x in tr]):.2f} {sum(x[1] for x in tr):+.0f} pts')
    x = [z[1] for z in wf]; per = lambda lo, hi: pf([z[1] for z in wf if lo <= z[0] // 10000 <= hi])
    nyr = len(x) / 10.8; ok = pf(x) >= 2.5 and nyr >= 20 and maxdd_usd(x) <= 1000 and min(per(2016, 2020), per(2021, 2024), per(2025, 2026)) >= 1.5
    print(f'WALK-FORWARD 2016-26: {len(x)} trades ({nyr:.0f}/yr) win {100*np.mean(np.array(x) > 0):.0f}% PF {pf(x):.2f} '
          f'mean {np.mean(x):+.2f} pts | PF 2016-20 {per(2016,2020):.2f} 2021-24 {per(2021,2024):.2f} 2025-26 {per(2025,2026):.2f} | '
          f'max DD 1 MNQ ${maxdd_usd(x):.0f} → {"PASS" if ok else "FAIL"}')
