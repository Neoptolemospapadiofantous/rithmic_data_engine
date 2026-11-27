#!/usr/bin/env python3
"""flag_mega_grid.py — research/preregistered/2026-11-08_flag_mega_grid.md. Read-only except out/flag_mega_grid/.
576 cells = ENTRY × SL × EXIT × BE × TIME × PAUSE × TIMESTOP on the arm-D config. Selection on 2019-22, payment on
2023-26 (never used for selection). Parallel replays of wick_flag_replay."""
import csv, itertools, json, math, os, statistics as st, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; BIN = '/tmp/wfr_test'
BASE_CFG = f'{ROOT}/config/lucid50flex_flags_gap_config.json'
CACHE = f'{ROOT}/data/edge_lab/cache'
OUT = f'{ROOT}/research/programs/out/flag_mega_grid'; os.makedirs(OUT, exist_ok=True)
GRID = dict(entry=('break', 'wickmid', 'flagmid'), stop=('wick', 'flag', 'cap'), tgt=('1', '1.25', 'split', 'r2'),
            be=('0', '1'), win=('15-90', '15-120'), second=('0', '1'), tstop=('0', '60'))
BASE = dict(entry='break', stop='wick', tgt='1', be='0', win='15-90', second='0', tstop='0')
NQ = G.load('NQ'); ATR = G.atr_series(NQ); NOW = ATR[max(ATR)]
SESS = [d for d in sorted(ATR) if d >= 20100701]
TRAIN = (20190101, 20221231); TEST = (20230101, 20261231)
def cell_name(c):
    return f"{c['entry']}|{c['stop']}|{c['tgt']}|be{c['be']}|{c['win']}|sec{c['second']}|ts{c['tstop']}"
def run_cell(c):
    nm = cell_name(c); path = f'{OUT}/{nm.replace("|", "_")}.csv'
    if not os.path.exists(path):
        cfg = json.load(open(BASE_CFG))
        cfg.update(wf_entry=c['entry'], wf_from=int(c['win'].split('-')[0]), wf_to=int(c['win'].split('-')[1]))
        cp = f'{OUT}/{nm.replace("|", "_")}.json'; json.dump(cfg, open(cp, 'w'))
        env = dict(os.environ, EXIT_STOP=c['stop'], EXIT_TGT=c['tgt'], EXIT_BE=c['be'], SECOND=c['second'],
                   EXIT_TIME=c['tstop'])
        with open(path, 'w') as f:
            subprocess.run([BIN, cp, CACHE, '20100701', '20261231'], stdout=f, stderr=subprocess.DEVNULL, env=env,
                           cwd=ROOT, check=True)
    return nm
cells = [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]
with ProcessPoolExecutor(max_workers=8) as ex:
    list(ex.map(run_cell, cells))
def score(nm):
    S = dict.fromkeys(SESS, 0.0); n = 0; days = set()
    for a in csv.reader(open(f'{OUT}/{nm.replace("|", "_")}.csv')):
        d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
        if d not in ATR or R <= 0: continue
        c = 1.36 + (0.5 if a[11] == 'stop' else 0.0)
        S[d] += float(a[9]) / R - c / (R * NOW / ATR[d]); n += 1; days.add(d)
    return S, n, len(days)
rows = []
for c in cells:
    nm = cell_name(c)
    S, n, nd = score(nm)
    tr = st.mean([S[d] for d in SESS if TRAIN[0] <= d <= TRAIN[1]])
    te = st.mean([S[d] for d in SESS if TEST[0] <= d <= TEST[1]])
    rows.append(dict(nm=nm, c=c, S=S, n=n, nd=nd, train=tr, test=te))
b = next(r for r in rows if all(r['c'][k] == BASE[k] for k in BASE))
print(f'{len(rows)} cells | base train {b["train"]:+.4f} test {b["test"]:+.4f} R/session | base {b["n"]} trades, {b["nd"]} days')
rows.sort(key=lambda r: -r['train'])
sel = rows[0]
oracle = max(rows, key=lambda r: r['test'])
med = st.median([r['test'] for r in rows])
rng = np.random.default_rng(20261108)
dd = np.array([sel['S'][d] - b['S'][d] for d in SESS if TEST[0] <= d <= TEST[1]])
boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)]); p = float((boot <= 0).mean())
top20 = [r for r in rows[:20] if r['test'] > b['test']]
print(f'\nSELECTED on 2019-22: {sel["nm"]}  train {sel["train"]:+.4f} → TEST 2023-26 {sel["test"]:+.4f} '
      f'(base {b["test"]:+.4f}, median cell {med:+.4f}, oracle {oracle["test"]:+.4f} [{oracle["nm"]}])')
print(f'  vs base on test: {dd.mean():+.4f} R/session, bootstrap p {p:.4f} → {"PASS" if dd.mean() > 0 and p <= 0.05 else "FAIL"}')
ny = (TEST[1] - TEST[0]) // 10000
print(f'  selected: {sel["n"]} trades over {sel["nd"]} days ({sel["n"]/16:.0f}/yr, {sel["nd"]/16/252:.2f} days with a trade)')
print(f'  oracle:   {oracle["n"]} trades over {oracle["nd"]} days ({oracle["n"]/16:.0f}/yr)')
print(f'  top-20 train cells above the base in test: {len(top20)}/20')
print('\ntrain rank → test rank of the top 10 (plateau check):')
test_rank = {r['nm']: i for i, r in enumerate(sorted(rows, key=lambda r: -r['test']))}
for i, r in enumerate(rows[:10]):
    print(f'  #{i+1:2} {r["nm"]:38} train {r["train"]:+.4f}  test {r["test"]:+.4f} (test rank {test_rank[r["nm"]] + 1}/{len(rows)})')
with open(f'{OUT}/summary.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['cell', 'train', 'test', 'n', 'days'])
    for r in rows: w.writerow([r['nm'], f"{r['train']:.5f}", f"{r['test']:.5f}", r['n'], r['nd']])
