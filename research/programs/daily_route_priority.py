#!/usr/bin/env python3
"""daily_route_priority.py — research/preregistered/2026-12-16_daily_route_priority.md. Read-only research. → out/daily_route_priority.txt
Daily routing of cascade 30/30, gap retest 40/40 and the 10:00 entry, one position at a time. NQ ticks 2023-03 → 2026-03."""
import csv, glob, math, os, zoneinfo
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; EL = f'{DB}/edge_lab_live'; OUT = f'{ROOT}/research/programs/out/daily_route_priority.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
src = open(f'{PR}/or30_box_break_pts.py').read(); B = {'__file__': f'{PR}/or30_box_break_pts.py', '__name__': 'backtest'}
exec(compile(src[:src.index('NY = zoneinfo')], 'or30_box_break_pts.py', 'exec'), B); TICK, COST, GAP = B['TICK'], B['COST'], B['GAP']
CAND = {}
for nm, fn in (('CASCADE', 'so_cascade__full'), ('RETEST', 'gap_or_retest__full')):
    for r in csv.DictReader(open(f'{EL}/reports/{fn}.wf_trades.csv')):
        d = int(r['date'])
        if nm not in CAND.setdefault(d, {}): CAND[d][nm] = (int(r['entry_epoch']) % 86400, int(r['dir']))
BR = {'CASCADE': 30, 'RETEST': 40}; MB = (('10/10', 10, False), ('20/20+POC', 20, True)); ROUTES = ('R1', 'R1x2', 'B', 'CEIL')
RES = {(rt, mb[0]): [] for rt in ROUTES for mb in MB}                      # rows (day, name, pts, pts on the other side)
ALONE = {}; SPLIT = {}; LATE = {}
def bracket(p, i, g, T):
    ent = p[i] + g * TICK; r = g * (p[i + 1:] - ent)
    if not len(r): return -COST, i
    a = r >= T + TICK; z = r <= -T; ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
    if ka == kz == 10**12: return r[-1] - COST, len(p) - 1
    return (T - COST, i + 1 + ka) if ka < kz else (r[kz] - COST, i + 1 + kz)
NY = zoneinfo.ZoneInfo('America/New_York'); used = 0; seen = set()
for fn in sorted(glob.glob(f'{DB}/all_ticks/*.csv.zst')):
    z = pd.read_csv(fn, header=None, names=list('abcde'), usecols=['a', 'b', 'c', 'd'], dtype={'a': 'category'}); z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    et = ((t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)).to_numpy(np.int64); px = z.c.to_numpy(float); sz = z.d.to_numpy(float)
    k = (et % 86400 >= 34200) & (et % 86400 < 57300); et, px, sz = et[k], px[k], sz[k]; day = et // 86400; sec = et % 86400
    for dd in np.unique(day):
        m = day == dd; x = pd.Timestamp(int(dd) * 86400, unit='s')
        if dd in seen or m.sum() < 20000 or x.weekday() >= 5: continue
        p, s, v = px[m], sec[m], sz[m]
        if s[0] > 34260 or s[-1] < 57000: continue
        seen.add(dd); used += 1; d = x.year * 10000 + x.month * 100 + x.day; c = dict(CAND.get(d, {})); g0 = GAP.get(int(dd)); i10 = int(np.searchsorted(s, 36000))
        m10 = None; poc = True
        if g0 and i10 >= 2000 and i10 < len(p) - 100:
            h = p[:i10].max() - p[:i10].min()
            if h >= 1 and g0 * (p[i10 - 1] - p[0]) / h >= 0.25:
                m10 = g0; lo = math.floor(p[:i10].min()); w = np.bincount(np.floor(p[:i10] - lo).astype(np.int64), weights=v[:i10]); poc = g0 * (p[i10] - (lo + int(w.argmax()) + 0.5)) >= 0
        if 'CASCADE' in c and 'RETEST' in c and c['CASCADE'][0] == c['RETEST'][0]:
            if c['CASCADE'][1] != c['RETEST'][1]: del c['CASCADE']
            del c['RETEST']
        ev = []                                                              # (index, order, name, side, bracket)
        for nm, (tt, g) in c.items():
            i = int(np.searchsorted(s, tt))
            if i < len(p) - 100: ev.append((i, 1, nm, g, BR[nm]))
        memo = {}
        def tr(i, g, T):
            if (i, g, T) not in memo: memo[(i, g, T)] = bracket(p, i, g, T)
            return memo[(i, g, T)]
        for i, _, nm, g, T in ev:
            pts = tr(i, g, T)[0]; ALONE.setdefault(nm, []).append((d, pts))
            SPLIT.setdefault((nm, 'no 10:00 signal' if m10 is None else '10:00 signal, same side' if m10 == g else '10:00 signal, other side'), []).append((d, pts))
            if s[i] >= 36000: LATE.setdefault(nm, []).append((d, pts))
        for lab, T, need in MB:
            on = m10 is not None and (poc or not need)
            if on: ALONE.setdefault('M10 ' + lab, []).append((d, tr(i10, m10, T)[0]))
            E = sorted(ev + ([(i10, 0, 'M10', m10, T)] if on else []))
            def take(e):
                i, _, nm, g, T_ = e; pts, ex = tr(i, g, T_); return (d, nm, pts, tr(i, -g, T_)[0]), ex
            if E:
                row, ex = take(E[0]); RES[('R1', lab)].append(row); RES[('R1x2', lab)].append(row)
                if row[2] > 0:
                    nx = [e for e in E[1:] if e[0] > ex and s[e[0]] < 41400]
                    if nx: RES[('R1x2', lab)].append(take(nx[0])[0])
            late = [e for e in sorted(ev) if s[e[0]] >= 36000]
            if on: RES[('B', lab)].append(take((i10, 0, 'M10', m10, T))[0]); RES[('CEIL', lab)].append(take((i10, 0, 'M10', m10, T))[0])
            else:
                if late: RES[('B', lab)].append(take(late[0])[0])
                if ev: RES[('CEIL', lab)].append(take(sorted(ev)[0])[0])
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331)); YRS = 37 / 12; rng = np.random.default_rng(20261216)
def daily(r):
    o = {}
    for row in r: o[row[0]] = o.get(row[0], 0.0) + row[2]
    d = np.array(sorted(o)); return d, np.array([o[q] for q in d])
