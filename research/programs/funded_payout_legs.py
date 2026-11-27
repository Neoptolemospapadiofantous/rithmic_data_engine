#!/usr/bin/env python3
"""funded_payout_legs.py — research/preregistered/2026-11-03_funded_payout_legs.md. Read-only.
Funded-phase legs chosen on the funded objective directly: every research-ready setup (+ the incumbent hw_gap_or_retest_rr075_s1),
sizes 1-3 MNQ, and pairs of the 20 best singles, through a fresh Lucid Flex 50K FUNDED account (DLL flatten fixed), choice 2016-20 starts,
judge 2022-24 starts, edge kept 100 / 50 / 0 %, quarter-block bootstrap of the paired difference vs the incumbent."""
import csv, statistics as st, random, subprocess, datetime as dt, itertools
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all'
COST, STOPX, REF = 1.36, 0.5, 307.0
INC = 'hw_gap_or_retest_rr075_s1'

def sessions():
    out = subprocess.run(['awk', '-F,', 'NR>1 && $1%86400==34200 {print $1}', f'{ROOT}/data/edge_lab/cache/NQ.csv'],
                         capture_output=True, text=True).stdout.split()
    return sorted({int(dt.datetime.fromtimestamp(int(e), dt.UTC).strftime('%Y%m%d')) for e in out})
SES = sessions(); IDX = {d: i for i, d in enumerate(SES)}; NS = len(SES)

def load(i):
    T = {}
    for r in csv.DictReader(open(f'{A}/reports/{i}__full.wf_trades.csv')):
        d = int(r['date'])
        if d not in IDX: continue
        k = REF / float(r['atr']); g = float(r['gross_pts']); sp = float(r['stop_pts']); ent = int(float(r['entry_epoch']))
        stopped = sp > 0 and g <= -sp + 0.01
        net = g * k - COST - (STOPX if stopped else 0.0)
        dip = min(min(0.0, float(r['mae'])) * k - COST, net)
        if d not in T or ent < T[d][0]: T[d] = (ent, net, dip)
    return T

