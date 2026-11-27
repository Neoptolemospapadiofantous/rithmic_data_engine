#!/usr/bin/env python3
"""flag_dsr.py — research/preregistered/2026-11-05_flag_deflated_sharpe.md. Read-only.
Deflated Sharpe Ratio (Bailey & López de Prado 2014) of the gap-side flag rule (s_wick_t_1_x_0), counting the search that found it.
usage: flag_dsr.py DIR   (DIR = every flag trial series, wick_flag_replay CSV format, one file per trial; the candidate must be in it)"""
import csv, glob, math, os, sys
import numpy as np
from statistics import NormalDist
ROOT = '/home/theone/Desktop/rithmic_engine'; DIR = sys.argv[1]; CAND = 's_wick_t_1_x_0'
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
N01 = NormalDist(); EG = 0.5772156649

def load(p):   # (day, net R) — same cost formula as flag_pbo.py
    out = []
    for a in csv.reader(open(p)):
        d = int(a[0])
        if d not in ATR: continue
        s = abs(float(a[4]) - float(a[5]))
        if s <= 0: continue
        out.append((d, float(a[9]) / s - (1.36 + (0.5 if a[11] in ('stop', 'trail') else 0.0)) / (s * 307.0 / ATR[d])))
    return out

T_ = {os.path.basename(p)[:-4]: load(p) for p in sorted(glob.glob(f'{DIR}/*.csv'))}
all_months = sorted({d // 100 for v in T_.values() for d, _ in v})
first, last = all_months[0], all_months[-1]
months = []
y, m = divmod(first, 100)
while y * 100 + m <= last:
    months.append(y * 100 + m); m += 1
    if m > 12: y, m = y + 1, 1

def monthly(v):
    s = dict.fromkeys(months, 0.0)
    for d, x in v: s[d // 100] += x
    return np.array([s[k] for k in months])

def moments(x):
    mu, sd = x.mean(), x.std(ddof=1); z = (x - mu) / x.std(ddof=0)
    return mu / sd, float((z ** 3).mean()), float((z ** 4).mean())

def sr0(V, N): return math.sqrt(V) * ((1 - EG) * N01.inv_cdf(1 - 1 / N) + EG * N01.inv_cdf(1 - 1 / (N * math.e)))

def dsr(sr, g3, g4, T, V, N):
    return N01.cdf((sr - sr0(V, N)) * math.sqrt(T - 1) / math.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr * sr))

NS = (25, 50, 100, 250, 500, 1000)
def report(label, x, V_emp):
    T = len(x); sr, g3, g4 = moments(x); V_null = 1 / (T - 1)
    print(f'{label}: T {T}, mean {x.mean():+.4f} R, SR {sr:+.4f}, skew {g3:+.2f}, kurt {g4:.2f}, '
          f'PSR(SR>0) {N01.cdf(sr * math.sqrt(T - 1) / math.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr * sr)):.4f}')
    for nm, V in (('V_null', V_null), ('V_emp', V_emp)):
        row = '  '.join(f'N{n}: SR0 {sr0(V, n):.3f} DSR {dsr(sr, g3, g4, T, V, n):.3f}' for n in NS)
        lo = next((n for n in range(2, 100001) if dsr(sr, g3, g4, T, V, n) < 0.95), None)
        print(f'  {nm} {V:.5f}  {row}\n    DSR < 0.95 from N = {lo}')
    return sr, g3, g4, T, V_null

print(f'trials {len(T_)}, months {len(months)} ({months[0]}-{months[-1]}); candidate {CAND} ({len(T_[CAND])} trades)\n')
M = {k: monthly(v) for k, v in T_.items()}
srs_m = np.array([moments(x)[0] for x in M.values()])
print('monthly Sharpe across trials: ' + ', '.join(f'{k} {moments(x)[0]:+.3f}' for k, x in sorted(M.items(), key=lambda kv: -moments(kv[1])[0])))
print(f'V_emp (monthly) = {srs_m.var(ddof=1):.5f}  (sd {srs_m.std(ddof=1):.3f})\n')
sr, g3, g4, T, Vn = report('MONTHLY (primary)', M[CAND], srs_m.var(ddof=1))

P = {k: np.array([x for _, x in v]) for k, v in T_.items()}
srs_t = np.array([moments(x)[0] for x in P.values()])
print(f'\nV_emp (per trade) = {srs_t.var(ddof=1):.6f}')
report('PER TRADE (secondary)', P[CAND], srs_t.var(ddof=1))

d_null = dsr(sr, g3, g4, T, Vn, 250); d_emp = dsr(sr, g3, g4, T, srs_m.var(ddof=1), 250)
d100 = min(dsr(sr, g3, g4, T, Vn, 100), dsr(sr, g3, g4, T, srs_m.var(ddof=1), 100))
verdict = 'PASS' if min(d_null, d_emp) >= 0.95 else ('FRAGILE' if d100 >= 0.95 else 'FAIL')
print(f'\nVERDICT (monthly, N 250): DSR V_null {d_null:.3f}, V_emp {d_emp:.3f}; at N 100 min {d100:.3f} → {verdict}')
