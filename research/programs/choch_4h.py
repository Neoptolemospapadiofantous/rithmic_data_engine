#!/usr/bin/env python3
"""choch_4h.py — 2026-11-01, research/preregistered/2026-11-01_video_choch_4h.md. Read-only on data/edge_lab/cache/{NQ,ES}.csv.
usage: choch_4h.py SYM [--tf 240] [--seeds 200]"""
import sys, math, collections, statistics as st, itertools
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
SYM = sys.argv[1]; TF = int(sys.argv[sys.argv.index('--tf') + 1]) if '--tf' in sys.argv else 240
SEEDS = int(sys.argv[sys.argv.index('--seeds') + 1]) if '--seeds' in sys.argv else 200
TICK = 0.25; COST0 = 1.5 if SYM == 'NQ' else 0.5; PV = 20 if SYM == 'NQ' else 50
a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/{SYM}.csv', delimiter=',', usecols=(0, 1, 2, 3, 4))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
o, h, l, c = a[:, 1], a[:, 2], a[:, 3], a[:, 4]
def ymd(d): return str(np.datetime64(int(d), 'D'))
# daily RTH ranges / closes → ATR14 (prior 14 RTH days) and the 3-day run
rth = (mod >= 570) & (mod < 960); dayC = {}; dayR = {}
for d in np.unique(day[rth]):
    m = np.where((day == d) & rth)[0]
    if len(m) >= 300: dayR[int(d)] = float(h[m].max() - l[m].min()); dayC[int(d)] = float(c[m[-1]])
rdays = sorted(dayR); atr = {}; run3 = {}
for i in range(14, len(rdays)):
    atr[rdays[i]] = float(np.mean([dayR[x] for x in rdays[i - 14:i]]))
    run3[rdays[i]] = np.sign(dayC[rdays[i - 1]] - dayC[rdays[i - 4]]) if i >= 4 else 0   # known at the start of day rdays[i]
ATR_TODAY = atr[rdays[-1]]
def before(d):   # newest RTH day strictly before calendar day d
    k = int(d) - 1
    while k >= rdays[14] and k not in atr: k -= 1
    return k if k in atr else None
def build(anchor_min):
    """TF-minute bars anchored at anchor_min (minutes after midnight ET). Returns arrays + 1m index ranges."""
    shift = ((mod - anchor_min) % 1440) % TF; key = (day * 1440 + mod - shift)   # bar start minute, anchored
    idx = np.where(np.diff(np.r_[key[0] - 1, key]) != 0)[0]; ends = np.r_[idx[1:], len(t)]
    B = [(int(s), int(e)) for s, e in zip(idx, ends) if e - s >= TF * 0.3]
    bo = np.array([o[s] for s, e in B]); bh = np.array([h[s:e].max() for s, e in B]); bl = np.array([l[s:e].min() for s, e in B])
    bc = np.array([c[e - 1] for s, e in B]); close_min = np.array([int(mod[e - 1]) + 1 for s, e in B]); bday = np.array([int(day[e - 1]) for s, e in B])
    return B, bo, bh, bl, bc, close_min, bday
def trades(anchor, n, rr, ny, r3, flip=False, rnd=None):
    B, bo, bh, bl, bc, cm, bd = build(anchor)
    N = len(B); sh = []; sl = []      # confirmed swings: (bar index, price)
    out = []; i = 2 * n; pos_until = -1
    pending = []                      # random-entry twin: list of (bar, dir, stop_atr)
    while i < N - 1:
        k = i - n                     # bar k is confirmed as a swing once bars k+1..k+n are closed (i = k + n)
        if all(bh[k] > bh[k - j] and bh[k] > bh[k + j] for j in range(1, n + 1)): sh.append((k, bh[k]))
        if all(bl[k] < bl[k - j] and bl[k] < bl[k + j] for j in range(1, n + 1)): sl.append((k, bl[k]))
        if i > pos_until and len(sh) >= 2 and len(sl) >= 2:
            up = sh[-1][1] > sh[-2][1] and sl[-1][1] > sl[-2][1]; dn = sh[-1][1] < sh[-2][1] and sl[-1][1] < sl[-2][1]
            d = 0; stop = None
            if up and bc[i] < sl[-1][1] and bc[i - 1] >= sl[-1][1]: d = -1; stop = sh[-1][1] + TICK
            if dn and bc[i] > sh[-1][1] and bc[i - 1] <= sh[-1][1]: d = 1; stop = sl[-1][1] - TICK
            if rnd is not None:       # random-entry twin: fire on a random bar instead, same stop distance in ATR
                d = 0
            if d and ny and not (480 <= cm[i] <= 960): d = 0
            pd = before(bd[i])
            if d and pd is None: d = 0
            if d and r3 and run3.get(pd, 0) == d: d = 0
            if d:
                if flip: d = -d; stop = bo[i + 1] - (stop - bo[i + 1])
                res = fill(B, i + 1, d, stop, rr, pd); out.append(res); pos_until = res[4]
        i += 1
    return out
