#!/usr/bin/env python3
"""flag_tick_grid_ctrl.py — other-day same-clock market twins (flag1m_tick mode 1) for the NY top-10 TRAIN cells' TEST trades."""
import glob, math, os, random, subprocess, sys, collections, pandas as pd
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
O = '/home/theone/Desktop/rithmic_engine/research/programs/out/flag_tick_grid'; MBO = '/home/theone/Desktop/bot/data/raw/mbo'; BIN = sys.argv[1]
TOP = [int(x) for x in sys.argv[2].split(',')]; NY = ZoneInfo('America/New_York'); rng = random.Random(20261108)
cols = ['cell', 'sess', 'dir', 'date', 'reg', 'fill_us', 'ei', 'er', 'stop', 't', 'kind', 'xr']
D = pd.concat([pd.read_csv(f, names=cols) for f in sorted(glob.glob(f'{O}/20*.csv'))], ignore_index=True)
D = D[(D.sess == 0) & D.cell.isin(TOP) & (D.date >= 20241001)].reset_index(drop=True)
D['risk'] = (D.ei - D.stop).abs(); D['R'] = (D.dir * (D.xr - D.er) - 0.20) / D.risk
loc = lambda us: datetime.fromtimestamp(us / 1e6, NY)
alld = collections.defaultdict(set)
for f in sorted(glob.glob(f'{O}/20*.csv')):
    for d in pd.read_csv(f, names=cols, usecols=[3]).date.unique():
        if d >= 20241001: alld[str(d)[:6]].add(int(d))
lines = []
for i, r in D.iterrows():
    e = loc(int(r.fill_us)); pool = sorted(alld[str(int(r.date))[:6]] - {int(r.date)})
    d2 = rng.choice(pool); y, m, dd = d2 // 10000, d2 // 100 % 100, d2 % 100
    t2 = datetime(y, m, dd, e.hour, e.minute, e.second, tzinfo=NY); fl = datetime(y, m, dd, 15, 55, tzinfo=NY)
    us = int(t2.timestamp() * 1e6); mo = datetime.fromtimestamp(us / 1e6, timezone.utc).strftime('%Y-%m')
    lines.append(f"{i},{mo},{int(r.dir)},{us},0,{r.risk:.2f},{abs(r.t - r.ei):.2f},{int(fl.timestamp() * 1e6)},1")
open(f'{O}/ctrl_in.csv', 'w').write('\n'.join(lines) + '\n')
files = collections.defaultdict(list)
for f in sorted(os.listdir(MBO)):
    if f.endswith('.dbn.zst') and f[:7] >= '2024-10': files[f[:7]].append(f'{MBO}/{f}')
def run(mo): return subprocess.run([BIN, f'{O}/ctrl_in.csv', mo] + files[mo], capture_output=True, text=True).stdout
out = ''.join(ThreadPoolExecutor(8).map(run, sorted(files)))
TW = {}
for ln in out.splitlines():
    a = ln.split(',')
    if a[1] == '1' and a[5] != 'U': TW[int(a[0])] = (int(D.loc[int(a[0]), 'dir']) * (float(a[7]) - float(a[4])) - 0.20) / D.loc[int(a[0]), 'risk']
D['twin'] = pd.Series(TW)
def t(x): x = x.dropna(); return x.mean() / (x.std() / math.sqrt(len(x))) if len(x) > 2 else float('nan')
print('NY TEST 2024-10 → 2026-03: flag R vs other-day same-clock control (same stop/target distances)')
for c in TOP:
    x = D[D.cell == c]; dlt = (x.R - x.twin).dropna()
    print(f'  cell {c}: flag {x.R.mean():+.3f} t{t(x.R):+.1f} n{len(x)} | control {x.twin.mean():+.3f} | flag − control {dlt.mean():+.3f} t{t(dlt):+.1f}')
