#!/usr/bin/env python3
"""book_combo_t234.py — preregistered/2026-11-08_test_all_round.md T2 (combined book on 1 NQ), T3 (10y yield read), T4 (release days)."""
import math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; S = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/48b92cb4-fc67-5ae4-a7b1-679085b46f05/scratchpad'
def flag(f):
    T = pd.read_csv(f, header=None).iloc[:, :12]; T.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
    T['risk'] = (T.entry - T.stop).abs(); T = T[T.risk > 0].copy(); T['R'] = T.pts / T.risk; T['d'] = 20 * (T.pts - 0.25); return T
F = flag(f'{S}/mg/R2_base_reenter_upto2.csv')
L = {'flags (arm F, ≤2/day)': F.groupby('date').d.sum()}
o = pd.read_csv(f'{ROOT}/research/programs/out/orb_new_15_hold1555.csv'); L['ORB15 gap side'] = (20 * (o.pts - 0.25)).groupby(o.date).sum()
for n in ('so_cascade', 'weak_day_long', 'gap_or_retest'):
    X = pd.read_csv(f'{ROOT}/data/readiness/reports/{n}__full.wf_trades.csv'); L[n] = (20 * (X.gross_pts - 0.25)).groupby(X.date).sum()
D = pd.DataFrame(L).fillna(0.0); D = D[(D.index >= 20200101)]
M = D.groupby(D.index // 100).sum()
def stats(s):
    eq = s.cumsum(); m = s.groupby(s.index // 100).sum() if s.index.max() > 30000000 else s
    return dict(usd_yr=s.sum() / 6.85, maxdd=(eq.cummax() - eq).max(), neg_months=100 * (s.groupby(s.index // 100).sum() < 0).mean(), worst_day=s.min())
print('T2 — 2020-01 → 2026-11 on 1 NQ ($5 a trade), daily P&L')
print(f'{"book":34s} {"$/yr":>9s} {"max DD":>8s} {"losing months":>13s} {"worst day":>9s}')
for c in D.columns: r = stats(D[c]); print(f'{c:34s} {r["usd_yr"]:+9.0f} {r["maxdd"]:8.0f} {r["neg_months"]:12.0f}% {r["worst_day"]:+9.0f}')
for combo in (['flags (arm F, ≤2/day)', 'ORB15 gap side'], ['flags (arm F, ≤2/day)', 'so_cascade', 'weak_day_long'], ['flags (arm F, ≤2/day)', 'ORB15 gap side', 'so_cascade', 'weak_day_long'],
              ['flags (arm F, ≤2/day)', 'ORB15 gap side', 'so_cascade', 'weak_day_long', 'gap_or_retest']):
    r = stats(D[combo].sum(axis=1)); print(f'{" + ".join(x.split(" ")[0] for x in combo):34s} {r["usd_yr"]:+9.0f} {r["maxdd"]:8.0f} {r["neg_months"]:12.0f}% {r["worst_day"]:+9.0f}')
print('\nmonthly P&L correlation:'); print(M.corr().round(2).to_string())
# T3 yields
Y = pd.read_csv(f'{ROOT}/data/edge_lab/cache/macro.csv', header=None, usecols=[0, 1], names=['date', 'y10']).dropna().set_index('date').y10
dy = Y.diff()
def prior(dte): i = dy.index.searchsorted(dte) - 1; return dy.iloc[i] if i >= 0 else np.nan
F2 = flag(f'{S}/mg/M0_base_1.25pole.csv'); F2['dy'] = [prior(x) for x in F2.date]; F2['dir'] = np.where(F2.side == 'LONG', 1, -1)
F2['dy_with'] = -F2.dir * F2.dy   # positive = yields moved the way that helps the flag (fall for bulls, rise for bears)
def welch(a, b):
    dm = a.mean() - b.mean(); se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); return dm / se
print('\nT3 — prior-day 10-year yield change vs arm F flags (R per flag by tercile; cuts from 2010-19)')
for col, lab in (('dy_with', 'yield move helping the flag side'), ('dy', '|Δ10y| size')):
    x = F2[col] if col != 'dy' else F2.dy.abs(); F2['_x'] = x; Dd = F2[F2.date <= 20191231].dropna(subset=['_x']); Cc = F2[F2.date >= 20200101].dropna(subset=['_x'])
    q1, q2 = Dd._x.quantile([1 / 3, 2 / 3])
    f = lambda X: (X[X._x <= q1].R.mean(), X[(X._x > q1) & (X._x <= q2)].R.mean(), X[X._x > q2].R.mean(), welch(X[X._x > q2].R, X[X._x <= q1].R))
    a = f(Dd); b = f(Cc); print(f'  {lab:34s} 2010-19 low/mid/high {a[0]:+.3f} {a[1]:+.3f} {a[2]:+.3f} (t {a[3]:+.1f}) | 2020-26 {b[0]:+.3f} {b[1]:+.3f} {b[2]:+.3f} (t {b[3]:+.1f})')
# T4 releases
rel = {}
for ln in open(f'{ROOT}/data/edge_lab/cache/releases.csv'):
    p = ln.strip().split(',')
    if len(p) == 2 and p[0].isdigit(): rel.setdefault(int(p[0]), set()).add(p[1])
fomc = set()
for ln in open(f'{ROOT}/data/edge_lab/cache/fomc.txt'):
    s = ln.strip().replace('-', '')
    if s[:8].isdigit(): fomc.add(int(s[:8]))
F2['kind'] = [('fomc' if x in fomc else '/'.join(sorted(rel[x])) if x in rel else 'none') for x in F2.date]
print('\nT4 — arm F flags on release days (R per flag)')
for k in ('none', 'cpi', 'ppi', 'nfp', 'fomc'):
    sel = F2.kind.str.contains(k) if k != 'none' else F2.kind == 'none'
    A = F2[sel & (F2.date <= 20191231)]; B = F2[sel & (F2.date >= 20200101)]
    rest = F2[~sel & (F2.date >= 20200101)]
    print(f'  {k:5s} 2010-19 n {len(A):4d} {A.R.mean():+.3f} | 2020-26 n {len(B):4d} {B.R.mean():+.3f} (vs others {rest.R.mean():+.3f}, t {welch(B.R, rest.R) if len(B) > 5 else float("nan"):+.1f})')
