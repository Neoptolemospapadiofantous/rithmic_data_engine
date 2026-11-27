#!/usr/bin/env python3
"""tod_conditioned.py — 2026-11-03, research/preregistered/2026-11-03_tod_conditioned.md (founder: "test all", audit item 5).
time_of_day_grid.py's entry × exit grid, conditioned on the pre-open state: gap sign (09:30, block A only) × prior VIX change sign ×
weak prior close (IBS ≤ 0.30). Points × 307 / ATR_d, cost 1.36 pts (main) and the v2 model (1.97, 4.43 at 10:00). Read-only."""
import math, collections
import numpy as np, pandas as pd
from scipy.stats import norm
ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/tod_conditioned.md'
COST = 1.36

df = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
t = df.t.values.astype(np.int64)
tm = ((t % 86400) // 60 - 1080) % 1440                      # minutes since 18:00
keep = tm < 1380
date = pd.to_datetime(t + 6 * 3600, unit='s').strftime('%Y%m%d').astype(int).values
df = pd.DataFrame({'date': date[keep], 'tm': tm[keep], 'o': df.o.values[keep], 'h': df.h.values[keep], 'l': df.l.values[keep], 'c': df.c.values[keep]})
del t, tm, date, keep
GRID = [i * 30 for i in range(46)]                           # 18:00 (0) … 16:30 (1350)
def hhmm(g): m = (g + 1080) % 1440; return f'{m // 60:02d}:{m % 60:02d}'
gs = df[df.tm.isin(GRID)]
P = gs.pivot_table(index='date', columns='tm', values='o', aggfunc='first').reindex(columns=GRID)
rth = df[(df.tm >= 930) & (df.tm < 1320)]
R = rth.groupby('date').agg(n=('tm', 'size'), tm0=('tm', 'min'), hi=('h', 'max'), lo=('l', 'min'), rc=('c', 'last'))
del df, gs, rth
alld = sorted(P.index.union(R.index))
def add(d, k): return int((pd.Timestamp(str(d)) + pd.Timedelta(days=k)).strftime('%Y%m%d'))
rolls = []
for y in range(2009, 2029):
    for m in (3, 6, 9, 12):
        d = pd.Timestamp(year=y, month=m, day=15)
        while d.weekday() != 4: d += pd.Timedelta(days=1)
        rolls.append(int((d - pd.Timedelta(days=8)).strftime('%Y%m%d')))
rollwin = set()
for r in rolls:
    for k in range(-3, 7): rollwin.add(add(r, k))
vix = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv')
vix['d'] = pd.to_datetime(vix.DATE, format='%m/%d/%Y').dt.strftime('%Y%m%d').astype(int)
vd = vix.d.values; vc = vix.CLOSE.values
# day facts
info = {}
ranges, prev = [], None
for d in alld:
    ok = d in R.index and R.at[d, 'n'] >= 350 and R.at[d, 'tm0'] == 930
    f = {}
    if prev is not None:
        if (pd.Timestamp(str(d)) - pd.Timestamp(str(prev))).days > 7: ranges = []; pv = None
        else:
            pr = R.loc[prev]; f['pc'] = pr.rc; f['ibs'] = (pr.rc - pr.lo) / (pr.hi - pr.lo) if pr.hi > pr.lo else np.nan
    if len(ranges) >= 14: f['atr'] = sum(ranges[-14:]) / 14
    j = np.searchsorted(vd, d) - 1                             # last VIX close strictly before the trading date
    if j >= 1: f['vup'] = vc[j] > vc[j - 1]
    info[d] = f
    if ok: ranges.append(R.at[d, 'hi'] - R.at[d, 'lo']); prev = d
days = [d for d in P.index if d >= 20110101 and info.get(d, {}).get('atr', 0) > 0 and 'pc' in info[d] and 'vup' in info[d]
        and not np.isnan(info[d].get('ibs', np.nan))]
Pm = P.loc[days].values.astype(float)
scale = np.array([307.0 / info[d]['atr'] for d in days])
D = np.array(days); yr = D // 10000
V = np.array([info[d]['vup'] for d in days]); W = np.array([info[d]['ibs'] <= 0.30 for d in days])
o930 = Pm[:, GRID.index(930)]
pcs = np.array([info[d]['pc'] for d in days])
gap_ok = np.array([d not in rollwin for d in days]) & ~np.isnan(o930)
G = o930 > pcs
PER = {'is': (yr >= 2011) & (yr <= 2019), 'oos': (yr >= 2020) & (yr <= 2024), 'wf': (yr >= 2011) & (yr <= 2024), 'ho': yr >= 2025}
def st_(v):
    v = v[~np.isnan(v)]; n = len(v)
    if n < 2: return n, np.nan, np.nan, np.nan
    m = v.mean(); s = v.std(ddof=1); return n, m, m / (s / math.sqrt(n)) if s > 0 else 0.0, s
states = []
for g in (True, False):
    for v in (True, False):
        for w in (True, False):
            states.append(('A', f"gap {'up' if g else 'dn'} · VIX {'up' if v else 'dn'} · {'weak' if w else 'not weak'}", gap_ok & (G == g) & (V == v) & (W == w)))
for v in (True, False):
    for w in (True, False):
        states.append(('B', f"VIX {'up' if v else 'dn'} · {'weak' if w else 'not weak'}", (V == v) & (W == w)))
uncA = gap_ok; uncB = np.ones(len(days), bool)
cells = []                                                    # (block, state, e, x, side, stats…)
for blk, nm, mask in states:
    ents = [g for g in GRID if (930 <= g <= 1320)] if blk == 'A' else [g for g in GRID if g <= 900]
    um = uncA if blk == 'A' else uncB
    for e in ents:
        ie = GRID.index(e)
        for x in GRID[ie + 1:]:
            ix = GRID.index(x)
            mv = (Pm[:, ix] - Pm[:, ie]) * scale
            for side in (1, -1):
                cv2 = 0.91 + 0.45 + (0.010 if e == 960 else 0.002) * 307
                net = side * mv - COST; net2 = side * mv - cv2
                r = {'blk': blk, 'state': nm, 'e': e, 'x': x, 'side': side}
                for p, pm in PER.items():
                    n, m, tt, s = st_(net[mask & pm]); r[p] = (n, m, tt, s)
                n2, m2, t2, _ = st_(net2[mask & PER['wf']]); r['wf2'] = (n2, m2, t2)
                nu, mu, tu, su = st_(net[um & PER['wf']]); r['unc_wf'] = (nu, mu, tu, su)
                r['unc_is'] = st_(net[um & PER['is']]); r['unc_oos'] = st_(net[um & PER['oos']]); r['unc_ho'] = st_(net[um & PER['ho']])
                cells.append(r)
cells = [c for c in cells if c['wf'][0] >= 100]
M = len(cells); bar = norm.ppf(1 - 0.05 / M)
L = ['# Conditioned time-of-day grid — 2026-11-03\n',
     f'Pre-registration research/preregistered/2026-11-03_tod_conditioned.md · program research/programs/tod_conditioned.py. Days {len(days)} '
     f'({D.min()}–{D.max()}); block A days with a defined gap {int(gap_ok.sum())}. Points at today\'s size (× 307 / ATR_d); main cost 1.36 pts per MNQ RT; '
     f'v2 view 1.97 (4.43 at 10:00). Cells with ≥ 100 trades 2011-24: **M = {M}** → Bonferroni bar t ≥ **{bar:.2f}** (one-sided 5 %).\n',
     '## State sizes (days 2011-24 / 2025-26)\n']
for blk, nm, mask in states: L.append(f'- {blk} {nm}: {int((mask & PER["wf"]).sum())} / {int((mask & PER["ho"]).sum())}')
over = sorted([c for c in cells if c['wf'][2] >= bar], key=lambda c: -c['wf'][2])
def fmt(c):
    n, m, tt, s = c['wf']; nu, mu, tu, su = c['unc_wf']
    dse = math.sqrt(s * s / n + su * su / nu); dz = (m - mu) / dse if dse > 0 else 0
    return (f"| {c['blk']} | {c['state']} | {hhmm(c['e'])}→{hhmm(c['x'])} | {'long' if c['side'] > 0 else 'short'} | {n} | {m:+.2f} | {tt:.2f} | "
            f"{c['wf2'][1]:+.2f} ({c['wf2'][2]:.2f}) | {mu:+.2f} ({tu:.2f}) | {dz:+.2f} | {c['ho'][0]} {c['ho'][1]:+.2f} ({c['ho'][2]:.2f}) |"), dz
HDR = '| blk | state | entry→exit | side | n 11-24 | pts/trade | t | v2 cost pts (t) | uncond. same cell pts (t) | diff z | 2025-26 n pts (t) |\n|---|---|---|---|---|---|---|---|---|---|---|'
L.append(f'\n## Cells over the luck bar (t ≥ {bar:.2f}, 2011-24, main cost): {len(over)}\n')
new = []
if over:
    L.append(HDR)
    for c in over[:40]:
        s, dz = fmt(c); L.append(s)
        if dz > 2 and c['ho'][1] > 0: new.append(c)
    if len(over) > 40: L.append(f'… {len(over) - 40} more')
L.append(f'\n**NEW evidence (bar + beats its own unconditional cell by > 2 SE + 2025-26 > 0): {len(new)}**' +
         (''.join(f"\n- {c['state']} {hhmm(c['e'])}→{hhmm(c['x'])} {'long' if c['side'] > 0 else 'short'}" for c in new)))
L.append(f'\nBy block/side over the bar: ' + ', '.join(f'{k} {v}' for k, v in collections.Counter((c['blk'], 'long' if c['side'] > 0 else 'short') for c in over).items()))
L.append('\n## Top 15 by t regardless of the bar\n'); L.append(HDR)
for c in sorted(cells, key=lambda c: -c['wf'][2])[:15]: L.append(fmt(c)[0])
L.append('\n## Best cell per state — chosen on 2011-19, judged 2020-24, holdout 2025-26 (main cost)\n')
L.append('| blk | state | chosen cell | side | 2011-19 pts (t) | 2020-24 pts (t) | 2025-26 pts (t) | same cell uncond. 2020-24 / 2025-26 |\n|---|---|---|---|---|---|---|---|')
pos_oos = pos_ho = nch = 0
for blk, nm, mask in states:
    cs = [c for c in cells if c['state'] == nm and c['blk'] == blk and c['is'][0] >= 50]
    if not cs: continue
    b = max(cs, key=lambda c: c["is"][2]); nch += 1; pos_oos += b['oos'][1] > 0; pos_ho += b['ho'][1] > 0
    L.append(f"| {blk} | {nm} | {hhmm(b['e'])}→{hhmm(b['x'])} | {'long' if b['side'] > 0 else 'short'} | {b['is'][1]:+.2f} ({b['is'][2]:.2f}) | "
             f"{b['oos'][1]:+.2f} ({b['oos'][2]:.2f}) | {b['ho'][1]:+.2f} ({b['ho'][2]:.2f}) | {b['unc_oos'][1]:+.2f} / {b['unc_ho'][1]:+.2f} |")
L.append(f'\nChosen cells positive out of sample: 2020-24 {pos_oos}/{nch}, 2025-26 {pos_ho}/{nch} (gap dn · VIX dn · weak has < 100 days 2011-24 and no eligible cell).')
# block-A-only bar for the RTH question alone (informational)
MA = sum(1 for c in cells if c['blk'] == 'A'); barA = norm.ppf(1 - 0.05 / MA)
overA = [c for c in cells if c['blk'] == 'A' and c['wf'][2] >= barA]
L.append(f'\nInformational: block A alone (RTH entries, {MA} cells, bar {barA:.2f}): {len(overA)} cells over it' +
         (': ' + '; '.join(f"{c['state']} {hhmm(c['e'])}→{hhmm(c['x'])} {'L' if c['side'] > 0 else 'S'} t {c['wf'][2]:.2f} ho {c['ho'][1]:+.2f}" for c in sorted(overA, key=lambda c: -c['wf'][2])[:10]) if overA else '.'))
open(OUT, 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
