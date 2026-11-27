#!/usr/bin/env python3
"""htf_level_1r.py (Amendment 1 of htf_level_bounce.md) — research/preregistered/2026-11-03_htf_level_bounce.md (events copied from)
level_probability_map.py — research/preregistered/2026-11-03_level_probability_map.md. Read-only.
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

hr = t // 3600; last_in_hour = np.nonzero(np.diff(hr, append=hr[-1] + 1) != 0)[0]
HC = a[last_in_hour, 4]; HK = hr[last_in_hour]
ema = np.empty_like(HC); al = 2 / 21
for j in range(len(HC)): ema[j] = HC[j] if j == 0 else al * HC[j] + (1 - al) * ema[j - 1]
HTREND = {}
for j in range(3, len(HC)):
    s_ = 1 if (HC[j] > ema[j] and ema[j] > ema[j - 3]) else -1 if (HC[j] < ema[j] and ema[j] < ema[j - 3]) else 0
    HTREND[int(HK[j])] = s_
def h_trend(epoch):     # last COMPLETED hour before the touch bar
    hk = epoch // 3600 - 1
    for back in range(0, 72):
        if hk - back in HTREND: return HTREND[hk - back]
    return 0
CLOSES = []
days = sorted(byday); prev_rth = None; rngs = []
EV = {0.10: []}   # (ymd, cell, gross_bounce_pts_scaled_info...)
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
            dtr = 0
            if len(CLOSES) >= 25:
                m20 = np.mean(CLOSES[-20:]); m20p = np.mean(CLOSES[-25:-5])
                dtr = 1 if (CLOSES[-1] > m20 and m20 > m20p) else -1 if (CLOSES[-1] < m20 and m20 < m20p) else 0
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
                        EV[k].append((ymd, cell, i, xb, gb, sb, gk, sk, 307.0 / atr, dtr, h_trend(int(a[r[0], 0]) + i * 60), e, en, L, atr, B))
    prof = profile(c, np.nan_to_num(v))
    prev_rth = dict(prof=prof, hi=np.nanmax(h), lo=np.nanmin(l)); rngs.append(np.nanmax(h) - np.nanmin(l)); CLOSES.append(c[~np.isnan(c)][-1])

def pf(x): x = np.asarray(x); lo = -x[x < 0].sum(); return x[x > 0].sum() / lo if lo > 0 else float('inf')
def net_of(g, stopped, sc): return (g - COST - (STOPX if stopped else 0)) * sc
def net_v2(g, stopped, sc): return g * sc - COST - (STOPX if stopped else 0)

def sim(B_, e, side, en, stop, tgt):
    h, l, c = B_[:, 1], B_[:, 2], B_[:, 3]
    for j in range(e, 386):
        if np.isnan(c[j]): continue
        if (l[j] <= stop) if side > 0 else (h[j] >= stop): return side * (stop - en), True, j
        if (h[j] >= tgt) if side > 0 else (l[j] <= tgt): return side * (tgt - en), False, j
        if j == 385: return side * (c[j] - en), False, j
    return 0.0, False, 385
RULES = {'ALL touches': lambda x, sd: True, 'A bounce with DAILY trend': lambda x, sd: x[9] == sd, 'B bounce with 60m trend': lambda x, sd: x[10] == sd,
         'C bounce with BOTH': lambda x, sd: x[9] == sd and x[10] == sd, 'mirror: bounce AGAINST both': lambda x, sd: x[9] == -sd and x[10] == -sd}
ev = EV[0.1]
print('1R with a structural stop just beyond the level; events', len(ev))
for s_ in (0.05, 0.10):
    print(f'\n===== stop = level ∓ {s_} ATR, target 1R')
    for rn, rule in RULES.items():
        rows = []; cur = None; busy = -1; n_today = 0
        for x in sorted(ev, key=lambda z: (z[0], z[2])):
            if x[0] != cur: cur, busy, n_today = x[0], -1, 0
            if x[2] <= busy or n_today >= 3: continue
            sd = 1 if x[1][2] == 1 else -1
            if not rule(x, sd): continue
            e, en, L, atr, B_ = x[11], x[12], x[13], x[14], x[15]
            stop = L - sd * s_ * atr
            if sd * (en - stop) <= 0: continue
            rr = abs(en - stop); tgt = en + sd * rr
            g, st, xb = sim(B_, e, sd, en, stop, tgt)
            go, sto, _ = sim(B_, e, -sd, en, en + sd * rr, en - sd * rr)
            sc = 307.0 / atr
            rows.append((x[0], (g - COST - (STOPX if st else 0)) * sc, g * sc - COST - (STOPX if st else 0), (go - COST - (STOPX if sto else 0)) * sc, g > 0))
            busy = xb; n_today += 1
        fit = [r_ for r_ in rows if 20110101 <= r_[0] <= 20241231]; ho = [r_ for r_ in rows if r_[0] >= 20250101]
        xs = np.array([r_[1] for r_ in fit]); opp = np.array([r_[3] for r_ in fit]); m = xs.mean()
        tt = m / (xs.std(ddof=1) / math.sqrt(len(xs)))
        e1 = np.mean([r_[1] for r_ in fit if r_[0] <= 20181231]); e2 = np.mean([r_[1] for r_ in fit if r_[0] >= 20190101])
        ct = 100 * np.mean([np.where(rng.random(len(xs)) < .5, xs, opp).mean() < m for _ in range(400)])
        hm = np.mean([r_[1] for r_ in ho]) if ho else float('nan'); nyr = len(xs) / 14
        ok = tt >= 3 and pf(xs) >= 1.2 and e1 > 0 and e2 > 0 and hm > 0 and ct >= 95 and nyr >= 20 and not rn.startswith('mirror')
        print(f'  {rn:30} n/yr {nyr:6.1f} win {100*np.mean([r_[4] for r_ in fit]):4.1f}% net {m:+6.2f} (v2 {np.mean([r_[2] for r_ in fit]):+6.2f}) '
              f't {tt:+6.2f} PF {pf(xs):4.2f} 11-18 {e1:+6.2f} 19-24 {e2:+6.2f} ctrl {ct:3.0f} | hold {hm:+6.2f} n {len(ho)}  {"PASS" if ok else "fail"}', flush=True)
