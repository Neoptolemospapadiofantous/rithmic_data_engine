#!/usr/bin/env python3
"""flag_pbo.py — research/preregistered/2026-11-05_flag_pbo.md. Read-only.
Probability of backtest overfitting (CSCV, Bailey et al. 2015) for the gap-side flag variant family: monthly net R per variant, 16
blocks, all C(16,8) in-sample / out-of-sample halves. usage: flag_pbo.py DIR (wick_flag_replay CSVs, one per variant)"""
import csv, glob, itertools, math, os, sys
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; DIR = sys.argv[1]
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
V = {}
for p in sorted(glob.glob(f'{DIR}/*.csv')):
    m = {}
    for a in csv.reader(open(p)):
        d = int(a[0])
        if d not in ATR: continue
        s = abs(float(a[4]) - float(a[5])); net = float(a[9]) / s - (1.36 + (0.5 if a[11] in ('stop', 'trail') else 0.0)) / (s * 307.0 / ATR[d])
        m[d // 100] = m.get(d // 100, 0.0) + net
    V[os.path.basename(p)[:-4]] = m
names = sorted(V); months = sorted(set().union(*[set(m) for m in V.values()]))
M = np.array([[V[n].get(mo, 0.0) for n in names] for mo in months])          # months × variants, net R summed per month
S = 16; blocks = np.array_split(np.arange(len(months)), S)
base = names.index('s_wick_t_1_x_0')
lam, deg, base_best, base_rank = [], [], 0, []
for IS in itertools.combinations(range(S), S // 2):
    i_is = np.concatenate([blocks[b] for b in IS]); i_os = np.concatenate([blocks[b] for b in range(S) if b not in IS])
    p_is, p_os = M[i_is].mean(0), M[i_os].mean(0)
    best = int(np.argmax(p_is))
    r = (np.argsort(np.argsort(p_os))[best] + 1) / (len(names) + 1)            # relative OOS rank of the IS best (1 = top)
    lam.append(math.log(r / (1 - r))); deg.append((p_is[best], p_os[best]))
    base_best += int(np.argmax(p_os) == base); base_rank.append((np.argsort(np.argsort(p_os))[base] + 1) / len(names))
lam = np.array(lam); n = len(lam)
print(f'variants {len(names)}, months {len(months)} ({months[0]}-{months[-1]}), splits {n}')
print(f'PBO = P(in-sample best is below the out-of-sample median) = {np.mean(lam <= 0):.3f}')
print(f'in-sample best: mean monthly R in-sample {np.mean([a for a, _ in deg]):+.3f} → out-of-sample {np.mean([b for _, b in deg]):+.3f}')
print(f'the BASE rule (measured move) is the out-of-sample best in {100 * base_best / n:.1f} % of splits (chance {100 / len(names):.1f} %); '
      f'its mean OOS percentile {100 * np.mean(base_rank):.0f}')
from collections import Counter
picks = Counter(names[int(np.argmax(M[np.concatenate([blocks[b] for b in IS])].mean(0)))] for IS in itertools.combinations(range(S), S // 2))
print('most often picked in-sample: ' + ', '.join(f'{k} {100 * v / n:.0f} %' for k, v in picks.most_common(5)))
