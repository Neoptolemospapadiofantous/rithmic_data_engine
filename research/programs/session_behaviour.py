#!/usr/bin/env python3
"""session_behaviour.py — how each NQ session moves, 2010-07 → 2026-10 (1m cache, epoch = ET wall clock). Descriptive, read-only.
Per session and era: size (bps of price), volume share, efficiency |close-open|/range, variance ratios (momentum > 1 > mean reversion),
first-half → second-half continuation, cost as a share of a typical 15-min range, and how one session's move leads into the next."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
df = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['ep', 'o', 'h', 'l', 'c', 'v'])
df['mod'] = (df.ep % 86400) // 60
df['td'] = (df.ep + 6 * 3600) // 86400                     # trading day: 18:00 ET belongs to the next day
S = [('globex_open 18-20', 1080, 1200), ('asia 20-03', 1200, 180), ('london 03-08', 180, 480), ('ny_pre 08-09:30', 480, 570),
     ('ny_open 09:30-10', 570, 600), ('ny_morning 10-11:30', 600, 690), ('ny_lunch 11:30-14', 690, 840), ('ny_pm 14-16', 840, 960),
     ('post 16-17', 960, 1020)]
def sid(m):
    for k, (_, a, b) in enumerate(S):
        if (a < b and a <= m < b) or (a > b and (m >= a or m < b)): return k
    return -1
lut = np.array([sid(m) for m in range(1440)]); df['s'] = lut[df['mod'].values]; df = df[df.s >= 0]
df['r1'] = np.log(df.c).groupby([df.td, df.s]).diff()
dfi = df.copy(); dfi['blk5'] = dfi['mod'] // 5; dfi['blk15'] = dfi['mod'] // 15; dfi['blk30'] = dfi['mod'] // 30
g = df.groupby(['td', 's'])
ses = g.agg(o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), v=('v', 'sum'), n=('c', 'size'), var1=('r1', 'var')).reset_index()
ses = ses[ses.n >= 20]
ses['rng'] = (ses.h - ses.l) / ses.o * 1e4; ses['ret'] = np.log(ses.c / ses.o) * 1e4
ses['eff'] = (ses.c - ses.o).abs() / (ses.h - ses.l).replace(0, np.nan)
ses['yr'] = pd.to_datetime(ses.td * 86400, unit='s').dt.year
def vr(blk, k):
    b = dfi.groupby(['td', 's', blk]).agg(o=('o', 'first'), c=('c', 'last'), n=('c', 'size')); b = b[b.n >= k * 0.8]
    b['r'] = np.log(b.c / b.o); return b.groupby(level=[0, 1])['r'].var()
for k, blk in ((5, 'blk5'), (30, 'blk30')): ses = ses.join(vr(blk, k).rename(f'var{k}'), on=['td', 's'])
r15 = dfi.groupby(['td', 's', 'blk15']).agg(h=('h', 'max'), l=('l', 'min'), o=('o', 'first'), n=('c', 'size'))
r15 = r15[r15.n >= 12]; r15['pts'] = r15.h - r15.l; med15 = r15.groupby(level=[0, 1])['pts'].median().rename('m15')
ses = ses.join(med15, on=['td', 's'])
# first half vs second half
df['half'] = 0
for k, (_, a, b) in enumerate(S):
    L = (b - a) % 1440; mid = (a + L // 2) % 1440; m = df.s == k
    rel = (df.loc[m, 'mod'] - a) % 1440; df.loc[m, 'half'] = (rel >= L // 2).astype(int)
h = df.groupby(['td', 's', 'half']).agg(o=('o', 'first'), c=('c', 'last'), n=('c', 'size')).reset_index()
h['r'] = np.log(h.c / h.o) * 1e4; hp = h.pivot_table(index=['td', 's'], columns='half', values='r').dropna()
ses = ses.join(hp.rename(columns={0: 'h1', 1: 'h2'}), on=['td', 's'])
COST = 1.86   # pts per round trip incl. typical stop slippage (edge_lab: 1.36 + 0.5)
ERAS = [('2010-17', 2010, 2017), ('2018-22', 2018, 2022), ('2023-26', 2023, 2026)]
print('NQ sessions, 1m cache 2010-07 → 2026-10; bps = basis points of price; ET times\n')
print(f'{"session":22} {"era":8} {"days":>5} {"range bps":>9} {"bps/hr":>7} {"vol/min %":>9} {"eff":>5} {"VR5":>5} {"VR30":>5} '
      f'{"h1→h2 same":>10} {"h2 w/ h1 bps":>12} {"15m rng pts":>11} {"cost/15m":>8}')
tot_vpm = {}
for en, a, b in ERAS:
    E = ses[(ses.yr >= a) & (ses.yr <= b)]; tot = (E.v / E.n).mean() * 0 + E.groupby('s').apply(lambda x: (x.v / x.n).mean()).sum(); tot_vpm[en] = tot
    for k, (nm, *_) in enumerate(S):
        x = E[E.s == k]
        if len(x) < 50: continue
        L = ((S[k][2] - S[k][1]) % 1440) / 60
        vr5 = (x.var5 / (5 * x.var1)).median(); vr30 = (x.var30 / (30 * x.var1)).median()
        same = (np.sign(x.h1) == np.sign(x.h2)).mean(); cont = (np.sign(x.h1) * x.h2).mean()
        print(f'{nm:22} {en:8} {len(x):5d} {x.rng.median():9.1f} {x.rng.median() / L:7.1f} {(x.v / x.n).mean() / tot * 100:9.1f} '
              f'{x.eff.median():5.2f} {vr5:5.2f} {vr30:5.2f} {same * 100:9.1f}% {cont:+12.2f} {x.m15.median():11.1f} {COST / x.m15.median():8.2f}')
    print()
# lead-lag: session k move → session k+1 move (same trading day order; asia → london → ... ; globex_open is first)
print('LEAD-LAG — does a session\'s move carry into the next one? (2010-26 / 2023-26)')
P = ses.pivot_table(index='td', columns='s', values='ret'); Y = ses.groupby('td').yr.first()
for k in range(len(S) - 1):
    for en, a, b in (('2010-26', 2010, 2026), ('2023-26', 2023, 2026)):
        m = (Y >= a) & (Y <= b); x, y = P.loc[m, k], P.loc[m, k + 1]; ok = x.notna() & y.notna(); x, y = x[ok], y[ok]
        same = (np.sign(x) == np.sign(y)).mean(); cont = (np.sign(x) * y).mean(); t = cont / ((np.sign(x) * y).std() / np.sqrt(len(x)))
        print(f'  {S[k][0]:22} → {S[k + 1][0]:22} {en}: same sign {same * 100:5.1f}%  next move with prior {cont:+6.2f} bps (t {t:+.1f}, n {len(x)})')
# overnight (globex_open+asia+london+pre) → NY day
on = P[[0, 1, 2, 3]].sum(axis=1, min_count=4); ny = P[[4, 5, 6, 7]].sum(axis=1, min_count=4)
for en, a, b in (('2010-26', 2010, 2026), ('2023-26', 2023, 2026)):
    m = (Y >= a) & (Y <= b) & on.notna() & ny.notna(); x, y = on[m], ny[m]; z = np.sign(x) * y
    print(f'  OVERNIGHT 18-09:30 → NY 09:30-16 {en}: same sign {(np.sign(x) == np.sign(y)).mean() * 100:5.1f}%  NY with overnight {z.mean():+6.2f} bps (t {z.mean() / (z.std() / np.sqrt(len(z))):+.1f}, n {len(z)})')
# drift by session (does price on average go up in a session?)
print('\nDRIFT — mean session return, bps (t) 2010-26 / 2023-26')
for k, (nm, *_) in enumerate(S):
    out = []
    for a, b in ((2010, 2026), (2023, 2026)):
        x = ses[(ses.s == k) & (ses.yr >= a) & (ses.yr <= b)].ret; out.append(f'{x.mean():+6.2f} (t {x.mean() / (x.std() / np.sqrt(len(x))):+.1f})')
    print(f'  {nm:22} ' + '   '.join(out))
