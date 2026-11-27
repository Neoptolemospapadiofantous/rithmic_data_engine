#!/usr/bin/env python3
"""smb_vwap_pullback.py — research/preregistered/2026-11-03_smb_vwap_pullback.md. Read-only. NQ 1m cache, epochs are ET wall clock."""
import math, collections, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261103)
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(dtype=float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
keep = (mod >= 240) & (mod < 960)
idx = collections.defaultdict(list)
for i in np.nonzero(keep)[0]: idx[int(day[i])].append(i)
import datetime as dt
COST, STOPX, TODAY_ATR = 1.5, 0.25, 400.0
O = 330   # 09:30 = minute 570 → row 330 in a 04:00-based array
days = []; hist = []
for d in sorted(idx):
    ii = np.array(idx[d]); ms = mod[ii]
    B = np.full((720, 5), np.nan); B[ms - 240] = a[ii, 1:6]
    if np.sum(~np.isnan(B[O:O + 386, 3])) < 350: continue
    o_, h, l, c, v = B.T; vv = np.nan_to_num(v); tp = np.nan_to_num((h + l + c) / 3)
    vw = {}
    for nm, s0 in (('rth', O), ('pre', 0)):
        pv = np.cumsum(np.where(np.arange(720) >= s0, tp * vv, 0)); cv = np.cumsum(np.where(np.arange(720) >= s0, vv, 0))
        vw[nm] = np.where(cv > 0, pv / np.where(cv > 0, cv, 1), np.nan)
    rg = np.nanmax(h[O:O + 390]) - np.nanmin(l[O:O + 390])
    if len(hist) >= 14:
        y = int((dt.date(1970, 1, 1) + dt.timedelta(days=d)).strftime('%Y%m%d'))
        days.append(dict(d=y, o=o_, h=h, l=l, c=c, vw=vw, atr=float(np.mean(hist[-14:]))))
    hist.append(rg)
FLAT = O + 385

def sim(D, e, side, entry, stop, tgt):
    h, l, c = D['h'], D['l'], D['c']
    for i in range(e, FLAT + 1):
        if np.isnan(c[i]): continue
        if (l[i] <= stop) if side > 0 else (h[i] >= stop): return side * (stop - entry), True
        if tgt is not None and ((h[i] >= tgt) if side > 0 else (l[i] <= tgt)): return side * (tgt - entry), False
        if i == FLAT: return side * (c[i] - entry), False
    return 0.0, False

def signals(D, anchor):
    h, l, c, o, V, A = D['h'], D['l'], D['c'], D['o'], D['vw'][anchor], D['atr']
    op = o[O] if not np.isnan(o[O]) else c[O]
    for i in range(O + 30, O + 240):   # armed 10:00-13:30
        if np.isnan(c[i]) or np.isnan(V[i]): continue
        for side in (1, -1):
            if side * (c[i] - op) >= A and side * (c[i] - V[i]) >= 0.75 * A:
                ext = np.nanmax(h[O:i + 1]) if side > 0 else np.nanmin(l[O:i + 1])
                for j in range(i + 1, FLAT - 5):
                    if np.isnan(c[j]): continue
                    ext = max(ext, h[j]) if side > 0 else min(ext, l[j])
                    if side * (c[j] - V[j]) < -0.25 * A: return None
                    touch = (l[j] <= V[j] + 0.10 * A) if side > 0 else (h[j] >= V[j] - 0.10 * A)
                    if touch and j - i >= 10:
                        pl = l[j] if side > 0 else h[j]
                        for k in range(j + 1, min(j + 16, FLAT - 2)):
                            if np.isnan(c[k]) or np.isnan(c[k - 1]): continue
                            pl = min(pl, l[k]) if side > 0 else max(pl, h[k])
                            if side * (c[k] - V[k]) < -0.25 * A: return None
                            if side * (c[k] - (h[k - 1] if side > 0 else l[k - 1])) > 0 and side * (c[k] - V[k]) <= 0.25 * A:
                                e = k + 1
                                while e < FLAT and np.isnan(o[e]): e += 1
                                return side, e, o[e], pl - side * 0.05 * A, ext
                        return None
                    if touch: return None   # touched too fast (not gradual)
                return None
    return None

def tstat(x): x = np.asarray(x); return x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))
cands = []
print(f'{len(days)} sessions {days[0]["d"]}..{days[-1]["d"]}')
for anchor in ('rth', 'pre'):
    S = [(D, s) for D in days if (s := signals(D, anchor))]
    print(f'\nVWAP anchor {anchor}: {len(S)} signals ({sum(1 for D,s in S if D["d"] <= 20241231 and D["d"] >= 20110101)/14:.1f}/yr 2011-24)')
    for ex in ('1R', '2R', 'HOD', 'hold'):
        rows = []
        for D, (side, e, en, stop, ext) in S:
            r = abs(en - stop)
            if r <= 0 or side * (en - stop) <= 0: continue
            tgt = en + side * r if ex == '1R' else en + side * 2 * r if ex == '2R' else (ext if side * (ext - en) > 0 else None) if ex == 'HOD' else None
            g, st = sim(D, e, side, en, stop, tgt)
            tgo = None if tgt is None else en - side * abs(tgt - en)
            go, sto = sim(D, e, -side, en, en + side * r, tgo)
            cr = COST + (STOPX if st else 0); co = COST + (STOPX if sto else 0)
            rows.append((D['d'], g - cr, (g - cr * D['atr'] / TODAY_ATR) if False else g - COST * D['atr'] / TODAY_ATR - (STOPX if st else 0), go - co, r))
        fit = [x for x in rows if 20110101 <= x[0] <= 20241231]; ho = [x for x in rows if x[0] >= 20250101]
        if len(fit) < 30: print(f'  {ex:5} too few ({len(fit)})'); continue
        net = np.array([x[1] for x in fit]); R = np.array([x[1] / x[4] for x in fit]); opp = np.array([x[3] for x in fit])
        e1 = np.mean([x[1] for x in fit if x[0] <= 20181231]); e2 = np.mean([x[1] for x in fit if x[0] >= 20190101])
        pf = net[net > 0].sum() / -net[net < 0].sum(); tt = tstat(net); m = net.mean()
        ct = 100 * np.mean([np.where(rng.random(len(net)) < .5, net, opp).mean() < m for _ in range(400)])
        hm = np.mean([x[1] for x in ho]) if ho else float('nan'); nyr = len(fit) / 14
        ok = tt >= 3 and pf >= 1.2 and e1 > 0 and e2 > 0 and hm > 0 and ct >= 95 and nyr >= 10
        if ok: cands.append((anchor, ex))
        print(f'  {ex:5} n/yr {nyr:5.1f} win {100*np.mean(net > 0):4.1f}% net {m:+7.2f} pts (v2 {np.mean([x[2] for x in fit]):+7.2f}) R {R.mean():+6.3f} '
              f't {tt:+5.2f} PF {pf:4.2f} 11-18 {e1:+7.2f} 19-24 {e2:+7.2f} ctrl {ct:3.0f} | hold {hm:+7.2f} n {len(ho)}  {"CANDIDATE" if ok else "fail"}', flush=True)
print('\ncandidates:', cands or 'none')
