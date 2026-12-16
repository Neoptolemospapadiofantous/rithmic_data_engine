#!/usr/bin/env python3
"""m10_second_trade.py — research/preregistered/2026-12-16_m10_second_trade.md. Read-only research. → out/m10_second_trade.txt
On 10:00 signal days: a second trade from a cascade / gap-retest signal that arrives after 10:00 and after the first exit. NQ ticks 2023-03 → 2026-03."""
import csv, glob, math, os, zoneinfo
import numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; EL = f'{DB}/edge_lab_live'; OUT = f'{ROOT}/research/programs/out/m10_second_trade.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
src = open(f'{PR}/or30_box_break_pts.py').read(); B = {'__file__': f'{PR}/or30_box_break_pts.py', '__name__': 'backtest'}
exec(compile(src[:src.index('NY = zoneinfo')], 'or30_box_break_pts.py', 'exec'), B); TICK, COST, GAP = B['TICK'], B['COST'], B['GAP']
CAND = {}
for nm, fn in (('CASCADE', 'so_cascade__full'), ('RETEST', 'gap_or_retest__full')):
    for r in csv.DictReader(open(f'{EL}/reports/{fn}.wf_trades.csv')):
        t = int(r['entry_epoch']) % 86400
        if t >= 36000: CAND.setdefault(int(r['date']), []).append((t, nm, int(r['dir'])))
TS = (10, 20, 30, 40); POOL = sorted(t for v in CAND.values() for t, _, _ in v)
def bracket(p, i, g, T):
    ent = p[i] + g * TICK; r = g * (p[i + 1:] - ent)
    if not len(r): return -COST, i
    a = r >= T + TICK; z = r <= -T; ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
    if ka == kz == 10**12: return r[-1] - COST, len(p) - 1
    return (T - COST, i + 1 + ka) if ka < kz else (r[kz] - COST, i + 1 + kz)
NY = zoneinfo.ZoneInfo('America/New_York'); rng = np.random.default_rng(20261216); seen = set(); DAYS = []     # one dict per session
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
        seen.add(dd); d = x.year * 10000 + x.month * 100 + x.day; g0 = GAP.get(int(dd)); i10 = int(np.searchsorted(s, 36000)); sig = False
        if g0 and i10 >= 2000 and i10 < len(p) - 100:
            h = p[:i10].max() - p[:i10].min(); sig = h >= 1 and g0 * (p[i10 - 1] - p[0]) / h >= 0.25
        ev = sorted(CAND.get(d, [])); R = dict(d=d, sig=sig, n_sig=len(ev))
        if sig:
            f, fx = bracket(p, i10, g0, 10); R.update(first=f, skip_side=0, skip_open=0)
            for tt, nm, g in ev:
                i = int(np.searchsorted(s, tt))
                if g != g0: R['skip_side'] += 1; continue
                if i <= fx: R['skip_open'] += 1; continue
                if i >= len(p) - 100: continue
                R.update(nm=nm, t=int(s[i]), second={T: (bracket(p, i, g, T)[0], bracket(p, i, -g, T)[0]) for T in TS}); break
            ct = [int(np.searchsorted(s, q)) for q in rng.choice(POOL, 20)]; ct = [i for i in ct if fx < i < len(p) - 100]
            R['clock'] = {T: [bracket(p, i, g0, T)[0] for i in ct] for T in TS}
        elif ev:
            tt, nm, g = ev[0]; i = int(np.searchsorted(s, tt))
            if i < len(p) - 100: R.update(nm=nm, other={T: bracket(p, i, g, T)[0] for T in TS})
        DAYS.append(R)
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331)); YRS = 37 / 12
def st(d, x):
    d = np.array(d); x = np.array(x, float)
    if len(x) < 3: return None
    m = [float(x[(d >= a) & (d <= b)].mean()) if ((d >= a) & (d <= b)).any() else float('nan') for a, b in PP]; run = cur = 0
    for q in x: cur = cur + 1 if q <= 0 else 0; run = max(run, cur)
    eq = np.cumsum(x); g = x[x > 0].sum(); l = -x[x < 0].sum()
    return dict(n=len(x), yr=len(x) / YRS, win=100 * (x > 0).mean(), mean=float(x.mean()), m=m, py=float(x.sum() / YRS), t=float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))), pf=g / l if l > 0 else float('nan'), run=run, dd=float((np.maximum.accumulate(eq) - eq).max()))
