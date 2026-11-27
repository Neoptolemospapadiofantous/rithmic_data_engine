#!/usr/bin/env python3
"""m10_wick_reentry_twin.py — 2026-11-19, ADDED AFTER m10_wick_reentry ran (not pre-registered): is the wick-off better than entering at the
same clock minute on another signal day? Twin of a trade at bar i on signal day j = the same entry (signal direction, 0.15 ATR stop, same exit)
at bar i on the next and on the previous signal day. Read-only. Output out/m10_wick_reentry_twin.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
src = open(f'{ROOT}/research/programs/m10_wick_reentry.py').read().split("T = pd.DataFrame(rows")[0]
src = src.replace("    atrR = 0.15 * float(np.mean(rng[n - 14:n]))", "    atrR = 0.15 * float(np.mean(rng[n - 14:n]))\n    if sig: STORE[day] = (m, o, h, l, c, d0, atrR)")
STORE = {}; exec(src)
T = pd.DataFrame(rows, columns=['d', 'kind', 'lev', 'stp', 'k', 'i', 'R', 'risk']); sd_ = sorted(STORE); ix = {d: j for j, d in enumerate(sd_)}
def at(day, i):
    m, o, h, l, c, d, R = STORE[day]
    return (unit(i + 1, o[i + 1], d, R, m, h, l, c)[0] - COST) / R
P3 = (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231))
L = [__doc__.strip(), '', 'net R per trade: wick-off | twin (same minute, neighbouring signal days) | difference, by period; t of the paired difference 2010-26']
for lev in ('E9', 'E20', 'VB'):
    F = T[(T.kind == 'S') & (T.k == 1) & (T.lev == lev) & (T.stp == 'ATR') & (T.i < 120)].copy()
    tw = []
    for r in F.itertuples():
        j = ix[r.d]; nb = [sd_[q] for q in (j - 1, j + 1) if 0 <= q < len(sd_)]
        tw.append(np.mean([at(q, r.i) for q in nb]))
    F['tw'] = tw; dd = F.R - F.tw; t = dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd)))
    L.append(f'  {lev:4s} ' + ' / '.join(f'{F[(F.d >= a) & (F.d <= z)].R.mean():+.3f} | {F[(F.d >= a) & (F.d <= z)].tw.mean():+.3f} | {(F[(F.d >= a) & (F.d <= z)].R - F[(F.d >= a) & (F.d <= z)].tw).mean():+.3f}' for _, a, z in P3) + f'   t {t:+.2f}  (n {len(F)})')
open(f'{ROOT}/research/programs/out/m10_wick_reentry_twin.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[2:]))
