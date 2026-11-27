#!/usr/bin/env python3
"""hand_round2.py — 2026-11-19, research/preregistered/2026-11-19_hand_trades_round2.md. Read-only. Output out/hand_round2.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
dt = pd.to_datetime(B.t, unit='s'); B['d'] = dt.dt.strftime('%Y%m%d').astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute - 570; B['wd'] = dt.dt.weekday
Call = B.c.values
R_ = B[(B.m >= 0) & (B.m < 390) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]; N = len(days)
cal = pd.read_csv(f'{ROOT}/research/programs/inputs_20261119/calendar_events.csv', header=None, names=['d', 'k']); CAL = {k: set(g.d) for k, g in cal.groupby('k')}
ev = pd.read_csv(f'{ROOT}/data/edge_lab/cache/events.csv', header=None, names=['d', 'k']); CAL['earn'] = set(ev[ev.k == 'earn'].d)
P = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}; P2 = {'2010-19': P['2010-19'], '2020-26': (20200101, 20261231), '2025-26': P['2025-26']}
yrs = lambda lo, hi: (hi // 10000 - lo // 10000 + 1) - (0.15 if hi // 10000 == 2026 else 0) - (0.5 if lo // 10000 == 2010 else 0)
def unit(i0, p, d, R, m, h, l, c):
    ps = d * p; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 384: break
        last = i; a = min(d * h[i], d * l[i]); f = max(d * h[i], d * l[i])
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
        if f >= ps + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = d * c[last] - ps
    return ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2
DELAYS = [0, 1, 2, 3, 5, 10]; rows = []; late = []; ERday = {}
for n in range(14, N):
    day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv'); gi0 = g.index[0]
    if m[0] != 0: continue
    pos = {mm: i for i, mm in enumerate(m)}; R = 0.15 * float(np.mean(rng[n - 14:n]))
    tp = (h + l + c) / 3; cv = np.maximum(np.cumsum(v), 1); vw = np.cumsum(tp * v) / cv
    pc = days[n - 1][1].c.values[-1]; gap = int(np.sign(o[0] - pc))
    def read(pm):   # the card's rule at the close of minute pm → (er, side, gates ok)
        if pm not in pos: return None
        ip = pos[pm]; G = gi0 + ip
        if G < 45: return None
        seg = Call[G - 45:G + 1]; mv = seg[-1] - seg[0]; path = np.abs(np.diff(seg)).sum(); d = int(np.sign(mv))
        if d == 0 or path <= 0: return None
        return abs(mv) / path, d, bool((c[ip] - vw[ip]) * d > 0 and (c[ip] - o[0]) * d > 0)
    ERday[day] = {pm: read(pm) for pm in range(14, 120)}          # for the flag × straight-move test
    r0 = read(29)
    if r0 and r0[2] and r0[0] >= 0.10:
        er, d, _ = r0; rec = dict(d=day, er=er, gapag=(d == gap), **{k: day in CAL[k] for k in ('fomc', 'cpi', 'nfp', 'earn')})
        for dl in DELAYS: rec[f'R{dl}'] = (unit(pos[30 + dl], o[pos[30 + dl]], d, R, m, h, l, c) - COST) / R if 30 + dl in pos else np.nan
        rows.append(rec)
    if not (r0 and r0[2] and r0[0] >= 0.30):
        for pm in (44, 59, 89):                                   # 10:15, 10:30, 11:00 reads
            rr = read(pm)
            if rr and rr[2] and rr[0] >= 0.30 and pm + 1 in pos:
                late.append(dict(d=day, at=pm + 1, R=(unit(pos[pm + 1], o[pos[pm + 1]], rr[1], R, m, h, l, c) - COST) / R)); break
M = pd.DataFrame(rows); LT = pd.DataFrame(late)
def stat(x): return (len(x), x.mean() if len(x) else np.nan, x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else 0.0)
def line3(x, dcol, extra=''):
    s = [stat(x[(dcol >= lo) & (dcol <= hi)]) for lo, hi in P.values()]; t = stat(x[dcol >= 20200101])[2]
    return '  '.join(f'{p} {a[1]:+.3f} (n {a[0]}, {a[0] / yrs(*P[p]):.0f}/yr)' for p, a in zip(P, s)) + f'   t 2020-26 {t:+.2f}', all(a[1] > 0 for a in s) and t >= 2
def filt(T, skip):
    ok = True; parts = []
    for p, (lo, hi) in P2.items():
        s = (T.d >= lo) & (T.d <= hi); a = T[s]; sk = a[skip[s]]; kp = a[~skip[s]]
        parts.append(f'{p}: all {len(a)} {a.R.mean():+.3f} (tot {a.R.sum():+.0f}) | skipped {len(sk)} {sk.R.mean():+.3f} | kept {len(kp)} {kp.R.mean():+.3f} (tot {kp.R.sum():+.0f})')
        if p != '2025-26': ok &= bool(len(sk) and len(kp) and sk.R.mean() < 0 and kp.R.mean() > a.R.mean())
        else: ok &= bool(len(kp) and kp.R.mean() >= a.R.mean())
        if p == '2020-26': ok &= bool(kp.R.sum() >= 0.9 * a.R.sum())
    return ok, parts
L = [__doc__.strip().splitlines()[0], '']
base = M[M.er >= 0.30]; L.append('BASE 10:00 trade (ER ≥ 0.30):   ' + line3(base.R0, base.d)[0]); L.append('')
L.append('R1 THE MARGINAL DAYS (net R per trade)')
for lo_, hi_, verdict in ((0.20, 0.30, True), (0.10, 0.20, False)):
    b = M[(M.er >= lo_) & (M.er < hi_)]; txt, ok = line3(b.R0, b.d)
    L.append(f'  ER {lo_:.2f}-{hi_:.2f}: {txt}' + (f'   {"PASS" if ok else "FAIL"}' if verdict else '   (printed, no verdict)'))
L += ['', 'R2 HAND DELAY — net R per signal day (ER ≥ 0.30) by entry minute']
for dl in DELAYS: L.append(f'  10:{dl:02d}: ' + '  '.join(f'{p} {base[(base.d >= lo) & (base.d <= hi)][f"R{dl}"].mean():+.3f}' for p, (lo, hi) in P.items()))
L += ['', 'R3 LATE SIGNALS (days with no signal at 10:00; first pass at 10:15 / 10:30 / 11:00)']
txt, ok = line3(LT.R, LT.d); L.append(f'  all late signals: {txt}   {"PASS" if ok else "FAIL"}')
for at in (45, 60, 90): b = LT[LT['at'] == at]; L.append(f'    entered {10 + (at - 30) // 60}:{(at - 30) % 60:02d}: ' + line3(b.R, b.d)[0])
L += ['', 'R4 CALENDAR AND CONTEXT on the 10:00 trade (skip rules)']; T = base.rename(columns={'R0': 'R'})
for k, name in (('fomc', 'FOMC day'), ('cpi', 'CPI morning'), ('nfp', 'NFP morning'), ('earn', 'mega-cap earnings session'), ('against', 'signal against the gap')):
    skip = ~T.gapag if k == 'against' else T[k]; ok, parts = filt(T, skip.astype(bool)); L.append(f'  {name}: {"PASS" if ok else "FAIL"}'); L += ['      ' + x for x in parts]
# R5 flags × the straight move
F = pd.read_csv(f'{OUT}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']; fr = []
for r in F.itertuples():
    em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]) - 570; R = abs(r.entry - r.stop); rd = ERday.get(r.date, {}).get(em - 1); d = 1 if r.side == 'LONG' else -1
    if R <= 0 or em - 1 < 14: continue
    fr.append(dict(d=r.date, R=(r.pts - COST) / R, agree=bool(rd and rd[0] >= 0.30 and rd[1] == d), known=em - 1 in ERday.get(r.date, {})))
FL = pd.DataFrame(fr); FL = FL[FL.known]
ok, parts = filt(FL, ~FL.agree); L += ['', f'R5 FLAGS × THE STRAIGHT MOVE (flags from 09:45; skip = no straight 45-minute move on the flag\'s side): {"PASS" if ok else "FAIL"}'] + ['      ' + x for x in parts]
# R6 the two as one book
FA = pd.DataFrame([dict(d=r.date, R=(r.pts - COST) / abs(r.entry - r.stop)) for r in F.itertuples() if abs(r.entry - r.stop) > 0])
def book(parts_, lo, hi):
    dd = pd.concat(parts_); dd = dd[(dd.d >= lo) & (dd.d <= hi)]; day = dd.groupby('d').R.sum(); eq = day.cumsum(); mdd = (eq.cummax() - eq).max() if len(eq) else 0
    mon = day.groupby(day.index // 100).sum(); run = cur = 0
    for x in day.values: cur = cur + 1 if x < 0 else 0; run = max(run, cur)
    return f'{dd.R.sum() / yrs(lo, hi):+6.1f} R/yr · {len(dd) / yrs(lo, hi):4.0f} trades/yr · months negative {100 * (mon < 0).mean():3.0f} % · worst day {day.min():+.1f} R · longest losing run {run} days · max drawdown {mdd:.0f} R'
L += ['', 'R6 THE TWO AS ONE BOOK (1 R of risk per trade; information only)']
M30 = base[['d', 'R0']].rename(columns={'R0': 'R'}); M20 = M[M.er >= 0.20][['d', 'R0']].rename(columns={'R0': 'R'})
for name, parts_ in (('flags alone', [FA]), ('10:00 alone (0.30)', [M30]), ('10:00 alone (0.20)', [M20]), ('flags + 10:00 (0.30)', [FA, M30]), ('flags + 10:00 (0.20)', [FA, M20])):
    L.append(f'  {name}'); L += [f'      {p}: {book(parts_, lo, hi)}' for p, (lo, hi) in P.items()]
both = FA.groupby('d').R.sum().to_frame('f').join(M30.set_index('d').R.rename('m'), how='inner')
L.append(f'  days both traded: {len(both)} · correlation of the two results {both.f.corr(both.m):+.2f} · both lost on {100 * ((both.f < 0) & (both.m < 0)).mean():.0f} % of them')
open(f'{OUT}/hand_round2.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
