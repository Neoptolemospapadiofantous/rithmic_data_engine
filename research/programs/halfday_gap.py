#!/usr/bin/env python3
"""halfday_gap.py — research/preregistered/2026-11-10_halfday_gap.md. Read-only.
After an early-close session: gap side vs the half-day close (H) or the last full session (F, current code)."""
import numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
OUT = f'{R}/research/programs/out'
COST = {'NQ': 0.25, 'ES': 0.10}; TICK = 0.25

def sessions(sym):
    d = pd.read_csv(f'{R}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
    m = (d.t % 86400) // 60; d['m'] = m
    d = d[(m >= 570) & (m <= 959)].copy(); d['day'] = d.t // 86400
    out = {}
    for day, g in d.groupby('day'):
        out[day] = g
    return out

def orb15(g, side):
    r = g[g.m < 585]; rest = g[(g.m >= 585) & (g.m <= 955)]
    if len(r) < 10 or rest.empty: return np.nan
    hi, lo = r.h.max(), r.l.min(); mid = (hi + lo) / 2
    trig = hi + TICK if side > 0 else lo - TICK
    ent = None
    for _, b in rest.iterrows():
        if ent is None:
            if (side > 0 and b.h >= trig) or (side < 0 and b.l <= trig):
                ent = trig
                if (side > 0 and b.l <= mid) or (side < 0 and b.h >= mid): return (mid - ent) * side   # same-bar stop, conservative
            continue
        if (side > 0 and b.l <= mid) or (side < 0 and b.h >= mid): return (mid - ent) * side
    if ent is None: return 0.0
    return (rest.c.iloc[-1] - ent) * side

af = pd.read_csv(f'{R}/research/programs/out/flags_abkcfg_trades.csv', header=None)
af_by_day = af.groupby(0)[10].sum()   # $ per day (column 10 = $ net, 10 MNQ = 1 NQ)
L = [__doc__.strip().splitlines()[0], '']
for sym in ('NQ', 'ES'):
    S = sessions(sym); days = sorted(S)
    # ATR14 of full sessions (true range on RTH)
    rows = []; full_prev = None; last_any = None; trs = []
    for day in days:
        g = S[day]; full = g.m.max() >= 930 and len(g) >= 300
        half = (g.m.max() < 930) and len(g) >= 60
        atr = np.mean(trs[-14:]) if len(trs) >= 14 else np.nan
        if full and last_any is not None and last_any['half'] and full_prev is not None and not np.isnan(atr):
            o = g.o.iloc[0]; cl = g[g.m <= 955].c.iloc[-1]
            sF = np.sign(o - full_prev['c']); sH = np.sign(o - last_any['c'])
            ymd = int(pd.Timestamp(day * 86400, unit='s').strftime('%Y%m%d'))
            rows.append(dict(day=ymd, sF=sF, sH=sH, retF=sF * (cl - o) / atr, retH=sH * (cl - o) / atr,
                             orbF=(orb15(g, sF) - COST[sym]) / atr if sF else np.nan, orbH=(orb15(g, sH) - COST[sym]) / atr if sH else np.nan,
                             af=af_by_day.get(ymd, np.nan) if sym == 'NQ' else np.nan, atr=atr))
        if full:
            if full_prev is not None:
                pc = full_prev['c']; trs.append(max(g.h.max() - g.l.min(), abs(g.h.max() - pc), abs(g.l.min() - pc)))
            full_prev = dict(c=g.c.iloc[-1])
        if full or half: last_any = dict(c=g.c.iloc[-1], half=half)
    x = pd.DataFrame(rows)
    diff = x[x.sF != x.sH]; same = x[x.sF == x.sH]
    L.append(f'== {sym}: {len(x)} sessions after a half-day; gap side differs F vs H on {len(diff)} ({100 * len(diff) / max(len(x), 1):.0f} %)')
    for nm, z in (('all', x), ('sides differ', diff), ('sides agree', same)):
        if z.empty: continue
        L.append(f'  {nm:13s} n {len(z):3d} | open→15:55 in gap dir (ATR): F {z.retF.mean():+.3f}  H {z.retH.mean():+.3f} | ORB15 gap side (ATR, net): F {z.orbF.mean():+.3f}  H {z.orbH.mean():+.3f}'
                 + (f' | arm F $/day (built with F) {z.af.mean():+.0f} on {z.af.notna().sum()} days' if sym == 'NQ' else ''))
    if not diff.empty:
        L.append('  sessions where the sides differ: ' + ', '.join(f'{int(r.day)} F{int(r.sF):+d}/H{int(r.sH):+d} retF {r.retF:+.2f}' for _, r in diff.iterrows()))
    L.append('')
open(f'{OUT}/halfday_gap.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
