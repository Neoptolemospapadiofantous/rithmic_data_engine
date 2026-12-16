#!/usr/bin/env python3
"""session_open_path.py — research/preregistered/2026-12-16_session_open_path.md. Read-only research. → out/session_open_path.txt
The 10:00 path-agree trade at other session opens (Asia, Tokyo, London, pre-market, afternoon), 10 / 20 point 1:1 bracket. NQ ticks 2023-03 → 2026-03."""
import glob, math, os, zoneinfo
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; OUT = f'{ROOT}/research/programs/out/session_open_path.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
src = open(f'{PR}/or30_box_break_pts.py').read(); B = {'__file__': f'{PR}/or30_box_break_pts.py', '__name__': 'backtest'}
exec(compile(src[:src.index('NY = zoneinfo')], 'or30_box_break_pts.py', 'exec'), B); TICK, COST, GAP = B['TICK'], B['COST'], B['GAP']
H = 3600
WIN = (('ASIA', 18 * H, 20 * H + 1800, 'rth'), ('TOKYO', 20 * H, 22 * H + 1800, 'globex'), ('LONDON', 3 * H, 5 * H + 1800, 'globex'),
       ('PRE', 8 * H + 1800, 9 * H + 1740, 'globex'), ('PM', 14 * H, 15 * H + 3300, 'open'), ('NY', 9 * H + 1800, 12 * H, 'gap'))
SIDES = ('PATH', 'AGREE'); THR = (0.55, 0.25); TS = (10, 20)
RES = {(w[0], sd, th, T): [] for w in WIN for sd in SIDES for th in THR for T in TS}
BASE = {(w[0], k, T): [] for w in WIN for k in ('with', 'against') for T in TS}; RNG = {w[0]: [] for w in WIN}
def bracket(p, g, ent, T):
    r = g * (p - ent)
    if not len(r): return None
    a = r >= T + TICK; z = r <= -T; ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
    return (r[-1] if ka == kz == 10**12 else (T if ka < kz else r[kz])) - COST
