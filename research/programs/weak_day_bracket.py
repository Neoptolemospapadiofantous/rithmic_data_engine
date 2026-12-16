#!/usr/bin/env python3
"""weak_day_bracket.py — research/preregistered/2026-12-16_weak_day_bracket.md. Read-only research. → out/weak_day_bracket.txt
The weak-day long with a 10–40 point target and a wide stop or none. NQ ticks 2023-03 → 2026-03."""
import csv, glob, math, os, zoneinfo
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; EL = f'{DB}/edge_lab_live'; OUT = f'{ROOT}/research/programs/out/weak_day_bracket.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
TICK, COST = 0.25, 0.25; TS = (10, 20, 30, 40); SM = (1, 2, 3, 0)                   # stop = multiple of the target; 0 = none
WEAK = {}
for r in csv.DictReader(open(f'{EL}/reports/weak_day_long__full.wf_trades.csv')):
    WEAK.setdefault(int(r['date']), (int(r['entry_epoch']) % 86400, float(r['gross_pts']) - 0.25))
def trade(p, i, T, S):
    ent = p[i] + TICK; r = p[i + 1:] - ent; a = r >= T + TICK; ka = int(a.argmax()) if a.any() else 10**12; kz = 10**12
    if S:
        z = r <= -S; kz = int(z.argmax()) if z.any() else 10**12
    return (r[-1] if ka == kz == 10**12 else (T if ka < kz else r[kz])) - COST
RES = {(k, T, m): [] for k in ('weak', 'ctl') for T in TS for m in SM}; OWN = []
NY = zoneinfo.ZoneInfo('America/New_York'); seen = set(); used = 0
for fn in sorted(glob.glob(f'{DB}/all_ticks/*.csv.zst')):
    z = pd.read_csv(fn, header=None, names=list('abcde'), usecols=['a', 'b', 'c'], dtype={'a': 'category'}); z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    et = ((t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)).to_numpy(np.int64); px = z.c.to_numpy(float)
    k = (et % 86400 >= 34200) & (et % 86400 < 57300); et, px = et[k], px[k]; day = et // 86400; sec = et % 86400
    for dd in np.unique(day):
        m = day == dd; x = pd.Timestamp(int(dd) * 86400, unit='s')
        if dd in seen or m.sum() < 20000 or x.weekday() >= 5: continue
        p, s = px[m], sec[m]
        if s[0] > 34260 or s[-1] < 57000: continue
        seen.add(dd); used += 1; d = x.year * 10000 + x.month * 100 + x.day; w = WEAK.get(d); i = int(np.searchsorted(s, w[0] if w else 34200))
        if w: OWN.append((d, w[1]))
        for T in TS:
            for mm in SM: RES[('weak' if w else 'ctl', T, mm)].append((d, trade(p, i, T, mm * T)))
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331)); YRS = 37 / 12
def st(r):
    d = np.array([a for a, _ in r]); x = np.array([b for _, b in r]); m = [float(x[(d >= a) & (d <= b)].mean()) for a, b in PP]; run = cur = 0
    for q in x: cur = cur + 1 if q <= 0 else 0; run = max(run, cur)
    eq = np.cumsum(x); g = x[x > 0].sum(); l = -x[x < 0].sum()
    return dict(x=x, n=len(x), win=100 * (x > 0).mean(), mean=float(x.mean()), m=m, t=float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))), pf=g / l if l > 0 else float('nan'),
                aw=float(x[x > 0].mean()) if (x > 0).any() else 0.0, al=float(x[x <= 0].mean()) if (x <= 0).any() else 0.0, worst=float(x.min()), run=run, dd=float((np.maximum.accumulate(eq) - eq).max()), py=float(x.sum() / YRS))
say(__doc__.strip().splitlines()[0]); say(f'sessions {used} · weak-day trades {len(RES[("weak", 10, 1)])} ({len(RES[("weak", 10, 1)])/YRS:.0f}/yr) · control sessions {len(RES[("ctl", 10, 1)])} · points after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03'); npass = 0
say(); say('target  stop  |  win | pts/trade      A      B      C |    t    PF | avg win  avg loss   worst | run  max DD | pts/yr | control (win, pts, Welch p) | verdict')
for T in TS:
    for mm in SM:
        q = st(RES[('weak', T, mm)]); c = st(RES[('ctl', T, mm)]); se = math.sqrt(q['x'].var(ddof=1) / q['n'] + c['x'].var(ddof=1) / c['n']); pw = 0.5 * math.erfc((q['mean'] - c['mean']) / se / math.sqrt(2))
        ok = mm != 1 and q['win'] >= 60 and min(q['m']) > 0 and q['t'] >= 3.0 and pw < 0.05; npass += bool(ok)
        say(f'{T:4d}   {("none" if not mm else str(mm * T)):>4s}  | {q["win"]:3.0f} % | {q["mean"]:+7.2f}  {q["m"][0]:+6.2f} {q["m"][1]:+6.2f} {q["m"][2]:+6.2f} | {q["t"]:+5.2f} {q["pf"]:5.2f} | {q["aw"]:+6.1f}   {q["al"]:+7.1f}  {q["worst"]:+7.1f} | {q["run"]:2d}   {q["dd"]:6.0f} | {q["py"]:+5.0f} | {c["win"]:.0f} %, {c["mean"]:+.2f}, p {pw:.3f} | ' + ('reference' if mm == 1 else 'PASS' if ok else 'FAIL'))
    say()
q = st(OWN); say(f'The list\'s own exit (hold to 15:55, no stop) on the same trades: win {q["win"]:.0f} % · {q["mean"]:+.2f} pts ({q["m"][0]:+.2f} / {q["m"][1]:+.2f} / {q["m"][2]:+.2f}) · t {q["t"]:+.2f} · PF {q["pf"]:.2f} · worst {q["worst"]:+.1f} · max DD {q["dd"]:.0f} · {q["py"]:+.0f} pts/yr')
say(); say('Limits: ~180 trades, 37 months, one market, long only in a rising market.')
say('A pass earns a forward record only, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 12 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
