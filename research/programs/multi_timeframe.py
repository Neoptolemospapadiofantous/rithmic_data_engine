#!/usr/bin/env python3
"""multi_timeframe.py — research/preregistered/2026-11-03_multi_timeframe.md. Read-only."""
import math, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; rng = np.random.default_rng(20261103); COST, SX = 1.36, 0.5
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4]).to_numpy(float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
idx = collections.defaultdict(list)
for i in np.nonzero((mod >= 570) & (mod < 960))[0]: idx[int(day[i])].append(i)
DAYS = []; rngs = []; closes = []
for d in sorted(idx):
    ii = np.array(idx[d])
    if len(ii) < 350: continue
    B = np.full((390, 4), np.nan); B[mod[ii] - 570] = a[ii, 1:5]
    o, h, l, c = B.T
    ymd = int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
    if len(rngs) >= 20:
        DAYS.append(dict(ymd=ymd, o=o, h=h, l=l, c=c, atr=float(np.mean(rngs[-14:])), dtrend=(1 if closes[-1] > np.mean(closes[-20:]) else -1)))
    rngs.append(np.nanmax(h) - np.nanmin(l)); closes.append(c[~np.isnan(c)][-1])
RULES = ['breakout follow', 'breakout reversal', 'EMA-20 trend side', 'two-bar momentum', 'two-bar reversal', 'close loc follow', 'close loc reversal']
TFS = [5, 15, 30, 60]; HIGHER = {5: 15, 15: 60, 30: 60, 60: 'D'}
def bars(D, tf):
    n = 390 // tf; O, H, L, C = [], [], [], []
    for k in range(n):
        s = slice(k * tf, (k + 1) * tf); ok = ~np.isnan(D['c'][s])
        if not ok.any(): O.append(np.nan); H.append(np.nan); L.append(np.nan); C.append(np.nan); continue
        O.append(D['o'][s][ok][0]); H.append(np.nanmax(D['h'][s])); L.append(np.nanmin(D['l'][s])); C.append(D['c'][s][ok][-1])
    return np.array(O), np.array(H), np.array(L), np.array(C)
# continuous EMA-20 and 14-bar range per timeframe across days
EMA = {}; RNG = {}; BARS = {}
for tf in TFS:
    al = 2 / 21; e = None; rq = collections.deque(maxlen=14)
    for di, D in enumerate(DAYS):
        O, H, L, C = bars(D, tf); BARS[(di, tf)] = (O, H, L, C); ev = []; rv = []
        for k in range(len(C)):
            if not np.isnan(C[k]): e = C[k] if e is None else al * C[k] + (1 - al) * e; rq.append(H[k] - L[k])
            ev.append(e); rv.append(np.mean(rq) if len(rq) >= 5 else np.nan)
        EMA[(di, tf)] = ev; RNG[(di, tf)] = rv
def htrend(di, tf, k):
    ht = HIGHER[tf]
    if ht == 'D': return DAYS[di]['dtrend']
    kk = ((k + 1) * tf) // ht - 1          # last completed higher bar at the end of bar k
    if kk < 1: return 0
    e = EMA[(di, ht)]; C = BARS[(di, ht)][3]
    if e[kk] is None or e[kk - 1] is None or np.isnan(C[kk]): return 0
    return 1 if (C[kk] > e[kk] and e[kk] > e[kk - 1]) else -1 if (C[kk] < e[kk] and e[kk] < e[kk - 1]) else 0
def sig(di, tf, k, r):
    O, H, L, C = BARS[(di, tf)]
    if k < 2 or np.isnan(C[k]) or np.isnan(C[k - 1]): return 0
    if r in (0, 1):
        s = 1 if C[k] > H[k - 1] else -1 if C[k] < L[k - 1] else 0; return s if r == 0 else -s
    if r == 2:
        e = EMA[(di, tf)]
        if e[k] is None or e[k - 1] is None: return 0
        return 1 if (C[k] > e[k] and e[k] > e[k - 1]) else -1 if (C[k] < e[k] and e[k] < e[k - 1]) else 0
    if r in (3, 4):
        if np.isnan(C[k - 2]): return 0
        s = 1 if C[k] > C[k - 1] > C[k - 2] else -1 if C[k] < C[k - 1] < C[k - 2] else 0; return s if r == 3 else -s
    cl = (C[k] - L[k]) / max(H[k] - L[k], 1e-9); s = 1 if cl >= 0.8 else -1 if cl <= 0.2 else 0
    return s if r == 5 else -s
def sim(D, i0, i1, side, en, stop):
    lo, hi, c = D['l'][i0:i1 + 1], D['h'][i0:i1 + 1], D['c'][i0:i1 + 1]
    hit = np.nonzero(lo <= stop)[0] if side > 0 else np.nonzero(hi >= stop)[0]
    if len(hit): return side * (stop - en), True, i0 + hit[0]
    cc = c[~np.isnan(c)]; return (side * (cc[-1] - en) if len(cc) else 0.0), False, i1
TR = collections.defaultdict(list)   # (tf, mtf, hold, rule) -> [(ymd, net_today_pts, net_v2, opp)]
for di, D in enumerate(DAYS):
    sc = 307.0 / D['atr']
    for tf in TFS:
        O, H, L, C = BARS[(di, tf)]; nb = len(C)
        for r in range(7):
            for mtf in (0, 1):
                for hold in ('1bar', 'close'):
                    key = (tf, mtf, hold, r); busy = -1; n_ = 0
                    for k in range(nb - 1):
                        start = (k + 1) * tf
                        if start < 5 or start > 330 or n_ >= 3 or start <= busy: continue
                        s = sig(di, tf, k, r)
                        if s == 0: continue
                        if mtf and htrend(di, tf, k) != s: continue
                        rg = RNG[(di, tf)][k]
                        if not rg or np.isnan(rg) or np.isnan(D['o'][start]): continue
                        en = D['o'][start]; stop = en - s * 0.5 * rg
                        end = min(start + tf - 1, 385) if hold == '1bar' else 385
                        g, st, xb = sim(D, start, end, s, en, stop); go, so, _ = sim(D, start, end, -s, en, en + s * 0.5 * rg)
                        cr = COST + (SX if st else 0); co = COST + (SX if so else 0)
                        TR[key].append((D['ymd'], (g - cr) * sc, g * sc - cr, (go - co) * sc)); busy = xb; n_ += 1
print('trade lists built', flush=True)
def pf(x): x = np.asarray(x); l = -x[x < 0].sum(); return x[x > 0].sum() / l if l > 0 else float('inf')
for tf in TFS:
    for mtf in (0, 1):
        for hold in ('1bar', 'close'):
            T = {r: TR[(tf, mtf, hold, r)] for r in range(7)}
            fullpf = ' '.join(f'{pf([x[1] for x in v if x[0] <= 20241231]):.2f}' for r, v in T.items())
            wf = []; picks = []
            for Y in range(2016, 2027):
                best = None
                for r, v in T.items():
                    past = [x[1] for x in v if Y - 5 <= x[0] // 10000 <= Y - 1]
                    if len(past) >= 100 and (best is None or sum(past) > best[0]): best = (sum(past), r)
                if best is None or best[0] <= 0: picks.append('-'); continue
                picks.append(str(best[1])); wf += [x for x in T[best[1]] if x[0] // 10000 == Y]
            lab = f'{tf:2d}m {"MTF" if mtf else "plain"} hold {hold:5}'
            if len(wf) < 30:
                print(f'{lab}: rules PF 2011-24 [{fullpf}] | walk-forward stands aside ({"".join(picks)}) → FAIL'); continue
            xs = np.array([x[1] for x in wf]); op = np.array([x[3] for x in wf]); m = xs.mean(); tt = m / (xs.std(ddof=1) / math.sqrt(len(xs)))
            per = lambda lo, hi: np.mean([x[1] for x in wf if lo <= x[0] // 10000 <= hi] or [float('nan')])
            ct = 100 * np.mean([np.where(rng.random(len(xs)) < .5, xs, op).mean() < m for _ in range(400)]); nyr = len(xs) / 10.8
            ok = tt >= 3 and pf(xs) >= 1.2 and per(2016, 2020) > 0 and per(2021, 2024) > 0 and per(2025, 2026) > 0 and ct >= 95 and nyr >= 50
            print(f'{lab}: rules PF 2011-24 [{fullpf}] | WF picks {"".join(picks)} n {len(xs)} ({nyr:.0f}/yr) PF {pf(xs):.2f} mean {m:+.2f} t {tt:+.2f} '
                  f'| 16-20 {per(2016,2020):+.2f} 21-24 {per(2021,2024):+.2f} 25-26 {per(2025,2026):+.2f} | rand {ct:.0f}% → {"PASS" if ok else "FAIL"}', flush=True)