ids = [r['id'] for r in csv.DictReader(open(f'{A}/scorecard.csv')) if r['level'] == 'RESEARCH-READY']
if INC not in ids: ids.append(INC)
RAW = {i: load(i) for i in ids}
YM = {i: {} for i in ids}
for i, T in RAW.items():
    by = {}
    for d, v in T.items(): by.setdefault(d // 10000, []).append(v[1])
    YM[i] = {y: st.mean(v) for y, v in by.items()}

def series(legs, keep):
    """per session: (net pts, dip pts) for 1 MNQ, or None; one trade a day, earliest entry."""
    S = [None] * NS
    best = [None] * NS
    for i in legs:
        for d, (ent, net, dip) in RAW[i].items():
            j = IDX[d]; c = (1 - keep) * YM[i][d // 10000]
            if best[j] is None or ent < best[j]: best[j] = ent; S[j] = (net - c, dip - c)
    return S

F = dict(start=50000, dd=2000, dll=1200, lock_at=2100, wday=150, cap=2000, pmin=500, split=0.9)
def funded(S, i0, q, H=252):
    bal = peak = F['start']; locked = False; wins = 0; cyc0 = bal; paid = 0.0; npay = 0
    for j in range(i0, min(i0 + H, NS)):
        x = S[j]
        if x is None: continue
        p = x[0] * 2 * q; dip = x[1] * 2 * q
        if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']
        floor = F['start'] + 100 if locked else peak - F['dd']
        if bal + dip <= floor: return paid, npay, (2 if npay == 0 else 1)
        bal += p; peak = max(peak, bal); locked = locked or bal - F['start'] > F['lock_at']
        wins += p >= F['wday']
        if wins >= 5 and bal - cyc0 > 0:
            amt = min(F['cap'], 0.5 * (bal - F['start']))
            if amt >= F['pmin']: bal -= amt; paid += amt * F['split']; npay += 1; wins = 0; cyc0 = bal; locked = True
    return paid, npay, 0

def starts(lo, hi): return [i for i in range(0, NS, 5) if lo <= SES[i] <= hi and i + 252 <= NS]
CH = starts(20160101, 20201231); JU = starts(20220101, 20241231)
def run(S, q, ST):
    R = [funded(S, i, q) for i in ST]
    return dict(paid=st.mean(r[0] for r in R), pays=st.mean(r[1] for r in R), breach=100 * st.mean(r[2] > 0 for r in R), b0=100 * st.mean(r[2] == 2 for r in R), per=[r[0] for r in R])
def dayst(S, q, lo, hi):
    v = [S[j][0] * 2 * q for j in range(NS) if S[j] and lo <= SES[j] <= hi]
    if not v: return 0, 0, 0
    yrs = (hi // 10000 - lo // 10000 + 1)
    return 100 * sum(x >= 150 for x in v) / len(v), len(v) / yrs, st.mean([x for x in v if x < 0] or [0])

out = []
def P(s=''): print(s, flush=True); out.append(s)
P(f'sessions {NS} {SES[0]}..{SES[-1]}; choice starts {len(CH)} (2016-20), judge starts {len(JU)} (2022-24); candidates {len(ids)}')
# ---- singles on the CHOICE window, edge 50 %
SING = []
for i in ids:
    S = series([i], 0.5)
    for q in (1, 2, 3):
        r = run(S, q, CH); SING.append((r['paid'], -r['breach'], i, q, r))
SING.sort(reverse=True)
P('\n== singles, CHOICE 2016-20, edge 50 %: top 25 (paid $ / payouts / breach % | P(day>=150) % / trades/yr / avg loss day $, 2016-21)')
for paid, _, i, q, r in SING[:25]:
    pd, ty, al = dayst(series([i], 0.5), q, 20160101, 20211231)
    P(f'  {i:42} {q} MNQ  {paid:6.0f} / {r["pays"]:.2f} / {r["breach"]:3.0f} | {pd:4.1f} / {ty:5.1f} / {al:6.0f}')
inc = [x for x in SING if x[2] == INC]
for paid, _, i, q, r in inc: P(f'  incumbent {i} {q} MNQ: {paid:6.0f} / {r["pays"]:.2f} / {r["breach"]:3.0f} | ' + ' / '.join(f'{x:.1f}' for x in dayst(series([i], 0.5), q, 20160101, 20211231)) + f'  rank {SING.index((paid, _, i, q, r)) + 1}')
# ---- pairs from the top 20 distinct singles (best size each)
top = []
for paid, _, i, q, r in SING:
    if i not in top: top.append(i)
    if len(top) == 20: break
PAIR = []
for a, b in itertools.combinations(top, 2):
    S = series([a, b], 0.5)
    for q in (1, 2, 3):
        r = run(S, q, CH); PAIR.append((r['paid'], -r['breach'], (a, b), q, r))
PAIR.sort(reverse=True)
P('\n== pairs (top-20 singles), CHOICE 2016-20, edge 50 %: top 10')
for paid, _, ab, q, r in PAIR[:10]: P(f'  {ab[0]} + {ab[1]}  {q} MNQ  {paid:6.0f} / {r["pays"]:.2f} / {r["breach"]:3.0f}')
# ---- choice (objective; ties within $25 → lower breach)
allc = [(p, b, (x if isinstance(x, tuple) else (x,)), q) for p, b, x, q, _ in SING + PAIR]
allc.sort(key=lambda z: -z[0]); bestp = allc[0][0]
tie = [z for z in allc if z[0] >= bestp - 25]; tie.sort(key=lambda z: (-z[1], -z[0]))
CHO = tie[0]; legs, qc = list(CHO[2]), CHO[3]
P(f'\nCHOSEN: {" + ".join(legs)} at {qc} MNQ (choice paid {CHO[0]:.0f}, breach {-CHO[1]:.0f} %); options searched {len(allc)}')

def boot_diff(a, b, ST, n=2000):
    q = [SES[i] // 10000 * 10 + (SES[i] // 100 % 100 - 1) // 3 for i in ST]
    Q = sorted(set(q)); G = {k: [x - y for x, y, z in zip(a, b, q) if z == k] for k in Q}
    rnd = random.Random(7); m = []
    for _ in range(n):
        s = [v for _ in Q for v in G[rnd.choice(Q)]]; m.append(st.mean(s))
    m.sort(); return st.mean(x - y for x, y in zip(a, b)), m[int(0.05 * n)], m[int(0.95 * n)]
def boot_mean(a, ST, n=2000): return boot_diff(a, [0] * len(a), ST, n)

P('\n== JUDGE 2022-24 starts (paths to 2025-12): paid $ [90 % quarter-block CI] / payouts / breach % | P(day>=150) / trades/yr / avg loss $ (2022-25)')
for keep in (1.0, 0.5, 0.0):
    Sc = series(legs, keep); Si = series([INC], keep)
    rc = run(Sc, qc, JU); ri = run(Si, 2, JU)
    mc = boot_mean(rc['per'], JU); mi = boot_mean(ri['per'], JU); df = boot_diff(rc['per'], ri['per'], JU)
    dc = dayst(Sc, qc, 20220101, 20251231); di = dayst(Si, 2, 20220101, 20251231)
    P(f' edge {int(keep*100):3d} %  chosen   {rc["paid"]:6.0f} [{mc[1]:5.0f},{mc[2]:5.0f}] / {rc["pays"]:.2f} / {rc["breach"]:3.0f} ({rc["b0"]:3.0f} before a payout) | {dc[0]:4.1f} / {dc[1]:5.1f} / {dc[2]:6.0f}')
    P(f'             incumbent {ri["paid"]:6.0f} [{mi[1]:5.0f},{mi[2]:5.0f}] / {ri["pays"]:.2f} / {ri["breach"]:3.0f} ({ri["b0"]:3.0f} before a payout) | {di[0]:4.1f} / {di[1]:5.1f} / {di[2]:6.0f}')
    P(f'             chosen − incumbent {df[0]:+6.0f} [{df[1]:+5.0f},{df[2]:+5.0f}]')
# incumbent at 1 / 3 MNQ and the top-5 singles, judge, 50 % (context only — not a second choice)
P('\n== context, JUDGE edge 50 %: incumbent sizes and the choice-window top-5 singles')
for q in (1, 3): r = run(series([INC], 0.5), q, JU); P(f'  incumbent {q} MNQ  {r["paid"]:6.0f} / {r["pays"]:.2f} / {r["breach"]:3.0f}')
for paid, _, i, q, r0 in SING[:5]:
    r = run(series([i], 0.5), q, JU); P(f'  {i:42} {q} MNQ  {r["paid"]:6.0f} / {r["pays"]:.2f} / {r["breach"]:3.0f}')
open(f'{ROOT}/research/programs/out/funded_payout_legs.txt', 'w').write('\n'.join(out) + '\n')
