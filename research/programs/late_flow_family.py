#!/usr/bin/env python3
"""late_flow_family.py — research/preregistered/2026-11-03_late_flow_family.md. Read-only.
Late-day forced-flow family scored as ONE hypothesis: pooled walk-forward trades (one a day, earliest entry), family-adjusted bar,
eras, sign-randomisation control, risk fit at 1 MNQ."""
import csv, json, glob, math, random, statistics as st, datetime as dt
from statistics import NormalDist
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'
REF = 307.0
FAM = ['bdh_1550', 'exhaustion_fade', 'exhaustion_fade__tape_rev', 'fri_pm_go', 'friday_derisk', 'half_hour_last', 'last_hour',
       'last_hour_all', 'late_hv_pool', 'm3_volctl_close', 'm4_eod_delta', 'm6_qr_gao_vix', 'opex_pm_fade', 'opex_pm_go', 'p2_cont1400',
       'p2_cont1400_ss', 'quad_close', 'rv_close', 'ta_letf_1545_close', 'ta_letf_1550_close', 'td_afternoon', 'w2_mend_close',
       'wi_on_lasthalf', 'x23_intraday_mom', 'x23_letf_close_1530', 'x23_letf_close_1545']
SCRATCH = {'practitioner P2 (1 / 1.5 / 2 %)': 3, 'm3_volctl_d2': 4, 'm3_cta_close': 4}
POOLS = {'A': ['p2_cont1400', 'm3_volctl_close', 'x23_letf_close_1545'],
         'B': ['p2_cont1400', 'm3_volctl_close', 'x23_letf_close_1545', 'x23_letf_close_1530', 'last_hour'],
         'C': [i for i in FAM if i not in ('late_hv_pool', 'p2_cont1400_ss', 'last_hour_all', 'exhaustion_fade__tape_rev', 'quad_close')]}
out = []
def P(s=''): print(s, flush=True); out.append(s)

nvar = 0
for i in FAM:
    d = json.load(open(f'{ROOT}/research/ideas/{i}.json'))
    nvar += math.prod(len(v) if isinstance(v, list) else 1 for v in (d.get('params') or {}).values())
n_ideas = len(FAM) + len(SCRATCH); n_var = nvar + sum(SCRATCH.values())
def zbar(n): return NormalDist().inv_cdf(1 - 0.05 / n)
P(f'family count: {len(FAM)} spec ids + {len(SCRATCH)} scratch ideas = {n_ideas} ideas; {n_var} variants')
P(f'bars: R9 t >= 3.00; family-adjusted (one-sided Bonferroni 0.05/{n_ideas} ideas) z >= {zbar(n_ideas):.2f}; over {n_var} variants z >= {zbar(n_var):.2f}')

def load(i):
    T = {}
    try: rows = list(csv.DictReader(open(f'{A}/{i}__full.wf_trades.csv')))
    except FileNotFoundError: return None
    for r in rows:
        d = int(r['date']); ent = int(float(r['entry_epoch']))
        if d not in T or ent < T[d]['ent']:
            T[d] = dict(ent=ent, g=float(r['gross_pts']), sp=float(r['stop_pts']), atr=float(r['atr']), mae=float(r['mae']), id=i)
    return T
RAW = {i: load(i) for i in FAM}
P('members with a WF trade file: ' + ', '.join(f'{i} ({len(T)})' for i, T in RAW.items() if T))
P('no WF file (not scored by readiness): ' + ', '.join(i for i, T in RAW.items() if not T))

def pool(ids):
    D = {}
    for i in ids:
        for d, t in (RAW[i] or {}).items():
            if d not in D or t['ent'] < D[d]['ent']: D[d] = t
    return D
def nets(D, cost, sign=None):
    rows = []
    for d, t in sorted(D.items()):
        k = REF / t['atr']; g = t['g'] if sign is None else t['g'] * sign[d]
        stopped = t['sp'] > 0 and g <= -t['sp'] + 0.01
        n = g * k - cost - (0.5 if stopped else 0)
        rows.append((d, n, n / REF, (t['sp'] * k) if t['sp'] > 0 else 0.5 * REF, t))
    return rows
