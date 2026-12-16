#!/usr/bin/env python3
"""vp_nodes_scalp_ticks.py — research/preregistered/2026-12-15_vp_nodes_scalp_ticks.md. Read-only research. → out/vp_nodes_scalp_ticks.txt
First-touch entries at NQ volume-profile nodes with fixed 10 / 15 / 20 point targets, resolved on ticks (09:30–11:40 ET, 2023-03 → 2026-03)."""
import datetime as dtm, glob, math, os
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{ROOT}/research/programs/out/vp_nodes_scalp_ticks.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def ymd(days): t = dtm.date(1970, 1, 1) + dtm.timedelta(days=int(days)); return t.year * 10000 + t.month * 100 + t.day
A = np.loadtxt(f'{DB}/edge_lab_live/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
EP = A[:, 0].astype(np.int64); O, H, L, C, V = A[:, 1], A[:, 2], A[:, 3], A[:, 4], A[:, 5]
TOD = EP % 86400; DAY = EP // 86400; COST = 0.25
def hist(i0, i1, b):
    if i1 - i0 < 30 or V[i0:i1].sum() <= 0: return None
    lo, hi, v = L[i0:i1], H[i0:i1], V[i0:i1]; base = lo.min()
    a = np.floor((lo - base) / b).astype(np.int64); z = np.floor((hi - base) / b).astype(np.int64); n = int(z.max()) + 1
    d = np.zeros(n + 1); per = v / (z - a + 1); np.add.at(d, a, per); np.add.at(d, z + 1, -per)
    return base, np.cumsum(d)[:n]
def nodes(i0, i1, b, ref):
    r = hist(i0, i1, b)
    if r is None: return None
    base, h = r; n = len(h); p = int(h.argmax()); l = q = p; got = h[p]; need = 0.70 * h.sum()
    while got < need and (l > 0 or q < n - 1):
        left = h[l - 1] if l > 0 else -1.0; right = h[q + 1] if q < n - 1 else -1.0
        if right > left: q += 1; got += right
        else: l -= 1; got += left
    px = lambda k: base + (k + 0.5) * b
    out = dict(POC=px(p), VAL=base + l * b, VAH=base + (q + 1) * b); mean = h[l:q + 1].mean(); hv, lv = [], []
    for k in range(2, n - 2):
        w = h[k - 2:k + 3]
        if h[k] == w.max() and h[k] >= 1.5 * mean and abs(k - p) >= 4: hv.append(px(k))
        if l <= k <= q and h[k] == w.min() and h[k] <= 0.4 * mean: lv.append(px(k))
    if hv: out['HVN'] = min(hv, key=lambda x: abs(x - ref))
    if lv: out['LVN'] = min(lv, key=lambda x: abs(x - ref))
    return out
rth = (TOD >= 34200) & (TOD < 57600); idx = np.flatnonzero(rth)
st = np.flatnonzero(np.diff(DAY[idx], prepend=-1) != 0); bounds = list(zip(idx[st], np.append(idx[st[1:] - 1], idx[-1]) + 1))
S = []
for i0, i1 in bounds:
    if i1 - i0 < 350 or TOD[i0] != 34200: continue
    S.append(dict(d=ymd(DAY[i0]), eday=int(DAY[i0]), i0=i0, i1=i1, close=C[i1 - 1], open=O[i0], rng=H[i0:i1].max() - L[i0:i1].min()))
rng = np.random.default_rng(20261215); BYDAY = {}
for j, s in enumerate(S):
    if s['d'] < 20230301 or s['d'] > 20260331: continue
    if j < 15 or any(S[k]['eday'] - S[k - 1]['eday'] > 7 for k in range(j - 13, j + 1)): continue
    p = S[j - 1]; atr = sum(S[k]['rng'] for k in range(j - 14, j)) / 14; s['atr'] = atr; b = max(0.25, 0.02 * atr)
    nd = nodes(p['i0'], p['i1'], b, p['close'])
    if nd is None: continue
    o0 = int(np.searchsorted(EP, EP[s['i0']] - 55800)); on = nodes(o0, s['i0'], b, p['close'])
    if on: nd['ONPOC'] = on['POC']
    while True:
        plc = p['close'] + rng.uniform(-1, 1) * atr
        if all(abs(plc - v) >= 0.05 * atr for v in nd.values()): break
    nd['PLACEBO'] = plc; s['lv'] = nd; BYDAY[s['d']] = s
NAMES = ('POC', 'VAH', 'VAL', 'HVN', 'LVN', 'ONPOC', 'PLACEBO'); BR = [(t, k * t) for t in (10, 15, 20) for k in (1, 2)]
RES = {(nm, thr, br): [] for nm in NAMES for thr in (False, True) for br in BR}
used = mism = 0
def day_run(s, px, sec):
    """px = trade prices from 09:30:00 to 11:39:30 ET, sec = seconds since midnight ET"""
    atr = s['atr']; arm = 0.05 * atr
    for nm, lv in s['lv'].items():
        up = np.flatnonzero(px >= lv + arm); dn = np.flatnonzero(px <= lv - arm)
        ia = min(up[0] if len(up) else 10**12, dn[0] if len(dn) else 10**12)
        if ia >= 10**12: continue
        side = 1 if (len(up) and up[0] == ia) else -1          # +1: price is above, coming down → fade is long
        q = px[ia:]
        hit = np.flatnonzero(q <= lv - 0.25) if side == 1 else np.flatnonzero(q >= lv + 0.25)
        if not len(hit): continue
        it = ia + int(hit[0])
        if sec[it] > 39600: continue
        r = px[it + 1:]
        for thr in (False, True):
            d = -side if thr else side; ent = px[it] if thr else lv
            for tgt, stop in BR:
                if d == 1: a = r >= ent + tgt + 0.25; z = r <= ent - stop
                else: a = r <= ent - tgt - 0.25; z = r >= ent + stop
                ka = int(a.argmax()) if a.any() else 10**12; kz = int(z.argmax()) if z.any() else 10**12
                if ka == kz == 10**12: pts = d * ((r[-1] if len(r) else px[it]) - ent)
                elif ka < kz: pts = tgt
                else: pts = d * (r[kz] - ent)
                RES[(nm, thr, (tgt, stop))].append((s['d'], pts - COST))
import zoneinfo
NY = zoneinfo.ZoneInfo('America/New_York')
files = sorted(glob.glob(f'{DB}/open_ticks/*.csv.zst')); seen = set()
for f in files:
    z = pd.read_csv(f, header=None, names=list('abcdef'), usecols=['a', 'b', 'c'], dtype={'a': 'category', 'b': np.int64, 'c': float})
    z = z[z.a == 'T']
    t = pd.to_datetime(z.b, unit='us', utc=True).dt.tz_convert(NY)
    dd = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).to_numpy(); sec = (t.dt.hour * 3600 + t.dt.minute * 60 + t.dt.second).to_numpy(); px = z.c.to_numpy()
    keep = (sec >= 34200) & (sec < 41970); dd, sec, px = dd[keep], sec[keep], px[keep]
    for d in np.unique(dd):
        s = BYDAY.get(int(d))
        if s is None or d in seen: continue
        m = dd == d; p1, s1 = px[m], sec[m]
        if len(p1) < 1000: continue
        if abs(p1[0] - s['open']) > 0.5 * s['atr']: mism += 1; continue
        seen.add(d); used += 1; day_run(s, p1, s1)
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331))
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
def split(key):
    rows = RES[key]; d = np.array([r[0] for r in rows]); x = np.array([r[1] for r in rows]); return [x[(d >= a) & (d <= b)] for a, b in PP], x
