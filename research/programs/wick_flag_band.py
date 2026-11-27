#!/usr/bin/env python3
"""wick_flag_band.py (2026-11-04) — the expectation band scripts/flags_daily.sh compares the forward flags with.
Input: wick_flag_replay CSV of the bot as configured (date,why,dir,HH:MM,entry,stop,target,units,exit,pts,usd,reason).
Net R per trade at TODAY's cost = (pts − 1.36 − 0.5 on stops) ÷ stop distance, computed at each trade's own price for the 2025-26
reference, and for the 2019-24 bootstrap with the cost re-expressed at the 2025-26 median stop (so old small-stop trades do not pay a
cost that is 5-10× larger in R than today's). Bootstrap: 4,000 draws of N flag-days (with replacement) from 2019-24 → percentiles of
the CUMULATIVE net R after N flag-days, N = 5 … 60; plus where the actual 2025-26 path was. Output CSV (data/flags_forward/band.csv):
  n,p05,p25,p50,p75,p95,ref_2025_26
usage: wick_flag_band.py REPLAY_CSV OUT_CSV"""
import csv, random, statistics as st, sys
rows = list(csv.reader(open(sys.argv[1])))
stop = lambda a: abs(float(a[4]) - float(a[5]))
med26 = st.median([stop(a) for a in rows if int(a[0]) >= 20250101])
cost_today = lambda a: 1.36 + (0.5 if a[11] == 'stop' else 0.0)
def by_day(sel, today_cost):
    d = {}
    for a in sel:
        g = float(a[9]) / stop(a)
        c = cost_today(a) / (med26 if today_cost else stop(a))
        d.setdefault(a[0], 0.0); d[a[0]] += g - c
    return [d[k] for k in sorted(d)]
base = by_day([a for a in rows if 20190101 <= int(a[0]) <= 20241231], True)
ref = by_day([a for a in rows if int(a[0]) >= 20250101], False)
rng = random.Random(20261104)
with open(sys.argv[2], 'w') as f:
    f.write('n,p05,p25,p50,p75,p95,ref_2025_26\n')
    for n in range(5, 61, 5):
        sims = sorted(sum(rng.choice(base) for _ in range(n)) for _ in range(4000))
        q = lambda p: sims[int(p * (len(sims) - 1))]
        r = sum(ref[:n]) if len(ref) >= n else float('nan')
        f.write(f'{n},{q(.05):.2f},{q(.25):.2f},{q(.5):.2f},{q(.75):.2f},{q(.95):.2f},{r:.2f}\n')
print(f'median 2025-26 stop {med26:.1f} pts; 2019-24 flag-days {len(base)}, mean {st.mean(base):+.3f} R/flag-day; 2025-26 {len(ref)} days, '
      f'mean {st.mean(ref):+.3f}', file=sys.stderr)
