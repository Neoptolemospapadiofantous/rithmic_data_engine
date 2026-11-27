#!/usr/bin/env python3
"""drift_long_history.py — research/preregistered/2026-11-03_drift_long_history.md. Read-only."""
import csv, math, datetime as dt, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
px = []
for r in csv.DictReader(open(f'{ROOT}/data/regime/NASDAQ100_fred.csv')):
    try: px.append((dt.date.fromisoformat(r['observation_date']), float(r['NASDAQ100'])))
    except ValueError: pass
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    VIX[dt.datetime.strptime(r['DATE'], '%m/%d/%Y').date()] = float(r['CLOSE'])
D = [p[0] for p in px]; C = np.array([p[1] for p in px]); R = np.diff(np.log(C))
print(f'Nasdaq-100 {D[0]} → {D[-1]}, {len(C)} closes')
def weights(kind):
    w = np.zeros(len(C))
    for k in range(200, len(C) - 1):
        vol = np.std(R[k - 20:k]) * math.sqrt(252); vt = min(2.0, 0.15 / vol) if vol > 0 else 1.0
        trend = C[k] > np.mean(C[k - 199:k + 1]); vx = VIX.get(D[k])
        w[k] = {'BUY & HOLD': 1.0, 'VOL-TARGET 15%': vt, 'TREND 200d': 1.0 if trend else 0.0, 'VOL-TARGET + TREND': vt if trend else 0.0,
                'VOL-TARGET + VIX<30': (vt if (vx is None or vx < 30) else 0.0)}[kind]
    return w
def stats(kind, lo, hi):
    w = weights(kind); eq = 1.0; curve = []; rets = []; years = {}; prev = 0.0
    for k in range(200, len(C) - 1):
        d = D[k + 1]
        if not (lo <= d.year <= hi): prev = w[k]; continue
        r = w[k] * (C[k + 1] / C[k] - 1) - 0.0002 * abs(w[k] - prev); prev = w[k]
        eq *= 1 + r; rets.append(r); curve.append((d, eq)); years.setdefault(d.year, 1.0); years[d.year] *= 1 + r
    e = np.array([c[1] for c in curve]); peak = np.maximum.accumulate(e); dd = (peak - e) / peak
    under = 0; longest = 0
    for x in dd: under = under + 1 if x > 0 else 0; longest = max(longest, under)
    yrs = len(rets) / 252; cagr = e[-1] ** (1 / yrs) - 1; sh = np.mean(rets) / np.std(rets) * math.sqrt(252)
    wy = min(years, key=years.get)
    return cagr, sh, dd.max(), years[wy] - 1, wy, longest / 252, curve
CRASH = {'2000-02': (dt.date(2000, 3, 10), dt.date(2002, 10, 9)), '2008': (dt.date(2007, 10, 31), dt.date(2009, 3, 9)),
         '2020': (dt.date(2020, 2, 19), dt.date(2020, 3, 23)), '2022': (dt.date(2021, 12, 31), dt.date(2022, 12, 28))}
for lo, hi in ((1986, 2026), (1986, 2009), (2010, 2026)):
    print(f'\n== {lo}-{hi}')
    for kind in ('BUY & HOLD', 'VOL-TARGET 15%', 'TREND 200d', 'VOL-TARGET + TREND', 'VOL-TARGET + VIX<30'):
        cagr, sh, mdd, wyr, wy, uw, curve = stats(kind, lo, hi)
        cr = ''
        if (lo, hi) == (1986, 2026):
            cd = dict(curve)
            def at(day):
                ks = [x for x in cd if x <= day]; return cd[max(ks)] if ks else None
            cr = ' | crashes: ' + ' '.join(f'{n} {100*(at(b)/at(a)-1):+.0f}%' for n, (a, b) in CRASH.items() if at(a) and at(b))
        print(f'  {kind:20} CAGR {100*cagr:5.1f}%  Sharpe {sh:4.2f}  max DD {100*mdd:5.1f}%  worst year {100*wyr:+6.1f}% ({wy})  longest under water {uw:4.1f} yrs{cr}')
