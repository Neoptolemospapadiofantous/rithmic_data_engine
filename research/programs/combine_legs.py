# 2026-10-30 combine_legs.py (founder: "sure" to combining the VWAP trend book with two separately proven edges). Research only.
# Rebuilds, from NQ 1m bars, the two other legs exactly as their configs describe, then combines them with the VWAP book's
# out-of-sample trades (ny_e2e.py DUMP) and writes dump-format CSVs for the Lucid simulation:
#  WEAK  config/tradeify_day_config.json: prior RTH day weak (IBS < 0.3 | RSI2 < 20 | 2 lower closes | body < −1 ATR) AND prior VIX
#        close ≥ 20 → buy the 09:30 open, sell 15:55, no stop; 1 unit, 2 units when VIX ≥ 25.
#  PD    config/paper_fleet.json pd_gap_1000: at the 10:00 1m close, |close − 09:30 open| / (09:30-10:00 range) ≥ 0.55, gap = open −
#        prior RTH close with |gap| ≥ 0.1 ATR and the move on the gap side → enter that way, stop 0.25 ATR, target 2R, flat 15:55.
#  WEAK150 the same WEAK trade flattened intraday when it is down 150 pts (the daily stop / Lucid's $1,200 at 4 MNQ).
#  ATR = 14-day Wilder ATR of RTH bars (prior days only). Points scaled to today's ATR (× 307 / ATR), 1.5 pts cost per unit.
#  COMBOS  FILL: the VWAP book trades as now; on days it takes no trade, WEAK (if it fires) else PD.
#          SLEEVES: all three run as separate positions; the day's total is floored at −150 (the daily stop, approximate).
# Usage: combine_legs.py <scratch dir with r4/base.csv> <out dir>
import csv, sys, math, collections, statistics as st
from datetime import datetime, timezone, date
S, OUT = sys.argv[1], sys.argv[2]; ANOW = 307.0; COST = 1.5; ROOT = '/home/theone/Desktop/rithmic_engine'
bars = collections.defaultdict(list)
with open(ROOT + '/data/edge_lab/cache/NQ.csv') as f:
    for line in f:
        p = line.split(','); t = int(p[0]); d = datetime.fromtimestamp(t, timezone.utc); m = d.hour * 60 + d.minute
        if 570 <= m < 960 and d.weekday() < 5: bars[d.year * 10000 + d.month * 100 + d.day].append((m, float(p[1]), float(p[2]), float(p[3]), float(p[4])))
days = sorted(k for k, v in bars.items() if len(v) >= 350)
vix = {}
for r in csv.DictReader(open(ROOT + '/data/regime/VIX_History.csv')):
    mo, dd, yy = r['DATE'].split('/'); vix[int(yy) * 10000 + int(mo) * 100 + int(dd)] = float(r['CLOSE'])
vdates = sorted(vix)
def prior_vix(d):
    import bisect
    i = bisect.bisect_left(vdates, d) - 1; return vix[vdates[i]] if i >= 0 else None
D = {}
atr = None; prev = None; rsi_up = rsi_dn = None
for d in days:
    b = bars[d]; o = b[0][1]; h = max(x[2] for x in b); l = min(x[3] for x in b); c = b[-1][4]
    x = dict(o=o, h=h, l=l, c=c, atr=atr, prev=prev)
    if prev:
        tr = max(h - l, abs(h - prev['c']), abs(l - prev['c'])); atr = tr if atr is None else atr + (tr - atr) / 14
        ch = c - prev['c']; up, dn = max(ch, 0), max(-ch, 0)
        rsi_up = up if rsi_up is None else rsi_up + (up - rsi_up) / 2; rsi_dn = dn if rsi_dn is None else rsi_dn + (dn - rsi_dn) / 2
        x['rsi2'] = 100 if rsi_dn == 0 else 100 - 100 / (1 + rsi_up / rsi_dn)
    D[d] = x; prev = x
legs = {'WEAK': {}, 'PD': {}, 'WEAK150': {}}
for i, d in enumerate(days):
    x = D[d]; p1 = x['prev']
    if not p1 or not x['atr'] or not p1.get('prev') or 'rsi2' not in p1: continue
    A = x['atr']; k = ANOW / A; b = bars[d]
    # WEAK
    v = prior_vix(d); p2 = p1['prev']
    weak = ((p1['c'] - p1['l']) / max(p1['h'] - p1['l'], 1e-9) < 0.3 or p1['rsi2'] < 20 or (p1['c'] < p2['c'] and p2.get('prev') and p2['c'] < p2['prev']['c'])
            or (p1['c'] - p1['o']) < -(p1['atr'] or 1e9))
    if v is not None and v >= 20 and weak:
        ex = next((y for y in b if y[0] >= 955), b[-1]); u = 2 if v >= 25 else 1
        legs['WEAK'][d] = dict(te=930, tx=955, side='BUY', E=x['o'], pts=(ex[1] - x['o']) * k * u - COST * u, units=u, raw=ex[1] - x['o'])
        # WEAK150: the same trade flattened intraday the moment it is down 150 pts (today's ATR scale, all units) — the daily stop
        stopPx = x['o'] - (150.0 / (k * u)); res, tx = None, 955
        for y in b:
            if y[0] >= 955: res = y[1] - x['o']; break
            if y[3] <= stopPx: res = stopPx - x['o']; tx = y[0]; break
        if res is None: res = b[-1][4] - x['o']
        legs.setdefault('WEAK150', {})[d] = dict(te=930, tx=tx, side='BUY', E=x['o'], pts=res * k * u - COST * u, units=u, raw=res)
    # PD gap side at the 10:00 close
    pre = [y for y in b if y[0] < 600]
    if len(pre) >= 25 and p1:
        c10 = pre[-1][4]; hod = max(y[2] for y in pre); lod = min(y[3] for y in pre); o = x['o']
        path = abs(c10 - o) / max(hod - lod, 1.0); gap = o - p1['c']
        if path >= 0.55 and abs(gap) >= 0.1 * A and (gap > 0) == (c10 > o) and c10 != o:
            dr = 1 if gap > 0 else -1; stp = 0.25 * A; tg = c10 + dr * 2 * stp; sl = c10 - dr * stp; res = None; tx = 955
            for y in b:
                if y[0] < 600: continue
                if y[0] >= 955: res = dr * (y[1] - c10); tx = 955; break
                if (y[3] <= sl) if dr > 0 else (y[2] >= sl): res = -stp; tx = y[0]; break
                if (y[2] >= tg) if dr > 0 else (y[3] <= tg): res = 2 * stp; tx = y[0]; break
            if res is None: res = dr * (b[-1][4] - c10)
            legs['PD'][d] = dict(te=600, tx=tx, side='BUY' if dr > 0 else 'SELL', E=c10, pts=res * k - COST, units=1, raw=res)
