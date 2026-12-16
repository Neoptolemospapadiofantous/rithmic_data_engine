#!/usr/bin/env python3
"""vp_nodes_scalp.py — research/preregistered/2026-12-15_vp_nodes_scalp.md. Read-only research. → out/vp_nodes_scalp.txt
First-touch entries at NQ volume-profile nodes with fixed 10 / 15 / 20 point targets, scored with stop-first (LOW) and target-first (HIGH) bars."""
import datetime as dtm, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/vp_nodes_scalp.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def ymd(days): t = dtm.date(1970, 1, 1) + dtm.timedelta(days=int(days)); return t.year * 10000 + t.month * 100 + t.day
A = np.loadtxt(f'{LIVE}/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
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
    S.append(dict(d=ymd(DAY[i0]), eday=int(DAY[i0]), i0=i0, i1=i1, close=C[i1 - 1], rng=H[i0:i1].max() - L[i0:i1].min()))
rng = np.random.default_rng(20261215)
for j, s in enumerate(S):
    if s['d'] < 20210101: continue
    if j < 15 or any(S[k]['eday'] - S[k - 1]['eday'] > 7 for k in range(j - 13, j + 1)): continue
    p = S[j - 1]; atr = sum(S[k]['rng'] for k in range(j - 14, j)) / 14; s['atr'] = atr; b = max(0.25, 0.02 * atr)
    nd = nodes(p['i0'], p['i1'], b, p['close'])
    if nd is None: continue
    o0 = int(np.searchsorted(EP, EP[s['i0']] - 55800)); on = nodes(o0, s['i0'], b, p['close'])
    if on: nd['ONPOC'] = on['POC']
    while True:
        plc = p['close'] + rng.uniform(-1, 1) * atr
        if all(abs(plc - v) >= 0.05 * atr for v in nd.values()): break
    nd['PLACEBO'] = plc; s['lv'] = nd
def entry(s, level):
    i0, i1 = s['i0'], s['i1']; atr = s['atr']; last = i0 + int(np.searchsorted(TOD[i0:i1], 54000))
    for i in range(i0 + 1, last):
        pcl = C[i - 1]
        if pcl >= level + 0.05 * atr and L[i] <= level - 0.25: return i, 1
        if pcl <= level - 0.05 * atr and H[i] >= level + 0.25: return i, -1
    return None
def outcome(s, level, i, side, tgt, stop, high):
    i1 = s['i1']; end = min(s['i0'] + int(np.searchsorted(TOD[s['i0']:i1], 57300)), i1)
    for j in range(i, end):
        if side == 1: hs = L[j] <= level - stop; ht = H[j] >= level + tgt
        else: hs = H[j] >= level + stop; ht = L[j] <= level - tgt
        if high:
            if ht: return tgt - COST
            if hs: return -stop - COST
        else:
            if hs: return -stop - COST
            if ht and j > i: return tgt - COST
    return side * (C[end - 1] - level) - COST
PP = ((20210101, 20221231), (20230101, 20241231), (20250101, 20261231))
NAMES = ('POC', 'VAH', 'VAL', 'HVN', 'LVN', 'ONPOC', 'PLACEBO'); ENT = {}
for nm in NAMES:
    ENT[nm] = [(s, s['lv'][nm], e) for s in S if 'lv' in s and nm in s['lv'] for e in [entry(s, s['lv'][nm])] if e]
def cell(nm, thr, tgt, stop, high):
    rows = [(s['d'], outcome(s, lv, e[0], -e[1] if thr else e[1], tgt, stop, high)) for s, lv, e in ENT[nm]]
    d = np.array([r[0] for r in rows]); x = np.array([r[1] for r in rows]); return [x[(d >= a) & (d <= b)] for a, b in PP], x
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
say(__doc__.strip().splitlines()[0])
say('points per trade after 0.25 cost · LOW = stop first in a bar holding both · HIGH = target first · periods A 2021-22, B 2023-24, C 2025-26')
say(); say('level   side    tgt stop |    n | LOW: A      B      C    all  win   PF     t | HIGH: all  win   PF | verdict')
npass = hi_pos = lo_pos = 0; plc_hi = 0
for nm in NAMES:
    for thr in (False, True):
        for tgt in (10, 15, 20):
            for stop in (tgt, 2 * tgt):
                x, a = cell(nm, thr, tgt, stop, False); xh, ah = cell(nm, thr, tgt, stop, True); pl, _ = cell('PLACEBO', thr, tgt, stop, False)
                m = [float(v.mean()) for v in x]; t = float(a.mean() / (a.std(ddof=1) / math.sqrt(len(a))))
                judged = nm != 'PLACEBO'
                ok = judged and min(len(v) for v in x) >= 60 and min(m) > 0 and t >= 3.3 and all(m[k] > pl[k].mean() for k in range(3))
                npass += bool(ok)
                if judged: hi_pos += pf(ah) > 1; lo_pos += pf(a) > 1
                else: plc_hi += pf(ah) > 1
                say(f'{nm:7s} {"THROUGH" if thr else "FADE   "} {tgt:3d} {stop:4d} | {len(a):4d} | {m[0]:+6.2f} {m[1]:+6.2f} {m[2]:+6.2f} {a.mean():+6.2f} {100*(a>0).mean():3.0f} % {pf(a):4.2f} {t:+5.2f} | '
                    f'{ah.mean():+6.2f} {100*(ah>0).mean():3.0f} % {pf(ah):4.2f} | ' + (('PASS' if ok else 'FAIL') if judged else 'reference'))
say(); say(f'cells with PF > 1: LOW {lo_pos} of 72 · HIGH {hi_pos} of 72 real levels · HIGH {plc_hi} of 12 placebo cells')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 72 cells pass on LOW' + ('' if npass or not hi_pos else f' ({hi_pos} have PF > 1 on HIGH: tick data needed to decide those)'))
open(OUT, 'w').write('\n'.join(LN) + '\n')
