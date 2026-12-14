#!/usr/bin/env python3
"""onval_level.py — the overnight value-area low the DRY flag copy reads (TrendConfig::wf_ahead_file).
research/preregistered/2026-12-14_flag_three_leads.md lead C: a flag whose entry has the overnight value-area low within 0.15 × ATR14
AHEAD of it is skipped. Run just before the open (scripts/onval_refresh.sh, 09:29:20 ET).

Overnight = NQ 1-minute bars (Postgres bars_1m) from 18:00 ET of the previous calendar day to the last completed minute before 09:30.
Profile as research/programs/vp_node_touches.py: bins of 0.02 × ATR14 (≥ 0.25), each bar's volume spread evenly over its low-high bins,
value area = 70 % of volume grown from the busiest bin by the larger neighbour; the level is the value area's lower edge.
ATR14 = mean high − low (09:30-15:59) of the 14 sessions before (sessions with ≥ 200 bars), as gap_limit.py.
Writes / replaces the session's line "YYYY-MM-DD,level,band_pts" in data/regime/onval_ahead.csv. Read-only on the database."""
import datetime as dt, os, sys
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/data/regime/onval_ahead.csv'
import psycopg2
from zoneinfo import ZoneInfo
NY = ZoneInfo('America/New_York'); now = dt.datetime.now(NY); day = now.date()
if len(sys.argv) > 1: day = dt.date.fromisoformat(sys.argv[1])
e = {}
for ln in open(f'{ROOT}/.env'):
    if '=' in ln and not ln.lstrip().startswith('#'):
        k, v = ln.rstrip('\n').split('=', 1); e[k.strip()] = v.strip().strip('"').strip("'")
con = psycopg2.connect(host=e.get('PG_HOST', 'localhost'), user=e.get('PG_USER', 'rithmic_user'), dbname=e.get('PG_DB', 'rithmic'), password=e.get('PG_PASSWORD', ''))
con.set_session(readonly=True); cur = con.cursor()
open_ts = dt.datetime.combine(day, dt.time(9, 30), NY)
cur.execute("""select (minute at time zone 'America/New_York')::date d, max(high) - min(low), count(*) from bars_1m
               where symbol='NQ' and minute >= %s and minute < %s
                 and (minute at time zone 'America/New_York')::time >= '09:30' and (minute at time zone 'America/New_York')::time < '16:00'
               group by 1 order by 1""", (open_ts - dt.timedelta(days=45), open_ts))
rngs = [float(r) for d, r, n in cur.fetchall() if d.weekday() < 5 and n >= 200 and d < day]
if len(rngs) < 14: sys.exit(f'onval_level: only {len(rngs)} sessions before {day} — no line written')
atr = sum(rngs[-14:]) / 14
start = dt.datetime.combine(day - dt.timedelta(days=1), dt.time(18, 0), NY)
cur.execute("select low, high, volume from bars_1m where symbol='NQ' and minute >= %s and minute < %s order by minute", (start, min(open_ts, now.replace(second=0, microsecond=0))))
rows = cur.fetchall(); con.close()
if len(rows) < 30: sys.exit(f'onval_level: only {len(rows)} overnight bars for {day} — no line written')
lo = np.array([r[0] for r in rows], float); hi = np.array([r[1] for r in rows], float); v = np.array([r[2] for r in rows], float)
if v.sum() <= 0: sys.exit('onval_level: no overnight volume — no line written')
b = max(0.25, 0.02 * atr); base = lo.min(); a = np.floor((lo - base) / b).astype(int); z = np.floor((hi - base) / b).astype(int); n = int(z.max()) + 1
d_ = np.zeros(n + 1); per = v / (z - a + 1); np.add.at(d_, a, per); np.add.at(d_, z + 1, -per); h = np.cumsum(d_)[:n]
p = int(h.argmax()); l = q = p; got = h[p]; need = 0.70 * h.sum()
while got < need and (l > 0 or q < n - 1):
    left = h[l - 1] if l > 0 else -1.0; right = h[q + 1] if q < n - 1 else -1.0
    if right > left: q += 1; got += right
    else: l -= 1; got += left
val = base + l * b; band = 0.15 * atr
head = ['# overnight value-area low and the skip band (0.15 x ATR14) per session. research/programs/onval_level.py.',
        '# Read by TrendStrategy wf_ahead_file (DRY copy lucidpro_eval_vaskip only): a flag with the level within the band AHEAD of its entry is skipped. No line = no skip.']
old = [x.rstrip('\n') for x in open(OUT)] if os.path.exists(OUT) else []
body = [x for x in old if x and not x.startswith('#') and not x.startswith(f'{day},')] + [f'{day},{val:.2f},{band:.2f}']
tmp = OUT + '.tmp'; open(tmp, 'w').write('\n'.join(head + sorted(body)) + '\n'); os.replace(tmp, OUT)
print(f'{day}: overnight value-area low {val:.2f} · band {band:.2f} pts (ATR14 {atr:.1f}, {len(rows)} overnight bars, value area {val:.2f}-{base + (q + 1) * b:.2f})')
