#!/usr/bin/env python3
"""flag_room_zones.py — 2026-11-10, research/preregistered/2026-11-10_flag_room_zones.md. Read-only. Output out/flag_room_zones.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute; B['wd'] = dt.dt.weekday
R_ = B[(B.m >= 570) & (B.m < 960) & (B.wd < 5)]; days = {k: g for k, g in R_.groupby('d') if len(g) >= 350}; dl = sorted(days)
F = pd.read_csv(f'{OUT}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
rows = []
pos = {d: i for i, d in enumerate(dl)}
for r in F.itertuples():
    if r.date not in pos or pos[r.date] == 0: continue
    g = days[r.date]; pg = days[dl[pos[r.date] - 1]]; em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]); dr = 1 if r.side == 'LONG' else -1
    # overnight: bars after the prior RTH day's 18:00 up to 09:29 today
    t0 = pg.t.iloc[-1]; t1 = g.t.iloc[0]; on = B[(B.t > t0) & (B.t < t1) & ((B.m >= 1080) | (B.m < 570))]
    before = g[g.m < em]
    lv = [pg.h.max(), pg.l.min(), pg.c.iloc[-1], g.o.iloc[0]]
    if len(on): lv += [on.h.max(), on.l.min()]
    if em >= 585: orr = g[g.m < 585]; lv += [orr.h.max(), orr.l.min()]
    if len(before): lv += [before.h.max(), before.l.min()]
    if len(before): vv = np.maximum(before.v.values, 1); lv.append(float(((before.h + before.l + before.c).values / 3 * vv).sum() / vv.sum()))
    R = abs(r.entry - r.stop)
    if R <= 0: continue
    k = np.floor(r.entry / 100) * 100; lv += [k, k + 100, k - 100, k + 200, k - 200]
    ahead = [(x - r.entry) * dr for x in lv if (x - r.entry) * dr > 0]
    room = min(ahead) / R if ahead else np.inf; tgtR = abs(r.tgt - r.entry) / R
    rows.append((r.date, (r.pts - 0.25) / R, room, tgtR))
X = pd.DataFrame(rows, columns=['d', 'R', 'room', 'tgtR'])
RULES = {'Z1 blocked (level < 1R)': X.room < 1, 'Z2 short room (level before target)': X.room < X.tgtR, 'Z3 at a zone (< 0.25R)': X.room < 0.25,
         'Z4 not clear (any level before target) = Z2': X.room < X.tgtR}
P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
L = [__doc__.strip().splitlines()[0], f'{len(X)} trades; net R per trade (0.25 pt cost); median room {X.room.replace(np.inf, np.nan).median():.2f} R, target median {X.tgtR.median():.2f} R, '
     f'no level ahead at all {100 * np.isinf(X.room).mean():.0f} %', '']
for name, skip in list(RULES.items())[:3]:
    ok = True; parts = []
    for p, (lo, hi) in P.items():
        s = (X.d >= lo) & (X.d <= hi); a = X[s]; sk = a[skip[s]]; kp = a[~skip[s]]
        parts.append(f'{p}: all {len(a)} {a.R.mean():+.3f} (tot {a.R.sum():+.0f}) | skipped {len(sk)} {sk.R.mean():+.3f} | kept {len(kp)} {kp.R.mean():+.3f} (tot {kp.R.sum():+.0f})')
        if p != '2025-26':
            ok &= sk.R.mean() < 0 and kp.R.mean() > a.R.mean()
        else: ok &= kp.R.mean() >= a.R.mean()
        if p == '2020-26': ok &= kp.R.sum() >= 0.9 * a.R.sum()
    L.append(f'{name}: {"PASS" if ok else "FAIL"}'); L += ['    ' + x for x in parts]
# description: R by room bucket
L.append(''); L.append('description — net R/trade by room to the nearest level ahead (2010-19 / 2020-26):')
for lo_, hi_ in ((0, 0.25), (0.25, 1), (1, 2), (2, 4), (4, np.inf)):
    b = (X.room >= lo_) & (X.room < hi_)
    L.append(f'  room {lo_:>4}–{hi_:<4} R: ' + ' / '.join(f'{X[b & (X.d >= lo) & (X.d <= hi)].R.mean():+.3f} (n {int((b & (X.d >= lo) & (X.d <= hi)).sum())})' for lo, hi in (P['2010-19'], P['2020-26'])))
open(f'{OUT}/flag_room_zones.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
