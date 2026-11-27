"""Fixed S:S bracket on 1m flag triggers, 1m bars, pessimistic / optimistic same-bar order. usage: barsim.py SYM TRADES FROM TO COST"""
import sys, csv, math
import numpy as np
from datetime import datetime, timezone
sym, tf, d0, d1, cost = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
a = np.loadtxt(f'/home/theone/Desktop/rithmic_engine/data/edge_lab/cache/{sym}.csv', delimiter=',', usecols=(0, 2, 3, 4))
T, H, L, C = a[:, 0].astype(np.int64), a[:, 1], a[:, 2], a[:, 3]
SN = {0: 'NY', 1: 'ASIA', 2: 'LONDON'}
def flat_ts(d, sess):   # ET wall epoch
    hh, mm = (15, 55) if sess == 0 else (9, 25)
    return int(datetime(d // 10000, d // 100 % 100, d % 100, hh, mm, tzinfo=timezone.utc).timestamp())
res = {}
for r in csv.DictReader(open(tf)):
    d = int(r['date'])
    if not (d0 <= d <= d1): continue
    sess, di, e, t0 = int(r['sess']), int(r['side']), float(r['trigger']), int(r['entry_et'])
    k = np.searchsorted(T, t0)
    if k >= len(T) or T[k] != t0: continue
    if not ((di > 0 and H[k] >= e) or (di < 0 and L[k] <= e)): continue      # trigger traded in the entry minute
    ft = flat_ts(d, sess)
    for s in (1, 2, 3, 4, 5):
        st, tg = e - di * s, e + di * s
        out = {}
        for mode in ('pess', 'opt'):
            j, p = k, None
            while j < len(T) and T[j] < ft and T[j] - t0 < 86400:
                hs = (L[j] <= st) if di > 0 else (H[j] >= st)
                ht = (H[j] >= tg) if di > 0 else (L[j] <= tg)
                if hs and ht: p = -s if mode == 'pess' else s; break
                if hs: p = -s; break
                if ht: p = s; break
                j += 1
            if p is None: p = di * (C[max(j - 1, k)] - e)
            out[mode] = p - cost
        res.setdefault((SN[sess], s), []).append((t0, out['pess'], out['opt']))
half = int(datetime(2018, 7, 1, tzinfo=timezone.utc).timestamp()) if d0 < 20200101 else int(datetime(2024, 10, 1, tzinfo=timezone.utc).timestamp())
def st_(x):
    n = len(x); m = sum(x) / n; sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1)); return n, m, m / (sd / math.sqrt(n))
print(f'{sym} {d0}-{d1} cost {cost} pts · one-at-a-time proxy (5 min) · net pts/trade')
print('sess    S     n  pess_net   t     opt_net   t    pess H1 / H2      pess win%')
for (sn, s), v in sorted(res.items()):
    v.sort(); keep, last = [], -10**12
    for x in v:
        if x[0] - last >= 300: keep.append(x); last = x[0]
    n, mp, tp = st_([x[1] for x in keep]); _, mo, to = st_([x[2] for x in keep])
    h1 = [x[1] for x in keep if x[0] < half]; h2 = [x[1] for x in keep if x[0] >= half]
    w = 100 * sum(x[1] > 0 for x in keep) / n
    print(f'{sn:7s} {s}  {n:5d}  {mp:+.3f} {tp:+6.2f}   {mo:+.3f} {to:+6.2f}   {sum(h1)/len(h1):+.3f} / {sum(h2)/len(h2):+.3f}   {w:4.1f}')
