#!/usr/bin/env python3
"""orb_path_book.py — founder 2026-11-09 "follow price instead of flags": one trade a day = ORB 15 gap side (midpoint stop, hold 15:55),
plus 1 more NQ when the 10:00 path rule agrees (path eff = |P10:00 − open| / range since 09:30 ≥ 0.55, move on the gap side, same side
as the ORB). The add goes in at max(ORB entry, 10:00 close) and leaves with the ORB. Compared on 1 NQ with arm F flags (≤ 2/day) and the
2026-11-08 "first trade owns the day" combination. Read-only; descriptive (no pass bar). $5 a trade a contract (0.25 pts)."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
A = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
d = pd.to_datetime(A.t, unit='s'); A['date'] = d.dt.strftime('%Y%m%d').astype(int); A['m'] = d.dt.hour * 60 + d.dt.minute
R = A[(A.m >= 570) & (A.m < 960)]
G = {k: g for k, g in R.groupby('date')}
days = sorted(G); prevc = {b: G[a].c.iloc[-1] for a, b in zip(days, days[1:])}

O = pd.read_csv(f'{OUT}/orb_new_15_hold1555.csv')
rows = []
for r in O.itertuples():
    g = G[r.date]; dd = int(r.d)
    rng = g[g.m < 585]; hi, lo = rng.h.max(), rng.l.min()
    bar = g[g.m == r.entry_m].iloc[0]; tl, ts = hi + 0.25, lo - 0.25
    e = (bar.o if bar.o > tl else tl) if dd == 1 else (bar.o if bar.o < ts else ts)
    x = e + dd * r.pts
    first = g[g.m < 600]; p10 = first.c.iloc[-1]; o930 = first.o.iloc[0]
    eff = abs(p10 - o930) / max(first.h.max() - first.l.min(), 1.0)
    gs = np.sign(o930 - prevc.get(r.date, np.nan)); ms = np.sign(p10 - o930)
    agree = eff >= 0.55 and ms == gs == dd
    add = np.nan
    if agree and r.exit_m > max(r.entry_m, 599):
        pin = e if r.entry_m >= 600 else p10
        add = dd * (x - pin)
    rows.append(dict(date=r.date, entry_m=r.entry_m, exit_m=r.exit_m, pts=r.pts, agree=agree, add_pts=add))
T = pd.DataFrame(rows)
T['orb_usd'] = 20 * (T.pts - COST); T['add_usd'] = np.where(T.add_pts.notna(), 20 * (T.add_pts.fillna(0) - COST), 0.0)

F = pd.read_csv(f'{OUT}/armf_upto2_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['usd'] = 20 * (F.pts - COST); F['entry_m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int)
fday = F.groupby('date').usd.sum(); ffirst = F.groupby('date').entry_m.min()

def stats(s, lab):
    out = []
    for p, lo, hi, yrs in (('2010-19', 20100101, 20191231, 9.5), ('2020-26', 20200101, 20261231, 6.85), ('2025-26', 20250101, 20261231, 1.85)):
        x = s[(s.index >= lo) & (s.index <= hi)].sort_index(); eq = x.cumsum()
        out.append(f'{(lab if p == "2010-19" else ""):44s} {p:8s} {x.sum()/yrs:+9.0f} {(eq.cummax()-eq).max():8.0f} '
                   f'{100*(x.groupby(x.index//100).sum()<0).mean():8.0f}% {x.min():+8.0f} {(x != 0).sum()/yrs:7.0f}')
    return '\n'.join(out)

orb = T.set_index('date').orb_usd; orbsz = T.set_index('date').eval('orb_usd + add_usd')
# "first trade owns the day": ORB unless a flag fired earlier (flags then own the day, ORB skipped)
own = {}
for dte in sorted(set(fday.index) | set(orb.index)):
    o = T[T.date == dte]
    if len(o) and (dte not in ffirst or ffirst[dte] >= o.entry_m.iloc[0]): own[dte] = o.orb_usd.iloc[0]
    else: own[dte] = fday.get(dte, 0.0)
own = pd.Series(own)
print('1 NQ ($20/pt), $5 a trade a contract. ORB 15 gap side, midpoint stop, hold 15:55; path add = +1 NQ when the 10:00 path rule agrees.')
print(f'agree days: {T.agree.sum()} of {len(T)} ORB trades ({100*T.agree.mean():.0f}%), add filled {T.add_pts.notna().sum()}; '
      f'add mean {T.add_pts.mean():+.1f} pts vs ORB on non-agree days {T[~T.agree].pts.mean():+.1f}, agree days {T[T.agree].pts.mean():+.1f}')
print(f'{"book":44s} {"period":8s} {"$/yr":>9s} {"max DD":>8s} {"los.mo":>9s} {"worst":>8s} {"days/yr":>7s}')
for s, lab in ((fday, 'arm F flags alone (≤2/day)'), (orb, 'ORB 15 gap side alone'), (orbsz, 'ORB 15 + path size-up (1→2 NQ)'),
               (own, 'ORB / flags, first trade owns the day')):
    print(stats(s, lab))
for p, lo, hi in (('2010-19', 20100101, 20191231), ('2020-26', 20200101, 20261231)):
    x = T[(T.date >= lo) & (T.date <= hi)]
    print(f'{p}: ORB pts agree {x[x.agree].pts.mean():+.1f} (n {x.agree.sum()}), not {x[~x.agree].pts.mean():+.1f}; add {x.add_pts.mean():+.1f} pts (n {x.add_pts.notna().sum()})')
T.to_csv(f'{OUT}/orb_path_book_trades.csv', index=False)
