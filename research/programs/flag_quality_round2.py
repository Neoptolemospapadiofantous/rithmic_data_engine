#!/usr/bin/env python3
"""flag_quality_round2.py — research/preregistered/2026-11-09_flag_quality_round2.md. Read-only.
Arm F (1m, CPI + earnings skip, ≤ 2/day) trades from wick_flag_replay (argv[1] = dir with tr_k1.0/1.25/1.5/2.0.csv)."""
import sys, math, statistics as st, numpy as np, pandas as pd
from datetime import date
D = sys.argv[1]; ROOT = '/home/theone/Desktop/rithmic_engine'
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
def load(k):
    T = pd.read_csv(f'{D}/tr_k{k}.csv', header=None).iloc[:, :12]; T.columns = cols; T['risk'] = (T.entry - T.stop).abs(); T = T[T.risk > 0].copy()
    T['R'] = (T.pts - 0.25) / T.risk; T['usd1'] = 20 * (T.pts - 0.25); T['y'] = T.date // 10000; return T
K = {k: load(k) for k in ('1.0', '1.25', '1.5', '2.0')}; B = K['1.25'].copy()
DIS = lambda T: T[T.date <= 20191231]; CON = lambda T: T[T.date >= 20200101]
def welch(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if len(a) < 5 or len(b) < 5: return float('nan'), float('nan')
    m = a.mean() - b.mean(); se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); z = m / se
    return m, math.erfc(abs(z) / math.sqrt(2))
print(f'base arm F 1m (CPI + earnings skip, ≤2/day): {len(B)} flags, R 2010-19 {DIS(B).R.mean():+.3f}, 2020-26 {CON(B).R.mean():+.3f}, 2025-26 {B[B.date>=20250101].R.mean():+.3f}')

# Q1 target walk-forward
print('\nQ1 TARGET (k × pole) — fixed per k, then the walk-forward choice (best prior-5y mean R) from 2016')
for k, T in K.items():
    print(f'  k {k:4s}: R 2010-19 {DIS(T).R.mean():+.3f} 2020-26 {CON(T).R.mean():+.3f} | $/yr 1 NQ ' + ' / '.join(f'{T[(T.y>=a)&(T.y<=b)].usd1.sum()/n:+.0f}' for a, b, n in ((2016, 2020, 5), (2021, 2024, 4), (2025, 2026, 1.85))) + ' (2016-20 / 2021-24 / 2025-26)')
wf = []; picks = []
for Y in range(2016, 2027):
    best = max(K, key=lambda k: K[k][(K[k].y >= Y - 5) & (K[k].y <= Y - 1)].R.mean()); picks.append(f'{Y}:{best}')
    wf.append(K[best][K[best].y == Y])
W = pd.concat(wf)
wfu = [W[(W.y >= a) & (W.y <= b)].usd1.sum() / n for a, b, n in ((2016, 2020, 5), (2021, 2024, 4), (2025, 2026, 1.85))]
fx = [B[(B.y >= a) & (B.y <= b)].usd1.sum() / n for a, b, n in ((2016, 2020, 5), (2021, 2024, 4), (2025, 2026, 1.85))]
print('  picks ' + ' '.join(picks))
print(f'  walk-forward $/yr {wfu[0]:+.0f} / {wfu[1]:+.0f} / {wfu[2]:+.0f} vs fixed 1.25 {fx[0]:+.0f} / {fx[1]:+.0f} / {fx[2]:+.0f} → ' + ('ADOPT the walk-forward target' if all(w >= f for w, f in zip(wfu, fx)) else 'keep 1.25'))

# Q2 second flag of the day
B = B.sort_values(['date', 'hhmm']); B['n'] = B.groupby('date').cumcount() + 1
print('\nQ2 FIRST vs SECOND FLAG OF THE DAY')
for p, f in (('2010-19', DIS), ('2020-26', CON)):
    q = f(B); print(f'  {p}: first {q[q.n==1].R.mean():+.3f} (n {int((q.n==1).sum())}), second {q[q.n==2].R.mean():+.3f} (n {int((q.n==2).sum())}), $/yr from second flags {q[q.n==2].usd1.sum()/(9.5 if p=="2010-19" else 6.85):+.0f}')
sec = [f(B)[f(B).n == 2].R.mean() for f in (DIS, CON)]
print('  → ' + ('cap at 1 a day' if all(x < 0.10 for x in sec) else 'keep ≤ 2 a day'))