NY = zoneinfo.ZoneInfo('America/New_York'); seen = set(); ce = np.zeros(0, np.int64); cp = np.zeros(0)
files = sorted(glob.glob(f'{DB}/all_ticks/*.csv.zst'))
for fi, fn in enumerate(files):
    z = pd.read_csv(fn, header=None, names=list('abcde'), usecols=['a', 'b', 'c'], dtype={'a': 'category'}); z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    et = ((t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)).to_numpy(np.int64); px = z.c.to_numpy(float); del z, t
    o = np.argsort(et, kind='stable'); et, px = np.concatenate([ce, et[o]]), np.concatenate([cp, px[o]])
    last_full = et[-1] // 86400 - (0 if fi == len(files) - 1 else 1)          # the file's last day is finished by the next file
    for dd in range(int(et[0] // 86400) + 4 if fi else int(et[0] // 86400), int(last_full) + 1):
        d0 = dd * 86400; x = pd.Timestamp(d0, unit='s'); d = x.year * 10000 + x.month * 100 + x.day
        for nm, ws, fl, anc in WIN:
            if (nm, dd) in seen: continue
            W = d0 + ws; i0 = int(np.searchsorted(et, W)); i1 = int(np.searchsorted(et, W + 1800)); i2 = int(np.searchsorted(et, d0 + fl))
            if i1 - i0 < 300 or i2 - i1 < 300 or et[i0] - W > 120: continue
            seen.add((nm, dd)); h = px[i0:i1].max() - px[i0:i1].min()
            if h < 1: continue
            RNG[nm].append(h); path = (px[i1 - 1] - px[i0]) / h; g = 1 if path > 0 else -1
            if path == 0: continue
            if anc == 'gap': a = GAP.get(dd, 0)
            elif anc == 'open':
                j = int(np.searchsorted(et, d0 + 34200)); a = np.sign(px[i0] - px[j]) if et[j] - (d0 + 34200) < 120 else 0
            elif anc == 'globex':
                S = (W - 64800) // 86400 * 86400 + 64800; j = int(np.searchsorted(et, S)); a = np.sign(px[i0] - px[j]) if j < i0 and et[j] - S < 600 else 0
            else:
                a = 0
                for k in range(0, 4):
                    O = d0 - k * 86400 + 34200; j = int(np.searchsorted(et, O))
                    if j < i0 and et[j] - O < 120 and i0 > 0: a = np.sign(px[i0 - 1] - px[j]); break
            seg = px[i1 + 1:i2]
            for T in TS:
                pts = bracket(seg, g, px[i1] + g * TICK, T)
                if pts is None: continue
                BASE[(nm, 'with', T)].append((d, pts)); q = bracket(seg, -g, px[i1] - g * TICK, T); BASE[(nm, 'against', T)].append((d, q))
                for th in THR:
                    if abs(path) < th: continue
                    RES[(nm, 'PATH', th, T)].append((d, pts))
                    if a == g: RES[(nm, 'AGREE', th, T)].append((d, pts))
    k = et >= (et[-1] // 86400 - 5) * 86400; ce, cp = et[k], px[k]
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331)); YRS = 37 / 12
def line(r):
    d = np.array([a for a, _ in r]); x = np.array([b for _, b in r]); m = [float(x[(d >= a) & (d <= b)].mean()) if ((d >= a) & (d <= b)).any() else float('nan') for a, b in PP]
    t = float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if len(x) > 2 else 0.0; g = x[x > 0].sum(); l = -x[x < 0].sum(); run = cur = 0
    for q in x: cur = cur + 1 if q <= 0 else 0; run = max(run, cur)
    return len(x), len(x) / YRS, 100 * (x > 0).mean(), float(x.mean()), m, x.sum() / YRS, t, g / l if l > 0 else float('nan'), run
say(__doc__.strip().splitlines()[0]); say(f'points after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03 · per year = ÷ {YRS:.2f}'); npass = 0
for nm, ws, fl, anc in WIN:
    say(); say(f'== {nm}  first half hour from {ws // H:02d}:{ws % H // 60:02d}, flat {fl // H:02d}:{fl % H // 60:02d} · windows {len(RNG[nm])} · median half-hour range {np.median(RNG[nm]) if RNG[nm] else float("nan"):.1f} pts' + ('   [reference, not judged]' if nm == 'NY' else ''))
    say('side   thr  bracket |    n  /yr  win | pts/trade      A      B      C | pts/yr     t    PF | worst run | verdict')
    for sd in SIDES:
        for th in THR:
            for T in TS:
                r = RES[(nm, sd, th, T)]
                if len(r) < 10: say(f'{sd:6s} {th:.2f} {T:2d} / {T:2d} | {len(r):4d}  too few'); continue
                n, yr, win, mean, m, py, t, pf, run = line(r); ok = nm != 'NY' and yr >= 40 and win >= 55 and min(m) > 0 and t >= 3.3; npass += bool(ok)
                say(f'{sd:6s} {th:.2f} {T:2d} / {T:2d} | {n:4d} {yr:4.0f} {win:3.0f} % | {mean:+8.2f}  {m[0]:+6.2f} {m[1]:+6.2f} {m[2]:+6.2f} | {py:+6.0f} {t:+5.2f} {pf:5.2f} | {run:6d}    | ' + ('reference' if nm == 'NY' else 'PASS' if ok else 'FAIL'))
    for k in ('with', 'against'):
        for T in TS:
            n, yr, win, mean, m, py, t, pf, run = line(BASE[(nm, k, T)])
            say(f'  every window, {k:7s} the half hour, {T:2d} / {T:2d}: {n} trades · win {win:.0f} % · {mean:+.2f} pts ({m[0]:+.2f} / {m[1]:+.2f} / {m[2]:+.2f}) · t {t:+.2f}')
say(); say('Limits: 37 months, one market; a 10-point bracket is a larger share of an overnight half hour than of the NY one; 40 cells.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 40 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
