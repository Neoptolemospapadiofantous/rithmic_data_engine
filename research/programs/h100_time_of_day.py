#!/usr/bin/env python3
"""h100_time_of_day.py — 2026-11-03, research/preregistered/2026-11-03_h100_time_of_day.md (items 41-60, program reads).

Read-only: data/edge_lab/cache/NQ.csv (ET wall-clock epochs), data/edge_lab/cache/fomc.txt, data/regime/VIX_History.csv, and the
legs' screen trades written by `build-exp/edge_lab run SPEC --trades --out DIR` (DIR/reports/<id>_full.trades.csv; specs = the leg
specs with "to" removed and "_full" appended to the id). Usage: python3 research/programs/h100_time_of_day.py LEG_TRADES_DIR
"""
import sys, math, collections, datetime as dt
import numpy as np, pandas as pd

def tstat(x):
    x = np.asarray(x, float)
    return x.mean() / (x.std() / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')

def per(y):
    return '2011-18' if y <= 2018 else '2019-24' if y <= 2024 else '2025-26'

a = pd.read_csv('data/edge_lab/cache/NQ.csv', header=None, usecols=range(6),
                names=['t', 'o', 'h', 'l', 'c', 'v']).to_numpy()
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
rth = np.where((mod >= 570) & (mod < 960))[0]
D = collections.defaultdict(dict)
for i in rth: D[int(day[i])][int(mod[i])] = i
alld = sorted(D)
full = [d for d in alld if 570 in D[d] and 959 in D[d] and len(D[d]) >= 380]
def date(d): return dt.date(1970, 1, 1) + dt.timedelta(days=int(d))
fomc = set(open('data/edge_lab/cache/fomc.txt').read().split())
vix = pd.read_csv('data/regime/VIX_History.csv'); vix['d'] = pd.to_datetime(vix['DATE'], format='%m/%d/%Y').dt.date
vixc = dict(zip(vix['d'], vix['CLOSE']))
def prior_vix(d):
    x = date(d) - dt.timedelta(days=1)
    for _ in range(10):
        if x in vixc: return vixc[x]
        x -= dt.timedelta(days=1)
    return float('nan')

def report(name, rows, cost_list=(1.0, 1.5)):
    """rows: list of (year, gross pts)."""
    print(f'  {name}')
    for c in cost_list:
        parts = []
        for p in ('2011-18', '2019-24', '2025-26'):
            x = [g - c for y, g in rows if per(y) == p]
            if x: parts.append(f'{p} n {len(x)} {np.mean(x):+.2f} t {tstat(x):+.2f}')
        x = [g - c for y, g in rows if y <= 2024]
        pos = sum(v for v in x if v > 0); neg = -sum(v for v in x if v < 0)
        print(f'    cost {c}: ' + ' | '.join(parts) + f' || 2011-24 t {tstat(x):+.2f} PF {pos/max(neg,1e-9):.2f}')

# ---------------------------------------------------------------- 41 / 42 / 43 exact (RTH first half hour → 15:30-15:59)
print('== 41/42/43: sign(open → 10:00) traded 15:30 → 15:59 (fill 15:30 open, exit 15:59 close; points, 1 contract)')
r41, r42, r43 = [], [], []
hist_abs, hist_vol = [], []
for d in full:
    idx = D[d]
    if 600 not in idx or 930 not in idx: continue
    o = a[idx[570], 1]; f30 = a[idx[600], 1] - o
    vol30 = sum(a[idx[m], 5] for m in range(570, 600) if m in idx)
    y = date(d).year
    if y >= 2011 and f30 != 0:
        g = np.sign(f30) * (a[idx[959], 4] - a[idx[930], 1])
        r41.append((y, g))
        if len(hist_abs) >= 20 and abs(f30 / o) > np.median(hist_abs[-20:]): r42.append((y, g))
        if len(hist_vol) >= 20 and vol30 > np.median(hist_vol[-20:]): r43.append((y, g))
    hist_abs.append(abs(f30 / o)); hist_vol.append(vol30)
report('41 all days', r41); report('42 |first 30 min| > 20-day median', r42); report('43 first-30-min volume > 20-day median', r43)

# ---------------------------------------------------------------- 48 VIX-scaled noise band (47 rule = research/programs/noise_band.py)
print('\n== 48: Zarattini noise band, sigma(t) × (prior VIX / mean prior VIX over the same 14 sessions)^p; pts/session')
mv = {}
for d in full:
    o = a[D[d][570], 1]; mv[d] = {m: abs(a[i, 4] / o - 1) for m, i in D[d].items()}
def band_run(p, cost):
    out = collections.defaultdict(list)
    for k in range(15, len(full)):
        d = full[k]; prev = full[k - 1]; hist = full[k - 14:k]
        if (d - prev) > 7: continue
        y = date(d).year
        if y < 2011: continue
        idx = D[d]; o = a[idx[570], 1]; pc = a[D[prev][959], 4]
        scale = 1.0
        if p:
            v0 = prior_vix(d); vh = [prior_vix(h) for h in hist]
            if not (v0 > 0) or not all(x > 0 for x in vh): continue
            scale = (v0 / np.mean(vh)) ** p
        pv = vv = 0.0; vw = {}
        for m in range(570, 960):
            if m in idx:
                i = idx[m]; tp = (a[i, 2] + a[i, 3] + a[i, 4]) / 3; vol = max(a[i, 5], 1); pv += tp * vol; vv += vol
            vw[m] = pv / vv if vv else o
        pos = 0; entry = 0.0; pnl = {1: 0.0, -1: 0.0}
        def fill(m):
            for q in range(m + 1, m + 5):
                if q in idx: return a[idx[q], 1]
            return None
        for m in range(600, 931, 30):
            if m not in idx: continue
            sig = np.mean([mv[h][m] for h in hist if m in mv[h]]) * scale
            ub = max(o, pc) * (1 + sig); lb = min(o, pc) * (1 - sig); px = a[idx[m], 4]
            want = pos
            if pos == 0: want = 1 if px > ub else -1 if px < lb else 0
            elif pos > 0 and px < max(ub, vw[m]): want = -1 if px < lb else 0
            elif pos < 0 and px > min(lb, vw[m]): want = 1 if px > ub else 0
            if want != pos:
                f = fill(m)
                if f is None: continue
                if pos != 0:
                    for s in (1, -1): pnl[s] += s * pos * (f - entry) - cost
                if want != 0: entry = f
                pos = want
        if pos != 0:
            f = a[idx[959], 4]
            for s in (1, -1): pnl[s] += s * pos * (f - entry) - cost
        out[per(y)].append(pnl[1]); out[per(y) + 'R'].append(pnl[-1])
    return out
for p in (0, 1, 0.5):
    for cost in (1.0, 1.5):
        o = band_run(p, cost)
        s = ' | '.join(f"{q} {np.mean(o[q]):+.2f} (t {tstat(o[q]):+.2f}, rev {np.mean(o[q+'R']):+.2f})" for q in ('2011-18', '2019-24', '2025-26'))
        x = o['2011-18'] + o['2019-24']
        print(f'  p {p} cost {cost}: {s} || 2011-24 {np.mean(x):+.2f} t {tstat(x):+.2f}')

# ---------------------------------------------------------------- 57 opex description
print('\n== 57: monthly opex Fridays (3rd Friday) vs other Fridays, RTH, by period')
atr = {}; rngs = []
for d in full:
    idx = D[d]; hi = max(a[i, 2] for i in idx.values()); lo = min(a[i, 3] for i in idx.values())
    if len(rngs) >= 14: atr[d] = np.mean(rngs[-14:])
    rngs.append(hi - lo)
stats = collections.defaultdict(lambda: collections.defaultdict(list))
for d in full:
    x = date(d)
    if x.weekday() != 4 or d not in atr or x.year < 2011: continue
    kind = 'opex' if 15 <= x.day <= 21 else 'other Fri'
    idx = D[d]; o = a[idx[570], 1]; c = a[idx[959], 4]
    hi = max(a[i, 2] for i in idx.values()); lo = min(a[i, 3] for i in idx.values())
    ih = max(a[idx[m], 2] for m in range(570, 630) if m in idx); il = min(a[idx[m], 3] for m in range(570, 630) if m in idx)
    q = stats[(kind, per(x.year))]
    q['range/atr'].append((hi - lo) / atr[d]); q['|c-o|/range'].append(abs(c - o) / max(hi - lo, 1e-9))
    q['close inside IB'].append(1.0 if il <= c <= ih else 0.0)
for p in ('2011-18', '2019-24', '2025-26'):
    for kind in ('opex', 'other Fri'):
        q = stats[(kind, p)]
        print(f"  {p} {kind:9s} n {len(q['range/atr']):3d}  range/ATR {np.mean(q['range/atr']):.2f}  "
              f"|close-open|/range {np.mean(q['|c-o|/range']):.2f}  close inside first-hour range {100*np.mean(q['close inside IB']):.0f}%")

# ---------------------------------------------------------------- filters 51 / 56 / 58 / 60 on the legs
print('\n== filters on the legs (best-variant screen trades, full history, net pts at edge_lab 1.0 cost; removed = the filter would skip)')
tset = set(full)
halfday = {d for d in alld if 570 in D[d] and max(D[d]) < 810 and date(d).weekday() < 5}
tdays = sorted(d for d in alld if len(D[d]) >= 100)
nextday = {tdays[i]: tdays[i + 1] for i in range(len(tdays) - 1)}
def prehol(d):   # next trading day is more than one weekday away (a weekday holiday in between)
    n = nextday.get(d)
    if n is None: return False
    gap = [date(d) + dt.timedelta(days=k) for k in range(1, n - d)]
    return any(x.weekday() < 5 for x in gap)
legdir = sys.argv[1]
def pr(sel, label):
    out = []
    for p in ('2010-18', '2019-24', '2025+'):
        x = [n for y, n in sel if {'2010-18': y <= 2018, '2019-24': 2019 <= y <= 2024, '2025+': y >= 2025}[p]]
        out.append(f'{p} n {len(x)} {np.mean(x) if x else 0:+.2f}')
    x = [n for y, n in sel if y <= 2024]
    print(f'    {label:22s} ' + ' | '.join(out) + f' || 2010-24 t {tstat(x):+.2f}')
for leg in ('so_cascade', 'gap_or_retest', 'pdm_gap_confirm', 'pdm_mom_confirm', 'weak_day_long', 'eu_close_cont'):
    tr = pd.read_csv(f'{legdir}/reports/{leg}_full.trades.csv')
    rows = []
    for _, r in tr.iterrows():
        d = int(r.entry_epoch) // 86400; m = (int(r.entry_epoch) % 86400) // 60; x = date(d)
        rows.append(dict(y=x.year, n=r.net_pts, m=m, wd=x.weekday(), fomc=x.isoformat() in fomc, d=d))
    print(f'  {leg}: {len(rows)} trades, entry minutes {min(r["m"] for r in rows)//60:02d}:{min(r["m"] for r in rows)%60:02d}'
          f'-{max(r["m"] for r in rows)//60:02d}:{max(r["m"] for r in rows)%60:02d}')
    pr([(r['y'], r['n']) for r in rows], 'all')
    pr([(r['y'], r['n']) for r in rows if 690 <= r['m'] < 810], '51 lunch entries')
    for w, nm in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri')):
        pr([(r['y'], r['n']) for r in rows if r['wd'] == w], f'56 {nm}')
    pr([(r['y'], r['n']) for r in rows if r['fomc'] and r['m'] < 840], '58 FOMC before 14:00')
    pr([(r['y'], r['n']) for r in rows if prehol(r['d'])], '60 pre-holiday')
    pr([(r['y'], r['n']) for r in rows if r['d'] in halfday], '60 half day')