# features for Q3-Q6
V = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); V['date'] = pd.to_datetime(V.DATE, format='%m/%d/%Y').dt.strftime('%Y%m%d').astype(int)
V = V.sort_values('date'); V['chg'] = V.CLOSE.pct_change(); vd = V.date.values
def prior(d):
    i = np.searchsorted(vd, d) - 1; return (V.CLOSE.values[i], V.chg.values[i]) if i >= 0 else (np.nan, np.nan)
pv = np.array([prior(d) for d in B.date]); B['vix'] = pv[:, 0]; B['vchg'] = pv[:, 1]
B['dow'] = [date(d // 10000, d // 100 % 100, d % 100).weekday() for d in B.date]
B['em'] = B.hhmm.str[:2].astype(int) * 60 + B.hhmm.str[3:].astype(int); B['win'] = np.where(B.em < 600, 0, np.where(B.em < 630, 1, 2))
fomc = {int(l.strip().replace('-', '')) for l in open(f'{ROOT}/data/edge_lab/cache/fomc.txt') if l[:1].isdigit()}; B['fomc'] = B.date.isin(fomc)
tests = []
def tercile(col, name):
    x = DIS(B)[col].dropna(); lo, hi = x.quantile(1 / 3), x.quantile(2 / 3)
    sel = lambda q, side: q[(q[col] > hi)] if side == 'top' else q[(q[col] <= lo)]
    tests.append((name, lambda q: sel(q, 'top'), lambda q: sel(q, 'bot'), f'cuts {lo:.3f}/{hi:.3f}'))
tercile('vix', 'Q3a VIX level top vs bottom tercile'); tercile('vchg', 'Q3b VIX 1-day change top vs bottom tercile')
dd_ = DIS(B); worst_d = dd_.groupby('dow').R.mean().idxmin()
tests.append((f'Q4 weekday {"MonTueWedThuFri"[3*worst_d:3*worst_d+3]} (worst in discovery) vs rest', lambda q, w=worst_d: q[q.dow == w], lambda q, w=worst_d: q[q.dow != w], ''))
worst_w = dd_.groupby('win').R.mean().idxmin(); wn = ['09:30-09:59', '10:00-10:29', '10:30-11:30'][worst_w]
tests.append((f'Q5 window {wn} (worst in discovery) vs rest', lambda q, w=worst_w: q[q.win == w], lambda q, w=worst_w: q[q.win != w], ''))
tests.append(('Q6 FOMC days vs rest', lambda q: q[q.fomc], lambda q: q[~q.fomc], ''))
print('\nQ3-Q6 (top/selected − rest, R per flag; Holm over the 6 discovery p-values)')
rows = []
for name, A_, Bf, note in tests:
    d1 = welch(A_(DIS(B)).R, Bf(DIS(B)).R); c1 = welch(A_(CON(B)).R, Bf(CON(B)).R)
    rows.append([name, note, d1, c1, len(A_(DIS(B))), len(A_(CON(B))), A_(DIS(B)).R.mean(), Bf(DIS(B)).R.mean(), A_(CON(B)).R.mean(), Bf(CON(B)).R.mean(), A_, Bf])
ps = sorted(range(len(rows)), key=lambda i: rows[i][2][1]); m = len(rows); adj = {}
run = 0
for r_, i in enumerate(ps): run = max(run, min(1, (m - r_) * rows[i][2][1])); adj[i] = run
for i, r in enumerate(rows):
    name, note, d1, c1, nd, nc, ad, bd, ac, bc, A_, Bf = r
    same = (d1[0] * c1[0] > 0) and c1[1] / 2 < 0.05
    # kept flags: drop the worse group
    drop = A_ if d1[0] < 0 else Bf
    keep_ok = True
    for f, y in ((DIS, 9.5), (CON, 6.85)):
        allu = f(B).usd1.sum() / y; q = f(B); kept = q.drop(drop(q).index).usd1.sum() / y
        keep_ok &= kept >= allu
    ok = adj[i] < 0.05 and same and keep_ok
    print(f'  {name:52s} {note:18s} disc {ad:+.3f} vs {bd:+.3f} (n {nd}) Δ {d1[0]:+.3f} p {d1[1]:.3f} Holm {adj[i]:.3f} | conf {ac:+.3f} vs {bc:+.3f} (n {nc}) Δ {c1[0]:+.3f} p {c1[1]:.3f} | {"PASS" if ok else "fail"}')
