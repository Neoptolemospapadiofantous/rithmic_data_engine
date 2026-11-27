#!/usr/bin/env python3
"""flag_size_open.py — research/preregistered/2026-11-08_flag_size_open.md. Read-only. argv[1] = arm D 1m trade export (2010-26)."""
import sys, math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
d = pd.to_datetime(B.t, unit='s'); B['date'] = d.dt.strftime('%Y%m%d').astype(int); B['m'] = d.dt.hour * 60 + d.dt.minute
O = B[(B.m >= 570) & (B.m < 585)].groupby('date').agg(hi=('h', 'max'), lo=('l', 'min'), o=('o', 'first'))
dates = sorted(O.index); nxt = dict(zip(dates, dates[1:]))
ev = B[B.m >= 1080].copy(); ev['date'] = ev.date.map(nxt); onb = pd.concat([ev.dropna(subset=['date']), B[B.m < 570]]); onb['date'] = onb.date.astype(int)
ON = onb.groupby('date').agg(hi=('h', 'max'), lo=('l', 'min'))
D = pd.DataFrame(index=O.index); D['or15'] = (O.hi - O.lo) / O.o; D['on'] = (ON.hi - ON.lo).reindex(D.index) / O.o
for c in ('or15', 'on'): D[c + '_n'] = D[c] / D[c].shift(1).rolling(60).median()
T = pd.read_csv(sys.argv[1], header=None).iloc[:, :12]; T.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
T['risk'] = (T.entry - T.stop).abs(); T = T[T.risk > 0]; T['R'] = (T.pts - 0.25) / T.risk
T = T.join(D[['or15_n', 'on_n']], on='date').dropna(subset=['or15_n', 'on_n'])
dis = T[T.date <= 20191231]; Dd = D[(D.index <= 20191231)].dropna()
or_lo = Dd.or15_n.quantile(1 / 3); on_hi = Dd.on_n.quantile(2 / 3)
print(f'cut points (discovery days): OR15 bottom third ≤ {or_lo:.3f}× its 60-day median; overnight top third > {on_hi:.3f}×')
RULES = {'S1 half if quiet open': lambda X: X.or15_n <= or_lo, 'S2 half if big overnight': lambda X: X.on_n > on_hi,
         'S3 half if either': lambda X: (X.or15_n <= or_lo) | (X.on_n > on_hi)}
def stats(X, w):
    w = w / w.mean(); d = (w - 1) * X.R
    t = d.mean() / (d.std(ddof=1) / math.sqrt(len(d))) if d.std() > 0 else 0
    pnl0 = X.groupby('date').R.sum(); pnl1 = (w * X.R).groupby(X.date).sum()
    sh = lambda p: p.mean() / p.std() * math.sqrt(252) if p.std() > 0 else 0
    dd = lambda p: (p.cumsum().cummax() - p.cumsum()).max()
    return d.mean(), t, sh(pnl0), sh(pnl1), dd(pnl0), dd(pnl1)
res = []
for nm, f in RULES.items():
    row = [nm]
    for lab, X in (('2010-19', T[T.date <= 20191231]), ('2020-26', T[T.date >= 20200101])):
        h = f(X); w = np.where(h, 0.5, 1.0); w = pd.Series(w, index=X.index)
        m, t, s0, s1, d0, d1 = stats(X, w)
        row += [lab, h.mean(), X[h].R.mean(), X[~h].R.mean(), m, t, s0, s1, d0, d1]
    res.append(row)
ps = sorted([(2 * (1 - 0.5 * (1 + math.erf(abs(r[16]) / math.sqrt(2)))), i) for i, r in enumerate(res)])
holm = {}; prev = 0
for k, (p, i) in enumerate(ps): a = min(1, max(prev, (len(ps) - k) * p)); holm[i] = a; prev = a
print(f'\n{"rule":26s} | {"period":7s} {"half-size %":>11s} {"R half":>7s} {"R full":>7s} {"gain R/trade":>12s} {"t":>5s} {"Sharpe base→rule":>17s} {"max DD R base→rule":>19s}')
for i, r in enumerate(res):
    for j in (0, 1):
        o = 1 + 10 * j
        print(f'{(r[0] if j == 0 else ""):26s} | {r[o]:7s} {100*r[o+1]:10.0f}% {r[o+2]:+7.3f} {r[o+3]:+7.3f} {r[o+4]:+12.3f} {r[o+5]:+5.1f} {r[o+6]:7.2f} → {r[o+7]:5.2f} {r[o+8]:8.1f} → {r[o+9]:6.1f}')
    ok = r[5] > 0 and r[15] > 0 and r[16] >= 2 and holm[i] < 0.05 and r[20] <= r[19]
    print(f'{"":26s}   Holm p (confirmation) {holm[i]:.3f} → {"PASS" if ok else "fail"}')