def fmt(q): return f'{q["n"]:4d} {q["yr"]:4.0f} {q["win"]:3.0f} % | {q["mean"]:+7.2f}  {q["m"][0]:+6.2f} {q["m"][1]:+6.2f} {q["m"][2]:+6.2f} | {q["py"]:+5.0f} {q["t"]:+5.2f} {q["pf"]:5.2f}'
S = [r for r in DAYS if r['sig']]; W = [r for r in S if 'second' in r]
say(__doc__.strip().splitlines()[0]); say(f'sessions {len(DAYS)} · signal days {len(S)} ({len(S)/YRS:.0f}/yr) · with a second trade {len(W)} · skipped: other side {sum(r["skip_side"] for r in S)}, first trade still open {sum(r["skip_open"] for r in S)}')
tt = np.array([r['t'] for r in W]); say(f'second-trade entry time: median {int(np.median(tt))//3600:02d}:{int(np.median(tt))%3600//60:02d} · before 10:30 {100*(tt<37800).mean():.0f} % · 10:30–12:00 {100*((tt>=37800)&(tt<43200)).mean():.0f} % · after 12:00 {100*(tt>=43200).mean():.0f} % · from cascade {sum(r["nm"]=="CASCADE" for r in W)}, retest {sum(r["nm"]=="RETEST" for r in W)}')
say('points after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03'); npass = 0
say(); say('condition   bracket |    n  /yr  win | pts/trade      A      B      C | pts/yr    t    PF | random p | clock control (win, pts, Welch p) | verdict')
for cond in ('ANY', 'AFTER WIN'):
    for T in TS:
        rows = [r for r in W if cond == 'ANY' or r['first'] > 0]; q = st([r['d'] for r in rows], [r['second'][T][0] for r in rows])
        if not q: say(f'{cond:10s} {T:2d} / {T:2d} | too few'); continue
        a = np.array([r['second'][T][0] for r in rows]); b = np.array([r['second'][T][1] for r in rows]); pick = rng.random((1000, len(a))) < 0.5
        pr = float((np.where(pick, a, b).mean(axis=1) >= a.mean()).mean())
        c = np.array([v for r in S if cond == 'ANY' or r['first'] > 0 for v in r['clock'][T]]); se = math.sqrt(a.var(ddof=1) / len(a) + c.var(ddof=1) / len(c)); pw = 0.5 * math.erfc((a.mean() - c.mean()) / se / math.sqrt(2))
        ok = q['yr'] >= 30 and q['win'] >= 55 and min(q['m']) > 0 and q['t'] >= 3.0 and pr < 0.01 and pw < 0.05; npass += bool(ok)
        say(f'{cond:10s} {T:2d} / {T:2d} | {fmt(q)} |  {pr:.3f}   | {100*(c>0).mean():.0f} %, {c.mean():+.2f}, p {pw:.3f} | ' + ('PASS' if ok else 'FAIL'))
say(); say('By source (condition ANY):')
for nm in ('CASCADE', 'RETEST'):
    for T in TS:
        rows = [r for r in W if r['nm'] == nm]; q = st([r['d'] for r in rows], [r['second'][T][0] for r in rows])
        if q: say(f'  {nm:8s} {T:2d} / {T:2d} | {fmt(q)}')
say(); say('The same list signal (first at or after 10:00) on days WITHOUT a 10:00 signal:')
O = [r for r in DAYS if 'other' in r]
for T in TS: say(f'  {T:2d} / {T:2d} | {fmt(st([r["d"] for r in O], [r["other"][T] for r in O]))}')
say(); say('The day as a whole on signal days (first trade 10 / 10, plus the second trade when there is one):')
q = st([r['d'] for r in S], [r['first'] for r in S]); say(f'  first trade alone           | {fmt(q)} | worst run {q["run"]} · max DD {q["dd"]:.0f}')
for cond in ('ANY', 'AFTER WIN'):
    for T in TS:
        y = [r['first'] + (r['second'][T][0] if 'second' in r and (cond == 'ANY' or r['first'] > 0) else 0.0) for r in S]; q = st([r['d'] for r in S], y)
        say(f'  + second {cond:10s} {T:2d}/{T:2d} | {fmt(q)} | worst run {q["run"]} · max DD {q["dd"]:.0f}   (win = share of positive days)')
say(); say('Limits: 37 months, one market; few second trades; the lists\' signals were tuned on these years.')
say('A pass earns a forward record only, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 8 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
