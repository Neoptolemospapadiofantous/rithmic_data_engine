#!/usr/bin/env python3
"""box_break_mbo.py — research/preregistered/2026-11-22_box_break_mbo.md. Read-only. → out/box_break_mbo.txt
Usage: box_break_mbo.py export <dir>     writes <dir>/events.csv (date,dir,bar_start_utc_us,edge,month) + <dir>/events_meta.csv
       box_break_mbo.py analyse <dir>    reads <dir>/feat_*.csv (box_break_mbo.cpp output per month) and prints the verdict"""
import sys, glob, numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; mode, SC = sys.argv[1], sys.argv[2]
if mode == 'export':
    B = pd.read_csv('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv', header=None, usecols=range(6), names=['t', 'o', 'h', 'l', 'c', 'v'])
    t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
    days = [(d, g[['m', 'h', 'l', 'c', 't', 'v']].values) for d, g in B.groupby('d') if len(g) >= 350]
    def ages(g, w):
        n = len(g); age = np.zeros(n, int); j = 0
        for i in range(n):
            while j < i and g[j:i + 1, 1].max() - g[j:i + 1, 2].min() > w: j += 1
            age[i] = i - j + 1
        return age
    rng = []; vhist = []; rows = []
    for d, g in days:
        A = np.mean(rng[-14:]) if len(rng) >= 14 else None; rng.append(g[:, 1].max() - g[:, 2].min()); vm = dict(zip(g[:, 0].astype(int), g[:, 5])); vh = vhist[-20:]; vhist.append(vm)
        if not A or not (20230301 <= d <= 20260318): continue
        a = ages(g, 0.20 * A)
        for i in range(1, len(g) - 30):
            if a[i - 1] >= 20 and a[i] < a[i - 1]:
                j0 = i - a[i - 1]; hi, lo = g[j0:i, 1].max(), g[j0:i, 2].min(); c = g[i, 3]
                if c > hi or c < lo:
                    s = 1 if c > hi else -1; ref = [x[int(g[i, 0])] for x in vh if int(g[i, 0]) in x]
                    us = int(pd.Timestamp(int(g[i, 4]), unit='s').tz_localize('America/New_York').tz_convert('UTC').value // 1000)
                    rows.append((d, s, us, hi if s > 0 else lo, f'{d//10000}-{d//100%100:02d}', s * (g[i + 30, 3] - c) / A, np.mean(ref) if len(ref) >= 10 else np.nan))
    E = pd.DataFrame(rows, columns=['d', 's', 'us', 'edge', 'month', 'fwd', 'refv'])
    E[['d', 's', 'us', 'edge', 'month']].to_csv(f'{SC}/events.csv', header=False, index=False); E.to_csv(f'{SC}/events_meta.csv', index=False)
    print(len(E), 'events', E.month.nunique(), 'months'); print(' '.join(sorted(E.month.unique())))
else:
    E = pd.read_csv(f'{SC}/events_meta.csv'); X = pd.concat([pd.read_csv(f, header=None, names=['d', 's', 'us', 'big', 'dirv', 'canc', 'fill', 'added', 'absv']) for f in sorted(glob.glob(f'{SC}/feat_*.csv'))])
    O = E.merge(X, on=['d', 's', 'us'], how='left'); O['g'] = O.d.map(lambda d: 0 if d < 20240101 else 1 if d < 20250101 else 2)
    O['M1'] = np.where(O.dirv > 0, O.big / O.dirv, np.nan); O['M2'] = np.where(O.canc + O.fill > 0, O.canc / (O.canc + O.fill), np.nan); O['M3'] = np.where(O.fill > 0, O.added / O.fill, np.nan); O['M4'] = O.absv / O.refv
    L = []
    def say(s=''): L.append(s); print(s, flush=True)
    say(__doc__.strip().splitlines()[0]); say(f'{len(O)} breaks of a 20+ box, 2023-03 → 2026-03 · with order-book features {int(O.dirv.notna().sum())} · groups 2023 | 2024 | 2025-26')
    say('next 30 minutes in the break\'s direction, ATR: top tercile − bottom tercile (n, t) · medians of the read per group'); V = {}
    for col, nm in (('M1', 'M1 large-lot share'), ('M2', 'M2 pulled share'), ('M3', 'M3 refill ratio'), ('M4', 'M4 absorption before')):
        out = []; med = []
        for gI in range(3):
            x = O[O.g == gI].dropna(subset=[col]); med.append(x[col].median())
            if len(x) < 90: out.append((np.nan, len(x), 0.0)); continue
            q1, q2 = x[col].quantile([1 / 3, 2 / 3]); hi_ = x[x[col] >= q2].fwd; lo_ = x[x[col] <= q1].fwd; se = np.sqrt(hi_.var(ddof=1) / len(hi_) + lo_.var(ddof=1) / len(lo_)); out.append((hi_.mean() - lo_.mean(), len(x), (hi_.mean() - lo_.mean()) / se))
        ok = all(abs(tt) >= 2 for _, _, tt in out) and len({np.sign(m) for m, _, _ in out}) == 1; V[nm] = 'PASS' if ok else 'FAIL'
        say(f'   {nm:24s} ' + ' | '.join(f'{m:+.4f} (n {n}, t {tt:+.1f})' for m, n, tt in out) + ' · median ' + ' | '.join(f'{v:.2f}' for v in med) + f'   → {V[nm]}')
    say(); say('VERDICT: ' + ' · '.join(f'{k} {v}' for k, v in V.items()) + ' → ' + ('PASS' if 'PASS' in V.values() else 'FAIL'))
    open(f'{ROOTP}/out/box_break_mbo.txt', 'w').write('\n'.join(L) + '\n')
