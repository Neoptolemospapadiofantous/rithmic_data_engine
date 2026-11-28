#!/usr/bin/env python3
"""weak_day_overnight_path.py — research/preregistered/2026-11-27_weak_day_overnight_path.md. Read-only. → out/weak_day_overnight_path.txt
Weak-day long (09:30 → 15:55, no stop) by the path before the open: overnight efficiency, pre-open efficiency, gap side. NQ, ES twin as confirmation."""
import math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/weak_day_overnight_path.txt'
F = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; L = []
def say(s=''): L.append(s); print(s, flush=True)
PV = [('2010-19', 20100101, 20191231, 20), ('2020-24', 20200101, 20241231, 20), ('2025-26', 20250101, 20261231, 10)]
def load(sym, name):
    B = pd.read_csv(f'{F}/cache/{sym}.csv', header=None, usecols=[0, 1, 4], names=['t', 'o', 'c']); T = B.t.values.astype(np.int64); O = B.o.values; C = B.c.values
    M = (T % 86400) // 60
    def eff(a, b):
        i, j = np.searchsorted(T, a), np.searchsorted(T, b)
        if j - i < 10: return np.nan
        c = C[i:j]; p = np.abs(np.diff(c)).sum(); return (c[-1] - c[0]) / p if p > 0 else np.nan
    t = pd.read_csv(f'{F}/out_filled/reports/{name}.wf_trades.csv'); rows = []
    for d, e, net, atr in zip(t.date.astype(int), t.entry_epoch.astype(np.int64), t.net_pts, t.atr):
        i = int(np.searchsorted(T, e))
        if i >= len(T) or T[i] != e or atr <= 0: continue
        j = i - 1
        while j > 0 and not (570 <= M[j] < 960): j -= 1                     # last RTH bar before the open = the prior RTH close
        gap = O[i] - C[j] if e - T[j] < 5 * 86400 else np.nan
        rows.append((d, net / atr, float(net > 0), eff(e - 930 * 60, e), eff(e - 45 * 60, e), gap))
    return pd.DataFrame(rows, columns=['date', 'u', 'win', 'O1', 'O2', 'gap'])
def groups(X, k, cuts=None):
    if k == 'O3': return X.gap > 0, X.gap < 0, 'gap up', 'gap down', None
    x = X[k]; q1, q2 = cuts if cuts else (x[X.date <= 20191231].quantile(1 / 3), x[X.date <= 20191231].quantile(2 / 3))
    return x >= q2, x <= q1, f'with the long (≥ {q2:+.2f})', f'against (≤ {q1:+.2f})', (q1, q2)
def read(X, k, cuts=None, quiet=False):
    hi, lo, nh, nl, cuts = groups(X, k, cuts); enough = True; up = dn = True; parts = []
    for lab, a, z, nd in PV:
        p = (X.date >= a) & (X.date <= z); A, B = X[p & hi], X[p & lo]
        if len(A) < nd or len(B) < nd: enough = False; parts.append(f'{lab} too few ({len(A)}/{len(B)})'); continue
        dw = 100 * (A.win.mean() - B.win.mean()); du = A.u.mean() - B.u.mean(); up &= dw >= 5 and du >= 0; dn &= dw <= -5 and du <= 0
        parts.append(f'{lab} {100 * A.win.mean():3.0f}% {100 * A.u.mean():+5.1f} ({len(A)}) vs {100 * B.win.mean():3.0f}% {100 * B.u.mean():+5.1f} ({len(B)})')
    p2 = X.date >= 20200101; A, B = X.win[p2 & hi], X.win[p2 & lo]; pp = (A.sum() + B.sum()) / max(1, len(A) + len(B)); se = math.sqrt(pp * (1 - pp) * (1 / max(1, len(A)) + 1 / max(1, len(B))))
    z = (A.mean() - B.mean()) / se if se > 0 else 0.0
    return dict(k=k, nh=nh, nl=nl, enough=enough, up=up, dn=dn, z=z, cuts=cuts, txt=' | '.join(parts), hi=hi, lo=lo)
NAMES = {'O1': 'O1 overnight path 18:00 → 09:29', 'O2': 'O2 pre-open path 08:45 → 09:29', 'O3': 'O3 gap side'}
say(__doc__.strip().splitlines()[0]); say('win % and mean result (% of ATR), counts in brackets; first group vs second group'); say()
N = load('NQ', 'weak_day_long__full'); E = load('ES', 'es_weak_day__full')
say(f'NQ weak-day long: {len(N)} trades · win ' + ', '.join(f'{lab} {100 * N.win[(N.date >= a) & (N.date <= z)].mean():.0f}%' for lab, a, z, _ in PV) + f' · ES twin {len(E)} trades'); say()
R = [read(N, k) for k in ('O1', 'O2', 'O3')]; ps = [math.erfc(abs(r['z']) / math.sqrt(2)) for r in R]; order = np.argsort(ps); adj = [1.0] * 3; run = 0.0
for rank, i in enumerate(order): run = max(run, min(1.0, ps[i] * (3 - rank))); adj[i] = run
res = []
for r, pa in zip(R, adj):
    e = read(E, r['k'], r['cuts']); sgn = 1 if r['up'] else -1 if r['dn'] else 0; es_ok = False; es_txt = []
    for lab, a, z in (('2010-19', 20100101, 20191231), ('2020-26', 20200101, 20261231)):
        p = (E.date >= a) & (E.date <= z); A, B = E.win[p & e['hi']], E.win[p & e['lo']]; es_txt.append(f'{lab} {100 * A.mean():3.0f}% ({len(A)}) vs {100 * B.mean():3.0f}% ({len(B)})')
    if sgn:
        es_ok = all(sgn * (E.win[(E.date >= a) & (E.date <= z) & e['hi']].mean() - E.win[(E.date >= a) & (E.date <= z) & e['lo']].mean()) > 0 for a, z in ((20100101, 20191231), (20200101, 20261231)))
    v = 'PASS' if r['enough'] and sgn and abs(r['z']) >= 2 and pa < 0.05 and es_ok else 'FAIL'
    say(f'{NAMES[r["k"]]}: {r["nh"]} vs {r["nl"]}'); say(f'   NQ  {r["txt"]} | z(2020-26) {r["z"]:+.2f}, Holm p {pa:.2f}'); say(f'   ES  ' + ' | '.join(es_txt)); say(f'   → {v}' + ('' if sgn else ' (no group ahead in all three periods)'))
    if v == 'PASS': res.append(NAMES[r['k']])
say(); say('VERDICT: ' + ('PASS — ' + ' · '.join(res) if res else 'FAIL — 0 of 3; no read of the path before the open raises the weak-day long\'s win rate in all three periods'))
open(OUT, 'w').write('\n'.join(L) + '\n')
