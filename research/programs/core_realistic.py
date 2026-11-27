#!/usr/bin/env python3
"""core_realistic.py — research/preregistered/2026-11-03_core_realistic.md. Read-only."""
import csv, math, datetime as dt, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
px = []
for r in csv.DictReader(open(f'{ROOT}/data/regime/NASDAQ100_fred.csv')):
    try: px.append((dt.date.fromisoformat(r['observation_date']), float(r['NASDAQ100'])))
    except ValueError: pass
TB = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/DTB3_fred.csv')):
    try: TB[dt.date.fromisoformat(r['observation_date'])] = float(r['DTB3']) / 100
    except ValueError: pass
tbd = sorted(TB)
import bisect
def tbill(d):
    i = bisect.bisect_right(tbd, d) - 1; return TB[tbd[i]] if i >= 0 else 0.0
D = [p[0] for p in px]; C = np.array([p[1] for p in px]); LR = np.diff(np.log(C))
W = np.zeros(len(C))
for k in range(200, len(C)):
    vol = np.std(LR[k - 20:k]) * math.sqrt(252); vt = min(2.0, 0.15 / vol) if vol > 0 else 1.0
    W[k] = vt if C[k] > np.mean(C[k - 199:k + 1]) else 0.0
def run(kind, bal0, y0, y1):
    bal = bal0; curve = []; rets = []; held = 0; zero_days = 0; want_days = 0; pos_frac = 0.0; prev_q = 0
    for k in range(200, len(C) - 1):
        d = D[k + 1]
        if not (y0 <= d.year <= y1): continue
        r_idx = C[k + 1] / C[k] - 1; rf = tbill(D[k]) / 252; w = W[k]; start = bal
        if kind == 'FRACTIONAL':
            bal *= 1 + w * r_idx + max(0.0, 1 - w) * rf - 0.0002 * abs(w - pos_frac); pos_frac = w
        elif kind == 'QQQ':
            bal *= 1 + w * (r_idx - 0.002 / 252) + max(0.0, 1 - w) * rf - 0.0001 * abs(w - pos_frac); pos_frac = w
        else:   # MNQ integer
            q = int(bal * w // (2 * C[k])) if w > 0 else 0
            if w > 0: want_days += 1; zero_days += q == 0
            pnl = q * 2 * (C[k + 1] - C[k]) - abs(q - prev_q) * 1.36 * 2 - (q * 0.5 * 2 if d.month in (3, 6, 9, 12) and d.day >= 14 and d.day <= 20 and d.weekday() == 3 else 0)
            bal += pnl + bal * rf; prev_q = q
        rets.append(bal / start - 1); curve.append(bal)
    e = np.array(curve); dd = ((np.maximum.accumulate(e) - e) / np.maximum.accumulate(e)).max(); yrs = len(rets) / 252
    cagr = (e[-1] / bal0) ** (1 / yrs) - 1 if e[-1] > 0 else -1
    sh = np.mean(rets) / np.std(rets) * math.sqrt(252)
    return cagr, sh, dd, (zero_days / want_days if want_days else 0.0)
for y0, y1 in ((2011, 2026), (1986, 2026)):
    print(f'\n== {y0}-{y1}')
    for bal0 in (5000, 25000, 50000, 100000):
        line = []
        for kind in ('FRACTIONAL', 'QQQ', 'MNQ'):
            cagr, sh, dd, z = run(kind, bal0, y0, y1)
            line.append(f'{kind} {100*cagr:5.1f}%/{sh:4.2f}/{100*dd:4.1f}%' + (f' (0 contracts on {100*z:3.0f}% of wanted days)' if kind == 'MNQ' else ''))
        print(f'  start ${bal0:>7,}: ' + ' | '.join(line))
print('\n(columns: CAGR / Sharpe / max drawdown)')
