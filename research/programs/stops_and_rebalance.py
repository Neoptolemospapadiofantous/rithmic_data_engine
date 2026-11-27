#!/usr/bin/env python3
"""stops_and_rebalance.py — research/preregistered/2026-11-03_stops_and_rebalance.md. Read-only."""
import csv, math, bisect, collections, datetime as dt, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
rows = list(csv.DictReader(open('/home/theone/starnet-work/rithmic_engine/research_data/fills_live.csv')))
print(f'1. live round trips: {len(rows)} ({rows[0]["trade_date"]} → {rows[-1]["trade_date"]}); strategies {collections.Counter(r["strategy"] for r in rows)}')
by = collections.defaultdict(list)
for r in rows:
    try: by[r['exit_reason']].append(float(r['exit_slippage_ticks']))
    except ValueError: pass
for k, v in sorted(((k, v) for k, v in by.items() if v), key=lambda z: -len(z[1])):
    v = np.array(v); print(f'   exit {k:16} n {len(v):3d} slippage ticks mean {v.mean():+.2f} median {np.median(v):+.1f} p90 {np.percentile(v, 90):+.1f} max {v.max():+.0f}')
for col in ('entry_slippage_ticks', 'entry_true_slip_ticks', 'entry_price_chase_ticks'):
    v = np.array([float(r[col]) for r in rows if r[col] not in ('', None)])
    if len(v): print(f'   {col:24} n {len(v)} mean {v.mean():+.2f} median {np.median(v):+.1f} p90 {np.percentile(v, 90):+.1f}')
lat = np.array([float(r['submit_to_fill_ms']) for r in rows if r['submit_to_fill_ms']])
print(f'   submit → fill ms: median {np.median(lat):.0f}, p90 {np.percentile(lat, 90):.0f}  (note: includes resting stop / limit time for non-market orders)')
# ---- 2
px = []
for r in csv.DictReader(open(f'{ROOT}/data/regime/NASDAQ100_fred.csv')):
    try: px.append((dt.date.fromisoformat(r['observation_date']), float(r['NASDAQ100'])))
    except ValueError: pass
TB = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/DTB3_fred.csv')):
    try: TB[dt.date.fromisoformat(r['observation_date'])] = float(r['DTB3']) / 100
    except ValueError: pass
tbd = sorted(TB)
def tb(d):
    i = bisect.bisect_right(tbd, d) - 1; return TB[tbd[i]] if i >= 0 else 0.0
D = [p[0] for p in px]; C = np.array([p[1] for p in px]); LR = np.diff(np.log(C))
TGT = np.zeros(len(C)); TR = np.zeros(len(C), bool)
for k in range(200, len(C)):
    vol = np.std(LR[k - 20:k]) * math.sqrt(252); vt = min(2.0, 0.15 / vol) if vol > 0 else 1.0
    TR[k] = C[k] > np.mean(C[k - 199:k + 1]); TGT[k] = vt if TR[k] else 0.0
def run(rule, y0, y1):
    bal = 1.0; w = 0.0; rets = []; curve = []; trades = 0; turn = 0.0; n = 0
    for k in range(200, len(C) - 1):
        d = D[k]
        if not (y0 <= D[k + 1].year <= y1): continue
        n += 1; t = TGT[k]
        if rule == 'daily': do = True
        elif rule == 'weekly': do = d.weekday() == 4 or (TR[k] != TR[k - 1])
        elif rule == 'monthly': do = (D[k + 1].month != d.month) or (TR[k] != TR[k - 1])
        else: do = (TR[k] != TR[k - 1]) or (t == 0 and w != 0) or (w == 0 and t > 0) or (w > 0 and abs(t / w - 1) > 0.20)
        if do and abs(t - w) > 1e-9: trades += 1; turn += abs(t - w); cost = 0.0001 * abs(t - w); w = t
        else: cost = 0.0
        r = w * (C[k + 1] / C[k] - 1 - 0.002 / 252) + max(0.0, 1 - w) * tb(d) / 252 - cost
        bal *= 1 + r; rets.append(r); curve.append(bal)
        # drift of the held weight with the price move (fraction invested changes as price moves)
        if w > 0: w = w * (1 + (C[k + 1] / C[k] - 1)) / (1 + r)
    e = np.array(curve); dd = ((np.maximum.accumulate(e) - e) / np.maximum.accumulate(e)).max(); yrs = n / 252
    return e[-1] ** (1 / yrs) - 1, np.mean(rets) / np.std(rets) * math.sqrt(252), dd, trades / yrs, turn / yrs
print('\n2. core rebalancing (QQQ, T-bills when flat): CAGR / Sharpe / max DD / rebalance trades per year / turnover per year (× balance)')
for y0, y1 in ((1986, 2026), (2011, 2026)):
    print(f'  {y0}-{y1}')
    for rule in ('daily', 'weekly', 'monthly', 'band 20%'):
        c, s, dd, tr, tu = run(rule, y0, y1); print(f'    {rule:9} {100*c:5.1f}% / {s:4.2f} / {100*dd:4.1f}% / {tr:5.1f} trades / {tu:5.1f}×')
