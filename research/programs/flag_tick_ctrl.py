#!/usr/bin/env python3
"""flag_tick_ctrl.py — Part 2 control: each tick-bar flag trade's market twin at the SAME ET clock time of its fill on a random OTHER
trading day of the same month and session, same stop/target distances (flag1m_tick mode 1). Other-day twins carry no look-ahead."""
import csv, glob, os, random, subprocess, sys, collections
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
O = '/home/theone/Desktop/rithmic_engine/research/programs/out/flag_tick'; MBO = '/home/theone/Desktop/bot/data/raw/mbo'; BIN = sys.argv[1]
NY = ZoneInfo('America/New_York'); rng = random.Random(20261108)
rows = []
for f in sorted(glob.glob(f'{O}/20*.csv')):
    for a in csv.DictReader(open(f)):
        if a['kind'] != 'U': rows.append(a)
loc = lambda us: datetime.fromtimestamp(int(us) / 1e6, NY)
dates = collections.defaultdict(set)
for a in rows: e = loc(a['fill_us']); dates[(a['sess'], e.strftime('%Y-%m'))].add(e.date())
lines = []
for i, a in enumerate(rows):
    e = loc(a['fill_us']); pool = sorted(dates[(a['sess'], e.strftime('%Y-%m'))] - {e.date()})
    if not pool: continue
    d2 = rng.choice(pool); t2 = datetime(d2.year, d2.month, d2.day, e.hour, e.minute, e.second, tzinfo=NY)
    fd = d2 if a['sess'] in ('0', '2') else d2 + timedelta(days=1); hh, mm = (15, 55) if a['sess'] == '0' else (9, 25)
    fl = datetime(fd.year, fd.month, fd.day, hh, mm, tzinfo=NY)
    us = int(t2.timestamp() * 1e6); mo = datetime.fromtimestamp(us / 1e6, timezone.utc).strftime('%Y-%m')
    ei, sp, tp = float(a['entry_ideal']), float(a['stop']), float(a['target'])
    lines.append(f"{i},{mo},{a['dir']},{us},0,{abs(ei - sp):.2f},{abs(tp - ei):.2f},{int(fl.timestamp() * 1e6)},1")
open(f'{O}/ctrl_in.csv', 'w').write('\n'.join(lines) + '\n'); print(len(lines), 'control rows', flush=True)
files = collections.defaultdict(list)
for f in sorted(os.listdir(MBO)):
    if f.endswith('.dbn.zst'): files[f[:7]].append(f'{MBO}/{f}')
def run(mo):
    r = subprocess.run([BIN, f'{O}/ctrl_in.csv', mo] + files[mo], capture_output=True, text=True)
    open(f'{O}/ctrl_{mo}.csv', 'w').write(r.stdout); return mo
with ThreadPoolExecutor(6) as ex: list(ex.map(run, sorted(files)))
print('done')
