#!/usr/bin/env python3
"""level_entries.py — 2026-11-02, research/preregistered/2026-11-02_level_entries.md. Read-only.
Resting limit entries just on the trend side of VWAP / +-1 SD / prior-day high-low / prior-day value area, NQ day session."""
import math, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261102)
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(dtype=float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60   # cache epochs are ET wall clock
rth = (mod >= 570) & (mod < 960)
idx = collections.defaultdict(list)
for i in np.nonzero(rth)[0]: idx[int(day[i])].append(i)
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))

vix = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv')
vix_d = {int(dt.datetime.strptime(s, '%m/%d/%Y').strftime('%Y%m%d')): c for s, c in zip(vix.DATE, vix.CLOSE)}
vix_keys = sorted(vix_d)

FIRST, LAST_ENTRY, FLAT, MAXTR = 15, 330, 385, 2
TODAY_ATR, COST, STOP_EXTRA, TICK = 400.0, 1.4, 0.75, 0.25

def value_area(c, v):
    ok = ~np.isnan(c) & (v > 0); c, v = c[ok], v[ok]
    if len(c) < 50: return None
    w = max(1.0, 0.0005 * c.mean()); b = np.floor(c / w).astype(int); lo = b.min()
    vol = np.bincount(b - lo, weights=v); poc = int(vol.argmax()); tot = vol.sum(); L = R = poc; acc = vol[poc]
    while acc < 0.7 * tot:
        nl = vol[L - 1] if L > 0 else -1; nr = vol[R + 1] if R + 1 < len(vol) else -1
        if nr >= nl: R += 1; acc += vol[R]
        else: L -= 1; acc += vol[L]
    return (lo + R + 1) * w, (lo + L) * w   # VAH, VAL

# per-session arrays + prior-day context
days = []
prev = None; rng_hist = []
for d in sorted(idx):
    ii = np.array(idx[d]); ms = mod[ii]; o = np.argsort(ms); ii = ii[o]; ms = ms[o]
    if len(ii) < 350: prev = None; continue
    B = np.full((390, 5), np.nan); B[ms - 570] = a[ii, 1:6]
    o_, h, l, c, v = B.T; vv = np.nan_to_num(v)
    tp = (h + l + c) / 3; tpz = np.nan_to_num(tp); pv = np.cumsum(tpz * vv); cv = np.cumsum(vv)
    vwap = np.where(cv > 0, pv / np.where(cv > 0, cv, 1), np.nan)
    var = np.where(cv > 0, np.cumsum(vv * tpz * tpz) / np.where(cv > 0, cv, 1) - vwap * vwap, np.nan)
    sd = np.sqrt(np.clip(var, 0, None))
    hi, lo_ = np.nanmax(h), np.nanmin(l)
    if prev is not None and len(rng_hist) >= 14:
        y = ymd(d)
        days.append(dict(d=y, h=h, l=l, c=c, vwap=vwap, sd=sd, atr=float(np.mean(rng_hist[-14:])),
                         pdh=prev['hi'], pdl=prev['lo'], vah=prev['va'][0] if prev['va'] else np.nan,
                         val=prev['va'][1] if prev['va'] else np.nan))
    prev = dict(hi=hi, lo=lo_, va=value_area(c, vv)); rng_hist.append(hi - lo_)
import bisect
for D in days:
    j = bisect.bisect_left(vix_keys, D['d']) - 1
    D['vix'] = vix_d[vix_keys[j]] if j >= 0 else np.nan

def level_at(D, lev, i, side):
    if lev == 'VW': return D['vwap'][i - 1]
    if lev == 'SD': return D['vwap'][i - 1] + side * D['sd'][i - 1]
    if lev == 'PD': return D['pdh'] if side > 0 else D['pdl']
    if lev == 'VA': return D['vah'] if side > 0 else D['val']

def sim_exit(D, i0, side, entry, stop, tgt, hold):
    h, l, c = D['h'], D['l'], D['c']
    for i in range(i0, FLAT + 1):
        if np.isnan(c[i]): continue
        if (l[i] <= stop) if side > 0 else (h[i] >= stop): return i, side * (stop - entry), True
        if not hold and ((h[i] >= tgt) if side > 0 else (l[i] <= tgt)): return i, side * (tgt - entry), False
        if i == FLAT: return i, side * (c[i] - entry), False
    return FLAT, 0.0, False

