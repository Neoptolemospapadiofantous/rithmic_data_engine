#!/usr/bin/env python3
"""heikin_ashi.py — 2026-10-31, research/preregistered/2026-10-31_heikin_ashi.md. Read-only on data/edge_lab/cache/NQ.csv."""
import numpy as np, collections, statistics as st, math, random
a = np.loadtxt('data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
D = collections.defaultdict(list)
for i in np.where((mod >= 570) & (mod < 960))[0]: D[int(day[i])].append(i)
days = sorted(D); COST = 1.0
rng_ = {d: a[D[d], 2].max() - a[D[d], 3].min() for d in days}
ATR = {d: np.mean([rng_[x] for x in days[k - 14:k]]) for k, d in enumerate(days) if k >= 14}
def year(d): return int(str(np.datetime64(d, 'D'))[:4])
def ema(x, n):
    out = np.empty_like(x); k = 2 / (n + 1); out[0] = x[0]
    for i in range(1, len(x)): out[i] = out[i - 1] + k * (x[i] - out[i - 1])
    return out
def bars(d, tf):
    idx = D[d]; o, h, l, c, v, m = a[idx, 1], a[idx, 2], a[idx, 3], a[idx, 4], a[idx, 5], mod[idx]
    if tf > 1:
        g = (m - 570) // tf; G = sorted(set(g)); sel = [np.where(g == x)[0] for x in G]
        o = np.array([o[s[0]] for s in sel]); h = np.array([h[s].max() for s in sel]); l = np.array([l[s].min() for s in sel])
        c = np.array([c[s[-1]] for s in sel]); v = np.array([v[s].sum() for s in sel]); m = np.array([570 + x * tf for x in G]) + tf - 1
    tp = (h + l + c) / 3; vv = np.maximum(v, 1); cv = np.cumsum(vv); vw = np.cumsum(tp * vv) / cv
    sd = np.sqrt(np.maximum(np.cumsum(tp * tp * vv) / cv - vw * vw, 0))
    hc = (o + h + l + c) / 4; ho = np.empty_like(hc); ho[0] = (o[0] + c[0]) / 2
    for i in range(1, len(hc)): ho[i] = (ho[i - 1] + hc[i - 1]) / 2
    hh = np.maximum(h, np.maximum(ho, hc)); hl = np.minimum(l, np.minimum(ho, hc))
    return dict(o=o, h=h, l=l, c=c, m=m, vw=vw, sd=sd, e9=ema(c, 9), e21=ema(c, 21), ho=ho, hc=hc, hh=hh, hl=hl)
def run(p, filt, exitk, atr, illusion=False, flip=None):
    n = len(p['m']); res = []; free = 0; eps = 1e-9
    col = np.sign(p['hc'] - p['ho'])
    for j in range(2, n - 1):
        if not (585 <= p['m'][j] + 1 <= 690) or j + 1 < free: continue
        s = 0
        if col[j] > 0 and abs(p['hl'][j] - p['ho'][j]) < eps and col[j - 1] < 0 and col[j - 2] < 0: s = 1
        if col[j] < 0 and abs(p['hh'][j] - p['ho'][j]) < eps and col[j - 1] > 0 and col[j - 2] > 0: s = -1
        if not s: continue
        k30 = max(j - (30 if p is not None and len(p['m']) > 100 else 6), 0)
        if filt == 'vwap' and not (s * (p['vw'][j] - p['vw'][k30]) >= 0.2 * max(p['sd'][j], 1e-9)): continue
        if filt == 'ema' and not (s * (p['e9'][j] - p['e21'][j]) > 0): continue
        if flip: s = flip(s)
        E = p['hc'][j] if illusion else p['o'][j + 1]
        ext = p['l'][j] if s > 0 else p['h'][j]
        sd_ = max(s * (E - ext) + 0.25, 0.02 * atr); stp = E - s * sd_; tgt = E + s * 2 * sd_; pnl = None
        for q in range(j + 1, n):
            if p['m'][q] >= 955: pnl = s * (p['o'][q] - E); free = q; break
            if (s > 0 and p['l'][q] <= stp) or (s < 0 and p['h'][q] >= stp): pnl = -sd_; free = q + 1; break
            if exitk == '2R' and ((s > 0 and p['h'][q] >= tgt) or (s < 0 and p['l'][q] <= tgt)): pnl = 2 * sd_; free = q + 1; break
            if exitk == 'flip' and col[q] == -s:
                if q + 1 < n: pnl = s * ((p['hc'][q] if illusion else p['o'][q + 1]) - E); free = q + 1
                else: pnl = s * (p['c'][q] - E); free = n
                break
        if pnl is None: pnl = s * (p['c'][-1] - E); free = n
        res.append(((pnl - COST) / sd_, pnl - COST, pnl, sd_))
    return res
P = {}
print(f"{'tf':3} {'filter':5} {'exit':5} | {'trades/day':>10} {'win%':>5} {'PF':>5} {'R/trade':>8} {'t':>6} {'gross pts':>9} | {'2025-26 R':>9} {'n':>4} | {'>rand':>6}")
rows = []
for tf in (1, 5):
    for filt in ('none', 'vwap', 'ema'):
        for exitk in ('flip', '2R', 'hold'):
            R = {'d': [], 'h': []}; G = []; nd = 0; per_trade = []
            for d in days:
                if d not in ATR or year(d) < 2011: continue
                if (d, tf) not in P: P[(d, tf)] = bars(d, tf)
                rr = run(P[(d, tf)], filt, exitk, ATR[d]); k = 'd' if year(d) <= 2024 else 'h'
                if k == 'd': nd += 1; per_trade += [(d, x) for x in rr]
                R[k] += [x[0] for x in rr]; G += [x[2] for x in rr] if k == 'd' else []
            x = R['d']; w = sum(v for v in x if v > 0); l = -sum(v for v in x if v < 0)
            tt = st.mean(x) / (st.pstdev(x) / math.sqrt(len(x))) if len(x) > 2 else float('nan')
            # random-direction control: re-run flipped side for each trade, mix by coin flips
            rnd = random.Random(1); beat = float('nan')
            if tt == tt and tt > 1.5:
                opp = []
                for d in days:
                    if d not in ATR or not (2011 <= year(d) <= 2024): continue
                    opp += [o[0] for o in run(P[(d, tf)], filt, exitk, ATR[d], flip=lambda s: -s)]
                beat = sum(sum(x) > sum(oo if rnd.random() < 0.5 else xx for xx, oo in zip(x, opp)) for _ in range(500)) / 500 if len(opp) == len(x) else float('nan')
            rows.append((tf, filt, exitk, tt))
            print(f"{tf:>2}m {filt:5} {exitk:5} | {len(x)/nd:10.2f} {100*sum(v>0 for v in x)/len(x):5.0f} {w/l if l else 0:5.2f} {st.mean(x):+8.3f} {tt:6.2f} {st.mean(G):+9.2f} | {st.mean(R['h']) if R['h'] else float('nan'):+9.3f} {len(R['h']):4} | {beat:6.2f}", flush=True)
print('\nILLUSION CHECK — the 1m no-filter rule filled at the Heikin-Ashi close (prices that never traded):')
for exitk in ('flip', '2R'):
    x = []; g = []
    for d in days:
        if d not in ATR or not (2011 <= year(d) <= 2024): continue
        rr = run(P[(d, 1)], 'none', exitk, ATR[d], illusion=True); x += [r[0] for r in rr]; g += [r[2] for r in rr]
    w = sum(v for v in x if v > 0); l = -sum(v for v in x if v < 0)
    print(f"  exit {exitk}: win {100*sum(v>0 for v in x)/len(x):.0f}%  PF {w/l:.2f}  R/trade {st.mean(x):+.3f}  gross pts/trade {st.mean(g):+.2f}")
