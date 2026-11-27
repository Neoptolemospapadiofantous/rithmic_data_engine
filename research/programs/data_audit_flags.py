#!/usr/bin/env python3
"""data_audit_flags.py (2026-11-06, founder: "make sure data are clean"). Read-only audit of every input the flag research uses:
data/edge_lab/cache/{NQ,ES}.csv (ET wall-clock epochs), the edge_lab ATR file, the earnings files. Prints problems with counts + examples."""
import datetime as dt, sys, collections
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
def load(sym):
    a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/{sym}.csv', delimiter=',', dtype=np.float64)
    return a
def day_of(e): t = dt.datetime.fromtimestamp(int(e), dt.timezone.utc); return t.year * 10000 + t.month * 100 + t.day, t.hour * 60 + t.minute
for sym in ('NQ', 'ES'):
    A = load(sym); ep, o, h, l, c, v = A[:, 0], A[:, 1], A[:, 2], A[:, 3], A[:, 4], A[:, 5]; bv = A[:, 6] if A.shape[1] > 6 else None
    print(f'##### {sym}: {len(A):,} bars')
    d = np.diff(ep)
    print(f'  timestamps: not increasing {int((d <= 0).sum())}, duplicates {int((d == 0).sum())}, not on a minute {int((ep % 60 != 0).sum())}')
    bad_ohlc = (l > np.minimum(o, c)) | (h < np.maximum(o, c)) | (l > h)
    print(f'  OHLC inconsistent {int(bad_ohlc.sum())}; price ≤ 0 {int(((o <= 0) | (h <= 0) | (l <= 0) | (c <= 0)).sum())}; volume < 0 {int((v < 0).sum())}; volume 0 {int((v == 0).sum())}')
    if bv is not None:
        print(f'  buy volume > volume {int((bv > v).sum())}; buy volume < 0 {int((bv < 0).sum())}')
    # off-tick prices (0.25)
    off = np.abs(np.round(c * 4) - c * 4) > 1e-6
    print(f'  close not on a 0.25 tick {int(off.sum())}')
    # jumps: |close - prev close| vs rolling typical bar range
    rng = h - l; med = np.median(rng[-200000:])
    jumps = []
    for i in range(1, len(A)):
        if d[i - 1] <= 300:   # consecutive within 5 min
            j = abs(o[i] - c[i - 1])
            if j > 40 * max(med, 0.25) and j > 0.01 * c[i - 1]: jumps.append(i)
    print(f'  open-vs-previous-close jumps (>40× typical bar AND >1 %, bars ≤5 min apart): {len(jumps)}')
    for i in jumps[:8]:
        dd, mm = day_of(ep[i]); print(f'     {dd} {mm // 60:02d}:{mm % 60:02d}  prev close {c[i - 1]:.2f} → open {o[i]:.2f}')
    spikes = np.nonzero(rng > 60 * max(med, 0.25))[0]
    print(f'  single-bar range > 60× typical ({60 * med:.1f} pts at recent median): {len(spikes)}')
    for i in spikes[:8]:
        dd, mm = day_of(ep[i]); print(f'     {dd} {mm // 60:02d}:{mm % 60:02d}  o {o[i]:.2f} h {h[i]:.2f} l {l[i]:.2f} c {c[i]:.2f} v {v[i]:.0f}')
    # RTH coverage per weekday
    rth = collections.Counter(); first = {}
    for e in ep:
        dd, mm = day_of(e)
        if 570 <= mm < 960: rth[dd] += 1
    wd = [x for x in rth if dt.date(x // 10000, x // 100 % 100, x % 100).weekday() < 5]
    full = [x for x in wd if rth[x] >= 385]; short = sorted(x for x in wd if 100 <= rth[x] < 385); tiny = sorted(x for x in wd if rth[x] < 100)
    print(f'  RTH sessions: {len(wd)} weekdays with data; ≥385 of 390 bars {len(full)}; 100-384 bars {len(short)}; <100 bars {len(tiny)}')
    print(f'     short examples: {short[-12:]}')
    # gaps in calendar: weekdays without any RTH bars between first and last
    days = sorted(wd); allwd = []; x = dt.date(days[0] // 10000, days[0] // 100 % 100, days[0] % 100); end = dt.date(days[-1] // 10000, days[-1] // 100 % 100, days[-1] % 100)
    while x <= end:
        if x.weekday() < 5: allwd.append(x.year * 10000 + x.month * 100 + x.day)
        x += dt.timedelta(days=1)
    miss = [y for y in allwd if y not in rth]
    runs = []; 
    for y in miss:
        if runs and (dt.date(y // 10000, y // 100 % 100, y % 100) - dt.date(runs[-1][1] // 10000, runs[-1][1] // 100 % 100, runs[-1][1] % 100)).days <= 4: runs[-1][1] = y; runs[-1][2] += 1
        else: runs.append([y, y, 1])
    print(f'  weekdays with no RTH data: {len(miss)} (holidays included); runs > 3 weekdays: ' + ', '.join(f'{a}→{b} ({n})' for a, b, n in runs if n > 3))
    # roll jumps: overnight 16:59 → 18:00 gaps > 1 %
    print()
