#!/usr/bin/env python3
"""cross_market_eu_asia.py — 2026-11-01, research/preregistered/2026-11-01_cross_market_europe_asia.md. Read-only.
usage: cross_market_eu_asia.py HISTDATA_DIR SCRATCH"""
import sys, glob, io, zipfile, datetime as dt, collections, statistics as st, math, csv, numpy as np
from zoneinfo import ZoneInfo
H, S = sys.argv[1], sys.argv[2]; NY = ZoneInfo('America/New_York')
def load(ins):
    days = collections.defaultdict(dict)
    for f in sorted(glob.glob(f'{H}/{ins}_*.zip')):
        with zipfile.ZipFile(f) as z:
            for nm in z.namelist():
                if not nm.endswith('.csv'): continue
                for ln in io.TextIOWrapper(z.open(nm)):
                    a = ln.strip().split(';')
                    if len(a) < 5: continue
                    t = dt.datetime.strptime(a[0], '%Y%m%d %H%M%S')   # New York local clock
                    days[int(t.strftime('%Y%m%d'))][t.hour * 60 + t.minute] = (float(a[1]), float(a[2]), float(a[3]), float(a[4]))
    return days
def feature(days, m0, m1):
    """return (close at m1 − open at m0) / own 14-day range ATR, per NY date (the window must be inside one NY date)."""
    ds = sorted(days); out = {}; rng = {}
    for d in ds:
        bars = [b for m, b in days[d].items() if m0 <= m <= m1]
        if len(bars) < 0.7 * (m1 - m0): continue
        rng[d] = max(b[1] for b in bars) - min(b[2] for b in bars)
    dk = sorted(rng)
    for i, d in enumerate(dk):
        if i < 14: continue
        atr = st.mean(rng[x] for x in dk[i - 14:i]); o = days[d].get(m0) or days[d].get(min(m for m in days[d] if m >= m0)); c = days[d].get(m1) or days[d].get(max(m for m in days[d] if m <= m1))
        if atr > 0: out[d] = (c[3] - o[0]) / atr
    return out
EU = feature(load('grxeur'), 180, 565); FT = feature(load('ukxgbp'), 180, 565)
NKd = load('jpxjpy')
# Nikkei session = 20:00 → ~02:00 NY, crosses midnight: assign to the NEXT NY date; use 20:00-23:59 of day d and 00:00-02:00 of d+1
NK = {}
nd = sorted(NKd)
for i, d in enumerate(nd[:-1]):
    d2 = nd[i + 1]
    if (dt.datetime.strptime(str(d2), '%Y%m%d') - dt.datetime.strptime(str(d), '%Y%m%d')).days > 3: continue
    ev = {m: b for m, b in NKd[d].items() if m >= 1200}; mo = {m: b for m, b in NKd[d2].items() if m <= 130}
    if len(ev) < 150 or len(mo) < 60: continue
    o = ev[min(ev)][0]; c = mo[max(mo)][3]; rng_ = max(b[1] for b in list(ev.values()) + list(mo.values())) - min(b[2] for b in list(ev.values()) + list(mo.values()))
    NK[d2] = (o, c, rng_)
nk_dates = sorted(NK); NKf = {}
for i, d in enumerate(nk_dates):
    if i < 14: continue
    atr = st.mean(NK[x][2] for x in nk_dates[i - 14:i]); NKf[d] = (NK[d][1] - NK[d][0]) / atr if atr > 0 else None
