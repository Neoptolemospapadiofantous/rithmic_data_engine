#!/usr/bin/env python3
"""flag_shape_grid.py — research/preregistered/2026-11-07_flag_shape_grid.md. Read-only on everything except out/.
Runs wick_flag_replay on the arm-D config with one shape knob changed per cell (configs generated in out/flag_shape_grid/),
scores net R per SESSION at today's cost vs the base, paired-session bootstrap + BH-FDR across the 17 cells."""
import csv, json, math, statistics as st, subprocess, sys, os
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT
BIN = '/tmp/wfr_test'
BASE_CFG = f'{ROOT}/config/lucid50flex_flags_gap_config.json'
CACHE = f'{ROOT}/data/edge_lab/cache'
OUT = f'{ROOT}/research/programs/out/flag_shape_grid'
os.makedirs(OUT, exist_ok=True)
CELLS = {'pole_x3': {'wf_pole_x': 3}, 'pole_x5': {'wf_pole_x': 5}, 'pole_x6': {'wf_pole_x': 6},
         'pole_up50': {'wf_pole_up': 0.5}, 'pole_up70': {'wf_pole_up': 0.7},
         'pull_10_40': {'wf_pull_lo': 0.10, 'wf_pull_hi': 0.40}, 'pull_20_50': {'wf_pull_lo': 0.20, 'wf_pull_hi': 0.50},
         'pull_20_60': {'wf_pull_lo': 0.20, 'wf_pull_hi': 0.60}, 'pull_15_65': {'wf_pull_lo': 0.15, 'wf_pull_hi': 0.65},
         'flagrange35': {'wf_flag_range': 0.35}, 'flagrange65': {'wf_flag_range': 0.65},
         'wick40': {'wf_wick': 0.4}, 'wick60': {'wf_wick': 0.6}, 'pos60': {'wf_pos': 0.6},
         'straight45': {'wf_straight': 0.45}, 'straight65': {'wf_straight': 0.65},
         'polebars10': {'wf_pole_bars': 10}, 'flagbars8': {'wf_flag_bars': 8}}
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
rng = np.random.default_rng(20261107)
NQ = G.load('NQ'); ATR_NQ = G.atr_series(NQ); NOW_NQ = ATR_NQ[max(ATR_NQ)]
ES_ = G.load('ES'); ATR_ES = G.atr_series(ES_); NOW_ES = ATR_ES[max(ATR_ES)]
SESS = [d for d in sorted(ATR_NQ) if d >= 20100701]
ES_CACHE = f'{OUT}/es_cache'; os.makedirs(ES_CACHE, exist_ok=True)
lnk = f'{ES_CACHE}/NQ.csv'
if not os.path.exists(lnk): os.symlink(f'{CACHE}/ES.csv', lnk)
def run(sym, cfg, tag):
    ATR, NOW = (ATR_NQ, NOW_NQ) if sym == 'nq' else (ATR_ES, NOW_ES)
    path = f'{OUT}/{sym.lower()}_{tag}.csv'
    if not os.path.exists(path):
        with open(path, 'w') as f:
            subprocess.run([BIN, cfg, CACHE if sym == 'nq' else ES_CACHE, '20100701', '20261231'], stdout=f,
                           stderr=subprocess.DEVNULL, check=True, cwd=ROOT)
    T = []
    for a in csv.reader(open(path)):
        d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
        if d not in ATR or R <= 0: continue
        c = 1.36 + (0.5 if a[11] == 'stop' else 0.0)
        T.append(dict(d=d, r=float(a[9]) / R - c / (R * NOW / ATR[d])))
    return T
def per_sess(T):
    s = dict.fromkeys(SESS, 0.0)
    for t in T: s[t['d']] = s.get(t['d'], 0.0) + t['r']
    return s
def eras(S, extra=''):
    return '  '.join(f'{g} {st.mean([S[d] for d in SESS if lo <= d <= hi]):+.4f}' for g, lo, hi in ERAS) + extra
base = run('nq', BASE_CFG, 'base')
B = per_sess(base)
print(f'today ATR {NOW_NQ:.0f} | base {len(base)} trades | per-session R: {eras(B)}')
rows = []
for nm, ov in CELLS.items():
    cfg = json.load(open(BASE_CFG)); cfg.update(ov)
    cp = f'{OUT}/{nm}.json'; json.dump(cfg, open(cp, 'w'))
    T = run('nq', cp, nm)
    V = per_sess(T)
    d19 = [V[d] - B[d] for d in SESS if 20190101 <= d <= 20221231]
    d23 = [V[d] - B[d] for d in SESS if 20230101 <= d <= 20261231]
    dd = np.array([V[d] - B[d] for d in SESS if d >= 20190101])
    boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean())
    e = [st.mean(x) for x in (d19, d23)]
    n = {g: sum(1 for t in T if lo <= t['d'] <= hi) for g, lo, hi in ERAS}
    rows.append(dict(nm=nm, n=n, e=e, p=p, T=T, V=V))
    print(f'{nm:12} n {n["2010-18"]:4}/{n["2019-22"]:4}/{n["2023-26"]:4}  vs base/session 2019-22 {e[0]:+.4f}  2023-26 {e[1]:+.4f}  p {p:.4f}')
# BH-FDR q 0.05 across the 17 cells
order = sorted(range(len(rows)), key=lambda i: rows[i]['p'])
crit = set()
for rank, i in enumerate(order, 1):
    if rows[i]['p'] <= rank / len(rows) * 0.05: crit.add(i)
nb = sum(1 for t in base if t['d'] >= 20190101)
print('\nverdicts (PASS = both eras up AND BH-FDR q 0.05 AND count rules; ES check runs on PASS cells only)')
passes = []
for i, r in enumerate(rows):
    n19 = r['n']['2019-22'] + r['n']['2023-26']
    if n19 < 0.6 * nb and (r['e'][0] > 0 and r['e'][1] > 0): v = 'REJECT (fewer trades: %d < 60%% of base %d)' % (n19, nb)
    elif min(r['n']['2019-22'], r['n']['2023-26']) < 25 and min(r['e']) > 0: v = 'TOO SMALL'
    elif r['e'][0] > 0 and r['e'][1] > 0 and i in crit: v = 'PASS → ES check'
    else: v = 'FAIL'
    if v.startswith('PASS'): passes.append(r['nm'])
    print(f'  {r["nm"]:12} {v}')
for nm in passes:
    cp = f'{OUT}/{nm}.json'
    Tes = run('es', cp, nm); Bes = per_sess(run('es', BASE_CFG, 'base')); Ves = per_sess(Tes)
    dd = np.array([Ves[d] - Bes[d] for d in SESS if d >= 20190101 and d in Ves])
    print(f'  ES {nm}: vs base/session 2019-26 {dd.mean():+.4f} → {"ES OK" if dd.mean() >= 0 else "ES WORSE → overall FAIL"}')
print('\nPASS cells:', passes or 'none')
