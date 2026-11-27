#!/usr/bin/env python3
"""flag_news_days.py — research/preregistered/2026-11-05_flag_news_days.md. Read-only.
Gap-side flags (arm D) on scheduled-news days (CPI / NFP / PPI / FOMC, Postgres calendar → inputs_20261019/news_days.csv) vs other days."""
import csv, math, statistics as st
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
NEWS = {}
for d, k in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/news_days.csv')): NEWS.setdefault(int(d), set()).add(k)
T = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/wick_flag_replay_D.csv')):
    d = int(a[0])
    if d not in ATR: continue
    s = abs(float(a[4]) - float(a[5])); T.append((d, float(a[9]) / s - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (s * 307.0 / ATR[d])))
D = np.array([t[0] for t in T]); Y = np.array([t[1] for t in T]); YR = D // 10000; N = np.array([d in NEWS for d in D])
def tt(x): x = np.asarray(x); return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
def fm(x): return f'{x.mean():+.3f} R n{len(x):4d} t{tt(x):+.1f}' if len(x) > 2 else f'n{len(x)}'
print(f'gap-side flags {len(T)}; on news days {N.sum()} ({100 * N.mean():.0f} %)')
for nm, m in (('2010-22', D < 20230101), ('2023-26', D >= 20230101)):
    print(f'  {nm}: news {fm(Y[m & N]):24} other {fm(Y[m & ~N]):24} other − news {Y[m & ~N].mean() - Y[m & N].mean():+.3f}')
print('  by kind (reported, not chosen):')
for k in ('cpi', 'nfp', 'ppi', 'fomc'):
    mk = np.array([k in NEWS.get(d, ()) for d in D])
    print(f'    {k:5} 2010-22 {fm(Y[mk & (D < 20230101)]):24} 2023-26 {fm(Y[mk & (D >= 20230101)])}')
def walk(Nv):
    took, allv = [], []
    for y in range(2016, 2027):
        tr, te = YR < y, YR == y
        if te.sum() == 0: continue
        skip = Y[tr & ~Nv].mean() - Y[tr & Nv].mean() >= 0.1
        took.append(Y[te & ~Nv] if skip else Y[te]); allv.append(Y[te])
    tk, al = np.concatenate(took), np.concatenate(allv)
    return tk.mean() - al.mean(), tk, al
real, tk, al = walk(N)
print(f'\nwalk-forward 2016-26: skip-rule {fm(tk)} vs every flag {fm(al)} → {real:+.3f} R per trade')
rng = np.random.default_rng(20261105); sh = []
for _ in range(20):
    Ns = N.copy()
    for y in np.unique(YR): i = np.nonzero(YR == y)[0]; Ns[i] = rng.permutation(Ns[i])
    sh.append(walk(Ns)[0])
print(f'shuffled news labels: median {np.median(sh):+.3f}, max {max(sh):+.3f}; shuffles ≥ real: {sum(v >= real for v in sh)}/20')
