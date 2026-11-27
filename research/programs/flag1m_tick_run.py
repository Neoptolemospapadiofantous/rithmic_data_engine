#!/usr/bin/env python3
"""flag1m_tick_run.py — research/preregistered/2026-11-08_flag_1m_tick.md. Builds the tick-replay input from
out/flag_1m_tick/trades.csv (flag_1m_select FLAG1M_EXPORT) and runs flag1m_tick per MBO month (4 at a time)."""
import csv, os, subprocess, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
ROOT = '/home/theone/Desktop/rithmic_engine'; O = f'{ROOT}/research/programs/out/flag_1m_tick'
MBO = '/home/theone/Desktop/bot/data/raw/mbo'; BIN = sys.argv[1]
NY = ZoneInfo('America/New_York')
def utc_us(et_wall):   # ET wall-clock epoch (bars.hpp) -> UTC microseconds
    w = datetime.fromtimestamp(et_wall, timezone.utc).replace(tzinfo=None)
    return int(w.replace(tzinfo=NY).timestamp() * 1_000_000)
def flat_us(d, sess):
    hh, mm = (15, 55) if sess == 0 else (9, 25)
    return int(datetime(d // 10000, d // 100 % 100, d % 100, hh, mm, tzinfo=NY).timestamp() * 1_000_000)
months = sorted(f[:7] for f in os.listdir(MBO) if f.endswith('.dbn.zst'))
lines = []
for i, a in enumerate(csv.DictReader(open(f'{O}/trades.csv'))):
    d = int(a['date'])
    if not (20230301 <= d <= 20260319): continue
    s, di, fl = int(a['sess']), int(a['side']), flat_us(int(a['date']), int(a['sess']))
    st = utc_us(int(a['entry_et'])); mo = datetime.fromtimestamp(st / 1e6, timezone.utc).strftime('%Y-%m')
    lines.append(f"{i},{mo},{di},{st},{a['trigger']},{a['stop']},{a['target']},{fl},0")
    if int(a['twin_et']) > 0:
        tw = utc_us(int(a['twin_et'])); mo2 = datetime.fromtimestamp(tw / 1e6, timezone.utc).strftime('%Y-%m')
        e, sp, tp = float(a['trigger']), float(a['stop']), float(a['target'])
        lines.append(f"{1000000 + i},{mo2},{di},{tw},0,{abs(e - sp):.2f},{abs(tp - e):.2f},{fl},1")
open(f'{O}/replay_in.csv', 'w').write('\n'.join(lines) + '\n')
print(f'{len(lines)} replay rows over {len(months)} months', flush=True)
def run(mo):
    out = f'{O}/replay_{mo}.csv'
    if os.path.exists(out) and os.path.getsize(out) > 0: return mo
    r = subprocess.run([BIN, f'{O}/replay_in.csv', mo, f'{MBO}/{mo}.dbn.zst'], capture_output=True, text=True, cwd=ROOT)
    open(out, 'w').write(r.stdout); print(mo, 'done', len(r.stdout.splitlines()), r.stderr[:200], flush=True); return mo
with ThreadPoolExecutor(4) as ex: list(ex.map(run, months))
