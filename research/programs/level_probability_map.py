#!/usr/bin/env python3
"""level_probability_map.py — research/preregistered/2026-11-03_level_probability_map.md. Read-only.
VWAP / SD bands / prior-day and overnight profile levels: bounce vs break probability per level × time × side × context,
walk-forward choice of cells that beat the cost."""
import math, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261103)
COST, STOPX = 1.36, 0.5
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(float)
t = a[:, 0].astype(np.int64); day = (t // 86400).astype(np.int64); mod = ((t % 86400) // 60).astype(np.int64)
byday = collections.defaultdict(list)
for i in range(len(t)): byday[int(day[i])].append(i)

def profile(c, v):
    ok = ~np.isnan(c) & (v > 0); c, v = c[ok], v[ok]
    if len(c) < 60: return None
    w = 0.0005 * c.mean(); b = np.floor(c / w).astype(int); lo = b.min()
    vol = np.bincount(b - lo, weights=v); poc = int(vol.argmax()); tot = vol.sum(); L = R = poc; acc = vol[poc]
    while acc < 0.7 * tot:
        nl = vol[L - 1] if L > 0 else -1; nr = vol[R + 1] if R + 1 < len(vol) else -1
        if nr >= nl: R += 1; acc += vol[R]
        else: L -= 1; acc += vol[L]
    return (lo + poc + 0.5) * w, (lo + R + 1) * w, (lo + L) * w   # POC, VAH, VAL

LEVELS = ['VWAP', 'VWAP+1', 'VWAP-1', 'VWAP+2', 'VWAP-2', 'PD POC', 'PD VAH', 'PD VAL', 'PD HIGH', 'PD LOW',
          'ON POC', 'ON VAH', 'ON VAL', 'ON HIGH', 'ON LOW']
BUCK = [(5, 30), (30, 90), (90, 150), (150, 270), (270, 330)]   # minutes after 09:30: 09:35-10, 10-11, 11-12, 12-14, 14-15
days = sorted(byday); prev_rth = None; rngs = []
EV = {0.10: [], 0.20: []}   # (ymd, cell, gross_bounce_pts_scaled_info...)
for di, d in enumerate(days):
    ii = np.array(byday[d]); ms = mod[ii]
    r = ii[(ms >= 570) & (ms < 960)]
    if len(r) < 350: continue
    r = r[np.argsort(mod[r])]
    B = np.full((390, 5), np.nan); B[mod[r] - 570] = a[r, 1:6]
    o, h, l, c, v = B.T
    # overnight: previous calendar day >= 18:00 + today < 09:30
    on = [k for k in byday.get(d - 1, []) if mod[k] >= 1080] + [k for k in ii if mod[k] < 570]
    ymd = int((dt.date(1970, 1, 1) + dt.timedelta(days=d)).strftime('%Y%m%d'))
    if prev_rth is not None and len(rngs) >= 14 and len(on) > 60:
        atr = float(np.mean(rngs[-14:]))
        onc = a[on, 4]; onv = a[on, 5]; onp = profile(onc, onv)
        if onp is not None and prev_rth['prof'] is not None:
            static = {'PD POC': prev_rth['prof'][0], 'PD VAH': prev_rth['prof'][1], 'PD VAL': prev_rth['prof'][2],
                      'PD HIGH': prev_rth['hi'], 'PD LOW': prev_rth['lo'], 'ON POC': onp[0], 'ON VAH': onp[1], 'ON VAL': onp[2],
                      'ON HIGH': np.nanmax(a[on, 2]), 'ON LOW': np.nanmin(a[on, 3])}
            vv = np.nan_to_num(v); tp = np.nan_to_num((h + l + c) / 3); cv = np.cumsum(vv); pv = np.cumsum(tp * vv)
            vw = np.where(cv > 0, pv / np.where(cv > 0, cv, 1), np.nan)
            sd = np.sqrt(np.clip(np.where(cv > 0, np.cumsum(vv * tp * tp) / np.where(cv > 0, cv, 1), np.nan) - vw ** 2, 0, None))
            op = o[0] if not np.isnan(o[0]) else c[0]
            seen = set()
            for i in range(5, 330):
                if np.isnan(h[i]) or np.isnan(c[i - 1]): continue
                bk = next(bi for bi, (s0, s1) in enumerate(BUCK) if s0 <= i < s1)
                lv = dict(static)
                if not np.isnan(vw[i - 1]):
                    lv.update({'VWAP': vw[i - 1], 'VWAP+1': vw[i - 1] + sd[i - 1], 'VWAP-1': vw[i - 1] - sd[i - 1],
                               'VWAP+2': vw[i - 1] + 2 * sd[i - 1], 'VWAP-2': vw[i - 1] - 2 * sd[i - 1]})
                for li, name in enumerate(LEVELS):
                    L = lv.get(name)
                    if L is None or (li, bk) in seen: continue
                    if not (l[i] <= L <= h[i]) or c[i - 1] == L: continue
                    seen.add((li, bk))
                    side = 1 if c[i - 1] > L else -1          # bounce direction: back the way price came
                    e = i + 1
                    while e < 386 and np.isnan(o[e]): e += 1
                    if e >= 380: continue
                    en = o[e]; xe = min(e + 60, 385); hh, ll = h[e:xe + 1], l[e:xe + 1]
                    ctx = int(abs(c[i] - op) >= 0.5 * atr); cell = (li, bk, int(side > 0), ctx)
                    for k in EV:
                        up = en + k * atr; dn = en - k * atr
                        hu = np.nonzero(hh >= up)[0]; hd = np.nonzero(ll <= dn)[0]
                        fu = hu[0] if len(hu) else 10 ** 6; fd = hd[0] if len(hd) else 10 ** 6
                        if fu == 10 ** 6 and fd == 10 ** 6:
                            cc = c[xe] if not np.isnan(c[xe]) else en; gl = cc - en
                            gb, gk, sb, sk, xb = side * gl, -side * gl, False, False, xe
                        elif fu == fd:                                   # both in one bar: stop first for either side
                            gb, gk, sb, sk, xb = -k * atr, -k * atr, True, True, e + fd
                        else:
                            gl = -k * atr if fd < fu else k * atr; xb = e + min(fd, fu)
                            gb, gk = side * gl, -side * gl
                            sb, sk = gb < 0, gk < 0
                        EV[k].append((ymd, cell, i, xb, gb, sb, gk, sk, 307.0 / atr))
    prof = profile(c, np.nan_to_num(v))
    prev_rth = dict(prof=prof, hi=np.nanmax(h), lo=np.nanmin(l)); rngs.append(np.nanmax(h) - np.nanmin(l))
print('events per k:', {k: len(v) for k, v in EV.items()}, flush=True)

def net_of(g, stopped, sc): return (g - COST - (STOPX if stopped else 0)) * sc
def pf(x): x = np.asarray(x); lo = -x[x < 0].sum(); return x[x > 0].sum() / lo if lo > 0 else float('inf')
def mdd(x):
    cc = np.cumsum(np.asarray(x) * 2.0); return float((np.maximum.accumulate(np.concatenate([[0.0], cc]))[1:] - cc).max()) if len(cc) else 0.0

def select_and_trade(ev, cellf):
    """walk-forward: each year trades cell-sides whose past net > +1 pt, t >= 2, n >= 60; one position at a time, <= 3/day."""
    out = []
    by_year = collections.defaultdict(list)
    for x in ev: by_year[x[0] // 10000].append(x)
    for Y in range(2016, 2027):
        st = collections.defaultdict(lambda: ([], []))
        for yy in range(2011, Y):
            for x in by_year[yy]:
                cb, ck = st[cellf(x)]
                cb.append(net_of(x[4], x[5], x[8])); ck.append(net_of(x[6], x[7], x[8]))
        good = {}
        for cl, (cb, ck) in st.items():
            for sd_, arr in ((1, cb), (-1, ck)):
                if len(arr) >= 60:
                    m = np.mean(arr); s = np.std(arr, ddof=1) / math.sqrt(len(arr))
                    if m > 1.0 and m / s >= 2: good[(cl, sd_)] = m
        cur_day = None; busy_until = -1; n_today = 0
        for x in sorted(by_year[Y], key=lambda z: (z[0], z[2])):
            if x[0] != cur_day: cur_day, busy_until, n_today = x[0], -1, 0
            if x[2] <= busy_until or n_today >= 3: continue
            cl = cellf(x); pick = [s for s in (1, -1) if (cl, s) in good]
            if not pick: continue
            s = max(pick, key=lambda q: good[(cl, q)])
            n_ = net_of(x[4], x[5], x[8]) if s == 1 else net_of(x[6], x[7], x[8])
            o_ = net_of(x[6], x[7], x[8]) if s == 1 else net_of(x[4], x[5], x[8])
            out.append((x[0], n_, o_)); busy_until = x[3]; n_today += 1
    return out

for k, ev in EV.items():
    print(f'\n===== barrier ± {k} ATR')
    fit = [x for x in ev if 2011 <= x[0] // 10000 <= 2024]
    tab = collections.defaultdict(list)
    for x in fit: tab[x[1]].append(1 if x[4] > 0 else 0)
    rows = sorted(((np.mean(v), len(v), cl) for cl, v in tab.items() if len(v) >= 200), key=lambda z: -abs(z[0] - 0.5))
    print('probability table 2011-24, most one-sided cells (bounce win rate; break = 1 − it; n):')
    for p_, n_, cl in rows[:12]:
        print(f'  {LEVELS[cl[0]]:8} {["09:35-10","10-11","11-12","12-14","14-15"][cl[1]]:9} from {"above" if cl[2] else "below"} '
              f'{"trend" if cl[3] else "balance":7} bounce {100*p_:4.1f}%  n {n_}')
    allb = [x[4] > 0 for x in fit]; print(f'  all touches: bounce {100*np.mean(allb):.1f}% of {len(allb)}')
    wf = select_and_trade(ev, lambda x: x[1])
    if not wf: print('  walk-forward: no cell qualified'); continue
    xs = np.array([w[1] for w in wf]); op_ = np.array([w[2] for w in wf]); m = xs.mean()
    tt = m / (xs.std(ddof=1) / math.sqrt(len(xs)))
    per = lambda lo, hi: np.mean([w[1] for w in wf if lo <= w[0] // 10000 <= hi] or [float('nan')])
    ct = 100 * np.mean([np.where(rng.random(len(xs)) < .5, xs, op_).mean() < m for _ in range(400)])
    sh = []
    for _ in range(20):
        cells = list({x[1] for x in ev}); perm = dict(zip(cells, rng.permutation(len(cells))))
        lab = {}
        for x in ev: lab.setdefault((x[0] // 10000, x[1]), perm[x[1]])
        # shuffle: within each year, each event gets a random cell label from that year's labels
        yearlabels = collections.defaultdict(list)
        for x in ev: yearlabels[x[0] // 10000].append(x[1])
        shuf = {}
        for y, lst in yearlabels.items():
            pl = list(rng.permutation(len(lst))); shuf[y] = [lst[p] for p in pl]
        cnt = collections.Counter(); mapping = {}
        for x in ev:
            y = x[0] // 10000; mapping[(x[0], x[2], x[1])] = shuf[y][cnt[y]]; cnt[y] += 1
        r_ = select_and_trade(ev, lambda x, mp=mapping: mp[(x[0], x[2], x[1])])
        sh.append(np.mean([w[1] for w in r_]) if r_ else 0.0)
    shp = 100 * np.mean(np.array(sh) < m)
    nyr = len(xs) / 10.8
    ok = pf(xs) >= 1.3 and tt >= 3 and per(2016, 2020) > 0 and per(2021, 2024) > 0 and per(2025, 2026) > 0 and ct >= 95 and shp >= 95 and nyr >= 30
    print(f'  WALK-FORWARD 2016-26: {len(xs)} trades ({nyr:.0f}/yr) win {100*np.mean(xs > 0):.1f}% net {m:+.2f} pts t {tt:+.2f} PF {pf(xs):.2f} '
          f'| 16-20 {per(2016,2020):+.2f} 21-24 {per(2021,2024):+.2f} 25-26 {per(2025,2026):+.2f} | random-dir {ct:.0f}% shuffled-cells {shp:.0f}% '
          f'(shuffled mean {np.mean(sh):+.2f}) | maxDD 1 MNQ ${mdd(xs):.0f} → {"PASS" if ok else "FAIL"}', flush=True)