def stat(r):
    x = np.array([row[2] for row in r]); d, y = daily(r); m = [float(y[(d >= a) & (d <= b)].mean()) if ((d >= a) & (d <= b)).any() else float('nan') for a, b in PP]
    t = float(y.mean() / (y.std(ddof=1) / math.sqrt(len(y)))) if len(y) > 2 else 0.0; run = cur = 0
    for q in x: cur = cur + 1 if q <= 0 else 0; run = max(run, cur)
    eq = np.cumsum(y); return dict(n=len(x), days=len(y) / YRS, win=100 * (x > 0).mean(), mean=float(x.mean()), m=m, py=float(x.sum() / YRS), t=t, run=run, dd=float((np.maximum.accumulate(eq) - eq).max()))
say(__doc__.strip().splitlines()[0]); say(f'sessions with ticks: {used} · points after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03 (mean points a DAY) · per year = ÷ {YRS:.2f}'); npass = 0
say(); say('routing  10:00 bracket |    n  days/yr  win | pts/trade | day A   day B   day C | pts/yr  daily t | worst run  max DD | random p | from (M10 / CASCADE / RETEST) | verdict')
for rt in ROUTES:
    for lab, T, need in MB:
        r = RES[(rt, lab)]; q = stat(r); a = np.array([row[2] for row in r]); b = np.array([row[3] for row in r])
        pick = rng.random((1000, len(a))) < 0.5; p_ = float((np.where(pick, a, b).mean(axis=1) >= a.mean()).mean()); base = stat([(d_, '', q_) for d_, q_ in ALONE['M10 ' + lab]])['py']
        cnt = {k: sum(1 for row in r if row[1] == k) for k in ('M10', 'CASCADE', 'RETEST')}
        ok = rt != 'CEIL' and q['days'] >= 150 and q['win'] >= 55 and min(q['m']) > 0 and q['t'] >= 3.0 and q['py'] > base and q['dd'] <= 300 and p_ < 0.01; npass += bool(ok)
        say(f'{rt:5s}    {lab:10s}   | {q["n"]:4d}   {q["days"]:4.0f}  {q["win"]:3.0f} % | {q["mean"]:+8.2f}  | {q["m"][0]:+5.2f}  {q["m"][1]:+5.2f}  {q["m"][2]:+5.2f} | {q["py"]:+6.0f}   {q["t"]:+5.2f} | {q["run"]:5d}    {q["dd"]:6.0f} |  {p_:.3f}   | {cnt["M10"]} / {cnt["CASCADE"]} / {cnt["RETEST"]} | ' + ('hindsight, not judged' if rt == 'CEIL' else 'PASS' if ok else 'FAIL'))
say(); say('Each setup alone on its bracket:')
for nm in ('M10 10/10', 'M10 20/20+POC', 'CASCADE', 'RETEST'):
    q = stat([(d, nm, pts) for d, pts in ALONE[nm]]); say(f'  {nm:14s} | {q["n"]:4d} trades ({q["days"]:3.0f}/yr) · win {q["win"]:3.0f} % · {q["mean"]:+6.2f} pts ({q["m"][0]:+.2f} / {q["m"][1]:+.2f} / {q["m"][2]:+.2f}) · {q["py"]:+5.0f} pts/yr · t {q["t"]:+.2f} · worst run {q["run"]} · max DD {q["dd"]:.0f}')
say(); say('Cascade 30/30 and retest 40/40 by what the 10:00 entry said that day:')
for nm in ('CASCADE', 'RETEST'):
    for k in ('10:00 signal, same side', '10:00 signal, other side', 'no 10:00 signal'):
        r = SPLIT.get((nm, k), [])
        if len(r) > 2: q = stat([(d, nm, pts) for d, pts in r]); say(f'  {nm:8s} {k:25s} | {q["n"]:4d} · win {q["win"]:3.0f} % · {q["mean"]:+6.2f} pts ({q["m"][0]:+.2f} / {q["m"][1]:+.2f} / {q["m"][2]:+.2f}) · t {q["t"]:+.2f}')
    q = stat([(d, nm, pts) for d, pts in LATE[nm]]); say(f'  {nm:8s} {"signals at or after 10:00":25s} | {q["n"]:4d} · win {q["win"]:3.0f} % · {q["mean"]:+6.2f} pts ({q["m"][0]:+.2f} / {q["m"][1]:+.2f} / {q["m"][2]:+.2f}) · t {q["t"]:+.2f}')
say(); say('Limits: 37 months, one market; the 30 and 40 brackets were chosen on these months; the lists\' signals were tuned on these years.')
say('A pass earns a forward record only, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 6 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