# NQ day trades from the 1m cache
a = np.loadtxt('data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4)); t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
O = {}; X1130 = {}; X = {}; hi = collections.defaultdict(lambda: -1e9); lo = collections.defaultdict(lambda: 1e9)
for d, m, o, h, l, c in zip(day, mod, a[:, 1], a[:, 2], a[:, 3], a[:, 4]):
    if m == 570: O[ymd(d)] = o
    if m == 690: X1130[ymd(d)] = o
    if m == 955: X[ymd(d)] = o
    if 570 <= m < 960: hi[ymd(d)] = max(hi[ymd(d)], h); lo[ymd(d)] = min(lo[ymd(d)], l)
ds = sorted(d for d in O if d in X and 20100701 <= d); ATR = {}
for i, d in enumerate(ds):
    if i >= 14: ATR[d] = st.mean(hi[x] - lo[x] for x in ds[i - 14:i])
def per(d): y = d // 10000; return '2010-18' if y <= 2018 else '2019-24' if y <= 2024 else '2025-26'
def tt(x): return st.mean(x) / (st.pstdev(x) / math.sqrt(len(x))) if len(x) > 2 else float('nan')
print("T1 — NQ 09:30 → 15:55 in the direction of the foreign session (pts at today's ATR, cost 1)")
for nm, F in (('DAX 03:00-09:25 ET', EU), ('FTSE 03:00-09:25 ET', FT), ('Nikkei session', NKf)):
    for k in (0.3, 0.5):
        rows = collections.defaultdict(list)
        for d in ds:
            v = F.get(d)
            if v is None or d not in ATR or abs(v) < k: continue
            s = 1 if v > 0 else -1; rows[per(d)].append((s * (X[d] - O[d]) * 307 / ATR[d]) - 1.0)
        allp = [v for p in rows for v in rows[p] if p != '2025-26']
        print(f"  {nm:20} |{nm[:3]}| ≥ {k}: " + '  '.join(f"{p} n{len(rows[p]):4} {st.mean(rows[p]) if rows[p] else 0:+6.1f}" for p in ('2010-18', '2019-24', '2025-26')) + f"  | 2010-24 t {tt(allp):5.2f}")
print("\nT2 — filter on the gap retest / 10:00 pair (R per trade, win %):")
for lab, path in (('gap retest', f'{S}/rank/out/reports/gap_retest.wf_trades.csv'), ('10:00 mom', f'{S}/rank/out/reports/pdm_mom.wf_trades.csv'), ('10:00 gap', f'{S}/rank/out/reports/pdm_gap.wf_trades.csv')):
    T = [(int(r['date']), int(r['dir']), float(r['net_pts']) / float(r['stop_pts'])) for r in csv.DictReader(open(path)) if int(r['date']) >= 20110101]
    for nm, F in (('DAX', EU), ('FTSE', FT), ('Nikkei', NKf)):
        for lo_, hi_, pl in ((2011, 2024, '2011-24'), (2025, 2026, '2025-26')):
            ag = [R for d, s, R in T if lo_ <= d // 10000 <= hi_ and F.get(d) is not None and abs(F[d]) >= 0.2 and s * F[d] > 0]
            dis = [R for d, s, R in T if lo_ <= d // 10000 <= hi_ and F.get(d) is not None and abs(F[d]) >= 0.2 and s * F[d] < 0]
            fl = [R for d, s, R in T if lo_ <= d // 10000 <= hi_ and F.get(d) is not None and abs(F[d]) < 0.2]
            f = lambda x: f"{st.mean(x):+.3f}R {100*sum(v>0 for v in x)/len(x):3.0f}% (n{len(x)})" if x else "—"
            print(f"  {lab:10} {nm:6} {pl}: agree {f(ag):26} disagree {f(dis):26} flat {f(fl)}")
print("\nT3 — European close 11:30 ET: NQ 09:30→11:30 move ≥ 0.3 ATR, then 11:30 → 15:55 with / against (pts, cost 1)")
for lab, sgn in (('with', 1), ('against', -1)):
    rows = collections.defaultdict(list)
    for d in ds:
        if d not in ATR or d not in X1130: continue
        mv = X1130[d] - O[d]
        if abs(mv) < 0.3 * ATR[d]: continue
        s = sgn * (1 if mv > 0 else -1); rows[per(d)].append(s * (X[d] - X1130[d]) * 307 / ATR[d] - 1.0)
    allp = [v for p in rows for v in rows[p] if p != '2025-26']
    print(f"  {lab:8}: " + '  '.join(f"{p} n{len(rows[p]):4} {st.mean(rows[p]) if rows[p] else 0:+6.1f}" for p in ('2010-18', '2019-24', '2025-26')) + f"  | 2010-24 t {tt(allp):5.2f}")
