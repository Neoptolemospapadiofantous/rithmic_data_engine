#!/usr/bin/env python3
"""m10_frequency_ladder.py — research/preregistered/2026-12-16_m10_frequency_ladder.md. Read-only research. → out/m10_frequency_ladder.txt
The 10–20 point gap-side trade from 10:00: looser day filters, more entries a day, and the session POC as a filter. NQ ticks 2023-03 → 2026-03."""
import glob, math, os, zoneinfo
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; OUT = f'{ROOT}/research/programs/out/m10_frequency_ladder.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
src = open(f'{PR}/or30_box_break_pts.py').read(); B = {'__file__': f'{PR}/or30_box_break_pts.py', '__name__': 'backtest'}
exec(compile(src[:src.index('NY = zoneinfo')], 'or30_box_break_pts.py', 'exec'), B); TICK, COST, GAP = B['TICK'], B['COST'], B['GAP']
FILT = (('path ≥ 0.55', 0.55), ('path ≥ 0.40', 0.40), ('path ≥ 0.25', 0.25), ('path ≥ 0', 0.0), ('every gap day', -9.0))
SCHED = ('ONE', 'CLOCK', 'CHAIN'); VP = ('none', 'POC'); TS = (10, 20)
RES = {(f, sc, vp, T): [] for f, _ in FILT for sc in SCHED for vp in VP for T in TS}                 # rows (day, points)
def trade(p, i, g, T, memo):
    """market at index i; returns (points after cost, exit index)"""
    if (i, T) in memo: return memo[(i, T)]
    ent = p[i] + g * TICK; r = g * (p[i + 1:] - ent); a = r >= T + TICK; z = r <= -T
    ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
    if not len(r): out = (-COST, i)
    elif ka == kz == 10**12: out = (r[-1] - COST, len(p) - 1)
    elif ka < kz: out = (T - COST, i + 1 + ka)
    else: out = (r[kz] - COST, i + 1 + kz)
    memo[(i, T)] = out; return out
def poc_ok(p, v, i, g, memo):
    if ('poc', i) not in memo:
        lo = math.floor(p[:i].min()); w = np.bincount(np.floor(p[:i] - lo).astype(np.int64), weights=v[:i]); memo[('poc', i)] = lo + int(w.argmax()) + 0.5
    return g * (p[i] - memo[('poc', i)]) >= 0
NY = zoneinfo.ZoneInfo('America/New_York'); used = 0; seen = set(); CLK = (36000, 37800, 39600, 41400)
for fn in sorted(glob.glob(f'{DB}/all_ticks/*.csv.zst')):
    z = pd.read_csv(fn, header=None, names=list('abcde'), usecols=['a', 'b', 'c', 'd'], dtype={'a': 'category'}); z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    et = ((t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)).to_numpy(np.int64); px = z.c.to_numpy(float); sz = z.d.to_numpy(float)
    k = (et % 86400 >= 34200) & (et % 86400 < 43200); et, px, sz = et[k], px[k], sz[k]; day = et // 86400; sec = et % 86400
    for dd in np.unique(day):
        g = GAP.get(int(dd))
        if not g or dd in seen: continue
        m = day == dd; p, s, v = px[m], sec[m], sz[m]; i10 = int(np.searchsorted(s, 36000))
        if i10 < 2000 or len(p) - i10 < 2000 or s[0] > 34260: continue
        seen.add(dd); used += 1; h = p[:i10].max() - p[:i10].min()
        if h < 1: continue
        path = g * (p[i10 - 1] - p[0]) / h; x = pd.Timestamp(int(dd) * 86400, unit='s'); d = x.year * 10000 + x.month * 100 + x.day
        memo = {}; clk = [int(np.searchsorted(s, c)) for c in CLK]; last = int(np.searchsorted(s, 41400, side='right'))
        for T in TS:
            for vp in VP:
                rows = {}
                ok = lambda i: i < len(p) - 1 and (vp == 'none' or poc_ok(p, v, i, g, memo))
                rows['ONE'] = [trade(p, i10, g, T, memo)[0]] if ok(i10) else []
                r = []; free = -1
                for i in clk:
                    if i <= free or not ok(i): continue
                    pts, free = trade(p, i, g, T, memo); r.append(pts)
                rows['CLOCK'] = r; r = []; i = i10
                while len(r) < 4 and i < last and ok(i):
                    pts, e = trade(p, i, g, T, memo); r.append(pts); i = e + 1
                rows['CHAIN'] = r
                for fname, thr in FILT:
                    if path < thr: continue
                    for sc in SCHED:
                        for pts in rows[sc]: RES[(fname, sc, vp, T)].append((d, pts))
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331)); YRS = 37 / 12
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
say(__doc__.strip().splitlines()[0]); say(f'mornings with ticks and a gap: {used} · points after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03 · t on daily sums · per year = ÷ {YRS:.2f}')
npass = 0; best = []
for T in TS:
    say(); say(f'== bracket {T} / {T} points')
    say('day filter     sched  profile |     n  /yr  win | pts/trade      A      B      C | pts/yr  daily t | worst run  max DD | verdict')
    for fname, _ in FILT:
        for sc in SCHED:
            for vp in VP:
                r = RES[(fname, sc, vp, T)]; d = np.array([a for a, _ in r]); x = np.array([b for _, b in r])
                per = [x[(d >= a) & (d <= b)] for a, b in PP]; m = [float(q.mean()) if len(q) else float('nan') for q in per]
                ds = pd.Series(x).groupby(d).sum().to_numpy(); t = float(ds.mean() / (ds.std(ddof=1) / math.sqrt(len(ds))))
                run = cur = 0
                for q in x: cur = cur + 1 if q <= 0 else 0; run = max(run, cur)
                eq = np.cumsum(x); dd_ = float((np.maximum.accumulate(eq) - eq).max()); yr = len(x) / YRS
                ok = yr >= 100 and min(m) > 0 and t >= 3.5; npass += bool(ok); best.append((x.sum() / YRS, fname, sc, vp, T, yr, 100 * (x > 0).mean(), x.mean(), t, ok))
                say(f'{fname:14s} {sc:5s}  {vp:5s}  | {len(x):5d} {yr:4.0f} {100*(x>0).mean():3.0f} % | {x.mean():+8.2f}  {m[0]:+6.2f} {m[1]:+6.2f} {m[2]:+6.2f} | {x.sum()/YRS:+6.0f}  {t:+6.2f} | {run:6d}    {dd_:6.0f} | {"PASS" if ok else "FAIL"}')
say(); say('Top 8 cells by points a year:')
for b in sorted(best, reverse=True)[:8]: say(f'  {b[0]:+6.0f} pts/yr · {b[1]}, {b[2]}, profile {b[3]}, {b[4]} / {b[4]} · {b[5]:.0f} trades/yr · {b[6]:.0f} % wins · {b[7]:+.2f} pts/trade · t {b[8]:+.2f} · {"PASS" if b[9] else "FAIL"}')
say(); say('Limits: 37 months, NY morning, one market; the base cell (path ≥ 0.55, ONE, no profile) was already seen; 60 cells.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 60 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
