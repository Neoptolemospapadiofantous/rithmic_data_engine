#!/usr/bin/env python3
"""flag_be_levels.py — research/preregistered/2026-11-19_flag_be_levels.md. Read-only. → out/flag_be_levels.txt
Breakeven / profit-lock stops at several trigger levels on the CURRENT flag rule (arm F, target 2x the pole), re-simulated
on 1-minute bars from the replay's own trade list. Usage: python3 flag_be_levels.py <scratch dir with flags_filled.csv> [parity]"""
import sys, numpy as np, pandas as pd
SC = sys.argv[1]; OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out'
B = pd.read_csv('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute
B = B[(B.m >= 570) & (B.m < 960)]; DAY = {d: g[['m', 'o', 'h', 'l', 'c']].values for d, g in B.groupby('d')}
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F = pd.read_csv(f'{SC}/flags_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1)
COST = 0.25; SLIP = 0.5          # $5 a contract; a moved stop is a stop order → 0.5 pt slippage (as flag_trail_variants)
def sim(r, be_at=None, lock=0.0, eod=955, same_bar=True):
    """be_at: once price has gone be_at × R in favour, the stop moves to entry + lock × R. Returns (gross pts, reason)."""
    g = DAY.get(r.date)
    if g is None: return None
    d = 1 if r.side == 'LONG' else -1; e, st, tg = r.entry, r.stop, r.tgt; R = abs(e - st); m0 = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]); moved = False
    for m, o, h, l, c in g:
        if m < m0 or (m == m0 and not same_bar): continue
        if m >= eod: return d * (o - e), 'eod'
        adv = (l <= st) if d > 0 else (h >= st)
        if adv: return (d * (st - e) - (SLIP if moved else 0.0)), ('be' if moved else 'stop')
        if (h >= tg) if d > 0 else (l <= tg): return d * (tg - e), 'target'
        if be_at is not None and not moved and ((h - e) if d > 0 else (e - l)) >= be_at * R: st = e + d * lock * R; moved = True
    return d * (g[-1][4] - e), 'eod'
if len(sys.argv) > 2:                                   # parity of the base re-simulation against the replay's own results
    for eod in (955, 954, 959):
        for sb in (True, False):
            x = [sim(r, eod=eod, same_bar=sb) for r in F.itertuples()]; ok = [(a is not None and a[1] == r.reason, a is not None and abs(a[0] - r.pts) < 0.26) for a, r in zip(x, F.itertuples())]
            print(f'eod {eod} same-bar {sb}: reason match {100*np.mean([o[0] for o in ok]):.1f} % · points match {100*np.mean([o[1] for o in ok]):.1f} % · sum pts {sum(a[0] for a in x if a):+.0f} vs list {F.pts.sum():+.0f}')
    sys.exit()
EOD, SB = int(open(f'{OUT}/flag_be_levels.conv').read().split()[0]), open(f'{OUT}/flag_be_levels.conv').read().split()[1] == 'True'
P = lambda d: 0 if d < 20200101 else 1 if d < 20250101 else 2
CELLS = [('BASE wick stop + target', None, 0), ('breakeven at +1 R', 1, 0), ('breakeven at +2 R', 2, 0), ('breakeven at +3 R', 3, 0), ('breakeven at +5 R', 5, 0),
         ('lock +1 R at +3 R', 3, 1), ('lock +2 R at +5 R', 5, 2)]
L = [__doc__.strip().splitlines()[0], f'{len(F)} flags 2010-07 → {F.date.max()} · net of $5 a contract · R = the flag\'s own stop · periods 2010-19 | 2020-24 | 2025-26', '']
base = None
for name, k, lock in CELLS:
    rows = []
    for r in F.itertuples():
        a = sim(r, k, lock, EOD, SB)
        if a: rows.append((r.date, (a[0] - COST) / abs(r.entry - r.stop), a[1]))
    x = pd.DataFrame(rows, columns=['d', 'R', 'why']); x['p'] = x.d.map(P); per = x.groupby('p').R.mean(); day = x.groupby('d').R.sum()
    if base is None: base = (per, day)
    diff = (day - base[1]).dropna(); tt = diff.mean() / (diff.std(ddof=1) / np.sqrt(len(diff))) if diff.std() > 0 else 0.0
    ok = k is not None and all(per[i] >= base[0][i] for i in range(3))
    L.append(f'{name:26s} R/flag {per[0]:+.3f} | {per[1]:+.3f} | {per[2]:+.3f} · win {100*(x.R>0).mean():4.1f} % · scratch (≈0) {100*(x.why=="be").mean():4.1f} % · full loss {100*(x.why=="stop").mean():4.1f} % · R a year {x.R.sum()/16.35:+6.1f} · worst losing run {max(len(s) for s in "".join("L" if v <= 0 else "W" for v in x.R).split("W"))} flags · per-day t vs base {tt:+.2f}' + ('' if k is None else ('   PASS' if ok else '   fail')))
open(f'{OUT}/flag_be_levels.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
