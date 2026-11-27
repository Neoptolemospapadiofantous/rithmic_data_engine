#!/usr/bin/env python3
"""flag_r_levers.py — research/preregistered/2026-11-05_flag_r_levers.md. Read-only.
Arm D (gap-side flags) under stop / target / time-stop variants and first-flag-only: net R on each trade's own stop at today's cost,
by era, walk-forward pick vs the base, paired per-day t; gap-size terciles. Inputs: wick_flag_replay CSVs (arg 1 = their directory)."""
import csv, glob, math, os, statistics as st, sys, bisect, calendar
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; DIR = sys.argv[1]
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
def load(p):
    out = []
    for a in csv.reader(open(p)):
        d = int(a[0])
        if d not in ATR: continue
        stop = abs(float(a[4]) - float(a[5])); today = stop * 307.0 / ATR[d]
        net = float(a[9]) / stop - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / today
        out.append((d, net))
    return out
V = {os.path.basename(p)[:-4]: load(p) for p in sorted(glob.glob(f'{DIR}/*.csv'))}
BASE = 's_wick_t_1_x_0'
def tt(x): return st.mean(x) / (st.stdev(x) / math.sqrt(len(x))) if len(x) > 2 and st.stdev(x) > 0 else float('nan')
E = (('2010-18', 0, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 99999999))
def era(v, lo, hi): return [x for d, x in v if lo <= d <= hi]
print('net R per trade on its own stop at today\'s cost (risk-sized: $ = R × $130); arm D = gap-side flags\n')
print(f'{"variant":22}' + ''.join(f'{e:>26}' for e, _, _ in E) + f'{"all":>22}')
for k, v in sorted(V.items(), key=lambda kv: -st.mean(x for _, x in kv[1])):
    row = ''.join(f'{st.mean(era(v, lo, hi)):+.3f} t{tt(era(v, lo, hi)):+4.1f} n{len(era(v, lo, hi)):4d}    ' for _, lo, hi in E)
    print(f'{k + (" (BASE)" if k == BASE else ""):22}{row}{st.mean(x for _, x in v):+.3f} t{tt([x for _, x in v]):+.1f}')
def daysum(v):
    s = {}
    for d, x in v: s[d] = s.get(d, 0.0) + x
    return s
print('\nWALK-FORWARD 2016-26: each year the variant with the best net R per trade over the earlier years (≥ 100 trades)')
picked = []
for y in range(2016, 2027):
    cand = [(st.mean([x for d, x in v if d // 10000 < y]), k) for k, v in V.items() if sum(1 for d, _ in v if d // 10000 < y) >= 100]
    m, k = max(cand); test = [(d, x) for d, x in V[k] if d // 10000 == y]; picked += test
    b = [x for d, x in V[BASE] if d // 10000 == y]
    print(f'  {y}: {k:20} (train {m:+.3f}) → {st.mean([x for _, x in test]) if test else float("nan"):+.3f} n{len(test):3d}   base {st.mean(b) if b else float("nan"):+.3f} n{len(b)}')
bw = [(d, x) for d, x in V[BASE] if 2016 <= d // 10000]
pw, bb = daysum(picked), daysum(bw); days = sorted(set(pw) | set(bb)); diff = [pw.get(d, 0.0) - bb.get(d, 0.0) for d in days]
late = [pw.get(d, 0.0) - bb.get(d, 0.0) for d in days if d >= 20230101]
print(f'  pooled: walk-forward {st.mean([x for _, x in picked]):+.3f} R/trade (n {len(picked)}) vs base {st.mean([x for _, x in bw]):+.3f} (n {len(bw)}); '
      f'per-day difference {st.mean(diff):+.3f} R (paired t {tt(diff):+.2f}); 2023-26 {st.mean(late):+.3f} (t {tt(late):+.2f})')
# lever 4: gap size terciles on the base
def bars(sym='NQ'):
    ep, o, c = [], [], []
    for ln in open(f'{ROOT}/data/edge_lab/cache/{sym}.csv'):
        a = ln.split(','); ep.append(int(a[0])); o.append(float(a[1])); c.append(float(a[4]))
    return np.array(ep), np.array(o), np.array(c)
EP, O, C = bars()
def et(d, m): return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + m * 60
import time
SES = sorted({int(time.strftime('%Y%m%d', time.gmtime(e))) for e in EP[(EP % 86400) // 60 == 570]})
GAP = {}
for k in range(1, len(SES)):
    d, p = SES[k], SES[k - 1]; i0 = bisect.bisect_left(EP, et(d, 570)); ip = bisect.bisect_left(EP, et(p, 960)) - 1
    if d in ATR and EP[i0] == et(d, 570): GAP[d] = abs(O[i0] - C[ip]) / ATR[d]
base = [(d, x) for d, x in V[BASE] if d in GAP]
cut = np.quantile([GAP[d] for d, _ in base if d < 20230101], [1 / 3, 2 / 3])
print(f'\nLEVER 4 GAP SIZE (|gap| ÷ ATR terciles cut on 2010-22: < {cut[0]:.3f} / {cut[0]:.3f}-{cut[1]:.3f} / ≥ {cut[1]:.3f})')
for nm, lo, hi in (('2010-22', 0, 20221231), ('2023-26', 20230101, 99999999)):
    cells = []
    for q in range(3):
        x = [v for d, v in base if lo <= d <= hi and np.searchsorted(cut, GAP[d], side='right') == q]
        cells.append(f'{["small", "mid", "big"][q]} {st.mean(x):+.3f} n{len(x):4d} t{tt(x):+.1f}')
    print(f'  {nm}: ' + ' | '.join(cells))
