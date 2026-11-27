#!/usr/bin/env python3
"""day_type_markov.py — research/preregistered/2026-11-22_day_type_markov.md. Read-only. → out/day_type_markov.txt
Usage: python3 day_type_markov.py <dir with flags_filled.csv>"""
import sys, numpy as np, pandas as pd
from scipy.stats import chi2_contingency
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; SC = sys.argv[1]
B = pd.read_csv('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
days = [(d, g[['m', 'h', 'l', 'c', 'o']].values) for d, g in B.groupby('d') if len(g) >= 350]
NM = ['TREND', 'SLOW CONT', 'RANGE', 'CHOPPY']; PN = ['2010-19', '2020-24', '2025-26']
P = lambda d: 0 if d < 20200101 else 1 if d < 20250101 else 2
def label(g, A):
    o = g[0, 4]; c = g[-1, 3]; hi = g[:, 1].max(); lo = g[:, 2].min(); rng = hi - lo; net = c - o
    if rng <= 0: return 2
    cl = (c - lo) / rng; f60 = g[g[:, 0] <= 629][-1, 3] - o
    if abs(net) >= 0.6 * rng and ((net > 0 and cl >= 0.8) or (net < 0 and cl <= 0.2)): return 0
    if abs(f60) >= 0.25 * rng and np.sign(f60) != np.sign(net) and net != 0: return 3
    if abs(net) < 0.25 * rng: return 3 if rng >= A else 2
    return 1
def ages(g, w):
    n = len(g); age = np.zeros(n, int); j = 0
    for i in range(n):
        while j < i and g[j:i + 1, 1].max() - g[j:i + 1, 2].min() > w: j += 1
        age[i] = i - j + 1
    return age
rng = []; rows = []; brk = []
for d, g in days:
    A = np.mean(rng[-14:]) if len(rng) >= 14 else None; r = g[:, 1].max() - g[:, 2].min(); rng.append(r)
    if not A: continue
    ty = label(g, A); rows.append((d, ty, int(r >= A)))
    a = ages(g, 0.20 * A)
    for i in range(1, len(g) - 30):
        if a[i - 1] >= 20 and a[i] < a[i - 1]:
            j0 = i - a[i - 1]; hi, lo = g[j0:i, 1].max(), g[j0:i, 2].min(); c = g[i, 3]
            if c > hi or c < lo: s = 1 if c > hi else -1; brk.append((d, ty, s * (g[i + 30, 3] - c) / A))
D = pd.DataFrame(rows, columns=['d', 'ty', 'wide']); D['p'] = D.d.map(P); D['prev'] = D.ty.shift(1); D['pwide'] = D.wide.shift(1); TY = dict(zip(D.d, D.ty))
K = pd.DataFrame(brk, columns=['d', 'ty', 'x']); K['p'] = K.d.map(P)
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F = pd.read_csv(f'{SC}/flags_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1)
F['R'] = (F.pts - 0.25) / (F.entry - F.stop).abs(); F['ty'] = F.date.map(TY); F = F.dropna(subset=['ty']); F['ty'] = F.ty.astype(int); F['p'] = F.date.map(P)
L = []
def say(s=''): L.append(s); print(s, flush=True)
say(__doc__.strip().splitlines()[0]); say(f'{len(D)} sessions · {len(F)} flags · {len(K)} range breaks · periods ' + ' | '.join(PN)); say()
say('0. SHARE OF SESSIONS PER TYPE');
for k in range(4): say(f'   {NM[k]:10s} ' + ' | '.join(f'{100*np.mean(D[D.p==p].ty==k):4.1f} %' for p in range(3)))
say(); say('1a. FLAGS BY THE DAY\'S ACTUAL TYPE: R per flag (n)')
MINN = [40, 40, 20]; fr = np.full((4, 3), np.nan)
for k in range(4):
    x = F[F.ty == k]; n = [int((x.p == p).sum()) for p in range(3)]
    for p in range(3):
        if n[p] >= MINN[p]: fr[k, p] = x[x.p == p].R.mean()
    say(f'   {NM[k]:10s} ' + ' | '.join(f'{x[x.p==p].R.mean():+.2f} ({n[p]})' for p in range(3)))
best = [int(np.nanargmax(fr[:, p])) for p in range(3)]; worst = [int(np.nanargmin(fr[:, p])) for p in range(3)]; gap = [np.nanmax(fr[:, p]) - np.nanmin(fr[:, p]) for p in range(3)]
p1a = len(set(best)) == 1 and len(set(worst)) == 1 and min(gap) >= 0.25
say(f'   best per period: {[NM[b] for b in best]} · worst: {[NM[w] for w in worst]} · best − worst: ' + ' | '.join(f'{v:.2f}' for v in gap) + f'   → 1a {"PASS" if p1a else "FAIL"}')
say(); say('1b. RANGE BREAKS BY THE DAY\'S ACTUAL TYPE: next 30 min in the break\'s direction, ATR (n, t)'); p1b = False; bk = None
for k in range(4):
    st = []
    for p in range(3):
        x = K[(K.ty == k) & (K.p == p)].x; st.append((x.mean(), len(x), x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 else 0))
    ok = all(m > 0 and tt >= 2 for m, n, tt in st); p1b |= ok; bk = k if ok else bk
    say(f'   {NM[k]:10s} ' + ' | '.join(f'{m:+.4f} ({n}, t {tt:+.1f})' for m, n, tt in st) + ('   ← passes' if ok else ''))
say(f'   → 1b {"PASS" if p1b else "FAIL"}')
def matrix(col, prev, names, title):
    say(); say(title); res = []; hits = None
    for p in [0, 1, 2, None]:
        X = D.dropna(subset=[prev]); X = X if p is None else X[X.p == p]; T = pd.crosstab(X[prev].astype(int), X[col]).reindex(index=range(len(names)), columns=range(len(names)), fill_value=0).values
        chi, pv, _, ex = chi2_contingency(T); base = T.sum(0) / T.sum(); pr = T / T.sum(1, keepdims=True)
        say(f'   {PN[p] if p is not None else "ALL"}: chi-square p = {pv:.4f} (n {T.sum()}) · base rates ' + ' '.join(f'{names[j]} {100*base[j]:.0f}%' for j in range(len(names))))
        for i in range(len(names)): say(f'      after {names[i]:10s} → ' + '  '.join(f'{names[j]} {100*pr[i,j]:4.1f}% ({T[i,j]})' for j in range(len(names))))
        if p is not None:
            ratio = pr / base; h = ((ratio >= 1.30) | (ratio <= 0.70)) & (ex >= 20); hi = np.where(ratio >= 1.30, 1, np.where(ratio <= 0.70, -1, 0)) * h
            hits = hi if hits is None else np.where(hits == hi, hits, 0); res.append(pv)
    cells = [(names[i], names[j], int(hits[i, j])) for i in range(len(names)) for j in range(len(names)) if hits[i, j] != 0]
    ok = all(v < 0.01 for v in res) and len(cells) > 0
    say(f'   cells ≥ 30 % off the base rate in all three periods: {cells if cells else "none"} · chi-square p per period ' + ' | '.join(f'{v:.4f}' for v in res) + f'   → {"PASS" if ok else "FAIL"}')
    return ok
p2 = matrix('ty', 'prev', NM, '2. TRANSITION MATRIX, DAY TYPE: P(today | yesterday), % (count)')
p2w = matrix('wide', 'pwide', ['NARROW', 'WIDE'], '2w. TRANSITION MATRIX, WIDE (range ≥ ATR14) vs NARROW')
say()
if (p1a or p1b) and p2:
    say('3. WALK-FORWARD PREDICTION'); tgt = best[0] if p1a else bk; ty = D.ty.values; pv = D.prev.values; good = {}
    for i in range(500, len(D)):
        if np.isnan(pv[i]): continue
        b = np.mean(ty[1:i] == tgt); m = pv[1:i] == pv[i]; c = np.mean(ty[1:i][m] == tgt) if m.sum() >= 30 else b; good[D.d.values[i]] = c >= 1.10 * b
    F['g'] = F.date.map(good); G = F.dropna(subset=['g']); a = [G[(G.g == True) & (G.p == p)].R for p in range(3)]; r = [G[(G.g == False) & (G.p == p)].R for p in range(3)]
    say(f'   target type {NM[tgt]} · flags on predicted-good days: ' + ' | '.join(f'{x.mean():+.2f} ({len(x)})' for x in a) + ' · the rest: ' + ' | '.join(f'{x.mean():+.2f} ({len(x)})' for x in r))
    filt = all(x.mean() < 0 and len(x) >= 40 for x in r); hint = all(y.mean() <= x.mean() - 0.15 for x, y in zip(a, r))
    v3 = 'FILTER' if filt else 'SIZE HINT' if hint else 'read only'
else: v3 = 'not run'; say('3. NOT RUN (needs 1a or 1b, and 2)')
say(); say(f'VERDICT: step 1a {"PASS" if p1a else "FAIL"} · 1b {"PASS" if p1b else "FAIL"} · step 2 day type {"PASS" if p2 else "FAIL"} · wide/narrow {"PASS" if p2w else "FAIL"} · step 3 {v3} → ' + ('PASS' if v3 in ('FILTER', 'SIZE HINT') else 'FAIL'))
open(f'{ROOTP}/out/day_type_markov.txt', 'w').write('\n'.join(L) + '\n')