def tstat(x): return st.mean(x) / (st.stdev(x) / math.sqrt(len(x))) if len(x) > 2 and st.stdev(x) > 0 else 0.0
ERAS = (('2011-18', 20110101, 20181231), ('2019-24', 20190101, 20241231), ('holdout 2025-26', 20250101, 20261231))
SES = None
def sessions():
    import subprocess
    o = subprocess.run(['awk', '-F,', 'NR>1 && $1%86400==34200 {print $1}', f'{ROOT}/data/edge_lab/cache/NQ.csv'], capture_output=True, text=True).stdout.split()
    return sorted({int(dt.datetime.fromtimestamp(int(e), dt.UTC).strftime('%Y%m%d')) for e in o})
SES = [d for d in sessions() if 20110101 <= d <= 20261231]

def report(name, ids, cost, ctrl=False):
    D = pool(ids); R = nets(D, cost)
    R = [r for r in R if r[0] >= 20110101]
    x = [r[2] for r in R]; rr = [r[1] / r[3] for r in R]; usd = [r[1] * 2 for r in R]
    yrs = len({r[0] // 10000 for r in R})
    P(f'  pool {name} cost {cost:.2f}: n {len(R)} ({len(R)/ (len(SES)/252):.0f}/yr), net {st.mean([r[1] for r in R]):+.2f} pts/trade today-size = ${st.mean(usd):+.1f}/MNQ, '
      f'R {st.mean(rr):+.4f}, t {tstat(x):.2f}, PF {sum(v for v in usd if v > 0) / -sum(v for v in usd if v < 0):.2f}, '
      f'years+ {sum(1 for y in {r[0]//10000 for r in R} if sum(v[1] for v in R if v[0]//10000 == y) > 0)}/{yrs}')
    for g, lo, hi in ERAS:
        e = [r for r in R if lo <= r[0] <= hi]
        if e: P(f'      {g:16} n {len(e):4d}  ${st.mean(r[1]*2 for r in e):+6.1f}/MNQ  R {st.mean(r[1]/r[3] for r in e):+.4f}  t {tstat([r[2] for r in e]):+.2f}')
    mix = {}
    for r in R: mix[r[4]['id']] = mix.get(r[4]['id'], 0) + 1
    P('      trades by member: ' + ', '.join(f'{k} {v}' for k, v in sorted(mix.items(), key=lambda z: -z[1])))
    if ctrl:
        rnd = random.Random(11); t0 = tstat(x); hit = 0
        for _ in range(2000):
            sg = {d: rnd.choice((1, -1)) for d in D}
            hit += tstat([r[2] for r in nets(D, cost, sg) if r[0] >= 20110101]) >= t0
        P(f'      sign-randomisation: {100 * hit / 2000:.1f} % of 2,000 random-direction pools reach t >= {t0:.2f}')
        stops = sorted(r[3] * 2 for r in R)
        P(f'      stop at 1 MNQ today-size: mean ${st.mean(stops):.0f}, 95th pct ${stops[int(0.95*len(stops))]:.0f}  (R11: ≤ $400)')
        by = {r[0]: r[1] * 2 for r in R}; daily = [by.get(d, 0.0) for d in SES]
        rnd = random.Random(5); dds = []
        for _ in range(2000):
            eq = pk = mdd = 0.0
            for _ in range(252):
                eq += rnd.choice(daily); pk = max(pk, eq); mdd = max(mdd, pk - eq)
            dds.append(mdd)
        dds.sort(); P(f'      95th-pct one-year max drawdown at 1 MNQ: ${dds[int(0.95*2000)]:.0f} (R11: ≤ $1,000); median ${dds[1000]:.0f}; '
                      f'mean year ${st.mean(daily)*252:+.0f}')
    return tstat(x)

for cost, lab in ((1.36, 'MAIN 1.36'), (0.91 + 0.45 + 0.002 * REF, 'readiness v2 view')):
    P(f'\n== cost {lab}')
    for name, ids in POOLS.items():
        report(name, ids, cost, ctrl=(name == 'A' and lab.startswith('MAIN')))
P('\nmembers alone (MAIN cost), for reference:')
for i in POOLS['B']:
    R = [r for r in nets(RAW[i], 1.36) if r[0] >= 20110101]
    P(f'  {i:22} n {len(R):4d}  ${st.mean(r[1]*2 for r in R):+6.1f}/MNQ  t {tstat([r[2] for r in R]):.2f}')
open(f'{ROOT}/research/programs/out/late_flow_family.txt', 'w').write('\n'.join(out) + '\n')
