#!/usr/bin/env python3
"""vwap_sd_1to1.py — 2026-11-02, research/preregistered/2026-11-02_vwap_sd_1to1.md. Read-only.
VWAP standard-deviation band entries with stop = target = 1 SD (1:1), NQ day session from the 1m cache."""
import math, statistics as st, collections, datetime as dt, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
rng_ = np.random.default_rng(20261102)
try:
    import pandas as pd
    a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(dtype=float)
except ImportError:
    a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
rth = (mod >= 570) & (mod < 960)
idx = collections.defaultdict(list)
for i in np.nonzero(rth)[0]: idx[int(day[i])].append(i)

FIRST, LAST_ENTRY, FLAT, MAXTR, FLOOR = 15, 330, 385, 3, 2.0   # bar offsets from 09:30: 09:45, 15:00, 15:55

def session(ii):
    ii = np.array(ii); ms = mod[ii]; order = np.argsort(ms); ii = ii[order]; ms = ms[order]
    full = np.full((390, 5), np.nan)
    full[ms - 570] = a[ii, 1:6]
    return full   # rows = minute offset, cols o h l c v

def run(variant, cost):
    trades = []   # (ymd, pts_net, dir)
    for d, ii in idx.items():
        if len(ii) < 350: continue
        B = session(ii); o, h, l, c, v = B.T
        tp = (h + l + c) / 3; vv = np.nan_to_num(v); pv = np.nancumsum(tp * vv); cv = np.cumsum(vv)
        vwap = np.where(cv > 0, pv / np.where(cv > 0, cv, 1), np.nan)
        var = np.where(cv > 0, np.nancumsum(vv * tp * tp) / np.where(cv > 0, cv, 1) - vwap * vwap, np.nan)
        sd = np.sqrt(np.clip(var, 0, None))
        pos = 0; n = 0; i = FIRST
        while i <= FLAT:
            if pos == 0 and i <= LAST_ENTRY and n < MAXTR and not any(np.isnan(x) for x in (c[i], c[i - 1], vwap[i], sd[i], vwap[i - 30])):
                s = max(sd[i], FLOOR); slope = (vwap[i] - vwap[i - 30]) / sd[i] if sd[i] > 0 else 0.0
                up, dn = vwap[i] + sd[i], vwap[i] - sd[i]; up2, dn2 = vwap[i] + 2 * sd[i], vwap[i] - 2 * sd[i]
                dirn = 0
                if variant == 'F1':
                    if c[i] >= up and c[i - 1] < vwap[i - 1] + sd[i - 1]: dirn = -1
                    elif c[i] <= dn and c[i - 1] > vwap[i - 1] - sd[i - 1]: dirn = 1
                elif variant == 'F1f':
                    if abs(slope) < 0.1:
                        if c[i] >= up and c[i - 1] < vwap[i - 1] + sd[i - 1]: dirn = -1
                        elif c[i] <= dn and c[i - 1] > vwap[i - 1] - sd[i - 1]: dirn = 1
                elif variant == 'F2':
                    if c[i] >= up2 and c[i - 1] < vwap[i - 1] + 2 * sd[i - 1]: dirn = -1
                    elif c[i] <= dn2 and c[i - 1] > vwap[i - 1] - 2 * sd[i - 1]: dirn = 1
                elif variant in ('T1', 'T1s'):
                    k = 0.2 if variant == 'T1s' else 0.0
                    if slope > k and c[i] <= vwap[i] and c[i - 1] > vwap[i - 1]: dirn = 1
                    elif slope < -k and c[i] >= vwap[i] and c[i - 1] < vwap[i - 1]: dirn = -1
                elif variant in ('T2', 'T2s'):
                    k = 0.2 if variant == 'T2s' else 0.0
                    if slope > k and c[i] > up and c[i - 1] <= vwap[i - 1] + sd[i - 1]: dirn = 1
                    elif slope < -k and c[i] < dn and c[i - 1] >= vwap[i - 1] - sd[i - 1]: dirn = -1
                if dirn:
                    pos = dirn; entry = c[i]; stop = entry - dirn * s; target = entry + dirn * s; n += 1
            elif pos != 0:
                hit_stop = (l[i] <= stop) if pos > 0 else (h[i] >= stop)
                hit_tgt = (h[i] >= target) if pos > 0 else (l[i] <= target)
                if hit_stop: trades.append((ymd(d), -s - cost, pos)); pos = 0
                elif hit_tgt: trades.append((ymd(d), s - cost, pos)); pos = 0
                elif i == FLAT and not np.isnan(c[i]): trades.append((ymd(d), pos * (c[i] - entry) - cost, pos)); pos = 0
            i += 1
    return trades

def tstat(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 and v.std(ddof=1) > 0 else float('nan')
def pf(v):
    v = np.asarray(v, float); g = v[v > 0].sum(); l = -v[v < 0].sum(); return g / l if l > 0 else float('inf')
def control(v, draws=500):
    v = np.asarray(v, float); sims = [(v * rng_.choice([-1, 1], len(v))).mean() for _ in range(draws)]   # sign flip ≈ opposite direction (cost symmetric enough at 1:1)
    return 100.0 * np.mean([m < v.mean() for m in sims])

print('VWAP SD bands, stop = target = 1 SD (floor 2 pts), entries 09:45-15:00 on bar closes, ≤ 3/day, flat 15:55; pts per trade after cost')
hdr = f"{'id':5} {'cost':4} | {'2010-18':>22} | {'2019-24':>22} | {'2025-26':>22} | {'2010-24 t':>9} {'PF':>5} {'win%':>5} {'/yr':>5} {'ctrl%':>5}"
for variant in ('F1', 'F1f', 'F2', 'T1', 'T1s', 'T2', 'T2s'):
    print(f'\n{variant}:'); print(hdr)
    for cost in (1.0, 1.5):
        T = run(variant, cost)
        E = {'2010-18': [p for d, p, _ in T if d <= 20181231], '2019-24': [p for d, p, _ in T if 20190101 <= d <= 20241231], '2025-26': [p for d, p, _ in T if d >= 20250101]}
        fit = [p for d, p, _ in T if d <= 20241231]
        cells = ' | '.join(f'n{len(v):5d} {st.mean(v) if v else float("nan"):+6.2f} {100 * np.mean(np.array(v) > 0) if v else float("nan"):3.0f}%' for v in E.values())
        print(f'{variant:5} {cost:4.1f} | {cells} | {tstat(fit):+9.2f} {pf(fit):5.2f} {100 * np.mean(np.array(fit) > 0):5.1f} {len(fit) / 14.5:5.0f} {control(fit) if cost == 1.0 else float("nan"):5.0f}')
    L = [p for d, p, s in T if s > 0 and d <= 20241231]; S = [p for d, p, s in T if s < 0 and d <= 20241231]
    print(f'      by side (cost 1.5, 2010-24): long n{len(L)} {st.mean(L) if L else float("nan"):+.2f} t {tstat(L):+.2f} | short n{len(S)} {st.mean(S) if S else float("nan"):+.2f} t {tstat(S):+.2f}')
