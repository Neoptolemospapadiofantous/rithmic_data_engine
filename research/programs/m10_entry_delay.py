#!/usr/bin/env python3
"""m10_entry_delay.py — research/preregistered/2026-12-16_m10_entry_delay.md. Read-only research. → out/m10_entry_delay.txt
The 10:00 gap + path entry with the fill delayed by seconds. NQ ticks 2023-03 → 2026-03."""
import glob, math, os, zoneinfo
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; OUT = f'{ROOT}/research/programs/out/m10_entry_delay.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
src = open(f'{PR}/or30_box_break_pts.py').read(); B = {'__file__': f'{PR}/or30_box_break_pts.py', '__name__': 'backtest'}
exec(compile(src[:src.index('NY = zoneinfo')], 'or30_box_break_pts.py', 'exec'), B); TICK, COST, GAP = B['TICK'], B['COST'], B['GAP']
DL = (0, 0.5, 1, 2, 3, 5, 10, 30, 60, 300); JUDGED = (1, 3, 5, 10, 30); TS = (10, 20); US = 1_000_000
def bracket(p, u, i, g, T, extra=0.0):
    ent = p[i] + g * (TICK + extra); r = g * (p[i + 1:] - ent)
    if not len(r): return -COST, 0.0
    a = r >= T + TICK; z = r <= -T; ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
    if ka == kz == 10**12: return r[-1] - COST, (u[-1] - u[i]) / US
    k = min(ka, kz); return (T if ka < kz else r[kz]) - COST, (u[i + 1 + k] - u[i]) / US
ROWS = []                                              # per signal/non-signal day: dict
NY = zoneinfo.ZoneInfo('America/New_York'); seen = set()
for fn in sorted(glob.glob(f'{DB}/all_ticks/*.csv.zst')):
    z = pd.read_csv(fn, header=None, names=list('abcde'), usecols=['a', 'b', 'c'], dtype={'a': 'category'}); z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    us = ((t - pd.Timestamp('1970-01-01')) // pd.Timedelta(microseconds=1)).to_numpy(np.int64); px = z.c.to_numpy(float); del z, t
    sod = us % (86400 * US); k = (sod >= 34200 * US) & (sod < 43200 * US); us, px, sod = us[k], px[k], sod[k]; o = np.argsort(us, kind='stable'); us, px, sod = us[o], px[o], sod[o]; day = us // (86400 * US)
    for dd in np.unique(day):
        g = GAP.get(int(dd))
        if not g or dd in seen: continue
        m = day == dd; p, u = px[m], sod[m]; i10 = int(np.searchsorted(u, 36000 * US))
        if i10 < 2000 or len(p) - i10 < 2000 or u[0] > 34260 * US: continue
        seen.add(dd); h = p[:i10].max() - p[:i10].min()
        if h < 1: continue
        path = g * (p[i10 - 1] - p[0]) / h; x = pd.Timestamp(int(dd) * 86400, unit='s'); R = dict(d=x.year * 10000 + x.month * 100 + x.day, g=g, path=path, res={}, giv={})
        for D in DL:
            i = int(np.searchsorted(u, int((36000 + D) * US)))
            if i >= len(p) - 100: continue
            R['giv'][D] = g * (p[i] - p[i10])
            for T in TS: R['res'][(D, T)] = (bracket(p, u, i, g, T), bracket(p, u, i, -g, T)[0])
        for ex in (1, 2):
            for T in TS: R['res'][(f'slip{ex}', T)] = (bracket(p, u, i10, g, T, ex * TICK), 0.0)
        ROWS.append(R)
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331)); YRS = 37 / 12; rng = np.random.default_rng(20261216)
def st(rows, key):
    rows = [r for r in rows if key in r['res']]; d = np.array([r['d'] for r in rows]); x = np.array([r['res'][key][0][0] for r in rows]); o = np.array([r['res'][key][1] for r in rows]); du = np.array([r['res'][key][0][1] for r in rows])
    m = [float(x[(d >= a) & (d <= b)].mean()) for a, b in PP]; t = float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))); g = x[x > 0].sum(); l = -x[x < 0].sum()
    pick = rng.random((1000, len(x))) < 0.5; pr = float((np.where(pick, x, o).mean(axis=1) >= x.mean()).mean())
    return dict(n=len(x), win=100 * (x > 0).mean(), mean=float(x.mean()), m=m, t=t, pf=g / l if l > 0 else float('nan'), pr=pr, dur=float(np.median(du)), py=float(x.sum() / YRS))
say(__doc__.strip().splitlines()[0]); say(f'gap days with ticks: {len(ROWS)} · points after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03'); npass = 0
for thr in (0.25, 0.55):
    S = [r for r in ROWS if r['path'] >= thr]
    for T in TS:
        say(); say(f'== path ≥ {thr:.2f} · bracket {T} / {T} · {len(S)} signal days ({len(S)/YRS:.0f}/yr)')
        say('delay   |    n  win | pts/trade      A      B      C |    t    PF | random p | median s in trade | given up before entry (pts, gap side) | pts/yr | verdict')
        for D in DL:
            q = st(S, (D, T)); gv = np.array([r['giv'][D] for r in S if D in r['giv']]); ok = D in JUDGED and q['win'] >= 55 and min(q['m']) > 0 and q['t'] >= 3.0 and q['pr'] < 0.01; npass += bool(ok)
            say(f'{D:5.1f} s | {q["n"]:4d} {q["win"]:3.0f} % | {q["mean"]:+7.2f}  {q["m"][0]:+6.2f} {q["m"][1]:+6.2f} {q["m"][2]:+6.2f} | {q["t"]:+5.2f} {q["pf"]:5.2f} |  {q["pr"]:.3f}   | {q["dur"]:8.1f}          | mean {gv.mean():+6.2f}, median {np.median(gv):+6.2f}          | {q["py"]:+5.0f} | ' + (('PASS' if ok else 'FAIL') if D in JUDGED else 'printed'))
        for ex in (1, 2):
            q = st(S, (f'slip{ex}', T)); say(f'  D = 0 with {ex} extra tick(s) of entry slippage: win {q["win"]:.0f} % · {q["mean"]:+.2f} pts ({q["m"][0]:+.2f} / {q["m"][1]:+.2f} / {q["m"][2]:+.2f}) · t {q["t"]:+.2f}')
        for D in (0, 3):
            for nm, gg in (('longs', 1), ('shorts', -1)):
                q = st([r for r in S if r['g'] == gg], (D, T)); say(f'  D = {D} s, {nm:6s}: {q["n"]} · win {q["win"]:.0f} % · {q["mean"]:+.2f} pts ({q["m"][0]:+.2f} / {q["m"][1]:+.2f} / {q["m"][2]:+.2f}) · t {q["t"]:+.2f}')
        N = [r for r in ROWS if r['path'] < thr]
        for D in (0, 3, 30):
            q = st(N, (D, T)); say(f'  days WITHOUT the signal, gap side, D = {D} s: {q["n"]} · win {q["win"]:.0f} % · {q["mean"]:+.2f} pts · t {q["t"]:+.2f}')
say(); say('Limits: 37 months, one market, years already seen; D = 0 is the non-blind base.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 20 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
