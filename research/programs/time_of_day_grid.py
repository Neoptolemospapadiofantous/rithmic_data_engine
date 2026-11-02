#!/usr/bin/env python3
"""time_of_day_grid.py — 2026-10-31 (founder: "there has to be a strategy that, executed at a specific time of day, is profitable").
Every entry time × exit time on a 30-minute grid inside one trading day (18:00 → 16:55 ET, never across the 17:00 break),
long and short, NQ 1-minute bars 2011 → 2026 (data/edge_lab/cache/NQ.csv). Points scaled to today's volatility (× 307 / that day's
RTH ATR14), cost 1.0 pt per round trip. Reports the best cells by era and how many cells a coin-flip market would make look good.
Read-only."""
import numpy as np, collections, statistics as st, math
a = np.loadtxt('data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 4))   # epoch(ET wall), open, close
t = a[:, 0].astype(np.int64); o = a[:, 1]; c = a[:, 2]
day = t // 86400; mod = (t % 86400) // 60
# trading day: bars from 18:00 belong to the next calendar day's session
tday = day + (mod >= 18 * 60)
grid = [((h * 60 + m) % 1440) for h in list(range(18, 24)) + list(range(0, 17)) for m in (0, 30)]   # 18:00 … 16:30
pos = {g: i for i, g in enumerate(grid)}
# open price at each grid minute per trading day
px = collections.defaultdict(dict)
sel = np.isin(mod, grid)
for td, mm, op in zip(tday[sel], mod[sel], o[sel]): px[int(td)][int(mm)] = op
# RTH ATR14 per trading day (prior 14 RTH ranges) for scaling
rth = (mod >= 570) & (mod < 960)
hi = collections.defaultdict(lambda: -1e18); lo = collections.defaultdict(lambda: 1e18)
hh = a[:, 1]  # placeholder (open) — use close range for speed
for td, v in zip(tday[rth], c[rth]): td = int(td); hi[td] = max(hi[td], v); lo[td] = min(lo[td], v)
days = sorted(d for d in px if d in hi)
rng = {d: hi[d] - lo[d] for d in days}; atr = {}
for i, d in enumerate(days):
    if i >= 14: atr[d] = sum(rng[x] for x in days[i - 14:i]) / 14
def era(d):
    y = (np.datetime64(int(d), 'D').astype(object)).year
    return '2011-18' if y <= 2018 else '2019-24' if y <= 2024 else '2025-26'
res = []
for i, e in enumerate(grid):
    for x in grid[i + 1:]:
        per = collections.defaultdict(list)
        for d in days:
            if d not in atr or e not in px[d] or x not in px[d] or atr[d] <= 0: continue
            y = (np.datetime64(int(d), 'D').astype(object)).year
            if y < 2011: continue
            per[era(d)].append((px[d][x] - px[d][e]) * 307.0 / atr[d])
        allv = [v for k in per for v in per[k]]
        if len(allv) < 1000: continue
        for side in (1, -1):
            m = {k: st.mean([side * v - 1.0 for v in per[k]]) for k in per}
            vals = [side * v - 1.0 for v in allv]
            tt = st.mean(vals) / (st.pstdev(vals) / math.sqrt(len(vals)))
            res.append((tt, e, x, side, m.get('2011-18', float('nan')), m.get('2019-24', float('nan')), m.get('2025-26', float('nan')), len(vals)))
f = lambda mm: f'{mm // 60:02d}:{mm % 60:02d}'
res.sort(reverse=True)
print(f'cells tested: {len(res)} (luck bar for the best of them: t ≈ {math.sqrt(2 * math.log(len(res))):.2f})')
print('TOP 25 by t (pts per trade at today\'s volatility, after 1-pt cost):')
print(f"{'entry':>6} {'exit':>6} {'side':>5} {'t':>6} {'2011-18':>8} {'2019-24':>8} {'2025-26':>8}  n")
for r in res[:25]: print(f"{f(r[1]):>6} {f(r[2]):>6} {'long' if r[3] > 0 else 'short':>5} {r[0]:6.2f} {r[4]:+8.1f} {r[5]:+8.1f} {r[6]:+8.1f}  {r[7]}")
allpos = [r for r in res if r[4] > 0 and r[5] > 0 and r[6] > 0]
print(f'\ncells positive in all three eras: {len(allpos)} of {len(res)} (long {sum(r[3] > 0 for r in allpos)}, short {sum(r[3] < 0 for r in allpos)})')
print('best SHORT cells:'); [print(f"  {f(r[1])}→{f(r[2])} t {r[0]:.2f}  {r[4]:+.1f} {r[5]:+.1f} {r[6]:+.1f}") for r in [r for r in res if r[3] < 0][:5]]
print('benchmark — long 18:00→16:30 (whole trading day):', [f"t {r[0]:.2f} {r[4]:+.1f} {r[5]:+.1f} {r[6]:+.1f}" for r in res if r[1] == 1080 and r[2] == 990 and r[3] > 0])
