#!/usr/bin/env python3
"""daily_book_first.py — research/preregistered/2026-12-16_daily_book_first.md. Read-only research. → out/daily_book_first.txt
One trade a day = the first trigger among weak-day long, cascade, gap retest, the 10:00 entry and the first flag, with a 10–40 point 1:1 bracket. NQ ticks 2023-03 → 2026-03."""
import csv, glob, math, os, zoneinfo
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; EL = f'{DB}/edge_lab_live'; OUT = f'{ROOT}/research/programs/out/daily_book_first.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
src = open(f'{PR}/or30_box_break_pts.py').read(); B = {'__file__': f'{PR}/or30_box_break_pts.py', '__name__': 'backtest'}
exec(compile(src[:src.index('NY = zoneinfo')], 'or30_box_break_pts.py', 'exec'), B); TICK, COST, GAP = B['TICK'], B['COST'], B['GAP']
TS = (10, 20, 30, 40); ORDER = ('WEAK', 'CASCADE', 'RETEST', 'M10', 'FLAG'); CAND = {}; OWN = {}
for nm, fn in (('WEAK', 'weak_day_long__full'), ('CASCADE', 'so_cascade__full'), ('RETEST', 'gap_or_retest__full')):
    for r in csv.DictReader(open(f'{EL}/reports/{fn}.wf_trades.csv')):
        d = int(r['date']); t = int(r['entry_epoch']) % 86400
        if nm not in CAND.setdefault(d, {}): CAND[d][nm] = (t, int(r['dir']), None); OWN.setdefault(nm, []).append((d, t, float(r['gross_pts']) - 0.25))
for r in csv.reader(open(f'{EL}/flags_abkcfg_trades.csv')):
    d = int(r[0]); t = int(r[3][:2]) * 3600 + int(r[3][3:]) * 60
    if 'FLAG' not in CAND.setdefault(d, {}): CAND[d]['FLAG'] = (t, 1 if r[2] == 'LONG' else -1, float(r[4])); OWN.setdefault('FLAG', []).append((d, t, float(r[9]) - 0.25))
RES = {(k, T, vp): [] for k in ORDER + ('BOOK',) for T in TS for vp in ('none', 'POC')}; SUP = {k: 0 for k in ORDER}
def bracket(p, i, g, ent, T, memo):
    if (i, ent, T) in memo: return memo[(i, ent, T)]
    r = g * (p[i + 1:] - ent); a = r >= T + TICK; z = r <= -T
    ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
    out = (r[-1] if ka == kz == 10**12 else (T if ka < kz else r[kz])) - COST; memo[(i, ent, T)] = out; return out
