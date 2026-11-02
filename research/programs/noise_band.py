#!/usr/bin/env python3
"""noise_band.py — 2026-10-31, research/preregistered/2026-10-31_noise_band_momentum.md. Read-only on data/edge_lab/cache/{NQ,ES}.csv."""
import numpy as np, collections, statistics as st, math, sys
def run(sym, cost):
    a = np.loadtxt(f'data/edge_lab/cache/{sym}.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
    t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
    D = collections.defaultdict(dict)
    for i in np.where((mod >= 570) & (mod < 960))[0]: D[int(day[i])][int(mod[i])] = i
    days = [d for d in sorted(D) if 570 in D[d] and 959 in D[d] and len(D[d]) >= 380]
    def year(d): return int(str(np.datetime64(d, 'D'))[:4])
    mv = {}
    for d in days:
        o = a[D[d][570], 1]; mv[d] = {m: abs(a[i, 4] / o - 1) for m, i in D[d].items()}
    out = collections.defaultdict(list); trades = collections.defaultdict(int)
    for k in range(15, len(days)):
        d = days[k]; prev = days[k - 1]; hist = days[k - 14:k]
        if (d - prev) > 7: continue
        idx = D[d]; o = a[idx[570], 1]; pc = a[D[prev][959], 4]
        # VWAP
        pv = v = 0.0; vw = {}
        for m in range(570, 960):
            if m in idx:
                i = idx[m]; tp = (a[i, 2] + a[i, 3] + a[i, 4]) / 3; vol = max(a[i, 5], 1); pv += tp * vol; v += vol
            vw[m] = pv / v if v else o
        pos = 0; entry = 0.0; pnl = {1: 0.0, -1: 0.0}; n = 0
        def fill(m):
            for q in range(m + 1, m + 5):
                if q in idx: return a[idx[q], 1]
            return None
        for m in range(600, 931, 30):
            if m not in idx: continue
            sig = np.mean([mv[h].get(m, np.nan) for h in hist if m in mv[h]]) if hist else 0
            ub = max(o, pc) * (1 + sig); lb = min(o, pc) * (1 - sig); px = a[idx[m], 4]
            want = pos
            if pos == 0: want = 1 if px > ub else -1 if px < lb else 0
            elif pos > 0 and px < max(ub, vw[m]): want = -1 if px < lb else 0
            elif pos < 0 and px > min(lb, vw[m]): want = 1 if px > ub else 0
            if want != pos:
                f = fill(m)
                if f is None: continue
                if pos != 0:
                    for s in (1, -1): pnl[s] += s * pos * (f - entry) - cost
                if want != 0: entry = f; n += 1
                pos = want
        if pos != 0:
            f = a[idx[959], 4]
            for s in (1, -1): pnl[s] += s * pos * (f - entry) - cost
        y = year(d); per = '2011-18' if y <= 2018 else '2019-24' if y <= 2024 else '2025-26'
        if y < 2011: continue
        out[per].append(pnl[1]); out[per + 'R'].append(pnl[-1]); trades[per] += n
    return out, trades
for sym, cost, usd in (('NQ', 1.0, 2), ('ES', 0.35, 5)):
    out, tr = run(sym, cost)
    print(f"== {sym} (cost {cost} pt/round trip; $ per day at 1 micro = pts × {usd})")
    for p in ('2011-18', '2019-24', '2025-26'):
        x = out[p]; r = out[p + 'R']; days_traded = sum(1 for v in x if v != 0)
        tt = st.mean(x) / (st.pstdev(x) / math.sqrt(len(x)))
        print(f"  {p}: sessions {len(x)}, trades/day {tr[p]/len(x):.2f}, days with a trade {100*days_traded/len(x):.0f}%, "
              f"pts/day {st.mean(x):+6.2f} (${usd*st.mean(x):+.2f}/micro), t {tt:5.2f}, winning days {100*sum(v>0 for v in x)/max(1,days_traded):.0f}% | reversed side {st.mean(r):+6.2f}")
    x = out['2011-18'] + out['2019-24']; print(f"  2011-24 t = {st.mean(x)/(st.pstdev(x)/math.sqrt(len(x))):.2f}")
