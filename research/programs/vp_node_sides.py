#!/usr/bin/env python3
"""vp_node_sides.py — research/preregistered/2026-12-14_vp_node_sides.md. Read-only research. → out/vp_node_sides.txt
Longs only / shorts only, fade and through, at yesterday's volume-profile nodes and the overnight POC, against a placebo level."""
import datetime as dtm, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/vp_node_sides.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def ymd(days): t = dtm.date(1970, 1, 1) + dtm.timedelta(days=int(days)); return t.year * 10000 + t.month * 100 + t.day
A = np.loadtxt(f'{LIVE}/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
EP = A[:, 0].astype(np.int64); O, H, L, C, V = A[:, 1], A[:, 2], A[:, 3], A[:, 4], A[:, 5]
TOD = EP % 86400; DAY = EP // 86400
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
rng = np.random.default_rng(20261214)
for j, s in enumerate(S):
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
def touch(s, level, through, want):
    i0, i1 = s['i0'], s['i1']; atr = s['atr']; stop = 0.20 * atr; tgt = 0.40 * atr
    last = i0 + int(np.searchsorted(TOD[i0:i1], 54000)); end = min(i0 + int(np.searchsorted(TOD[i0:i1], 57300)), i1)
    for i in range(i0 + 1, last):
        pcl = C[i - 1]
        if pcl >= level + 0.05 * atr and L[i] <= level - 0.25: side = 1
        elif pcl <= level - 0.05 * atr and H[i] >= level + 0.25: side = -1
        else: continue
        if through: side = -side
        if side != want: return None
        for j in range(i, end):
            if side == 1:
                if L[j] <= level - stop: return (-stop - 0.25) / stop
                if j > i and H[j] >= level + tgt: return (tgt - 0.25) / stop
            else:
                if H[j] >= level + stop: return (-stop - 0.25) / stop
                if j > i and L[j] <= level - tgt: return (tgt - 0.25) / stop
        return (side * (C[end - 1] - level) - 0.25) / stop
    return None
PP = ((20110101, 20181231), (20190101, 20241231), (20250101, 20261231))
NAMES = ('POC', 'VAH', 'VAL', 'HVN', 'LVN', 'ONPOC', 'PLACEBO'); RES = {}
TR = (('LONG FADE', False, 1), ('SHORT FADE', False, -1), ('LONG THROUGH', True, 1), ('SHORT THROUGH', True, -1))
for nm in NAMES:
    for tn, thr, want in TR:
        rows = []
        for s in S:
            lv = s.get('lv')
            if not lv or nm not in lv: continue
            r = touch(s, lv[nm], thr, want)
            if r is not None: rows.append((s['d'], r))
        RES[(nm, tn)] = [np.array([r for d, r in rows if a <= d <= b]) for a, b in PP]
say(__doc__.strip().splitlines()[0]); say()
say('level   trade         | P1 2011-18 n  meanR  win | P2 2019-24 n  meanR  win | P3 2025-26 n  meanR  win | P1+P2 t | vs placebo P1   P2  | verdict')
npass = 0
for nm in NAMES:
    for tn, thr, want in TR:
        x = RES[(nm, tn)]; pl = RES[('PLACEBO', tn)]
        m = [float(v.mean()) if len(v) else float('nan') for v in x]; w = [100 * float((v > 0).mean()) if len(v) else float('nan') for v in x]
        pool = np.concatenate(x[:2]); t = float(pool.mean() / (pool.std(ddof=1) / math.sqrt(len(pool)))) if len(pool) > 2 else float('nan')
        judged = nm != 'PLACEBO'
        ok = judged and len(x[0]) >= 40 and len(x[1]) >= 40 and len(x[2]) >= 10 and min(m) > 0 and t >= 3.2 and m[0] > pl[0].mean() and m[1] > pl[1].mean()
        npass += bool(ok)
        say(f'{nm:7s} {tn:13s} | {len(x[0]):5d} {m[0]:+.3f} {w[0]:3.0f} % | {len(x[1]):5d} {m[1]:+.3f} {w[1]:3.0f} % | {len(x[2]):5d} {m[2]:+.3f} {w[2]:3.0f} % | {t:+5.2f} | '
            + (f'{m[0]-pl[0].mean():+.3f} {m[1]-pl[1].mean():+.3f}' if judged else '      —     ') + ' | ' + (('PASS' if ok else 'FAIL') if judged else 'reference'))
say(); say('Cells chosen after the pooled result. A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 24 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