vw = collections.defaultdict(list)
for r in csv.DictReader(open(S + '/r4/base.csv')): vw[int(r['date'])].append(r)
start = min(vw); allds = [d for d in days if d >= start]
def leg_stats(name, L):
    v = [t['pts'] for d, t in L.items() if d >= start]; raw = [t['raw'] for d, t in L.items()]
    yrs = (allds[-1] - allds[0]) / 10000
    gw = sum(x for x in v if x > 0); gl = -sum(x for x in v if x < 0)
    print(f'  {name:5s} {len(v)} trades 2015-26 ({len(v)/yrs:.0f}/yr) | {st.mean(v):+.1f} pts/trade (today-ATR scale) | win {100*sum(x>0 for x in v)/len(v):.0f}% | PF {gw/gl:.2f} | worst {min(v):+.0f}')
print('Legs, rebuilt (check vs published: WEAK PF 1.60, 33/yr, 14/16 years; PD 2019-24 ~ +28 raw pts/trade):')
leg_stats('WEAK', legs['WEAK']); leg_stats('W150', legs['WEAK150']); leg_stats('PD', legs['PD'])
pd19 = [t['raw'] - 1.0 for d, t in legs['PD'].items() if 20190101 <= d < 20250101]; print(f'  PD 2019-24 raw pts/trade at 1.0 cost: {st.mean(pd19):+.1f} (n {len(pd19)})')
wy = collections.defaultdict(float)
for d, t in legs['WEAK'].items(): wy[d // 10000] += t['raw'] * t['units']
print(f'  WEAK positive years {sum(v > 0 for v in wy.values())}/{len(wy)}')
vd = {d for d in vw}; wd = {d for d in legs['WEAK'] if d >= start}; pdd = {d for d in legs['PD'] if d >= start}
print(f'\nDays 2015-26: VWAP book trades {len(vd)} | WEAK {len(wd)} (on VWAP days {len(wd & vd)}) | PD {len(pdd)} (on VWAP days {len(pdd & vd)})')
day_v = {d: sum(float(r['pts_net']) for r in rs) for d, rs in vw.items()}
for name, L in (('WEAK', legs['WEAK']), ('PD', legs['PD'])):
    both = [d for d in L if d in day_v]
    if len(both) > 10:
        a = [day_v[d] for d in both]; b = [L[d]['pts'] for d in both]
        ma, mb = st.mean(a), st.mean(b); cov = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / len(a)
        print(f'  same-day correlation VWAP vs {name}: {cov / (st.pstdev(a) * st.pstdev(b)):+.2f} over {len(both)} shared days')
def write(fn, rows):
    with open(fn, 'w') as f:
        f.write('date,entry_et,exit_et,entry,gate,slot,exit_rule,side,entry_px,pts_net,how\n')
        for d, leg, t in sorted(rows, key=lambda z: z[0]):
            f.write(f"{d},{t['te']//60:02d}:{t['te']%60:02d},{t['tx']//60:02d}:{t['tx']%60:02d},{leg},,,,{t['side']},{t['E']:.2f},{t['pts']:.1f},exit\n")
fill = []; sleeves = []
for d in allds:
    if d in vw:
        for r in vw[d]:
            hh, mm = map(int, r['entry_et'].split(':')); hx, mx = map(int, r['exit_et'].split(':'))
            fill.append((d, 'VWAP', dict(te=hh * 60 + mm, tx=hx * 60 + mx, side=r['side'], E=float(r['entry_px']), pts=float(r['pts_net']))))
    elif d in legs['WEAK']: fill.append((d, 'WEAK', legs['WEAK'][d]))
    elif d in legs['PD']: fill.append((d, 'PD', legs['PD'][d]))
    tot = day_v.get(d, 0) + (legs['WEAK'][d]['pts'] if d in legs['WEAK'] else 0) + (legs['PD'][d]['pts'] if d in legs['PD'] else 0)
    if d in vw or d in legs['WEAK'] or d in legs['PD']: sleeves.append((d, 'ALL', dict(te=930, tx=955, side='BUY', E=0, pts=max(tot, -150.0))))
write(OUT + '/combo_fill.csv', fill); write(OUT + '/combo_sleeves.csv', sleeves)
for name in ('WEAK', 'PD', 'WEAK150'):
    write(OUT + f'/leg_{name.lower()}.csv', [(d, name, t) for d, t in legs[name].items() if d >= start])
print('wrote', OUT)
