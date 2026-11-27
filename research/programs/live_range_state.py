#!/usr/bin/env python3
"""live_range_state.py — research/preregistered/2026-11-19_live_range_state.md. Read-only. → out/live_range_state.txt"""
import sys, numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; SC = sys.argv[1]
B = pd.read_csv('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
days = [(d, g[['m', 'h', 'l', 'c']].values) for d, g in B.groupby('d') if len(g) >= 350]
def ages(g, w):
    """range age per bar (two-pointer over the session)"""
    n = len(g); age = np.zeros(n, int); j = 0
    for i in range(n):
        while j < i and g[j:i + 1, 1].max() - g[j:i + 1, 2].min() > w: j += 1
        age[i] = i - j + 1
    return age
P = lambda d: 0 if d < 20200101 else 1 if d < 20250101 else 2
ST = lambda a: 0 if a < 10 else 1 if a < 20 else 2 if a < 40 else 3; NM = ['MOVING <10', 'FORMING 10-19', 'IN RANGE 20-39', 'OLD RANGE 40+']
rng = []; AGE = {}; share = np.zeros((3, 4)); brk = [[] for _ in range(3)]; rnd = [[] for _ in range(3)]; rs = np.random.RandomState(7)
for d, g in days:
    A = np.mean(rng[-14:]) if len(rng) >= 14 else None; rng.append(g[:, 1].max() - g[:, 2].min())
    if not A: continue
    a = ages(g, 0.20 * A); AGE[d] = dict(zip(g[:, 0].astype(int), a)); p = P(d)
    for s in range(4): share[p, s] += np.sum(np.vectorize(ST)(a) == s)
    for i in range(1, len(g) - 30):
        if a[i - 1] >= 20 and a[i] < a[i - 1]:                     # the box of bar i-1 was broken at bar i
            j0 = i - a[i - 1]; hi, lo = g[j0:i, 1].max(), g[j0:i, 2].min(); c = g[i, 3]
            if c > hi or c < lo: s = 1 if c > hi else -1; brk[p].append(s * (g[i + 30, 3] - c) / A)
    for i in rs.randint(1, len(g) - 30, 6): s = 1 if g[i, 3] >= g[i - 1, 3] else -1; rnd[p].append(s * (g[i + 30, 3] - g[i, 3]) / A)
L = []
def say(s=''): L.append(s); print(s, flush=True)
say(__doc__.strip().splitlines()[0]); say('range age = longest run of 1-minute bars inside a band of 0.20 × ATR14 · periods 2010-19 | 2020-24 | 2025-26'); say('')
say('1. SHARE OF RTH MINUTES IN EACH STATE')
for s in range(4): say(f'   {NM[s]:16s} ' + ' | '.join(f'{100*share[p,s]/share[p].sum():4.1f} %' for p in range(3)))
say('   WHEN A RANGE OF 20+ MINUTES BREAKS (a close outside the box): move over the next 30 minutes in the break\'s direction, in ATR')
say('   breaks  ' + ' | '.join(f'{np.mean(brk[p]):+.4f} (n {len(brk[p])}, t {np.mean(brk[p])/(np.std(brk[p],ddof=1)/np.sqrt(len(brk[p]))):+.1f}, up {100*np.mean(np.array(brk[p])>0):.0f} %)' for p in range(3)))
say('   random  ' + ' | '.join(f'{np.mean(rnd[p]):+.4f} (n {len(rnd[p])}, up {100*np.mean(np.array(rnd[p])>0):.0f} %)' for p in range(3)))
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F = pd.read_csv(f'{SC}/flags_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1)
F['R'] = (F.pts - 0.25) / (F.entry - F.stop).abs(); F['m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int)
F['age'] = [AGE.get(d, {}).get(m - 1, np.nan) for d, m in zip(F.date, F.m)]; F = F.dropna(subset=['age']); F['st'] = F.age.map(ST); F['p'] = F.date.map(P)
say(''); say(f'2. FLAGS BY THE STATE ONE MINUTE BEFORE THE ENTRY ({len(F)} flags): R per flag (n) per period · winners %')
for s in range(4):
    x = F[F.st == s]; o = F[F.st != s]
    per = [x[x.p == p].R.mean() for p in range(3)]; oth = [o[o.p == p].R.mean() for p in range(3)]; n = [int((x.p == p).sum()) for p in range(3)]
    filt = all(v < 0 for v in per) and min(n) >= 40; hint = all(a <= b - 0.15 for a, b in zip(per, oth)) and min(n) >= 40
    say(f'   {NM[s]:16s} ' + ' | '.join(f'{v:+.2f} ({k})' for v, k in zip(per, n)) + f' · winners {100*(x.R>0).mean():4.1f} % · the other flags ' + ' | '.join(f'{v:+.2f}' for v in oth) + ('   → FILTER' if filt else '   → SIZE HINT' if hint else '   → read only'))
x = F[F.age >= 20]; say(f'   all "in range" (20+): ' + ' | '.join(f'{x[x.p==p].R.mean():+.2f} ({int((x.p==p).sum())})' for p in range(3)) + f' · flags in a range are {100*len(x)/len(F):.0f} % of all flags')
open(f'{ROOTP}/out/live_range_state.txt', 'w').write('\n'.join(L) + '\n')
