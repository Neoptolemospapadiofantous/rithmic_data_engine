#!/usr/bin/env python3
"""fleet_history_mine.py — research/preregistered/2026-11-03_fleet_history_mine.md. Read-only, streams the export once."""
import csv, math, collections
SRC = '/home/theone/starnet-work/rithmic_engine/research_data'
want = {'nq_bars_m1', 'nq_bars', 'nq_hist', 'tradeify'}
S = collections.defaultdict(lambda: collections.defaultdict(list))   # sid -> period -> [daily pnl]
T = collections.defaultdict(lambda: collections.Counter())
with open(f'{SRC}/daily_pnl_1full.csv') as f:
    r = csv.reader(f); next(r)
    for lab, sid, sym, d, tr, w, pts, usd, worst, mae in r:
        if lab not in want: continue
        p = float(pts)
        if lab == 'nq_bars_m1': per = 'S1a' if d < '2016-01-01' else 'S1b'
        elif lab == 'nq_bars':
            if d < '2021-06-01': continue
            per = 'S2'
        elif lab == 'nq_hist': per = 'S3'
        else: per = 'S4'
        S[sid][per].append(p); T[sid][per] += int(tr)
LB = {}
with open(f'{SRC}/leaderboard_365d_session.csv') as f:
    for row in csv.DictReader(f): LB[row['strategy_id']] = row
def pf(x):
    g = sum(v for v in x if v > 0); l = -sum(v for v in x if v < 0); return g / l if l > 0 else float('inf')
def tstat(x):
    n = len(x)
    if n < 3: return 0.0
    m = sum(x) / n; sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1)); return m / (sd / math.sqrt(n)) if sd > 0 else 0.0
s1 = []; seen = {}
for sid, P in S.items():
    a, b = P.get('S1a', []), P.get('S1b', []); x = a + b
    if T[sid]['S1a'] + T[sid]['S1b'] < 200 or not a or not b: continue
    if pf(x) >= 1.25 and tstat(x) >= 3.5 and sum(a) > 0 and sum(b) > 0:
        key = (round(sum(x), 3), len(x))
        if key in seen: continue
        seen[key] = sid; s1.append(sid)
print(f'strategies with S1 data: {sum(1 for s in S if S[s].get("S1a"))}; pass S1: {len(s1)}')
s2 = [s for s in s1 if S[s].get('S2') and sum(S[s]['S2']) > 0 and pf(S[s]['S2']) >= 1.10]
s3 = [s for s in s2 if S[s].get('S3') and sum(S[s]['S3']) > 0 and pf(S[s]['S3']) >= 1.10]
print(f'pass S2: {len(s2)}; pass S3: {len(s3)}')
print('\nS1 passers (top 25 by S1 t): S1 n/PF/t/pts-per-day | S2 PF/sum | S3 PF/sum | S4 forward sum (days) | live_runnable')
for s in sorted(s1, key=lambda s: -tstat(S[s]['S1a'] + S[s]['S1b']))[:25]:
    x = S[s]['S1a'] + S[s]['S1b']; s2x = S[s].get('S2', []); s3x = S[s].get('S3', []); s4x = S[s].get('S4', [])
    lr = LB.get(s, {}).get('live_runnable', '?')
    print(f'  {s[:44]:44} {T[s]["S1a"]+T[s]["S1b"]:5d}/{pf(x):4.2f}/{tstat(x):4.1f}/{sum(x)/len(x):+5.2f} | {pf(s2x) if s2x else float("nan"):4.2f}/{sum(s2x):+7.1f} | '
          f'{pf(s3x) if s3x else float("nan"):4.2f}/{sum(s3x):+7.1f} | {sum(s4x):+7.1f} ({len(s4x)}) | {lr}  {"SURVIVOR" if s in s3 else ""}')
print('\nSURVIVORS (S1-S3):')
for s in s3:
    x = S[s]['S1a'] + S[s]['S1b']
    print(f'  {s} | S1 PF {pf(x):.2f} t {tstat(x):.1f} | S2 PF {pf(S[s]["S2"]):.2f} | S3 PF {pf(S[s]["S3"]):.2f} sum {sum(S[s]["S3"]):+.1f} | fwd {sum(S[s].get("S4", [])):+.1f} ({len(S[s].get("S4", []))} d) | live_runnable {LB.get(s, {}).get("live_runnable", "?")}')
