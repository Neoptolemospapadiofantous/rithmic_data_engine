#!/usr/bin/env python3
"""flag_window_cap.py — research/preregistered/2026-11-07_flag_window_cap.md. Read-only except out/.
W1 wf_to=120 · W2 cap 2 · W3 cap 3 · W4 wf_to=120 + cap 2 · W5 wf_to=120 + cap 3, vs the arm-D base; per-session R,
both-eras rule, BH-FDR across the 5 cells."""
import csv, json, math, statistics as st, subprocess, sys, os
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; BIN = '/tmp/wfr_test'
BASE_CFG = f'{ROOT}/config/lucid50flex_flags_gap_config.json'
CACHE = f'{ROOT}/data/edge_lab/cache'
OUT = f'{ROOT}/research/programs/out/flag_window_cap'; os.makedirs(OUT, exist_ok=True)
CELLS = {'W1_window1130': {'wf_to': 120}, 'W2_cap2': {'max_daily_trades': 2}, 'W3_cap3': {'max_daily_trades': 3},
         'W4_win_cap2': {'wf_to': 120, 'max_daily_trades': 2}, 'W5_win_cap3': {'wf_to': 120, 'max_daily_trades': 3}}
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
    path = f'{OUT}/{sym}_{tag}.csv'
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
base = run('nq', BASE_CFG, 'base'); B = per_sess(base)
nb = sum(1 for t in base if t['d'] >= 20190101)
print(f'today ATR {NOW_NQ:.0f} | base {len(base)} trades')
rows = []
for nm, ov in CELLS.items():
    cfg = json.load(open(BASE_CFG)); cfg.update(ov)
    cp = f'{OUT}/{nm}.json'; json.dump(cfg, open(cp, 'w'))
    T = run('nq', cp, nm); V = per_sess(T)
    e = [st.mean([V[d] - B[d] for d in SESS if lo <= d <= hi]) for lo, hi in ((20190101, 20221231), (20230101, 20261231))]
    dd = np.array([V[d] - B[d] for d in SESS if d >= 20190101])
    boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)]); p = float((boot <= 0).mean())
    n = {g: sum(1 for t in T if lo <= t['d'] <= hi) for g, lo, hi in ERAS}
    rows.append(dict(nm=nm, n=n, e=e, p=p))
    print(f'{nm:14} n {n["2010-18"]:4}/{n["2019-22"]:4}/{n["2023-26"]:4}  vs base/session 2019-22 {e[0]:+.4f}  2023-26 {e[1]:+.4f}  p {p:.4f}')
order = sorted(range(len(rows)), key=lambda i: rows[i]['p']); crit = set()
for rank, i in enumerate(order, 1):
    if rows[i]['p'] <= rank / len(rows) * 0.05: crit.add(i)
print('\nverdicts')
for i, r in enumerate(rows):
    n19 = r['n']['2019-22'] + r['n']['2023-26']
    if min(r['e']) > 0 and n19 < 0.6 * nb: v = f'REJECT (trades {n19} < 60% of base {nb})'
    elif r['e'][0] > 0 and r['e'][1] > 0 and i in crit: v = 'PASS → ES check'
    else: v = 'FAIL'
    print(f'  {r["nm"]:14} {v}')
    if v.startswith('PASS'):
        cp = f'{OUT}/{r["nm"]}.json'
        Bes = per_sess(run('es', BASE_CFG, 'base')); Ves = per_sess(run('es', cp, r['nm']))
        dd = np.array([Ves[d] - Bes[d] for d in SESS if d >= 20190101])
        print(f'    ES 2019-26 vs base {dd.mean():+.4f} → {"ES OK" if dd.mean() >= 0 else "ES WORSE → overall FAIL"}')