say(__doc__.strip().splitlines()[0])
say(f'days with ticks and a profile: {used} · dropped for a price mismatch: {mism} · points per trade after 0.25 cost · A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03')
say(); say('level   side    tgt stop |    n |      A      B      C    all  win   PF     t | vs placebo (all) | verdict')
npass = pos = plc_pos = 0
for nm in NAMES:
    for thr in (False, True):
        for br in BR:
            x, a = split((nm, thr, br)); pl, pa = split(('PLACEBO', thr, br))
            m = [float(v.mean()) if len(v) else float('nan') for v in x]; t = float(a.mean() / (a.std(ddof=1) / math.sqrt(len(a)))) if len(a) > 2 else float('nan')
            judged = nm != 'PLACEBO'
            ok = judged and min(len(v) for v in x) >= 30 and min(m) > 0 and t >= 3.3 and all(m[k] > pl[k].mean() for k in range(3))
            npass += bool(ok)
            if judged: pos += pf(a) > 1
            else: plc_pos += pf(a) > 1
            say(f'{nm:7s} {"THROUGH" if thr else "FADE   "} {br[0]:3d} {br[1]:4d} | {len(a):4d} | {m[0]:+6.2f} {m[1]:+6.2f} {m[2]:+6.2f} {a.mean():+6.2f} {100*(a>0).mean():3.0f} % {pf(a):4.2f} {t:+5.2f} | '
                + (f'{a.mean()-pa.mean():+6.2f}' if judged else '   —  ') + '           | ' + (('PASS' if ok else 'FAIL') if judged else 'reference'))
say(); say(f'cells with PF > 1 after cost: {pos} of 72 real levels · {plc_pos} of 12 placebo cells')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 72 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
