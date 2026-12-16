#!/usr/bin/env python3
"""leg_poc_retest.py — research/preregistered/2026-12-16_leg_poc_retest.md. Read-only research. → out/leg_poc_retest.txt
Lower high → lower low (mirror for longs), then a limit at the POC of that leg's own volume profile; NQ ticks 09:30–12:00, 2023-03 → 2026-03."""
import glob, math, os, zoneinfo
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; OUT = f'{ROOT}/research/programs/out/leg_poc_retest.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
TICK = 0.25; COST = 0.25; rng = np.random.default_rng(20261216)
RES = {(tf, k): [] for tf in (1, 5) for k in ('POC', 'MID', 'RANDOM')}          # rows (day, side, R to the leg low, R at 1 R)
def score(q, i0, E, stop, L):
    """short on the (possibly mirrored) price series q, filled at index i0 at E; returns (R leg-low target, R 1-R target)"""
    r = q[i0 + 1:]; risk = stop - E; out = []
    for tgt in (L, E - risk):
        a = r <= tgt - TICK; z = r >= stop
        ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
        if ka == kz == 10**12: pts = E - (r[-1] if len(r) else E)
        elif ka < kz: pts = E - tgt
        else: pts = E - r[kz]
        out.append((pts - COST) / risk)
    return out
def run(d, q, sz, sec, tf, side):
    """bearish logic on q (q = −price for longs)"""
    b = (sec - 34200) // (60 * tf); ub, first = np.unique(b, return_index=True); n = len(ub)
    if n < 8: return
    ends = np.append(first[1:], len(q)); hi = np.maximum.reduceat(q, first); lo = np.minimum.reduceat(q, first)
    ev = []
    for j in range(2, n - 2):
        if j + 3 > n - 1: break
        c = int(first[j + 3]) if j + 3 < n else len(q)
        if hi[j] > hi[j - 2:j].max() and hi[j] >= hi[j + 1:j + 3].max(): ev.append((c, 0, j))
        if lo[j] < lo[j - 2:j].min() and lo[j] <= lo[j + 1:j + 3].min(): ev.append((c, 1, j))
    ev.sort(); highs = []; lows = []; e_end = int(np.searchsorted(sec, 41400))
    for c, typ, j in ev:
        if typ == 0: highs.append(j); continue
        prev = lows[-1] if lows else None; lows.append(j)
        if prev is None or not lo[j] < lo[prev]: continue
        hs = [h for h in highs if prev < h < j]
        if not hs: continue
        h1 = hs[-1]; before = [h for h in highs if h < h1]
        if not before or not hi[h1] < hi[before[-1]]: continue
        H, L = hi[h1], lo[j]
        if H - L < 10 or c >= e_end: continue
        a, z = int(first[h1]), int(ends[j]); bins = np.floor(q[a:z] - L).astype(np.int64); bins[bins < 0] = 0
        vol = np.bincount(bins, weights=sz[a:z]); poc = round((L + int(vol.argmax()) + 0.5) * 4) / 4
        stop = H + TICK; cur = q[c]; rest = q[c:e_end]
        void = rest <= L - TICK; kv = int(void.argmax()) if void.any() else 10**12
        for kind, E in (('POC', poc), ('MID', round((H + L) / 2 * 4) / 4), ('RANDOM', round((L + (0.1 + 0.8 * rng.random()) * (H - L)) * 4) / 4)):
            if E < cur + TICK or stop - E < 2: continue
            f = rest >= E + TICK
            if not f.any(): continue
            kf = int(f.argmax())
            if kf > kv: continue
            RES[(tf, kind)].append((d, side) + tuple(score(q, c + kf, E, stop, L)))
NY = zoneinfo.ZoneInfo('America/New_York'); used = 0; seen = set()
for fn in sorted(glob.glob(f'{DB}/all_ticks/*.csv.zst')):
    z = pd.read_csv(fn, header=None, names=list('abcde'), usecols=['a', 'b', 'c', 'd'], dtype={'a': 'category'}); z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    et = ((t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)).to_numpy(np.int64); px = z.c.to_numpy(float); sz = z.d.to_numpy(float)
    k = (et % 86400 >= 34200) & (et % 86400 < 43200); et, px, sz = et[k], px[k], sz[k]; day = et // 86400; sec = et % 86400
    for dd in np.unique(day):
        m = day == dd
        if dd in seen or m.sum() < 5000 or pd.Timestamp(int(dd) * 86400, unit='s').weekday() >= 5: continue
        seen.add(dd); used += 1; x = pd.Timestamp(int(dd) * 86400, unit='s'); d = x.year * 10000 + x.month * 100 + x.day
        for tf in (1, 5):
            run(d, px[m], sz[m], sec[m], tf, -1); run(d, -px[m], sz[m], sec[m], tf, 1)
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331))
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
def daily_t(d, x):
    s = pd.Series(x).groupby(d).sum().to_numpy(); return float(s.mean() / (s.std(ddof=1) / math.sqrt(len(s)))) if len(s) > 2 else float('nan')
say(__doc__.strip().splitlines()[0]); say(f'mornings with ticks: {used} · R after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03 · t on daily sums')
say(); say('cell                      |     n |      A      B      C    all  win    PF daily t | short R  long R | verdict'); npass = 0
for tf in (1, 5):
    for ti, tn in enumerate(('target leg low', 'target 1 R')):
        stats = {}
        for kind in ('POC', 'MID', 'RANDOM'):
            T = np.array(RES[(tf, kind)], float); d, side, r = T[:, 0], T[:, 1], T[:, 2 + ti]
            stats[kind] = (d, side, r, [r[(d >= a) & (d <= b)] for a, b in PP])
        for kind in ('POC', 'MID', 'RANDOM'):
            d, side, r, per = stats[kind]; m = [float(v.mean()) for v in per]; t = daily_t(d, r)
            ok = kind == 'POC' and min(len(v) for v in per) >= 30 and min(m) > 0 and t >= 3.0 and all(m[i] > stats['MID'][3][i].mean() and m[i] > stats['RANDOM'][3][i].mean() for i in range(3))
            npass += bool(ok)
            say(f'{tf}m · {tn:14s} {kind:6s} | {len(r):5d} | {m[0]:+6.3f} {m[1]:+6.3f} {m[2]:+6.3f} {r.mean():+6.3f} {100*(r>0).mean():3.0f} % {pf(r):5.2f} {t:+6.2f} | {r[side==-1].mean():+6.3f} {r[side==1].mean():+6.3f} | '
                + (('PASS' if ok else 'FAIL') if kind == 'POC' else 'control'))
        say()
say('Limits: 37 months, NY morning; setups may overlap; the swing rule, bins, stop and targets are ours — the video gives none.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 4 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
