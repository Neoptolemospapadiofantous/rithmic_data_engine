#!/usr/bin/env python3
"""flagimp_exit_score.py (2026-11-08, research/preregistered/2026-11-08_flagimp_exit.md) — scores the exit variants of the 1-minute
gap-side wick flag against the base (out/flagimp_exit/*.csv from flagimp_exit.cpp). 1 NQ: $ = pts*20 - 5; R = (pts-0.25)/|entry-stop|.
Daily paired difference variant - base over every session where either trades; t, two-sided normal p, Holm over the 6 counted variants."""
import csv, math, os, sys
from collections import defaultdict
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'flagimp_exit')
PER = [('DISC 2010-07..2019-12', 20100701, 20191231), ('CONF 2020-01..2026-11', 20200101, 20261106)]
YEARS = {PER[0][0]: (20191231 - 20100701) / 10000 + 0.5, PER[1][0]: 6 + 310 / 365}   # 9.5 y / 6.85 y
VARS = [('V1 thirds 1R/1x/2x pole', 'v1_third'), ('V2 runner 1/2 at pole, rest BE to 15:55', 'v2_runner'),
        ('V3 5m close back in flag after +1R', 'v3_inside5'), ('V4 time exit 11:30', 'v4_t1130'),
        ('V5 time exit 13:00', 'v5_t1300'), ('V6 target 2x pole', 'v6_tgt2')]
DESC = [('d  time exit 12:00 (descriptive)', 'd_t1200'), ('d  split 1/2@1x+1/2@1.5x (descriptive)', 'd_split')]
def load(name):
    rows = []
    for r in csv.reader(open(os.path.join(O, name + '.csv'))):
        d = int(r[0]); ent, stp, pts = float(r[4]), float(r[5]), float(r[9])
        rows.append(dict(d=d, side=r[2], hhmm=r[3], ent=ent, R=abs(ent - stp), pts=pts, usd=pts * 20 - 5, rr=(pts - 0.25) / max(abs(ent - stp), 0.25),
                         reason=r[11], exitpx=float(r[8])))
    return rows
def stats(rows, a, b):
    s = [x for x in rows if a <= x['d'] <= b]
    n = len(s)
    if not n: return dict(n=0, win=0, usd=0, rr=0)
    return dict(n=n, win=100 * sum(x['usd'] > 0 for x in s) / n, usd=sum(x['usd'] for x in s), rr=sum(x['rr'] for x in s) / n)
def daily(rows):
    m = defaultdict(float)
    for x in rows: m[x['d']] += x['usd']
    return m
def paired(bd, vd, a, b):
    days = sorted(k for k in set(bd) | set(vd) if a <= k <= b)
    df = [vd.get(k, 0.0) - bd.get(k, 0.0) for k in days]
    n = len(df); mu = sum(df) / n; sd = math.sqrt(sum((x - mu) ** 2 for x in df) / (n - 1)) if n > 1 else 0
    t = mu / (sd / math.sqrt(n)) if sd > 0 else 0.0
    p = math.erfc(abs(t) / math.sqrt(2))
    return dict(days=n, mean=mu, sum=sum(df), t=t, p=p)
base = load('base'); bd = daily(base)
out = []
def P(s=''): out.append(s); print(s)
P('flagimp_exit — 1m gap-side wick flag (arm D, wf_tfs 1, 09:45-11:00), exits. 1 NQ, $5 cost a trade.')
P(f"{'variant':44s} {'period':22s} {'trades':>6s} {'win%':>5s} {'$ 1NQ':>9s} {'$/yr':>8s} {'R/tr':>6s} | {'d$/sess':>7s} {'d$ sum':>8s} {'t':>6s} {'p':>6s}")
def row(label, rows, counted):
    res = {}
    for pn, a, b in PER:
        st = stats(rows, a, b)
        pr = paired(bd, daily(rows), a, b) if rows is not base else None
        res[pn] = (st, pr)
        tail = f"| {pr['mean']:7.2f} {pr['sum']:8.0f} {pr['t']:6.2f} {pr['p']:6.3f}" if pr else '|'
        P(f"{label:44s} {pn:22s} {st['n']:6d} {st['win']:5.1f} {st['usd']:9.0f} {st['usd']/YEARS[pn]:8.0f} {st['rr']:6.3f} {tail}")
    return res
row('BASE measured move', base, False)
R = {}
for lab, f in VARS: R[lab] = row(lab, load(f), True)
for lab, f in DESC: row(lab, load(f), False)
# Holm over 6 counted, on confirmation p
conf = PER[1][0]; disc = PER[0][0]
ps = sorted(((R[l][conf][1]['p'], l) for l, _ in VARS))
holm = {}; run = 0
for i, (p, l) in enumerate(ps):
    adj = min(1.0, (len(ps) - i) * p); run = max(run, adj); holm[l] = run
P(); P('VERDICTS (pass = diff > 0 both periods AND (conf t >= 2 OR Holm p < 0.05) AND conf $/yr >= base):')
bconf = stats(base, PER[1][1], PER[1][2])['usd']
for l, _ in VARS:
    dd, cc = R[l][disc][1], R[l][conf][1]
    ok = dd['mean'] > 0 and cc['mean'] > 0 and (cc['t'] >= 2 or holm[l] < 0.05) and R[l][conf][0]['usd'] >= bconf
    P(f"  {l:44s} disc d {dd['mean']:+7.2f}/sess (t {dd['t']:+.2f})  conf d {cc['mean']:+7.2f}/sess (t {cc['t']:+.2f}, Holm p {holm[l]:.3f})  -> {'PASS' if ok else 'FAIL'}")
# late-session decomposition for time exits: base P&L that the cut removes = base - variant on the affected trades
P(); P('Where the base edge lives (base trades still open at the cut; their $ under the base vs under the cut):')
for lab, f in [('11:30', 'v4_t1130'), ('12:00', 'd_t1200'), ('13:00', 'v5_t1300')]:
    v = load(f)
    for pn, a, b in PER:
        vv = [x for x in v if a <= x['d'] <= b and x['reason'] == 'time']
        P(f"  cut {lab} {pn}: {len(vv)} trades cut, $ at the cut {sum(x['usd'] for x in vv):+.0f}; whole-variant diff vs base {paired(bd, daily(v), a, b)['sum']:+.0f}")
# exit reasons per variant
P(); P('Exit reasons (all years):')
for lab, f in [('BASE', 'base')] + VARS + DESC:
    rs = defaultdict(int)
    for x in load(f): rs[x['reason']] += 1
    P(f"  {lab:44s} " + ', '.join(f"{k} {v}" for k, v in sorted(rs.items())))
# per-year diff for the counted variants
P(); P('Per-year $ difference vs base (1 NQ):')
yrs = sorted({x['d'] // 10000 for x in base})
P(f"  {'variant':44s} " + ' '.join(f"{y:>6d}" for y in yrs))
for lab, f in VARS + DESC:
    vd = daily(load(f))
    P(f"  {lab:44s} " + ' '.join(f"{paired(bd, vd, y*10000+101, y*10000+1231)['sum']:6.0f}" for y in yrs))
P(f"  {'BASE $':44s} " + ' '.join(f"{stats(base, y*10000+101, y*10000+1231)['usd']:6.0f}" for y in yrs))
open(os.path.join(O, 'score.txt'), 'w').write('\n'.join(out) + '\n')
