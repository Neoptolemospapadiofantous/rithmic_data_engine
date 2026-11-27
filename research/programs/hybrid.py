#!/usr/bin/env python3
"""hybrid.py — research/preregistered/2026-11-03_hybrid.md. Read-only."""
import csv, math, statistics as st, datetime as dt, collections, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
# ---------- CORE daily returns (vol-target 15 % + 200d trend) from FRED Nasdaq-100
px = []
for r in csv.DictReader(open(f'{ROOT}/data/regime/NASDAQ100_fred.csv')):
    try: px.append((dt.date.fromisoformat(r['observation_date']), float(r['NASDAQ100'])))
    except ValueError: pass
D = [p[0] for p in px]; C = np.array([p[1] for p in px]); LR = np.diff(np.log(C))
CORE = {}; prev = 0.0
for k in range(200, len(C) - 1):
    vol = np.std(LR[k - 20:k]) * math.sqrt(252); vt = min(2.0, 0.15 / vol) if vol > 0 else 1.0
    w = vt if C[k] > np.mean(C[k - 199:k + 1]) else 0.0
    CORE[D[k + 1]] = w * (C[k + 1] / C[k] - 1) - 0.0002 * abs(w - prev); prev = w
# ---------- legs + prop account from payout_levers_flex.py (DLL fix, account(), LEG, shrink)
src = open(f'{ROOT}/research/programs/payout_levers_flex.py').read()
exec(src[:src.index("PER = (('2019-24'")])
shrink(0.5)
def ymd2date(x): return dt.date(x // 10000, x // 100 % 100, x % 100)
def leg_pnl(d):        # opening book first-of(pair, cascade, gor) + weak-day, 2 MNQ each, $ (today size)
    out = 0.0; c = [LEG[k][d] for k in ('pair', 'cascade') if d in LEG[k]]
    if c: out += min(c, key=lambda v: v[0])[1] * 2 * 2
    if d in LEG['weak']: out += LEG['weak'][d][1] * 2 * 2
    return out
# ---------- A
days = sorted(d for d in CORE if dt.date(2011, 1, 1) <= d <= dt.date(2026, 10, 15))
legd = {ymd2date(s): leg_pnl(s) for s in SES}
def book(kind, cap=50000.0):
    eq = cap; curve = []; rets = []; yr = collections.defaultdict(lambda: 1.0)
    for d in days:
        r = 0.0
        if 'CORE' in kind: r += CORE[d]
        if 'LEGS' in kind: r += legd.get(d, 0.0) / eq
        eq *= 1 + r; rets.append(r); curve.append(eq); yr[d.year] *= 1 + r
    e = np.array(curve); dd = ((np.maximum.accumulate(e) - e) / np.maximum.accumulate(e)).max()
    yrs = len(rets) / 252; wy = min(yr, key=yr.get)
    return (e[-1] / cap) ** (1 / yrs) - 1, np.mean(rets) / np.std(rets) * math.sqrt(252), dd, yr[wy] - 1, wy, rets
print('A. own account $50,000, 2011-01 → 2026-10 (legs at half edge, 2 MNQ each)')
R = {}
for k in ('CORE', 'LEGS', 'CORE + LEGS'):
    cagr, sh, dd, wyr, wy, rets = book(k); R[k] = rets
    print(f'  {k:12} CAGR {100*cagr:5.1f}%  Sharpe {sh:4.2f}  max DD {100*dd:5.1f}%  worst year {100*wyr:+6.1f}% ({wy})')
print(f'  daily correlation CORE vs LEGS: {np.corrcoef(R["CORE"], R["LEGS"])[0,1]:+.2f}')
# ---------- B
F['fee'] = 45.15; F['budget'] = 4 * F['fee']
SESD = [ymd2date(s) for s in SES]
def hybrid(y0, years):
    flows = collections.defaultdict(float); fees = 0.0
    for y in range(y0, y0 + years):
        i0 = next((i for i, d in enumerate(SESD) if d >= dt.date(y, 1, 1)), None)
        if i0 is None or i0 + 252 > len(SES): continue
        for k in range(5):
            for t, a in account(i0 + 5 * k, H=252):
                d = SESD[min(i0 + 5 * k + t, len(SESD) - 1)]
                if a > 0: flows[d] += a
                else: fees += -a
    bal = 0.0; end = dt.date(y0 + years, 1, 1)
    for d in sorted(CORE):
        if d < dt.date(y0, 1, 1) or d >= end: continue
        bal *= 1 + CORE[d]; bal += flows.get(d, 0.0)
    return fees, sum(flows.values()), bal
print('\nB. hybrid: 5 discounted Lucid Flex slots opened each January, payouts → own account running CORE (half edge)')
for years in (1, 2, 5):
    rows = []
    for y0 in range(2016, 2026 - years + 1):
        f, p, b = hybrid(y0, years); rows.append((y0, f, p, b))
    if not rows: continue
    bals = [r[3] for r in rows]; nets = [r[3] - r[1] for r in rows]
    print(f'  {years}-year windows ({len(rows)} start years): fees paid median ${st.median(r[1] for r in rows):,.0f} | payouts in median ${st.median(r[2] for r in rows):,.0f} '
          f'| own-account balance median ${st.median(bals):,.0f} (worst ${min(bals):,.0f}, best ${max(bals):,.0f}) | balance − fees median ${st.median(nets):,.0f}, worst ${min(nets):,.0f}')
    for y0, f, p, b in rows: print(f'      start {y0}: fees ${f:,.0f}  payouts ${p:,.0f}  balance ${b:,.0f}')
