#!/usr/bin/env python3
"""leg_poc_path_days.py — research/preregistered/2026-12-16_leg_poc_path_days.md. Read-only research. → out/leg_poc_path_days.txt
On 10:00 path-agree days, gap side only: the retrace into the POC of the first structure leg as the entry, against the market entry at 10:00. NQ ticks 2023-03 → 2026-03."""
import glob, math, os, zoneinfo
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; OUT = f'{ROOT}/research/programs/out/leg_poc_path_days.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
src = open(f'{PR}/or30_box_break_pts.py').read(); B = {'__file__': f'{PR}/or30_box_break_pts.py', '__name__': 'backtest'}
exec(compile(src[:src.index('NY = zoneinfo')], 'or30_box_break_pts.py', 'exec'), B)
TICK, COST, TS, GAP, exit_pts = B['TICK'], B['COST'], B['TS'], B['GAP'], B['exit_pts']; rng = np.random.default_rng(20261216)
KINDS = ('POC', 'MID', 'RANDOM'); PTS = {(k, T): [] for k in KINDS + ('MARKET',) for T in TS}; RR = {k: [] for k in KINDS}
def fills(q, sz, sec):
    """leg_poc_retest.run on 1-minute bars, bearish logic on q; setups confirmed from 10:00; returns {kind: (fill index, E, stop, L)} = first fill of the day"""
    b = (sec - 34200) // 60; ub, first = np.unique(b, return_index=True); n = len(ub); best = {}
    if n < 8: return best
    ends = np.append(first[1:], len(q)); hi = np.maximum.reduceat(q, first); lo = np.minimum.reduceat(q, first); ev = []
    for j in range(2, n - 2):
        if j + 3 > n - 1: break
        c = int(first[j + 3])
        if hi[j] > hi[j - 2:j].max() and hi[j] >= hi[j + 1:j + 3].max(): ev.append((c, 0, j))
        if lo[j] < lo[j - 2:j].min() and lo[j] <= lo[j + 1:j + 3].min(): ev.append((c, 1, j))
    ev.sort(); highs = []; lows = []; e_end = int(np.searchsorted(sec, 41400)); i10 = int(np.searchsorted(sec, 36000))
    for c, typ, j in ev:
        if typ == 0: highs.append(j); continue
        prev = lows[-1] if lows else None; lows.append(j)
        if prev is None or not lo[j] < lo[prev]: continue
        hs = [h for h in highs if prev < h < j]
        if not hs: continue
        h1 = hs[-1]; before = [h for h in highs if h < h1]
        if not before or not hi[h1] < hi[before[-1]]: continue
        H, L = hi[h1], lo[j]
        if H - L < 10 or c >= e_end or c < i10: continue
        a, z = int(first[h1]), int(ends[j]); bins = np.floor(q[a:z] - L).astype(np.int64); bins[bins < 0] = 0
        vol = np.bincount(bins, weights=sz[a:z]); poc = round((L + int(vol.argmax()) + 0.5) * 4) / 4
        stop = H + TICK; cur = q[c]; rest = q[c:e_end]; void = rest <= L - TICK; kv = int(void.argmax()) if void.any() else 10**12
        for kind, E in (('POC', poc), ('MID', round((H + L) / 2 * 4) / 4), ('RANDOM', round((L + (0.1 + 0.8 * rng.random()) * (H - L)) * 4) / 4)):
            if E < cur + TICK or stop - E < 2: continue
            f = rest >= E + TICK
            if not f.any(): continue
            kf = int(f.argmax())
            if kf > kv: continue
            if kind not in best or c + kf < best[kind][0]: best[kind] = (c + kf, E, stop, L)
    return best
NY = zoneinfo.ZoneInfo('America/New_York'); agree = 0; seen = set()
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
        seen.add(dd); bh, bl = p[:i10].max(), p[:i10].min(); h = bh - bl; mv = p[i10 - 1] - p[0]
        if h < 1 or abs(mv) / h < 0.55 or (1 if mv > 0 else -1) != g: continue
        agree += 1; x = pd.Timestamp(int(dd) * 86400, unit='s'); d = x.year * 10000 + x.month * 100 + x.day
        for T in TS: PTS[('MARKET', T)].append((d, exit_pts(p[i10 + 1:], g, p[i10] + g * TICK, T)))
        q = -g * p                                                    # gap up → mirrored series, so the bearish logic finds the up leg
        for kind, (i, E, stop, L) in fills(q, v, s).items():
            ent = -g * E
            for T in TS: PTS[(kind, T)].append((d, exit_pts(p[i + 1:], g, ent, T)))
            r = q[i + 1:]; risk = stop - E; a = r <= L - TICK; zz = r >= stop
            ka = int(a.argmax()) if a.any() else 10**12; kz = int(zz.argmax()) if zz.any() else 10**12
            pts = (E - (r[-1] if len(r) else E)) if ka == kz == 10**12 else ((E - L) if ka < kz else (E - r[kz]))
            RR[kind].append((d, (pts - COST) / risk, risk))
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331))
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
def per(k):
    r = PTS[k]; d = np.array([v[0] for v in r]); x = np.array([v[1] for v in r]); return x, [x[(d >= a) & (d <= b)] for a, b in PP]
say(__doc__.strip().splitlines()[0]); say(f'path-agree days: {agree} · points per trade after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03')
say(); say('entry    bracket |   n |      A       B       C     all  win    PF     t | n per period | verdict'); npass = 0
for T in TS:
    for kind in ('POC', 'MID', 'RANDOM', 'MARKET'):
        x, p = per((kind, T)); m = [float(v.mean()) if len(v) else float('nan') for v in p]; t = float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))
        ok = False
        if kind == 'POC':
            mk = per(('MARKET', T))[1]; md = per(('MID', T))[1]
            ok = min(len(v) for v in p) >= 20 and min(m) > 0 and t >= 3.0 and all(m[i] > mk[i].mean() and m[i] > md[i].mean() for i in range(3)); npass += bool(ok)
        say(f'{kind:7s} {T:2d} / {T:2d}  | {len(x):3d} | {m[0]:+6.2f}  {m[1]:+6.2f}  {m[2]:+6.2f}  {x.mean():+6.2f}  {100*(x>0).mean():3.0f} % {pf(x):5.2f} {t:+5.2f} | {len(p[0]):3d} {len(p[1]):3d} {len(p[2]):3d}  | '
            + (('PASS' if ok else 'FAIL') if kind == 'POC' else 'control'))
    say()
say('The video\'s own stop (beyond the swing) and target (the leg extreme), R after cost — printed, not judged:')
for kind in KINDS:
    r = np.array([v[1] for v in RR[kind]]); rk = np.array([v[2] for v in RR[kind]])
    say(f'  {kind:7s} | {len(r):3d} trades · mean {r.mean():+.3f} R · win {100*(r>0).mean():.0f} % · PF {pf(r):.2f} · median stop {np.median(rk):.1f} pt')
say(); say('Limits: about 170 days; the swing rule and the 1-point bins are ours; the same years were already seen on bars.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 4 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
