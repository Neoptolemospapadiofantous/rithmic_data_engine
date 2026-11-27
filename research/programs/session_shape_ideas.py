#!/usr/bin/env python3
"""session_shape_ideas.py — research/preregistered/2026-11-05_session_shape_ideas.md. Read-only, NQ 1m cache."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
df = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 4], names=['ep', 'c'])
df['mod'] = (df.ep % 86400) // 60; df['td'] = (df.ep + 6 * 3600) // 86400
df['yr'] = pd.to_datetime(df.td * 86400, unit='s').dt.year
COST = 1.86
def at(m0):   # last close at or before minute m0 of each trading day (within 15 min)
    x = df[(df['mod'] <= m0) & (df['mod'] > m0 - 15)] if m0 >= 15 else df[(df['mod'] <= m0)]
    return x.groupby('td').c.last()
def first_at(m0):
    x = df[(df['mod'] >= m0) & (df['mod'] < m0 + 15)]; return x.groupby('td').c.first()
YR = df.groupby('td').yr.first()
def report(name, side, px_in, px_out):
    t = pd.concat([side.rename('d'), px_in.rename('a'), px_out.rename('b')], axis=1).dropna(); t = t[t.d != 0]
    t['net'] = (t.d * (t.b - t.a) - COST) / t.a * 1e4; t['yr'] = YR.reindex(t.index)
    out = [f'{name:34}']
    for a, b in ((2010, 2017), (2018, 2022), (2023, 2026), (2010, 2026)):
        x = t[(t.yr >= a) & (t.yr <= b)].net
        out.append(f'{x.mean():+6.2f} t{x.mean() / (x.std() / np.sqrt(len(x))):+5.1f} n{len(x):4d}')
    yrs = t.groupby('yr').net.mean(); x = t.net
    ok = all(t[(t.yr >= a) & (t.yr <= b)].net.mean() > 0 for a, b in ((2010, 2017), (2018, 2022), (2023, 2026))) and \
         x.mean() / (x.std() / np.sqrt(len(x))) >= 2.0
    print('  '.join(out) + f'  yrs+ {(yrs > 0).sum()}/{len(yrs)}  ${x.mean() * 5.6:+6.2f}/MNQ  {"PASS" if ok else "fail"}')
    return t
print('net bps per trade at 1.86 pts cost: 2010-17 | 2018-22 | 2023-26 | 2010-26; $ per MNQ at 28,000\n')
c0300, c0530, c0800 = at(179), at(329), at(479)
d1 = -np.sign(np.log(c0530 / c0300)); report('I1 london fade 05:30→08:00', d1, c0530, c0800)
mv = np.log(c0530 / c0300); sd = mv.rolling(60).std().shift(1); d1b = d1.where(mv.abs() >= sd, 0); report('I1b london fade, move ≥ 1 SD', d1b, c0530, c0800)
o1800 = first_at(1080); o0930 = first_at(570); c1600 = at(959)
d2 = -np.sign(np.log(o0930 / o1800)); report('I2 NY fades overnight 09:30→16:00', d2, o0930, c1600)
o2000 = first_at(1200); report('I4 asia long 20:00→03:00', pd.Series(1, index=o2000.index), o2000, c0300)
report('I4b globex long 18:00→03:00', pd.Series(1, index=o1800.index), o1800, c0300)
# I3: 30-min blocks inside asia
A = df[(df['mod'] >= 1200) | (df['mod'] < 180)].copy(); A['rel'] = (A['mod'] - 1200) % 1440; A['blk'] = A.rel // 30
B = A.groupby(['td', 'blk']).c.agg(['first', 'last']); B['r'] = np.log(B['last'] / B['first'])
sdn = B.r.groupby(level=0).apply(lambda s: np.sqrt((s ** 2).mean())).rolling(20).mean().shift(1)
rows = []
for td, g in B.groupby(level=0):
    s = sdn.get(td, np.nan)
    if not np.isfinite(s): continue
    g = g.droplevel(0); bl = list(g.index)
    for i in range(len(bl) - 1):
        if bl[i + 1] != bl[i] + 1: continue
        if abs(g.r.iloc[i]) >= 1.5 * s:
            a, b = g['last'].iloc[i], g['last'].iloc[i + 1]; rows.append((td, -np.sign(g.r.iloc[i]), a, b))
            break   # one position per night (first signal) keeps trades independent
R = pd.DataFrame(rows, columns=['td', 'd', 'a', 'b']).set_index('td')
report('I3 asia 30-min fade (first per night)', R.d, R.a, R.b)