def fill(B, j, d, stop, rr, pd):
    e = o[B[j][0]]; risk = abs(e - stop)
    if risk <= 0: risk = TICK
    tgt = e + d * rr * risk; k = j; pnl = None
    while k < len(B):
        s, en = B[k]
        for m in range(s, en):
            if d > 0 and l[m] <= e - risk or d < 0 and h[m] >= e + risk: pnl = -risk; break
            if d > 0 and h[m] >= tgt or d < 0 and l[m] <= tgt: pnl = rr * risk; break
        if pnl is not None: break
        k += 1
    if pnl is None: pnl = d * (c[-1] - e); k = len(B) - 1
    cost = COST0 * atr[pd] / ATR_TODAY
    return (int(day[B[j][0]]), d, pnl - cost, risk / atr[pd], k, k - j)
def era(d): y = int(ymd(d)[:4]); return '2010-18' if y <= 2018 else '2019-24' if y <= 2024 else '2025-26'
def tstat(x): return st.mean(x) / (st.pstdev(x) / math.sqrt(len(x))) if len(x) > 2 and st.pstdev(x) > 0 else float('nan')
print(f'{SYM} {TF}-minute CHoCH; cost {COST0} pts scaled by ATR14/{ATR_TODAY:.0f}; $ per contract at {PV}/pt')
print(f"{'anchor n rr ny run3':22} {'n':>5} {'win%':>4} {'net/trade':>9} {'t 10-24':>7} {'10-18':>7} {'19-24':>7} {'25-26':>7} {'hold bars':>9} {'locked 2y $':>11} {'>flip':>5} {'>rand':>5}  verdict")
rng = np.random.default_rng(20261101)
for anchor, n, rr, ny, r3 in itertools.product((1080, 0), (2, 3), (1, 2), (1, 0), (1, 0)):
    T = trades(anchor, n, rr, ny, r3)
    if len(T) < 30: print(f'{anchor:5} {n} {rr} {ny} {r3}  too few ({len(T)})'); continue
    R = [x[2] for x in T]; main = [x[2] for x in T if era(x[0]) != '2025-26']
    by = collections.defaultdict(list)
    for x in T: by[era(x[0])].append(x[2])
    last_day = rdays[-1]; locked = [x[2] for x in T if x[0] > last_day - 730]
    exact = (rr == 1 and ny == 1 and r3 == 1)
    if exact:
        F = [x[2] for x in trades(anchor, n, rr, ny, r3, flip=True) if era(x[0]) != '2025-26']
        # random-entry twin: same count, random bars, same stop distance in ATR units, same rr
        B, bo, bh, bl, bc, cm, bd = build(anchor); beat_r = 0; beat_f = 0
        for sd in range(SEEDS):
            # flip control: coin-flip side per trade (uses the flipped and real outcomes)
            mix = [r if rng.random() < 0.5 else f for r, f in zip(main, F)]
            beat_f += st.mean(main) > st.mean(mix)
            # random entry control (40 seeds only — each needs fills)
            if sd < 40:
                picks = rng.choice(np.arange(20, len(B) - 2), size=len(main), replace=False); picks.sort(); tot = []
                for p, x in zip(picks, [y for y in T if era(y[0]) != '2025-26']):
                    pd = before(bd[p])
                    if pd is None: continue
                    d = int(rng.choice([-1, 1])); stop = bo[p + 1] - d * x[3] * atr[pd]
                    tot.append(fill(B, p + 1, d, stop, rr, pd)[2])
                beat_r += st.mean(main) > st.mean(tot)
        bf = beat_f / SEEDS; br = beat_r / 40
        ok = st.mean(main) > 0 and tstat(main) >= 2 and by['2025-26'] and st.mean(by['2025-26']) > 0 and bf >= 0.95 and br >= 0.95
    else: bf = br = float('nan'); ok = None
    print(f"{anchor:5} {n} {rr} {ny} {r3}  {len(T):5} {100*sum(r>0 for r in R)/len(R):4.0f} {st.mean(R):+9.2f} {tstat(main):7.2f} "
          + ' '.join(f"{st.mean(by[e]):+7.2f}" if by[e] else f"{'—':>7}" for e in ('2010-18', '2019-24', '2025-26'))
          + f" {st.mean([x[5] for x in T]):9.1f} {PV*sum(locked):+11.0f} {bf*100 if bf==bf else float('nan'):5.0f} {br*100 if br==br else float('nan'):5.0f}  {'PASS' if ok else 'FAIL' if ok is not None else ''}")
