#!/usr/bin/env python3
"""cpi_next_days.py — research/preregistered/2026-11-10_cpi_next_days.md. Read-only.
Does the CPI day's move set the direction for the next 1/2/3/5 trading days? vs every other day, shuffled-sign permutation."""
import numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
OUT = f'{R}/research/programs/out'
COST = {'NQ': 0.25, 'ES': 0.10}
cpi = set()
for ln in open(f'{R}/config/skip_days/cpi.txt'):
    if ln[:2] == '20': cpi.add(pd.Timestamp(ln[:10]).date())

def daily(sym):
    d = pd.read_csv(f'{R}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
    m = (d.t % 86400) // 60
    d = d[(m >= 570) & (m <= 959)].copy(); d['day'] = pd.to_datetime(d.t // 86400, unit='D').dt.date
    g = d.groupby('day').agg(o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), n=('c', 'size'))
    g = g[g.n >= 300]
    pc = g.c.shift(1)
    tr = np.maximum(g.h - g.l, np.maximum((g.h - pc).abs(), (g.l - pc).abs()))
    g['atr'] = tr.rolling(14).mean().shift(1)
    g['A'] = g.c - pc; g['B'] = g.c - g.o
    return g.dropna()

rng = np.random.default_rng(7)
L = [__doc__.strip().splitlines()[0], '']
for sym in ('NQ', 'ES'):
    g = daily(sym); days = list(g.index); c = g.c.values
    is_cpi = np.array([d in cpi for d in days])
    L.append(f'== {sym}: {len(days)} sessions, {is_cpi.sum()} CPI days')
    L.append(f'{"sig":3s} {"size":5s} {"N":>2s} | {"period":8s} {"nCPI":>4s} {"CPI ATR":>8s} {"all ATR":>8s} {"diff":>7s} {"CI lo":>7s} {"CI hi":>7s} | perm p (2010-26)')
    for sig in ('A', 'B'):
        s = np.sign(g[sig].values); big = (np.abs(g[sig].values) / g.atr.values) >= 0.5
        for size in ('all', 'big'):
            for N in (1, 2, 3, 5):
                fwd = np.full(len(c), np.nan); fwd[:-N] = c[N:] - c[:-N]
                ret = (s * fwd - COST[sym]) / g.atr.values
                ok = ~np.isnan(ret) & (s != 0) & (big if size == 'big' else True)
                yrs = np.array([d.year for d in days])
                for per, lo, hi in (('2010-18', 2010, 2018), ('2019-26', 2019, 2026), ('2010-26', 2010, 2026)):
                    pm = ok & (yrs >= lo) & (yrs <= hi)
                    a = ret[pm & is_cpi]; b = ret[pm & ~is_cpi]
                    if len(a) < 5: continue
                    bs = [rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(2000)]
                    line = f'{sig:3s} {size:5s} {N:2d} | {per:8s} {len(a):4d} {a.mean():+8.3f} {b.mean():+8.3f} {a.mean() - b.mean():+7.3f} {np.percentile(bs, 2.5):+7.3f} {np.percentile(bs, 97.5):+7.3f}'
                    if per == '2010-26':
                        mag = np.abs(fwd[pm & is_cpi]); sg = (s * fwd)[pm & is_cpi] / np.where(mag > 0, mag, 1)
                        rr = ret[pm & is_cpi]; base = rr.mean()
                        # shuffle the CPI-day signal sign
                        raw = (fwd[pm & is_cpi]) / g.atr.values[pm & is_cpi]; cost = COST[sym] / g.atr.values[pm & is_cpi]
                        perm = np.array([(rng.choice([-1, 1], len(raw)) * raw - cost).mean() for _ in range(2000)])
                        line += f' | p {(perm >= base).mean():.3f}'
                    L.append(line)
    L.append('')
open(f'{OUT}/cpi_next_days.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
