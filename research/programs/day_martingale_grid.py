#!/usr/bin/env python3
"""day_martingale_grid.py — 2026-11-19, research/preregistered/2026-11-19_day_martingale_grid.md. Read-only. Output out/day_martingale_grid.txt."""
import sys, itertools, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; SC = sys.argv[1]; COST = 0.25; CUT = 20261105
FILLED = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv'
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F = pd.concat([pd.read_csv(f'{SC}/flags4_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1).query('date <= @CUT'),
               pd.read_csv(f'{SC}/flags4_tail.csv', header=None).iloc[:, :12].set_axis(cols, axis=1).query('date > @CUT')]).reset_index(drop=True)
F['em'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int); F['risk'] = (F.entry - F.stop).abs(); F = F[F.risk > 0].reset_index(drop=True)
# best open profit of each trade BEFORE its exit, in R (bars strictly after the entry minute, and before the minute of a stop-out)
def bars(p, lo=0):
    B = pd.read_csv(p, header=None, usecols=[0, 2, 3], names=['t', 'h', 'l']); B = B[B.t >= lo]
    t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute
    return {d: (g.m.values, g.h.values, g.l.values) for d, g in B[(B.m >= 570) & (B.m < 960)].groupby('d')}
BD = bars(FILLED, 1262304000); BD.update({d: x for d, x in bars(f'{SC}/cache/NQ.csv').items() if d > CUT})
mfe = []
for r in F.itertuples():
    m, h, l = BD.get(r.date, (np.array([]),) * 3); d = 1 if r.side == 'LONG' else -1; best = 0.0
    for i in np.flatnonzero(m > r.em):
        if r.reason == 'stop' and ((l[i] <= r.stop) if d > 0 else (h[i] >= r.stop)): break
        if r.reason == 'target' and ((h[i] >= r.tgt) if d > 0 else (l[i] <= r.tgt)): best = max(best, abs(r.tgt - r.entry)); break
        if m[i] >= 955: break
        best = max(best, d * ((h[i] if d > 0 else l[i]) - r.entry))
    mfe.append(best / r.risk)
F['mfe'] = mfe; F['R'] = (F.pts - COST) / F.risk; F['cR'] = COST / F.risk
DAYS = {d: g.sort_values('em')[['R', 'mfe', 'cR']].values for d, g in F.groupby('date')}
def day(tr, g, N, be, saw):
    """→ (day result in U, [(result U, risk U) per flag], largest size)"""
    tot = 0.0; mult = 1.0; losses = 0; ev = []; big = 1.0
    for R, mf, cR in tr[:N]:
        big = max(big, mult)
        if be and tot < 0:
            x = -tot / mult + cR                                   # R this flag must show to bring the day back to zero after its cost
            if mf >= x: ev.append((-tot, mult)); tot = 0.0; break   # closed at the day's breakeven; the day stops
        res = R * mult; ev.append((res, mult)); tot += res
        if res > 0:
            if saw: break
            mult = 1.0; losses = 0
        else:
            losses += 1; mult = g ** min(losses, 3)
    return tot, ev, big
P3 = (('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231))
YR = {'2010-19': 9.5, '2020-24': 5.0, '2025-26': 1.88}
def run(g, N, be, saw):
    s = pd.Series({d: day(tr, g, N, be, saw)[0] for d, tr in DAYS.items()}).sort_index(); big = max(day(tr, g, N, be, saw)[2] for tr in DAYS.values())
    return s, big
base, _ = run(1, 2, False, False); L = [__doc__.strip().splitlines()[0], f'{len(F)} flags (up to 4 a day) on {len(DAYS)} days · 1 U = the risk of the day\'s first flag · per cell: net U a year 2010-19 / 2020-24 / 2025-26 · green days · worst day · deepest drawdown · largest size', '']
rows = []
for g, N, be, saw in itertools.product((0.5, 1, 1.5, 2), (2, 3, 4), (False, True), (False, True)):
    s, big = run(g, N, be, saw); yr = [s[(s.index >= a) & (s.index <= z)].sum() / YR[p] for p, a, z in P3]; byr = [base[(base.index >= a) & (base.index <= z)].sum() / YR[p] for p, a, z in P3]
    dd = s - base; t = dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if dd.std() > 0 else 0.0; eq = s.cumsum(); mdd = (eq.cummax() - eq).max(); beq = base.cumsum(); bdd = (beq.cummax() - beq).max()
    ok = all(a > b for a, b in zip(yr, byr)) and t >= 2 and mdd <= 1.25 * bdd
    rows.append(dict(g=g, N=N, be=be, saw=saw, y1=yr[0], y2=yr[1], y3=yr[2], green=100 * (s > 0).mean(), worst=s.min(), mdd=mdd, big=big, t=t, ok=ok))
R = pd.DataFrame(rows)
def fmt(r): return f'  size ×{r.g:<3} after a loss · up to {r.N} flags · {"breakeven exit" if r.be else "normal exit   "} · {"stop after a win" if r.saw else "keep going     "}: {r.y1:+6.1f} / {r.y2:+6.1f} / {r.y3:+6.1f} U/yr · green {r.green:3.0f} % · worst day {r.worst:+6.1f} · drawdown {r.mdd:5.0f} · max size ×{r.big:.1f} · t {r.t:+.2f}  {"PASS" if r.ok else ""}'
b = R[(R.g == 1) & (R.N == 2) & (~R.be) & (~R.saw)].iloc[0]; L.append('BASE (today\'s rule):'); L.append(fmt(b)); L.append('')
L.append('ALL 48 CELLS, best 2020-24 first:'); L += [fmt(r) for r in R.sort_values('y2', ascending=False).itertuples()]
L.append(''); L.append(f'PASS cells: {int(R.ok.sum())} of 48')
L.append('each lever, average over the other settings (U a year 2010-19 / 2020-24 / 2025-26 · green days · deepest drawdown):')
for col, nm in (('g', 'size after a loss ×'), ('N', 'flags a day'), ('be', 'breakeven exit'), ('saw', 'stop after a win')):
    for k, v in R.groupby(col): L.append(f'   {nm} {k}: {v.y1.mean():+6.1f} / {v.y2.mean():+6.1f} / {v.y3.mean():+6.1f} · {v.green.mean():3.0f} % · {v.mdd.mean():5.0f}')
open(f'{ROOT}/research/programs/out/day_martingale_grid.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:5] + L[5:22] + L[-16:]))
