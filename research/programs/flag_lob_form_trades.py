#!/usr/bin/env python3
"""flag_lob_form_trades.py — research/preregistered/2026-11-07_flag_lob_formation.md. Read-only.
Turns the FEAT=1 wick_flag_replay rows (arm D, 2023-01 → 2026-04) into the trades file for mbo_flag_form.cpp:
date,dir,pole_start_us,pole_end_us,entry_minute_us,trigger,month   (UTC µs; pole_end = flag start, flag end = entry minute).
Chart bars are anchored at 09:30 ET, so the wick candle's close = 570 + mm − (mm % tf) session minutes."""
import csv, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
ET = ZoneInfo('America/New_York')
FEAT = '/tmp/nq_feat.csv'
MBO_LO, MBO_HI = 20230301, 20260319   # the archive's span
out = open('/home/theone/Desktop/rithmic_engine/research/programs/out/flag_lob_form_trades.csv', 'w')
kept = dropped = 0
for a in csv.reader(open(FEAT)):
    d = int(a[0])
    if d < MBO_LO or d > MBO_HI: continue
    tf, mm, pb, fb = int(a[12]), int(a[13]), int(a[14]), int(a[15])
    if tf < 1 or pb < 1 or fb < 1: dropped += 1; continue
    hh, mi = int(a[3][:2]), int(a[3][3:])
    et = datetime(d // 10000, d // 100 % 100, d % 100, hh, mi, tzinfo=ET)
    entry_us = int(et.timestamp()) * 1_000_000
    fe = et - timedelta(minutes=mm % tf)                 # the wick candle's close (mm % tf == 0 → the bar just started)
    fs = fe - timedelta(minutes=fb * tf)
    ps = fs - timedelta(minutes=pb * tf)
    if ps.hour * 60 + ps.minute < 570: dropped += 1; continue   # pole would reach into the pre-market (bars are RTH only)
    dirn = 1 if a[2] == 'LONG' else -1
    out.write(f"{d},{dirn},{int(ps.timestamp())*1000000},{int(fs.timestamp())*1000000},{entry_us},{a[4]},{d//10000:04d}-{d//100%100:02d}\n")
    kept += 1
out.close()
print(f'kept {kept}, dropped {dropped}', file=sys.stderr)
