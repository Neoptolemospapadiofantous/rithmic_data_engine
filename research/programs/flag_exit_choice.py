#!/usr/bin/env python3
"""flag_exit_choice.py — research/preregistered/2026-11-05_flag_exit_choice.md. Read-only.
Gap-side flags with three exits (measured move / trail / 2 R) matched per flag; can a rule using only what is known at entry pick
the exit better than always-measured-move? Walk-forward 2016-26 + 20 within-year shuffles + the hindsight upper bound.
usage: flag_exit_choice.py DIR (mm.csv trail.csv r2.csv from wick_flag_replay.cpp FEAT=1, arm D config)"""
import csv, itertools, math, sys, statistics as st
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; D = sys.argv[1]
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
def load(p):
    out = {}
    for a in csv.reader(open(p)):
        d = int(a[0])
        if d not in ATR: continue
        stop = abs(float(a[4]) - float(a[5])); g = float(a[9]) / stop
        net = g - (1.36 + (0.5 if a[11] in ('stop', 'trail') else 0.0)) / (stop * 307.0 / ATR[d])
        tgtR = abs(float(a[6]) - float(a[4])) / stop
        out[(d, a[3], a[1], a[2])] = (net, [float(x) for x in a[12:25]], tgtR)
    return out
MM, TR, R2 = load(f'{D}/mm.csv'), load(f'{D}/trail.csv'), load(f'{D}/r2.csv')
keys = sorted(set(MM) & set(TR) & set(R2))
ATRX = np.array([ATR[k[0]] for k in keys])
X = np.array([MM[k][1] + [MM[k][2], ATR[k[0]]] for k in keys])        # 13 measurements + pole in R + day ATR
NAMES = ['tf', 'minute', 'pole_bars', 'flag_bars', 'pole_x_bar', 'pullback', 'flag_range', 'wick', 'close_pos', 'pole_up', 'straight',
         'vwap_dist', 'risk_x_bar', 'pole_in_R', 'day_atr']
Y = np.array([[MM[k][0], TR[k][0], R2[k][0]] for k in keys])            # columns: MM, trail, 2R
EX = ['MM', 'trail', '2R']
YR = np.array([k[0] // 10000 for k in keys])
def tt(x): x = np.asarray(x); return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
print(f'flags with all three exits: {len(keys)} (of MM {len(MM)}, trail {len(TR)}, 2R {len(R2)})')
print('mean net R per trade on these flags: ' + ', '.join(f'{EX[j]} {Y[:, j].mean():+.3f}' for j in range(3)) +
      f'; hindsight best-of-three {Y.max(1).mean():+.3f} (upper bound, not reachable)')
def cells(Xt, i, q=3):
    if NAMES[i] == 'tf': return lambda x: int(x)
    cut = np.quantile(Xt[:, i], [k / q for k in range(1, q)]); return lambda x: int(np.searchsorted(cut, x, side='right'))
def fit_rule(tr, Yv, two=False):
    """best feature (or pair) on the training rows: per cell the exit with the best training mean; gain vs always-MM on training"""
    best = (0.0, None)
    combos = itertools.combinations(range(X.shape[1]), 2) if two else ((i,) for i in range(X.shape[1]))
    for combo in combos:
        fs = [cells(X[tr], i) for i in combo]
        keyf = lambda row: tuple(f(row[i]) for f, i in zip(fs, combo))
        groups = {}
        for r in np.nonzero(tr)[0]: groups.setdefault(keyf(X[r]), []).append(r)
        choice = {}; gain = 0.0
        for g, rows in groups.items():
            m = Yv[rows].mean(0)
            j = int(np.argmax(m)) if len(rows) >= 40 else 0
            choice[g] = j; gain += (m[j] - m[0]) * len(rows)
        gain /= tr.sum()
        if gain > best[0]: best = (gain, (combo, fs, choice))
    return best
def walk(Yv, two=False, verbose=False):
    got, base, days = [], [], []
    for y in range(2016, 2027):
        tr, te = YR < y, YR == y
        if te.sum() == 0: continue
        g, rule = fit_rule(tr, Yv, two)
        for r in np.nonzero(te)[0]:
            j = 0
            if rule:
                combo, fs, choice = rule; j = choice.get(tuple(f(X[r][i]) for f, i in zip(fs, combo)), 0)
            got.append(Yv[r, j]); base.append(Yv[r, 0])
        if verbose:
            nm = ' & '.join(NAMES[i] for i in rule[0]) if rule else 'always MM'
            sel = [Yv[r, (rule[2].get(tuple(f(X[r][i]) for f, i in zip(rule[1], rule[0])), 0) if rule else 0)] for r in np.nonzero(te)[0]]
            print(f'  {y}: {nm:28} (train gain {g:+.3f}) → {np.mean(sel):+.3f} vs MM {Yv[te, 0].mean():+.3f}  n {te.sum()}')
    got, base = np.array(got), np.array(base); d = got - base
    late = np.array([YR[r] >= 2023 for r in range(len(YR)) if 2016 <= YR[r] <= 2026])
    return d.mean(), tt(d), d[late].mean() if late.any() else float('nan'), got.mean(), base.mean()
for two in (False, True):
    print(f'\nWALK-FORWARD, {"two features" if two else "one feature"} per rule')
    m, t, late, g, b = walk(Y, two, True)
    print(f'  pooled 2016-26: chosen exits {g:+.3f} vs always MM {b:+.3f} → {m:+.3f} R per trade (paired t {t:+.2f}); 2023-26 {late:+.3f}')
    rng = np.random.default_rng(20261105); sh = []
    for _ in range(20):
        Ys = Y.copy()
        for y in np.unique(YR): i = np.nonzero(YR == y)[0]; Ys[i] = Ys[rng.permutation(i)]
        sh.append(walk(Ys, two)[0])
    print(f'  shuffled flags: median {np.median(sh):+.3f}, max {max(sh):+.3f}; real beats {sum(m > s for s in sh)}/20')
