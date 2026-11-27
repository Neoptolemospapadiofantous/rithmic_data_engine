# metals_grid.py — 2026-11-03: every variant of the 80-variant METALS grid, 2010-01..2024-12 only (no holdout), net and gross
# (before cost) per micro. Context for the walk-forward verdicts — not a selection step. usage: python3 metals_grid.py DATA_DIR
import sys, os, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from metals_sim import *
G, A = pickle.load(open(f'{S}/built.pkl', 'rb')); res = pickle.load(open(f'{S}/res.pkl', 'rb'))
tot = 0; pos = 0
for idea, V in res.items():
    d = A if 'silver_path' in idea else G; c = COST[d['p']]
    rows = []
    for v, tr in V.items():
        x = [(r[0], r[4]) for k, r in tr.items() if '2010' <= str(d['dates'][k])[:4] <= '2024']
        if not x: continue
        net = np.array([a for a, _ in x]); risk = np.array([b for _, b in x])
        rows.append((net.sum(), len(net), (net + c).mean(), ((net + c) / risk).mean(), (net / risk).mean(), (net > 0).mean(), v))
    rows.sort(key=lambda r: -r[0]); tot += len(rows); pos += sum(r[0] > 0 for r in rows)
    print(f"== {idea}: {len(rows)} variants, {sum(r[0]>0 for r in rows)} net-positive 2010-24 (in-sample, full period)")
    for r in rows:
        print(f"   net ${r[0]:+8.0f}  n {r[1]:5d}  gross/trade ${r[2]:+6.2f} ({r[3]:+.3f}R)  net {r[4]:+.3f}R  WR {r[5]:.1%}  {r[6]}")
print(f"TOTAL {tot} variants, {pos} net-positive over 2010-24 in-sample")