def poc_ok(p, v, i, g):
    if i < 500: return True
    lo = math.floor(p[:i].min()); w = np.bincount(np.floor(p[:i] - lo).astype(np.int64), weights=v[:i]); return g * (p[i] - (lo + int(w.argmax()) + 0.5)) >= 0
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
        if g0 and i10 >= 2000:
            h = p[:i10].max() - p[:i10].min()
            if h >= 1 and g0 * (p[i10 - 1] - p[0]) / h >= 0.25: c['M10'] = (36000, g0, None)
        ent = {}
        for nm, (tt, g, epx) in c.items():
            i = int(np.searchsorted(s, tt))
            if nm == 'FLAG':
                j = int(np.searchsorted(s, tt + 120)); hit = np.flatnonzero(g * (p[i:j] - epx) >= 0)
                if len(hit): i = i + int(hit[0]); e = p[i]
                else: i = int(np.searchsorted(s, tt + 60)); e = p[min(i, len(p) - 1)] + g * TICK
            else: e = p[min(i, len(p) - 1)] + g * TICK
            if i < len(p) - 100: ent[nm] = (i, g, e)
        if not ent: continue
        first = min(ent, key=lambda nm: (s[ent[nm][0]], ORDER.index(nm))); SUP[first] += 1; memo = {}
        for nm, (i, g, e) in ent.items():
            ok = poc_ok(p, v, i, g)
            for T in TS:
                pts = bracket(p, i, g, e, T, memo)
                for vp in ('none', 'POC'):
                    if vp == 'POC' and not ok: continue
                    RES[(nm, T, vp)].append((d, pts))
                    if nm == first: RES[('BOOK', T, vp)].append((d, pts))
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331)); YRS = 37 / 12
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
say(__doc__.strip().splitlines()[0]); say(f'sessions with ticks: {used} · points after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03 · per year = ÷ {YRS:.2f}')
say('the book\'s trade came from: ' + ' · '.join(f'{k} {SUP[k]}' for k in ORDER)); npass = 0
for vp in ('none', 'POC'):
    say(); say(f'== profile filter: {vp}')
    say('trade    bracket |    n  /yr  win | pts/trade      A      B      C | pts/yr     t | worst run  max DD | verdict')
    for nm in ('BOOK',) + ORDER:
        for T in TS:
            r = RES[(nm, T, vp)]
            if len(r) < 5: continue
            d = np.array([a for a, _ in r]); x = np.array([b for _, b in r]); per = [x[(d >= a) & (d <= b)] for a, b in PP]; m = [float(q.mean()) if len(q) else float('nan') for q in per]
            t = float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))); run = cur = 0
            for q in x: cur = cur + 1 if q <= 0 else 0; run = max(run, cur)
            eq = np.cumsum(x); dd_ = float((np.maximum.accumulate(eq) - eq).max()); yr = len(x) / YRS; win = 100 * (x > 0).mean()
            ok = nm == 'BOOK' and yr >= 150 and win >= 55 and min(m) > 0 and t >= 3.0; npass += bool(ok)
            say(f'{nm:8s} {T:2d} / {T:2d} | {len(x):4d} {yr:4.0f} {win:3.0f} % | {x.mean():+8.2f}  {m[0]:+6.2f} {m[1]:+6.2f} {m[2]:+6.2f} | {x.sum()/YRS:+6.0f} {t:+5.2f} | {run:6d}    {dd_:6.0f} | ' + (('PASS' if ok else 'FAIL') if nm == 'BOOK' else 'reference'))
        say()
say('Each list on its OWN exit (gross − 0.25 pt) — printed, not judged:')
book = {}
for nm in ('WEAK', 'CASCADE', 'RETEST', 'FLAG'):
    r = OWN[nm]; d = np.array([a for a, _, _ in r]); x = np.array([c for _, _, c in r]); k = (d >= 20230301) & (d <= 20260331); yrs = (d.max() // 10000 - d.min() // 10000 + 1)
    say(f'  {nm:8s} | tick period: {k.sum():4d} trades ({k.sum()/YRS:3.0f}/yr) · {x[k].mean():+7.2f} pts · win {100*(x[k]>0).mean():3.0f} % · PF {pf(x[k]):.2f} | full history: {len(x)} ({len(x)/yrs:.0f}/yr) · {x.mean():+7.2f} pts · win {100*(x>0).mean():.0f} % · PF {pf(x):.2f}')
    for dd, tt, pts in r:
        if dd not in book or tt < book[dd][0]: book[dd] = (tt, pts)
d = np.array(sorted(book)); x = np.array([book[q][1] for q in d]); k = (d >= 20230301) & (d <= 20260331); yrs = (d.max() // 10000 - d.min() // 10000 + 1)
say(f'  BOOK of the four, first trigger, own exits | tick period: {k.sum()} days ({k.sum()/YRS:.0f}/yr) · {x[k].mean():+.2f} pts · win {100*(x[k]>0).mean():.0f} % · PF {pf(x[k]):.2f} | full history: {len(x)} ({len(x)/yrs:.0f}/yr) · {x.mean():+.2f} pts · win {100*(x>0).mean():.0f} % · PF {pf(x):.2f}')
say(); say('Limits: 37 months; flag fills approximated from a minute stamp; the lists\' own exits were tuned on these years; one market.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 8 book cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
