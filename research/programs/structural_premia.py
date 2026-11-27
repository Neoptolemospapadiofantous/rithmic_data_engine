#!/usr/bin/env python3
"""structural_premia.py — research/preregistered/2026-11-03_structural_premia.md. Read-only."""
import csv, math, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
def sessions(sym):
    a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 4]).to_numpy(float)
    t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
    out = {}
    for i in np.nonzero(mod == 570)[0]: out.setdefault(int(day[i]), [None, None])[0] = a[i, 1]
    for i in np.nonzero((mod >= 955) & (mod <= 959))[0]:
        if int(day[i]) in out: out[int(day[i])][1] = a[i, 2]
    return sorted((dt.date(1970, 1, 1) + dt.timedelta(days=d), o, c) for d, (o, c) in out.items() if o and c)
NQ = [s for s in sessions('NQ') if s[0].year >= 2010]
print(f'NQ sessions {len(NQ)} {NQ[0][0]} → {NQ[-1][0]}')
def run(kind):
    eq = 1.0; curve = []; rets = []; byyear = collections.defaultdict(float)
    cc = [math.log(NQ[k][2] / NQ[k - 1][2]) for k in range(1, len(NQ))]
    for k in range(21, len(NQ)):
        d, o, c = NQ[k]; pc = NQ[k - 1][2]
        vol = np.std(cc[k - 21:k - 1]) * math.sqrt(252); w = min(2.0, 0.15 / vol) if vol > 0 else 1.0
        r = {'FULL': c / pc - 1, 'OVERNIGHT': o / pc - 1, 'INTRADAY': c / o - 1}[kind]
        cost = (1.36 * 10 / 20) / (c * 20) * w * (1 if kind == 'FULL' else 2)   # pts per NQ via 10 MNQ, as a fraction of notional; 2 trades/day for split holds
        net = w * r - cost; eq *= 1 + net; rets.append(net); curve.append(eq); byyear[d.year] += math.log(1 + net)
    yrs = len(rets) / 252; cagr = eq ** (1 / yrs) - 1; sh = np.mean(rets) / np.std(rets) * math.sqrt(252)
    peak = np.maximum.accumulate(curve); dd = float(((peak - curve) / peak).max())
    yr = {y: math.exp(v) - 1 for y, v in byyear.items()}
    per = lambda lo, hi: np.mean([v for y, v in yr.items() if lo <= y <= hi]) * 100
    print(f'  {kind:9} CAGR {100*cagr:5.1f}%  Sharpe {sh:4.2f}  max DD {100*dd:5.1f}%  worst year {100*min(yr.values()):6.1f}% ({min(yr, key=yr.get)})  '
          f'losing years {sum(1 for v in yr.values() if v < 0)}/{len(yr)}  | mean year 2011-18 {per(2011,2018):+.1f}% 2019-24 {per(2019,2024):+.1f}% 2025-26 {per(2025,2026):+.1f}%')
print('\nA. NQ drift, vol-targeted 15 %, after cost')
for k in ('FULL', 'OVERNIGHT', 'INTRADAY'): run(k)
# B. VRP
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    VIX[dt.datetime.strptime(r['DATE'], '%m/%d/%Y').date()] = float(r['CLOSE'])
ES = [s for s in sessions('ES') if s[0].year >= 2010]
gaps = []; prox = []
for k in range(1, len(ES) - 22):
    d = ES[k][0]
    if d not in VIX: continue
    rr = [math.log(ES[j][2] / ES[j - 1][2]) for j in range(k + 1, k + 22)]
    rv = math.sqrt(np.mean(np.square(rr)) * 252) * 100; iv = VIX[d]
    gaps.append((d, iv - rv)); prox.append((d, (iv ** 2 - rv ** 2) / (2 * iv)))
g = np.array([x[1] for x in gaps]); p = np.array([x[1] for x in prox])
print(f'\nB. volatility risk premium (VIX vs realised ES vol over the next 21 sessions), {gaps[0][0]} → {gaps[-1][0]}, {len(g)} days')
print(f'  mean gap {g.mean():+.2f} vol pts (median {np.median(g):+.2f}); positive on {100*np.mean(g > 0):.0f} % of days')
print(f'  short-variance proxy mean {p.mean():+.2f} vol pts; worst 1 % of days {np.percentile(p, 1):+.1f}; worst day {p.min():+.1f} ({prox[int(p.argmin())][0]})')
for lo, hi in ((2010, 2018), (2019, 2024), (2025, 2026)):
    gg = [v for d, v in gaps if lo <= d.year <= hi]; print(f'  {lo}-{hi}: mean gap {np.mean(gg):+.2f}, positive {100*np.mean(np.array(gg) > 0):.0f} %')
worst = sorted(prox, key=lambda x: x[1])[:5]; print('  worst windows (start date, proxy):', ', '.join(f'{d} {v:+.0f}' for d, v in worst))
