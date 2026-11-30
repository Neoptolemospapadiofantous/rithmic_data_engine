#!/usr/bin/env python3
"""first_hours_grid.py — research/preregistered/2026-11-30_first_hours_grid.md. Read-only research, a measurement.
The move of the first 30/60/90/120 minutes of the NY session (in ATR) against what the rest of the day did. → out/first_hours_grid.txt"""
import math, os, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); OUT = f'{PR}/out/first_hours_grid.txt'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
L = []
def say(s=''): print(s, flush=True); L.append(s)
B = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
B['m'] = (B.t % 86400) // 60; B = B[(B.m >= 570) & (B.m <= 959)]
d0 = pd.to_datetime(B.t, unit='s'); B['d'] = (d0.dt.year * 10000 + d0.dt.month * 100 + d0.dt.day).astype(int); B = B[d0.dt.weekday < 5]
DAYS = {int(d): g[['m', 'o', 'h', 'l', 'c']].values for d, g in B.groupby('d')}; DAYS = {d: a for d, a in DAYS.items() if len(a) >= 300}
del B
ALLS = sorted(DAYS); R_ = {d: float(a[:, 2].max() - a[:, 3].min()) for d, a in DAYS.items()}
rows = []
for i, d in enumerate(ALLS):
    if i < 14: continue
    a = DAYS[d]; atr = float(np.mean([R_[x] for x in ALLS[i - 14:i]])); op = a[0, 1]; gap = op - DAYS[ALLS[i - 1]][-1, 4]
    e = np.searchsorted(a[:, 0], 955); cl = a[e, 1] if e < len(a) else a[-1, 4]
    for W in (30, 60, 90, 120):
        j = np.searchsorted(a[:, 0], 570 + W)
        if j >= e or j < 5: continue
        pw = a[j, 1]; mv = (pw - op) / atr; hi = a[:j, 2].max(); lo = a[:j, 3].min(); s = 1 if mv >= 0 else -1; rest = a[j:e]
        k = 'strong up' if mv >= 0.30 else 'up' if mv >= 0.10 else 'flat' if mv > -0.10 else 'down' if mv > -0.30 else 'strong down'
        if k == 'flat': s = 1
        cont = s * (cl - pw) / atr
        back = bool((rest[:, 3].min() <= op) if pw > op else (rest[:, 2].max() >= op)) if k != 'flat' else False
        held = bool(s * (cl - op) > 0)
        newx = bool(rest[:, 2].max() > hi or rest[:, 3].min() < lo) if k == 'flat' else bool((rest[:, 2].max() > hi) if s > 0 else (rest[:, 3].min() < lo))
        rows.append((d, W, k, cont, back, held, newx, abs(pw - op) >= 0.5 * (hi - lo), (gap * s) > 0))
D = pd.DataFrame(rows, columns=['d', 'W', 'k', 'cont', 'back', 'held', 'newx', 'straight', 'withgap'])
PERS = (('2010-19', 20100701, 20191231), ('2020-26', 20200101, 20261231))
def cell(x):
    n = len(x)
    if n < 20: return f'{n:4d}   —', None, n
    p = float((x.cont > 0).mean()); se = math.sqrt(0.25 / n)
    return f'{n:4d} {100*p:3.0f}% {x.cont.mean():+.2f} {100*x.back.mean():3.0f}% {100*x.held.mean():3.0f}% {100*x.newx.mean():3.0f}%', (p - 0.5) / se, n
def line(name, sub):
    out = []; zs = []
    for _, lo, hi in PERS:
        txt, z, n = cell(sub[(sub.d >= lo) & (sub.d <= hi)]); out.append(txt); zs.append((z, n))
    mark = all(z is not None and n >= 100 and abs(z) >= 2 for z, n in zs) and (zs[0][0] > 0) == (zs[1][0] > 0)
    say(f"{name:<34} | {out[0]:<30} | {out[1]:<30} |{' MARKED ' + ('continues' if zs[0][0] > 0 else 'reverses') if mark else ''}")
    return mark
say('WHAT THE FIRST HOURS SAY ABOUT THE REST OF THE DAY (NQ, NY session 2010-07 → 2026-11; move of the first W minutes in ATR; a measurement)')
say('columns per period: days · CONT % (closes further in the first move\'s direction) · MORE (mean further move, ATR) · BACK % (trades back to the open) · HELD % (same side of the open at 15:55) · NEWX % (beyond the window\'s extreme)')
NM = 0
for W in (30, 60, 90, 120):
    say(); say(f'first {W} minutes                    | 2010-19                        | 2020-26                        |')
    for k in ('strong up', 'up', 'flat', 'down', 'strong down'): NM += line(f'  {k}', D[(D.W == W) & (D.k == k)])
for W in (60, 120):
    say(); say(f'first {W} minutes, by shape and gap  | 2010-19                        | 2020-26                        |')
    for k in ('strong up', 'up', 'down', 'strong down'):
        for nm, m in (('straight', D.straight), ('choppy', ~D.straight), ('with the gap', D.withgap), ('against the gap', ~D.withgap)): NM += line(f'  {k}, {nm}', D[(D.W == W) & (D.k == k) & m])
say(); say(f'VERDICT: MEASUREMENT — {NM} cell(s) marked (CONT % ≥ 2 standard errors from 50 % the same way in both periods, ≥ 100 days each); a marked cell is a question for a trade test, not a result')
open(OUT, 'w').write('\n'.join(L) + '\n')
