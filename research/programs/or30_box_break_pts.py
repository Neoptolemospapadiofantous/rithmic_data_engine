#!/usr/bin/env python3
"""or30_box_break_pts.py — research/preregistered/2026-12-16_or30_box_break_pts.md. Read-only research. → out/or30_box_break_pts.txt
Gap-side breakout of the 09:30–10:00 box on 10:00 path-agree days with a fixed 10 / 20 / 30 / 40 point 1:1 bracket, NQ ticks 2023-03 → 2026-03."""
import glob, math, os, zoneinfo
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; OUT = f'{ROOT}/research/programs/out/or30_box_break_pts.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
A = np.loadtxt(f'{DB}/edge_lab_live/cache/NQ.csv', delimiter=',', usecols=(0, 1, 4)); A = A[A[:, 0] >= 1672531200]
EP = A[:, 0].astype(np.int64); TOD = EP % 86400; DAY = EP // 86400; GAP = {}; pc = None
for dd in np.unique(DAY):
    m = DAY == dd; t = TOD[m]; r = (t >= 34200) & (t < 57600)
    if r.sum() < 350: continue
    o = A[m][r][0, 1]; c = A[m][r][-1, 2]
    if pc is not None and t[r][0] == 34200: GAP[int(dd)] = 1 if o > pc else (-1 if o < pc else 0)
    pc = c
TICK = 0.25; COST = 0.25; TS = (10, 20, 30, 40); RES = {(k, T): [] for k in ('BREAK', 'MARKET') for T in TS}
def exit_pts(px, side, ent, T):
    """px = prints after the entry up to 12:00"""
    if not len(px): return -COST
    a = side * (px - ent) >= T + TICK; z = side * (px - ent) <= -T
    ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
    if ka == kz == 10**12: return side * (px[-1] - ent) - COST
    return (T if ka < kz else side * (px[kz] - ent)) - COST
NY = zoneinfo.ZoneInfo('America/New_York'); used = agree = 0; seen = set(); hs = []
for f in sorted(glob.glob(f'{DB}/all_ticks/*.csv.zst')):
    z = pd.read_csv(f, header=None, names=list('abcde'), usecols=['a', 'b', 'c'], dtype={'a': 'category'}); z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    et = ((t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)).to_numpy(np.int64); px = z.c.to_numpy(float)
    k = (et % 86400 >= 34200) & (et % 86400 < 43200); et, px = et[k], px[k]; day = et // 86400; sec = et % 86400
    for dd in np.unique(day):
        g = GAP.get(int(dd))
        if not g or dd in seen: continue
        m = day == dd; p, s = px[m], sec[m]; i10 = int(np.searchsorted(s, 36000))
        if i10 < 2000 or len(p) - i10 < 2000 or s[0] > 34260: continue
        seen.add(dd); used += 1; bh, bl = p[:i10].max(), p[:i10].min(); h = bh - bl; mv = p[i10 - 1] - p[0]
        if h < 1 or abs(mv) / h < 0.55 or (1 if mv > 0 else -1) != g: continue
        agree += 1; hs.append(h); d = pd.Timestamp(int(dd) * 86400, unit='s'); d = d.year * 10000 + d.month * 100 + d.day
        q, qs = p[i10:], s[i10:]; lvl = bh + TICK if g == 1 else bl - TICK
        hit = np.flatnonzero((g * (q - lvl) >= 0) & (qs <= 41400))
        for T in TS:
            if len(hit): j = int(hit[0]); RES[('BREAK', T)].append((d, exit_pts(q[j + 1:], g, q[j], T)))
            RES[('MARKET', T)].append((d, exit_pts(q[1:], g, q[0] + g * TICK, T)))
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331))
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
say(__doc__.strip().splitlines()[0])
say(f'days with ticks: {used} · path-agree days: {agree} · median box height on them {np.median(hs):.0f} pt · points per trade after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03')
say(); say('cell             |   n |      A       B       C     all  win    PF     t | n per period | verdict'); npass = 0
for k in ('BREAK', 'MARKET'):
    for T in TS:
        r = RES[(k, T)]; d = np.array([v[0] for v in r]); x = np.array([v[1] for v in r]); per = [x[(d >= a) & (d <= b)] for a, b in PP]
        mk = RES[('MARKET', T)]; md = np.array([v[0] for v in mk]); mx = np.array([v[1] for v in mk]); mper = [mx[(md >= a) & (md <= b)].mean() for a, b in PP]
        t = float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))); m = [float(v.mean()) for v in per]
        ok = k == 'BREAK' and min(len(v) for v in per) >= 20 and min(m) > 0 and t >= 3.0 and all(m[i] > mper[i] for i in range(3)); npass += bool(ok)
        say(f'{k:6s} {T:2d} / {T:2d}   | {len(x):3d} | {m[0]:+6.2f}  {m[1]:+6.2f}  {m[2]:+6.2f}  {x.mean():+6.2f}  {100*(x>0).mean():3.0f} % {pf(x):5.2f} {t:+5.2f} | {len(per[0]):3d} {len(per[1]):3d} {len(per[2]):3d}  | '
            + (('PASS' if ok else 'FAIL') if k == 'BREAK' else 'control'))
say(); say('Limits: 37 months and few days; the same years were already seen on bars; MARKET pays one tick of slippage, BREAK fills at its print.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 4 breakout cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
