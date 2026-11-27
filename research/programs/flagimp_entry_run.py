#!/usr/bin/env python3
"""flagimp_entry_run.py — research/preregistered/2026-11-08_flagimp_entry.md. Exports the 1m arm-D trades (wick_flag_replay on the
cft1 config, 09:45-11:00) for the MBO months, builds the tick-replay input and runs flagimp_entry per month (4 at a time).
usage: flagimp_entry_run.py BIN CONFIG [TAG]   (TAG: output prefix, e.g. lat500 with RT_LAT_MS=500 set)"""
import csv, os, subprocess, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
ROOT = '/home/theone/Desktop/rithmic_engine'; O = f'{ROOT}/research/programs/out/flagimp_entry'
MBO = '/home/theone/Desktop/bot/data/raw/mbo'; BIN, CFG = sys.argv[1], sys.argv[2]; TAG = (sys.argv[3] + '_') if len(sys.argv) > 3 else ''
NY = ZoneInfo('America/New_York'); os.makedirs(O, exist_ok=True)
r = subprocess.run([f'{ROOT}/data/flags_forward/wick_flag_replay', CFG, f'{ROOT}/data/edge_lab/cache', '20230301', '20260319'],
                   capture_output=True, text=True, cwd=ROOT)
open(f'{O}/base_trades.csv', 'w').write(r.stdout)
def us(d, hh, mm): return int(datetime(d // 10000, d // 100 % 100, d % 100, hh, mm, tzinfo=NY).timestamp() * 1_000_000)
lines = []
for i, a in enumerate(csv.reader(open(f'{O}/base_trades.csv'))):
    d = int(a[0]); hh, mm = map(int, a[3].split(':')); di = 1 if a[2] == 'LONG' else -1
    st = us(d, hh, mm); mo = datetime.fromtimestamp(st / 1e6, timezone.utc).strftime('%Y-%m')
    lines.append(f'{i},{mo},{di},{st},{a[4]},{a[5]},{a[6]},{us(d, 15, 55)}')
open(f'{O}/replay_in.csv', 'w').write('\n'.join(lines) + '\n')
files = {}
for f in sorted(os.listdir(MBO)):
    if f.endswith('.dbn.zst'): files.setdefault(f[:7], []).append(f'{MBO}/{f}')
print(f'{len(lines)} trades over {len(files)} months', flush=True)
def run(mo):
    out = f'{O}/{TAG}replay_{mo}.csv'
    if os.path.exists(out) and os.path.getsize(out) > 0: return
    p = subprocess.run([BIN, f'{O}/replay_in.csv', mo] + files[mo], capture_output=True, text=True, cwd=ROOT)
    open(out, 'w').write(p.stdout); print(mo, len(p.stdout.splitlines()), p.stderr[:200], flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(run, sorted(files)))