def run(lev, k, hold):
    out = []   # (ymd, R_net, atr_net, R_net_opposite, vol_day)
    for D in days:
        h, l, c, vw = D['h'], D['l'], D['c'], D['vwap']; atr = D['atr']; scale = atr / TODAY_ATR
        armed = {1: False, -1: False}; used = set(); n = 0; i = FIRST
        while i <= LAST_ENTRY and n < MAXTR:
            if np.isnan(c[i]) or np.isnan(vw[i - 1]) or np.isnan(vw[i - 31]) if i > 30 else True: i += 1; continue
            side = 1 if vw[i - 1] - vw[i - 31] > 0 else -1 if vw[i - 1] - vw[i - 31] < 0 else 0
            if side == 0 or side in used: i += 1; continue
            L = level_at(D, lev, i, side)
            if L is None or np.isnan(L): i += 1; continue
            entry = L + side * 2 * TICK
            if armed[side] and ((l[i] <= entry - TICK) if side > 0 else (h[i] >= entry + TICK)):
                s = abs(entry - (L - side * k * atr)); stop = entry - side * s; tgt = entry + side * 2 * s
                # entry bar itself: stop first if the bar also reached the stop
                if (l[i] <= stop) if side > 0 else (h[i] >= stop): j, g, st = i, -s, True
                else: j, g, st = sim_exit(D, i + 1, side, entry, stop, tgt, hold)
                stop_o = entry + side * s; tgt_o = entry - side * 2 * s   # opposite side, mirrored, same bars
                if (h[i] >= stop_o) if side > 0 else (l[i] <= stop_o): go, sto = -s, True
                else: _, go, sto = sim_exit(D, i + 1, -side, entry, stop_o, tgt_o, hold)
                cost = COST * scale; net = g - cost - (STOP_EXTRA * scale if st else 0); neto = go - cost - (STOP_EXTRA * scale if sto else 0)
                out.append((D['d'], net / s, net / atr, neto / s, D['vix'] >= 20)); used.add(side); n += 1; armed[side] = False
                i = j + 1; continue
            if (c[i] >= L + 0.05 * atr) if side > 0 else (c[i] <= L - 0.05 * atr): armed[side] = True
            i += 1
    return out

def tstat(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 and v.std(ddof=1) > 0 else float('nan')
def pf(v):
    v = np.asarray(v, float); g = v[v > 0].sum(); l = -v[v < 0].sum(); return g / l if l > 0 else float('inf')
def control(r, o, draws=400):
    r = np.asarray(r); o = np.asarray(o); m = r.mean()
    return 100.0 * np.mean([np.where(rng.random(len(r)) < 0.5, r, o).mean() < m for _ in range(draws)])

print(f'{len(days)} sessions {days[0]["d"]}..{days[-1]["d"]}; R per trade after cost; fit 2010-24, holdout 2025-26')
print(f"{'lev':3} {'k':4} {'exit':4} {'filt':4} | {'n/yr':>5} {'win%':>5} {'R 10-18':>8} {'R 19-24':>8} {'R fit':>7} {'t':>6} {'PF':>5} {'ATR/tr':>7} {'ctrl%':>5} | {'R hold':>7} {'n':>4}  verdict")
cands = []
for lev in ('VW', 'SD', 'PD', 'VA'):
    for k in (0.05, 0.10, 0.20):
        for hold in (False, True):
            T = run(lev, k, hold)
            for filt in ('all', 'VOL'):
                S = [x for x in T if filt == 'all' or x[4]]
                fit = [x for x in S if x[0] <= 20241231]; ho = [x for x in S if x[0] >= 20250101]
                e1 = [x[1] for x in fit if x[0] <= 20181231]; e2 = [x[1] for x in fit if x[0] >= 20190101]
                R = [x[1] for x in fit]; O = [x[3] for x in fit]; H = [x[1] for x in ho]
                if len(R) < 20: print(f'{lev:3} {k:4.2f} {"hold" if hold else "2R":4} {filt:4} | too few ({len(R)})'); continue
                nyr = len(R) / 14.5; tt = tstat(R); p = pf(R); ct = control(R, O); mh = np.mean(H) if H else float('nan')
                ok = (tt >= 3 and p >= 1.2 and np.mean(e1) > 0 and np.mean(e2) > 0 and nyr >= (30 if filt == 'all' else 10)
                      and mh > 0 and ct >= 95)
                if ok: cands.append((lev, k, hold, filt))
                print(f'{lev:3} {k:4.2f} {"hold" if hold else "2R":4} {filt:4} | {nyr:5.0f} {100*np.mean(np.array(R) > 0):5.1f} '
                      f'{np.mean(e1):+8.3f} {np.mean(e2):+8.3f} {np.mean(R):+7.3f} {tt:+6.2f} {p:5.2f} {np.mean([x[2] for x in fit]):+7.4f} {ct:5.0f} | '
                      f'{mh:+7.3f} {len(H):4d}  {"CANDIDATE" if ok else "fail"}', flush=True)
print('\ncandidates:', cands if cands else 'none')
