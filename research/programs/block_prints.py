#!/usr/bin/env python3
"""block_prints.py — research/preregistered/2026-11-03_block_prints.md. Read-only (inputs: per-minute MBO aggregates from
scratchpad blocks/run_month.sh over bot/data/raw/mbo)."""
import glob, csv, collections, datetime as dt, statistics as st, math, numpy as np, sys
from zoneinfo import ZoneInfo
NY = ZoneInfo('America/New_York'); ROOT = '/home/theone/Desktop/rithmic_engine'
SP = sys.argv[1]; FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
agg = collections.defaultdict(lambda: np.zeros(6))
for f in glob.glob(f'{SP}/blocks/*.csv'):
    for r in csv.reader(open(f)):
        if not r or not r[0].strip(): continue
        t = dt.datetime.fromtimestamp(int(r[0]) * 60, tz=dt.timezone.utc).astimezone(NY)
        if t.hour == 9 and 30 <= t.minute <= 59:
            agg[int(t.strftime('%Y%m%d'))] += np.array([float(x) for x in r[1:7]])
a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
O10, O1555, hi, lo = {}, {}, collections.defaultdict(lambda: -1e18), collections.defaultdict(lambda: 1e18)
sel = (mod >= 570) & (mod < 960)
for d, m, o, h, l in zip(day[sel], mod[sel], a[sel, 1], a[sel, 2], a[sel, 3]):
    y = ymd(d)
    if m == 600: O10[y] = o
    if m == 955: O1555[y] = o
    hi[y] = max(hi[y], h); lo[y] = min(lo[y], l)
ds = sorted(O10); ATR = {}
for i, d in enumerate(ds):
    if i >= 14: ATR[d] = st.mean(hi[x] - lo[x] for x in ds[i - 14:i])
days = sorted(d for d in agg if d in O10 and d in O1555 and d in ATR)
print(f'{len(days)} sessions with MBO first-half-hour aggregates {days[0]}..{days[-1]}')
def tt(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 else float('nan')
sig = {}
for d in days:
    ba, sa, b20, s20, b50, s50 = agg[d]
    sig[d] = {'D all-order delta': np.sign(ba - sa),
              'B20': np.sign(b20 - s20) if (b20 + s20) > 0 and abs(b20 - s20) >= 0.25 * (b20 + s20) else 0,
              'B50': np.sign(b50 - s50) if (b50 + s50) > 0 and abs(b50 - s50) >= 0.25 * (b50 + s50) else 0}
share20 = st.mean(sum(agg[d][2:4]) / max(1, sum(agg[d][0:2])) for d in days); share50 = st.mean(sum(agg[d][4:6]) / max(1, sum(agg[d][0:2])) for d in days)
print(f'block share of first-half-hour volume: ≥20 {100*share20:.1f} %, ≥50 {100*share50:.1f} %')
print('\n10:00 → 15:55 in the signal direction (pts net of 1.5 at that day\'s price; also × 307/ATR):')
res = {}
for k in ('D all-order delta', 'B20', 'B50'):
    v = [(sig[d][k] * (O1555[d] - O10[d]) - 1.5) for d in days if sig[d][k] != 0]
    w = [(sig[d][k] * (O1555[d] - O10[d]) - 1.5) * 307 / ATR[d] for d in days if sig[d][k] != 0]
    res[k] = w
    print(f'  {k:18} n {len(v):4}  win {100*np.mean(np.array(v) > 0):4.0f} %  {st.mean(v):+7.1f} pts (t {tt(v):+.2f})  today-vol {st.mean(w):+6.1f}')
for k in ('B20', 'B50'):
    A = res[k]; B = res['D all-order delta']
    print(f'  {k} − D: {st.mean(A) - st.mean(B):+.1f} today-pts')
print('\nas a confirm on the 10:00 pair (R as written, 1R exits):')
for lab in ('pdm_mom', 'pdm_gap'):
    T = []
    for r in csv.DictReader(open(f'{FULL}/{lab}__full.wf_trades.csv')):
        sp = float(r['stop_pts']); net = float(r['net_pts']); net = sp - 1.0 if float(r['mfe']) >= sp else net
        T.append((int(r['date']), int(r['dir']), net / sp))
    for k in ('B20', 'B50'):
        Ag = [x for d, s, x in T if d in sig and sig[d][k] == s]; Dg = [x for d, s, x in T if d in sig and sig[d][k] == -s]
        if len(Ag) > 2 and len(Dg) > 2:
            t2 = (st.mean(Ag) - st.mean(Dg)) / math.sqrt(st.variance(Ag) / len(Ag) + st.variance(Dg) / len(Dg))
            print(f'  {lab:8} {k}: agree {st.mean(Ag):+.3f} (n {len(Ag)})  disagree {st.mean(Dg):+.3f} (n {len(Dg)})  diff t {t2:+.2f}')
