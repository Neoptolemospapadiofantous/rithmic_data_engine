#!/usr/bin/env python3
"""flag_window_cap_trail.py — amendment in research/preregistered/2026-11-07_flag_window_cap.md. Read-only except out/.
The 5 window/cap cells with the trail exit, judged against the TRAIL base."""
import csv, json, statistics as st, subprocess, sys, os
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
NQ = G.load('NQ'); ATR = G.atr_series(NQ); NOW = ATR[max(ATR)]
SESS = [d for d in sorted(ATR) if d >= 20100701]
def run(cfg, tag):
    path = f'{OUT}/trail_{tag}.csv'
    if not os.path.exists(path):
        with open(path, 'w') as f:
            subprocess.run([BIN, cfg, CACHE, '20100701', '20261231', 'trail'], stdout=f, stderr=subprocess.DEVNULL,
                           check=True, cwd=ROOT)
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
base = run(BASE_CFG, 'base'); B = per_sess(base)
print(f'today ATR {NOW:.0f} | TRAIL base {len(base)} trades | per-session R: ' +
      '  '.join(f'{g} {st.mean([B[d] for d in SESS if lo <= d <= hi]):+.4f}' for g, lo, hi in ERAS))
rows = []
for nm, ov in CELLS.items():
    cfg = json.load(open(BASE_CFG)); cfg.update(ov)
    cp = f'{OUT}/{nm}.json'
    T = run(cp, nm); V = per_sess(T)
    e = [st.mean([V[d] - B[d] for d in SESS if lo <= d <= hi]) for lo, hi in ((20190101, 20221231), (20230101, 20261231))]
    dd = np.array([V[d] - B[d] for d in SESS if d >= 20190101])
    boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)]); p = float((boot <= 0).mean())
    n = {g: sum(1 for t in T if lo <= t['d'] <= hi) for g, lo, hi in ERAS}
    rows.append(dict(nm=nm, n=n, e=e, p=p))
    print(f'{nm:14} n {n["2010-18"]:4}/{n["2019-22"]:4}/{n["2023-26"]:4}  vs trail-base/session 2019-22 {e[0]:+.4f}  2023-26 {e[1]:+.4f}  p {p:.4f}')
order = sorted(range(len(rows)), key=lambda i: rows[i]['p']); crit = set()
for rank, i in enumerate(order, 1):
    if rows[i]['p'] <= rank / len(rows) * 0.05: crit.add(i)
print('\nverdicts (vs the trail base; the measured move already beats the trail)')
for i, r in enumerate(rows):
    v = 'PASS' if (r['e'][0] > 0 and r['e'][1] > 0 and i in crit) else 'FAIL'
    print(f'  {r["nm"]:14} {v}')
