#!/usr/bin/env python3
"""vwap_1m_window.py — 2026-10-31, research/preregistered/2026-10-31_vwap_1m_window.md. Read-only on data/edge_lab/cache/NQ.csv."""
import numpy as np, collections, statistics as st, math, random, sys
a = np.loadtxt('data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
D = collections.defaultdict(list)
for i in np.where((mod >= 570) & (mod < 960))[0]: D[int(day[i])].append(i)
days = sorted(D); COST = 1.0
rng_ = {d: a[D[d], 2].max() - a[D[d], 3].min() for d in days}
ATR = {d: np.mean([rng_[x] for x in days[k - 14:k]]) for k, d in enumerate(days) if k >= 14}
def year(d): return int(str(np.datetime64(d, 'D'))[:4])
WIN = {'W1': (585, 645), 'W2': (600, 660), 'W3': (585, 705)}
def ema(x, n):
    out = np.empty_like(x); k = 2 / (n + 1); out[0] = x[0]
    for i in range(1, len(x)): out[i] = out[i - 1] + k * (x[i] - out[i - 1])
    return out
def prep(d):
    idx = D[d]; o, h, l, c, v = (a[idx, j] for j in (1, 2, 3, 4, 5)); m = mod[idx]
    tp = (h + l + c) / 3; vv = np.maximum(v, 1); cv = np.cumsum(vv); vw = np.cumsum(tp * vv) / cv
    var = np.maximum(np.cumsum(tp * tp * vv) / cv - vw * vw, 0); sd = np.sqrt(var)
    return dict(o=o, h=h, l=l, c=c, m=m, vw=vw, sd=sd, e9=ema(c, 9), e21=ema(c, 21))
def signals(p, w0, w1, mode, atr):
    """→ list of (bar index of entry, side, stop distance) in time order (entries at the open of bar i)."""
    m = p['m']; n = len(m); i0 = int(np.searchsorted(m, w0)); i1 = int(np.searchsorted(m, w1))
    if i0 < 10 or i1 >= n: return [], None
    k = i0 - 1; path = abs(p['c'][k] - p['o'][0]) / max(p['h'][:k + 1].max() - p['l'][:k + 1].min(), 1)
    slope = p['vw'][k] - p['vw'][max(k - 30, 0)]; sdk = max(p['sd'][k], 1e-9)   # slope over min(30, minutes since 09:30); sdk = max(p['sd'][k], 1e-9)
    trend = path >= 0.55 and abs(slope) >= 0.2 * sdk; tside = 1 if slope > 0 else -1
    logic = 'T' if mode == 'WITH' or (mode == 'AUTO' and trend) else 'R'
    out = []; minstop = 0.02 * atr
    for j in range(i0, i1 - 1):                       # decide on bar j's close, enter at bar j+1's open
        vw, sd = p['vw'][j], max(p['sd'][j], 1e-9)
        if logic == 'T':
            s = tside if mode != 'WITH' or True else tside
            if mode == 'WITH':
                sl_ = p['vw'][j] - p['vw'][max(j - 30, 0)]; s = 1 if sl_ > 0 else -1
            lv = [vw, vw + s * sd]
            ext = p['l'][j] if s > 0 else p['h'][j]
            touch = min(abs(ext - x) for x in lv) <= 0.15 * sd or (s > 0 and p['l'][j] <= vw <= p['h'][j]) or (s < 0 and p['l'][j] <= vw <= p['h'][j])
            if touch and s * (p['e9'][j] - p['e21'][j]) > 0 and s * (p['c'][j] - p['e9'][j]) > 0:
                out.append((j + 1, s, max(s * (p['o'][j + 1] - ext) + 0.25, minstop)))
        else:
            for s, band, ext in ((-1, vw + sd, p['h'][j]), (1, vw - sd, p['l'][j])):
                if (s < 0 and ext >= band - 0.15 * sd) or (s > 0 and ext <= band + 0.15 * sd):
                    for q in range(j, min(j + 4, i1 - 1)):
                        cr = (p['e9'][q] - p['e21'][q]) * s > 0 and (p['e9'][q - 1] - p['e21'][q - 1]) * s <= 0
                        if cr: out.append((q + 1, s, max(s * (p['o'][q + 1] - ext) + 0.25, minstop))); break
    return out, i1
def simulate(p, sigs, i1, exitk, lock, flip=None):
    """One position at a time; exits 1R/2R/TRAIL; day lock in R; flat at i1 open. Returns list of (R, pts)."""
    res = []; free = 0; dayR = 0.0
    for (e, s, sdist) in sigs:
        if e < free or e >= i1: continue
        if lock and dayR >= lock: break
        if dayR <= -2: break
        if flip is not None: s = flip(s)
        E = p['o'][e]; stp = E - s * sdist; tgt = E + s * exitk * sdist if exitk != 'T' else None; best = E; pnl = None
        for j in range(e, i1):
            if s * (p['o'][j] - stp) <= 0 and j > e: pnl = s * (p['o'][j] - E); free = j; break
            if (s > 0 and p['l'][j] <= stp) or (s < 0 and p['h'][j] >= stp): pnl = s * (stp - E); free = j + 1; break
            if tgt is not None and ((s > 0 and p['h'][j] >= tgt) or (s < 0 and p['l'][j] <= tgt)): pnl = s * (tgt - E); free = j + 1; break
            if exitk == 'T':
                best = max(best, p['c'][j]) if s > 0 else min(best, p['c'][j])
                if s * (best - E) >= sdist: stp = best - s * sdist if s * (best - s * sdist - stp) > 0 else stp
        if pnl is None: pnl = s * (p['o'][i1] - E); free = i1
        net = pnl - COST; r = net / sdist; res.append((r, net)); dayR += r
    return res
P = {}
def per(y): return 'disc' if y <= 2024 else 'hold'
rows = []
for wn, (w0, w1) in WIN.items():
    for mode in ('WITH', 'AGAINST', 'AUTO'):
        S = {}
        for d in days:
            if d not in ATR or year(d) < 2011: continue
            if d not in P: P[d] = prep(d)
            sg, i1 = signals(P[d], w0, w1, mode, ATR[d])
            if i1: S[d] = (sg, i1)
        for exitk in (1, 2, 'T'):
            for lock in (0, 1, 2):
                R = {'disc': [], 'hold': []}; perday = {'disc': [], 'hold': []}; nd = {'disc': 0, 'hold': 0}
                for d, (sg, i1) in S.items():
                    rr = simulate(P[d], sg, i1, exitk, lock); k = per(year(d)); nd[k] += 1
                    R[k] += [x[1] * 307 / ATR[d] for x in rr]; perday[k].append(sum(x[1] * 307 / ATR[d] for x in rr))
                x = R['disc']
                tt = st.mean(x) / (st.pstdev(x) / math.sqrt(len(x))) if len(x) > 2 and st.pstdev(x) > 0 else float('nan')
                rows.append((wn, mode, exitk, lock, len(x) / max(nd['disc'], 1), st.mean(x) if x else float('nan'), tt,
                             st.mean(perday['disc']) if perday['disc'] else 0, st.mean(R['hold']) if R['hold'] else float('nan'),
                             st.mean(perday['hold']) if perday['hold'] else 0, 100 * sum(v > 0 for v in x) / max(len(x), 1)))
                print(f"{wn} {mode:7} exit {str(exitk):2} lock {lock}: trades/day {rows[-1][4]:.2f} win {rows[-1][10]:3.0f}% pts/trade {rows[-1][5]:+6.2f} t {tt:5.2f} pts/day {rows[-1][7]:+6.2f} | 2025-26 pts/trade {rows[-1][8]:+6.2f} pts/day {rows[-1][9]:+6.2f}", flush=True)
best = max(rows, key=lambda r: r[6] if r[6] == r[6] else -9)
print('\nBEST BY DISCOVERY t:', best[:4], f't {best[6]:.2f}', 'luck bar 3.0')
