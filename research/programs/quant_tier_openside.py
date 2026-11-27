#!/usr/bin/env python3
"""quant_tier_openside.py — follow-up to quant_tier_legs.py: the no-fit rule 'take the trade only when the last closed 1m bar before entry is on
the trade's side of the 09:30 open' on every leg, all years (2010-14 unseen by Test F), per year, and in R (risk-normalised). Read-only."""
import sys, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; C = 0.25; PV = 20
sys.path.insert(0, f'{ROOT}/research/programs'); from bias_features import load
import importlib.util
NQ = load('NQ'); c = NQ['M']['c']; o = NQ['M']['o']; di = {d: i for i, d in enumerate(NQ['dates'])}
spec = importlib.util.spec_from_file_location('legs', f'{ROOT}/research/programs/quant_tier_legs.py')
src = open(f'{ROOT}/research/programs/quant_tier_legs.py').read().split('# ---------- model scores')[0]
ns = {'__doc__': ''}; exec(compile(src, 'legs', 'exec'), ns); legs = ns['legs']
L = [__doc__.strip().splitlines()[0], '']
for name, T in legs.items():
    T = T[(T.off >= 1) & T.date.isin(di)].copy(); i = T.date.map(di).values
    mv = c[i, T.off.values - 1] - o[i, 0]; T['agree'] = np.sign(mv) == T.dir.values; T['yr'] = T.date // 10000
    L.append(f'== {name}: {len(T)} trades, agree {T.agree.mean():.0%}')
    L.append(f'   {"period":8s} {"all $/tr":>9s} {"agree":>14s} {"disagree":>14s}  {"total all":>10s} {"total agree":>11s}')
    for a, b in ((2010, 2014), (2015, 2019), (2020, 2026), (2010, 2026)):
        m = (T.yr >= a) & (T.yr <= b); g = T[m]
        L.append(f'   {a}-{b % 100:02d}  {g.pts.mean() * PV:9.1f} {g.pts[g.agree].mean() * PV:8.1f} ({g.agree.sum():4d}) {g.pts[~g.agree].mean() * PV:8.1f} ({(~g.agree).sum():4d})  '
                 f'{g.pts.sum() * PV:10.0f} {g.pts[g.agree].sum() * PV:11.0f}')
    yy = T.groupby('yr').apply(lambda g: g.pts[g.agree].mean() - g.pts[~g.agree].mean() if (~g.agree).sum() >= 5 else np.nan)
    L.append(f'   years where agree beats disagree: {(yy > 0).sum()} of {yy.notna().sum()}  ' + ' '.join(f'{y % 100:02d}:{v * PV:+.0f}' for y, v in yy.items() if np.isfinite(v)))
    L.append('')
open(f'{OUT}/quant_tier_openside.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
