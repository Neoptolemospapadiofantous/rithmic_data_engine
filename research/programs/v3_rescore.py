#!/usr/bin/env python3
"""v3_rescore.py — 2026-11-03, research/preregistered/2026-11-03_v3_rescore.md (founder: "test all").
Re-implements readiness.cpp (standard v2) in Python from the existing walk-forward trade files, checks it reproduces the v2 scorecard,
then applies the v3 PROPOSAL changes that need no rerun (#1 R8 decay, #3 R2 lower bound, #4 R9 by family, #5 R6 NQ-only, #8 R5 latency ×1).
Read-only. Output research/programs/out/v3_rescore.md."""
import csv, math, re, collections, json, glob, os
import numpy as np, pandas as pd
from scipy.stats import norm
ROOT = '/home/theone/Desktop/rithmic_engine'
A = f'{ROOT}/data/readiness/all'
OUT = f'{ROOT}/research/programs/out/v3_rescore.md'

# ---- today's ATR exactly as bars.hpp build_days (ok days, 14 prior RTH ranges, reset after a > 7-day hole)
def atr_now(path):
    df = pd.read_csv(path, header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'], usecols=[0, 2, 3, 4])
    t = df.t.values.astype(np.int64)
    tm = ((t % 86400) // 60 - 1080) % 1440
    keep = tm < 1380
    date = pd.to_datetime((t + 6 * 3600), unit='s').strftime('%Y%m%d').astype(int).values
    df = pd.DataFrame({'date': date[keep], 'tm': tm[keep], 'h': df.h.values[keep], 'l': df.l.values[keep], 'c': df.c.values[keep]})
    r = df[(df.tm >= 930) & (df.tm < 1320)]
    g = r.groupby('date').agg(n=('tm', 'size'), tm0=('tm', 'min'), hi=('h', 'max'), lo=('l', 'min'))
    alld = sorted(df.date.unique())
    ranges, prev, atr = [], None, {}
    for d in alld:
        ok = d in g.index and g.loc[d, 'n'] >= 350 and g.loc[d, 'tm0'] == 930
        if prev is not None:
            gap = (pd.Timestamp(str(d)) - pd.Timestamp(str(prev))).days
            if gap > 7: ranges = []
        if len(ranges) >= 14: atr[d] = sum(ranges[-14:]) / 14
        if ok: ranges.append(g.loc[d, 'hi'] - g.loc[d, 'lo']); prev = d
    lastok = [d for d in alld if d in g.index and g.loc[d, 'n'] >= 350 and g.loc[d, 'tm0'] == 930 and atr.get(d, 0) > 0]
    return atr[lastok[-1]], lastok[-1]

ATR, ATR_DAY = atr_now(f'{ROOT}/data/edge_lab/cache/NQ.csv')

def family(i):
    b = re.sub(r'^(hw_|rg_|vx_|vwd_)', '', i)
    rules = [(r'cascade|casc_', 'cascade'), (r'gap_or_retest|^gor_|_gor', 'gap_retest'), (r'^orbx', 'orbx'), (r'^pdm_', 'pdm'),
             (r'flag5|flag1m', 'flag'), (r'weak_day', 'weak_day'), (r'^strong_open|^so_|late_so', 'strong_open'), (r'box_', 'box'),
             (r'^orb|_orb', 'orb'), (r'^fc[235]_', 'fc'), (r'fomc|cpi|news|nf_rel|bond_shock', 'event'),
             (r'^cal_|opex|turn_of_month|month_end|pre_holiday|^monday|^tue|friday|^fri_|nf_seas|quad_close|weekend', 'calendar'),
             (r'^m1|^scalp_|daily_1005|open_momentum', 'ten_am')]
    for p, f in rules:
        if re.search(p, b): return f
    return b.split('_')[0]

def score(row, inp):
    cost = 1.5
    tr = []
    with open(f"{ROOT}/{inp['wf_file']}") as f:
        rd = csv.reader(f); next(rd)
        for v in rd:
            d = int(v[0]); atr = float(v[10])
            if atr > 0 and 20110701 <= d <= 20261023:
                tr.append((d, float(v[4]), float(v[9]), atr, int(int(v[1]) % 86400 // 60)))
    nostop = sum(1 for x in tr if not x[2] > 0) > len(tr) // 2
    def rof(x): return 0.5 * x[3] if nostop or not x[2] > 0 else x[2]
    def parts(x):
        d, g, s, a, hm = x
        clock = hm in (600, 601); stopped = s > 0 and g <= -0.95 * s
        base = 0.91 + 0.45 + (0.5 if stopped else 0.0); k = (0.010 if clock else 0.002) * ATR
        return base, k, clock
    Z, RR, ZS2, ZS3, D = [], [], [], [], []
    for x in tr:
        base, k, clock = parts(x); c = base + k
        z = x[1] / x[3] - c / ATR
        Z.append(z); RR.append(z * x[3] / rof(x)); D.append(x[0])
        ZS2.append(z - c / ATR)                                         # v2: twice the whole cost
        ZS3.append(x[1] / x[3] - ((2 * base + k) if clock else 2 * c) / ATR)   # v3 #8: latency term ×1 on 10:00 entries
    Z, RR, ZS2, ZS3, D = map(np.array, (Z, RR, ZS2, ZS3, D))
    def pf(v): l = -v[v < 0].sum(); return v[v > 0].sum() / l if l > 0 else 99.0
    wf = (D >= 20110701) & (D <= 20241231); ho = (D >= 20250101) & (D <= 20261023)
    n = wf.sum(); mean = Z[wf].mean() if n else 0; sd = Z[wf].std() if n > 1 else 0
    t = mean / sd * math.sqrt(n) if sd > 0 else 0
    wfR = RR[wf].mean() if n else 0
    def per(a, b): m = (D >= a) & (D <= b); return RR[m].mean() if m.sum() else 0
    e0, e1, e2 = per(20110701, 20151231), per(20160101, 20201231), per(20210101, 20241231)
    yr = collections.defaultdict(float)
    for d, z in zip(D, Z):
        if d <= 20241231: yr[d // 10000] += z
    yp = sum(1 for v in yr.values() if v > 0)
    hn = ho.sum(); hm = Z[ho].mean() if hn else 0; hsd = Z[ho].std() if hn > 1 else 0
    hoT = hm / hsd * math.sqrt(hn) if hsd > 0 else 0
    hoR = RR[ho].mean() if hn else 0; hoRse = RR[ho].std(ddof=1) / math.sqrt(hn) if hn > 1 else float('nan')
    wfRse = RR[wf].std(ddof=1) / math.sqrt(n) if n > 1 else float('nan')
    G = {}
    G['R2'] = 'PASS' if n >= 150 and pf(Z[wf]) >= 1.15 and wfR >= 0.08 else 'FAIL'
    G['R4'] = 'PASS' if e1 > 0 and e2 > 0 and e0 > -0.05 and yr and yp >= 0.6 * len(yr) else 'FAIL'
    zs = ZS2[wf]; G['R5'] = 'PASS' if zs[zs > 0].sum() > -zs[zs < 0].sum() and pf(zs) >= 1.05 else 'FAIL'
    G['R8'] = 'FAIL' if hoT < -1.0 else 'WARN' if hn < 30 else 'PASS' if Z[ho].sum() > 0 else 'WARN'
    G['R9'] = 'PASS' if t >= 3.0 else 'WARN' if t >= 2.5 else 'FAIL'
    V = {}
    lb80 = wfR - 0.8416 * wfRse if n > 1 else -1
    V['R2'] = 'PASS' if n >= 150 and pf(Z[wf]) >= 1.15 and wfR >= 0.05 and lb80 >= 0 else 'FAIL'
    zs = ZS3[wf]; V['R5'] = 'PASS' if zs[zs > 0].sum() > -zs[zs < 0].sum() and pf(zs) >= 1.05 else 'FAIL'
    decay = hn >= 2 and hoR < wfR - 2 * hoRse
    V['R8'] = 'FAIL' if decay else G['R8']
    N = FAMN[family(row['id'])]; bar = max(2.5, norm.ppf(1 - 0.025 / N))
    V['R9'] = 'PASS' if t >= bar else 'WARN' if t >= 2.5 else 'FAIL'
    num = dict(n=n, wfR=wfR, lb80=lb80, t=t, hn=hn, hoR=hoR, hoRse=hoRse, decay=decay, bar=bar, N=N,
               pf_s2=pf(ZS2[wf]), pf_s3=pf(ZS3[wf]), n1000=int(sum(1 for x, w in zip(tr, wf) if w and x[4] in (600, 601))),
               ho_pf=pf(Z[ho]), wf_pf=pf(Z[wf]))
    return G, V, num

def level(g):
    if any(g[k] == 'FAIL' for k in ['R%d' % i for i in range(1, 10)]): return 'NOT READY'
    if g['R10'] != 'PASS': return 'RESEARCH-READY'
    return 'LIVE-READY' if g['R11'] == 'PASS' and g['R12'] == 'PASS' else 'BUILD-READY'

rows = list(csv.DictReader(open(f'{A}/scorecard.csv')))
inp = {r['id']: r for r in csv.DictReader(open(f'{A}/inputs.tsv'), delimiter='\t')}
FAMN = collections.Counter(family(r['id']) for r in rows)
# #5: NQ-only declarations in spec text
nqonly = []
pat = re.compile(r'nq[- ]only|nq[- ]specific|only in nq|nasdaq(-100)? (index )?rebal|mega[- ]cap|nasdaq[- ]only', re.I)
for f in glob.glob(f'{A}/specs/*.json'):
    s = json.load(open(f)); txt = (s.get('name', '') + ' ' + s.get('why', ''))
    if pat.search(txt): nqonly.append(os.path.basename(f)[:-5])

mism, res = [], []
for r in rows:
    G, V, num = score(r, inp[r['id']])
    for k in G:
        if G[k] != r[k]: mism.append((r['id'], k, r[k], G[k]))
    g2 = {k: r[k] for k in r if re.fullmatch(r'R\d+', k)}
    g3 = dict(g2); g3.update(V)
    if r['id'] in nqonly and g3['R6'] == 'FAIL': g3['R6'] = 'WARN'
    res.append((r['id'], g2, g3, num, level(g2), level(g3), r['level']))

L = []
L.append('# Readiness v3 (PROPOSAL) vs v2 — side-by-side re-score, 2026-11-03\n')
L.append(f'Pre-registration: research/preregistered/2026-11-03_v3_rescore.md · program research/programs/v3_rescore.py · '
         f'today ATR {ATR:.1f} (last ok day {ATR_DAY}). Approximation: #1 decay, #3 R2 bound, #4 R9 family, #5 R6 NQ-only, #8 R5 latency ×1 '
         'computed; #2 holdout leak, #6 book R11, #7 one cost NOT computed (need edge_lab reruns).\n')
L.append(f'**Step 0 — reproduction of v2:** {len(rows)} setups, {len(mism)} gate mismatches between this Python port and the v2 scorecard'
         + (' (listed at the end).' if mism else ' — exact.') + f' Level check: {sum(1 for x in res if x[4] != x[6])} level mismatches.\n')
order = ['NOT READY', 'RESEARCH-READY', 'BUILD-READY', 'LIVE-READY']
c2 = collections.Counter(x[4] for x in res); c3 = collections.Counter(x[5] for x in res)
L.append('## Counts per level\n\n| level | v2 | v3 (approx) |\n|---|---|---|')
for o in order: L.append(f'| {o} | {c2[o]} | {c3[o]} |')
L.append('\n## Gate flips (whether or not the level moves)\n\n| gate | change | v2 PASS→v3 FAIL | v2 FAIL→v3 PASS | other flips |\n|---|---|---|---|---|')
for k, nm in (('R2', '#3 lower bound'), ('R5', '#8 latency ×1'), ('R8', '#1 decay'), ('R9', '#4 family bar'), ('R6', '#5 NQ-only')):
    pf_ = sum(1 for x in res if x[1][k] == 'PASS' and x[2][k] == 'FAIL'); fp = sum(1 for x in res if x[1][k] == 'FAIL' and x[2][k] == 'PASS')
    ot = collections.Counter(f'{x[1][k]}→{x[2][k]}' for x in res if x[1][k] != x[2][k] and not ({x[1][k], x[2][k]} == {'PASS', 'FAIL'}))
    L.append(f'| {k} | {nm} | {pf_} | {fp} | {", ".join(f"{a} {b}" for a, b in ot.items()) or "—"} |')
L.append(f'\n#5: spec texts declaring an NQ-only flow: {", ".join(nqonly) if nqonly else "none"} → R6 unchanged everywhere.')
L.append(f'#8: setups with any 10:00-minute entries in the walk-forward: {sum(1 for x in res if x[3]["n1000"] > 0)}.\n')
ch = [x for x in res if x[4] != x[5]]
L.append(f'## Every setup whose level changes ({len(ch)})\n')
L.append('| setup | family (N, bar) | v2 → v3 | gates that moved | wf R (80 % LB) | t | holdout n, R (± SE) | stress PF v2 → v3 |\n|---|---|---|---|---|---|---|---|')
for x in sorted(ch, key=lambda x: (x[5], x[0])):
    i, g2, g3, n = x[0], x[1], x[2], x[3]
    mv = ', '.join(f'{k} {g2[k]}→{g3[k]}' for k in g3 if g2[k] != g3[k])
    L.append(f'| {i} | {family(i)} ({n["N"]}, {n["bar"]:.2f}) | {x[4]} → {x[5]} | {mv} | {n["wfR"]:+.3f} ({n["lb80"]:+.3f}) | {n["t"]:.2f} | '
             f'{n["hn"]}, {n["hoR"]:+.3f} (±{n["hoRse"]:.3f}) | {n["pf_s2"]:.2f} → {n["pf_s3"]:.2f} |')
L.append('\n## R9 label changes without a level change (PASS↔WARN; WARN means R12 needs 80 forward trades)\n')
r9 = [x for x in res if x[1]['R9'] != x[2]['R9'] and x[4] == x[5] and x[5] != 'NOT READY']
for x in sorted(r9, key=lambda x: x[0]): L.append(f'- {x[0]} ({family(x[0])}, N {x[3]["N"]}, bar {x[3]["bar"]:.2f}, t {x[3]["t"]:.2f}): R9 {x[1]["R9"]} → {x[2]["R9"]}')
L.append('\n## Families (N setups → Bonferroni bar)\n\n' + ', '.join(f'{f} {n} ({max(2.5, norm.ppf(1 - 0.025 / n)):.2f})' for f, n in FAMN.most_common()))
L.append('\n## Named cases\n')
for nm in ('gap_or_retest', 'weak_day_long', 'monday_long', 'm3_volctl_close', 'scalp_m1_1000', 'cascade_gap_agree', 'm1_10am_wide'):
    for x in res:
        if x[0] == nm:
            n = x[3]
            L.append(f'- **{nm}**: v2 {x[4]} → v3 {x[5]}; wf {n["wfR"]:+.3f} R (LB80 {n["lb80"]:+.3f}), t {n["t"]:.2f} (family bar {n["bar"]:.2f}), '
                     f'holdout n {n["hn"]} {n["hoR"]:+.3f} R ± {n["hoRse"]:.3f} → decay {"YES" if n["decay"] else "no"}, stress PF {n["pf_s2"]:.2f} → {n["pf_s3"]:.2f}; '
                     f'v3 gates ' + ' '.join(f'{k}:{x[2][k][0]}' for k in ['R%d' % j for j in range(1, 10)]))
if mism:
    L.append('\n## Reproduction mismatches\n'); [L.append(f'- {a} {b}: scorecard {c}, port {d}') for a, b, c, d in mism[:200]]
open(OUT, 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[:30]))
