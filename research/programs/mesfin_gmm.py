#!/usr/bin/env python3
"""mesfin_gmm.py — 2026-11-01, research/preregistered/2026-11-01_online_round2.md (B, C).
Proxies of the two GMM-regime "positive controls" in Mesfin, arXiv 2605.04004 (Appendix A), on the NQ 1-minute cache with yearly
walk-forward refits. Read-only on data/edge_lab/cache/NQ.csv. usage: mesfin_gmm.py [london|rth|both] [--seeds N]"""
import sys, math, collections, statistics as st
import numpy as np
from sklearn.mixture import GaussianMixture

ROOT = '/home/theone/Desktop/rithmic_engine'
which = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'both'
SEEDS = int(sys.argv[sys.argv.index('--seeds') + 1]) if '--seeds' in sys.argv else 200
COST_TODAY, ATR_TODAY = 1.5, 441.0          # cost per round trip at today's range, scaled by the day's ATR (never scale P&L up)

a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60      # epoch = ET wall clock encoded as UTC
tday = np.where(mod >= 18 * 60, day + 1, day)                                 # trading day 18:00 → 17:00 ET
def ymd(d): return str(np.datetime64(int(d), 'D')).replace('-', '')
def year(d): return int(ymd(d)[:4])

# daily ATR (14 prior RTH ranges) per trading day
rth = (mod >= 570) & (mod < 960)
rng = {}
for d in np.unique(day[rth]):
    m = (day == d) & rth
    if m.sum() >= 300: rng[int(d)] = float(a[m, 2].max() - a[m, 3].min())
rdays = sorted(rng); atr14 = {}
for i in range(14, len(rdays)):
    atr14[rdays[i]] = float(np.mean([rng[x] for x in rdays[i - 14:i]]))
def atr_for(td):                      # ATR known before trading day td: last RTH day strictly before td's RTH
    k = int(td) - 1
    while k >= rdays[14] and k not in atr14: k -= 1
    return atr14.get(k, np.nan)

def bars(tf, m0, m1):
    """Completed tf-minute bars inside [m0, m1) minutes-after-midnight on each trading day. Returns arrays."""
    sel = np.where((mod >= m0) & (mod < m1))[0]
    key = tday[sel] * 10000 + (mod[sel] - m0) // tf
    out = []
    first = 0
    while first < len(sel):
        last = first
        while last + 1 < len(sel) and key[last + 1] == key[first]: last += 1
        s = sel[first:last + 1]
        if last - first + 1 >= tf * 0.6:
            out.append((int(tday[s[0]]), int(mod[s[0]]) - (int(mod[s[0]]) - m0) % tf, a[s[0], 1], a[s, 2].max(), a[s, 3].min(), a[s[-1], 4], a[s, 5].sum(),
                        float(np.mean(a[s, 2] - a[s, 3]))))   # mean 1-min range inside the bar (for the 1-min ATR proxy)
        first = last + 1
    return out

def zroll(x, n):
    x = np.asarray(x, float); z = np.full(len(x), np.nan)
    for i in range(n, len(x)):
        w = x[i - n:i]; s = np.nanstd(w)
        z[i] = (x[i] - np.nanmean(w)) / s if s > 0 else 0.0
    return z

def rolling_median_1y(vals, days_):
    """median of vals over the ~252 trading days before each bar's day (prior days only)."""
    out = np.full(len(vals), np.nan); byday = collections.defaultdict(list)
    for v, d in zip(vals, days_): byday[d].append(v)
    ds = sorted(byday); dmed = {d: float(np.median(byday[d])) for d in ds}
    hist = collections.deque(); pos = {}
    for i, d in enumerate(ds):
        pos[d] = float(np.median(hist)) if len(hist) >= 60 else np.nan
        hist.append(dmed[d])
        if len(hist) > 252: hist.popleft()
    for i, d in enumerate(days_): out[i] = pos.get(d, np.nan)
    return out

def tstat(x): return st.mean(x) / (st.pstdev(x) / math.sqrt(len(x))) if len(x) > 2 and st.pstdev(x) > 0 else float('nan')
def era(y): return '2012-18' if y <= 2018 else '2019-24' if y <= 2024 else '2025-26'

def fit_labels(F, years, mapper):
    """Yearly walk-forward GMM: fit on all earlier years (≥ 2 years of data), label this year's rows. Returns regime per row (-1 = none)."""
    lab = np.full(len(F), -1); ys = sorted(set(years))
    if '--debug' in sys.argv:
        print('   feature NaN share:', [f'{np.isnan(F[:, k]).mean():.3f}' for k in range(F.shape[1])], 'rows', len(F))
    for y in ys:
        tr = (years < y) & np.isfinite(F).all(1); te = (years == y) & np.isfinite(F).all(1)
        if tr.sum() < 2000 or te.sum() == 0: continue
        g = GaussianMixture(3, covariance_type='full', random_state=0, n_init=2).fit(F[tr])
        comp = g.predict(F[te]); lab[te] = mapper(g, F[tr], g.predict(F[tr]))[comp]
        if '--debug' in sys.argv: print(f'   {y}: labelled {te.sum()} of {(years == y).sum()} bars, shares R0/R1/R2 = ' + '/'.join(f'{(lab[te] == k).mean():.2f}' for k in range(3)))
    return lab

def report(name, trades, ctrl_fn):
    """trades: list of (tday, net_pts). Prints the pre-registered verdict."""
    if len(trades) < 30: print(f'{name}: too few trades ({len(trades)})'); return
    R = [p for _, p in trades]; ys = [year(d) for d, _ in trades]
    by = collections.defaultdict(list)
    for y, r in zip(ys, R): by[era(y)].append(r)
    main = [r for y, r in zip(ys, R) if y <= 2024]
    tt = tstat(main)
    beats = ctrl_fn()
    pos_eras = sum(1 for e in ('2012-18', '2019-24', '2025-26') if by[e] and st.mean(by[e]) > 0)
    ok = st.mean(main) > 0 and tt >= 2 and pos_eras >= 2 and by['2025-26'] and st.mean(by['2025-26']) > 0 and beats >= 0.95
    print(f'{name}: n {len(R)} ({len(R)/max(1,len(set(ys))):.0f}/yr), win {100*sum(r>0 for r in R)/len(R):.0f} %, '
          f'2012-24 mean {st.mean(main):+.2f} pts t {tt:.2f} | ' + ' | '.join(f"{e} {st.mean(by[e]):+.2f} ({len(by[e])})" if by[e] else f'{e} —' for e in ('2012-18', '2019-24', '2025-26'))
          + f' | beats shuffled labels {100*beats:.0f} % → {"PASS" if ok else "FAIL"}')
    yrs = collections.defaultdict(list)
    for y, r in zip(ys, R): yrs[y].append(r)
    print('   by year: ' + ' '.join(f'{y}:{st.mean(v):+.1f}({len(v)})' for y, v in sorted(yrs.items())))

def cost_for(td): return COST_TODAY * atr_for(td) / ATR_TODAY

# ---------------------------------------------------------------- B. London Signal B
def london(delay=0, fixed_stop=False):
    B = bars(15, 180, 510)                                   # 03:00 … 08:30 ET, 15-minute bars
    td = np.array([b[0] for b in B]); mn = np.array([b[1] for b in B]); o = np.array([b[2] for b in B]); h = np.array([b[3] for b in B])
    l = np.array([b[4] for b in B]); c = np.array([b[5] for b in B]); v = np.array([b[6] for b in B]); r1 = np.array([b[7] for b in B])
    years = np.array([year(d) for d in td])
    ret = np.r_[0.0, np.diff(c)] / c; ret[np.r_[True, td[1:] != td[:-1]]] = 0.0          # first bar of the session: no return (0, not NaN)
    rngb = h - l; atr20 = np.array([np.mean(rngb[max(0, i - 20):i]) if i >= 20 else np.nan for i in range(len(B))])
    atr_ratio = atr20 / rolling_median_1y(atr20, td)
    volz = zroll(v, 50); cpos = np.where(rngb > 0, (c - l) / np.where(rngb > 0, rngb, 1), 0.5)
    sgn = np.sign(np.nan_to_num(ret)); cons = np.array([abs(sgn[max(0, i - 3):i + 1].sum()) / 4 if i >= 3 else np.nan for i in range(len(B))])
    F0 = np.c_[atr_ratio, volz, cpos, ret, cons]
    F = np.c_[[zroll(F0[:, k], 200) for k in range(5)]].T
    F = (F - np.nanmean(F, 0)) / np.nanstd(F, 0)             # the paper's second StandardScaler pass
    def mapper(g, Ftr, comp):
        mv = [Ftr[comp == k, 1].mean() if (comp == k).any() else -9 for k in range(3)]
        r1_ = int(np.argmax(mv)); rest = [k for k in range(3) if k != r1_]
        mr = [Ftr[comp == k, 3].mean() if (comp == k).any() else -9 for k in rest]
        r2_ = rest[int(np.argmax(mr))]; r0_ = rest[1 - int(np.argmax(mr))]
        m = np.zeros(3, int); m[r0_] = 0; m[r1_] = 1; m[r2_] = 2; return m
    lab = fit_labels(F, years, mapper)
    def run(labels):
        T = []; i = 0
        while i < len(B) - 1:
            if (labels[i] == 2 and i >= 3 and labels[i - 1] == 0 and td[i - 1] == td[i] and labels[i - 2] != 1 and labels[i - 3] != 1
                    and td[i - 3] == td[i]):
                j = i + 1 + delay
                if j >= len(B) or td[j] != td[i]: i += 1; continue
                e = o[j]; atrd = atr_for(td[i])
                if not np.isfinite(atrd): i += 1; continue
                stop = 20.0 if fixed_stop else 20.0 * atrd / 300.0
                pnl = None; k = j
                while k < len(B) and td[k] == td[i] and mn[k] < mn[j] + 60:
                    if l[k] <= e - stop: pnl = -stop; break
                    k += 1
                if pnl is None:                              # time exit: the open of the bar after 60 min, else the session's last close
                    pnl = (o[k] if k < len(B) and td[k] == td[i] else c[k - 1]) - e
                T.append((int(td[i]), float(pnl - cost_for(td[i]))))
                i = max(k, i + 1)
            else: i += 1
        return T
    T = run(lab)
    def ctrl():
        rng_ = np.random.default_rng(20261101); main = st.mean([p for d, p in T if year(d) <= 2024]); beat = 0
        for _ in range(SEEDS):
            sh = lab.copy()
            for y in np.unique(years):
                idx = np.where(years == y)[0]; sh[idx] = rng_.permutation(sh[idx])
            Ts = [p for d, p in run(sh) if year(d) <= 2024]
            beat += (st.mean(Ts) if Ts else -9) < main
        return beat / SEEDS
    return T, ctrl

# ---------------------------------------------------------------- C. RTH Confluence
def rth_conf():
    B = bars(5, 570, 960)                                    # 09:30 … 16:00 ET, 5-minute bars
    td = np.array([b[0] for b in B]); mn = np.array([b[1] for b in B]); o = np.array([b[2] for b in B]); h = np.array([b[3] for b in B])
    l = np.array([b[4] for b in B]); c = np.array([b[5] for b in B]); v = np.array([b[6] for b in B]); r1 = np.array([b[7] for b in B])
    years = np.array([year(d) for d in td])
    ret = np.r_[0.0, np.diff(c)] / c; ret[np.r_[True, td[1:] != td[:-1]]] = 0.0
    atr1 = np.array([np.mean(r1[max(0, i - 4):i + 1]) for i in range(len(B))])       # ≈ 20-bar 1-min ATR merged at the 5-min close
    atr_ratio = atr1 / rolling_median_1y(atr1, td)
    volz = zroll(v, 50); rngb = h - l; cpos = np.where(rngb > 0, (c - l) / np.where(rngb > 0, rngb, 1), 0.5)
    F = np.c_[atr_ratio, volz, cpos, ret]
    def mapper(g, Ftr, comp):
        ma = [Ftr[comp == k, 0].mean() if (comp == k).any() else 9 for k in range(3)]
        order = np.argsort(ma); m = np.zeros(3, int)
        for rank, k in enumerate(order): m[k] = rank
        return m
    lab = fit_labels(F, years, mapper)
    def run(labels):
        T = []; i = 1; trans = collections.deque(); n12 = 0; n1 = 0
        while i < len(B):
            if td[i] == td[i - 1] and labels[i - 1] == 1:
                trans.append(labels[i] == 2); n1 += 1; n12 += labels[i] == 2
                if len(trans) > 200: n12 -= trans.popleft(); n1 -= 1
            p12 = n12 / n1 if n1 >= 20 else 0
            if labels[i] == 1 and p12 > 0.15 and volz[i] > 0.5 and np.isfinite(atr1[i]) and mn[i] <= 945:
                pull = c[i] - 2.42 * atr1[i]; j = i + 1; filled = None
                while j < len(B) and td[j] == td[i] and j <= i + 6:
                    if l[j] <= pull: filled = j + 1; break
                    j += 1
                if filled is not None and filled < len(B) and td[filled] == td[i]:
                    e = o[filled]; stop = 7.74 * atr1[i]; pnl = None; k = filled
                    while k < len(B) and td[k] == td[i] and k <= i + 13 and mn[k] < 955:
                        if l[k] <= e - stop: pnl = -stop; break
                        k += 1
                    if pnl is None: pnl = (o[k] if k < len(B) and td[k] == td[i] else c[k - 1]) - e
                    T.append((int(td[i]), float(pnl - cost_for(td[i]))))
                    i = max(k, i + 1); continue
            i += 1
        return T
    T = run(lab)
    def ctrl():
        rng_ = np.random.default_rng(20261101); main = st.mean([p for d, p in T if year(d) <= 2024]); beat = 0
        for _ in range(SEEDS):
            sh = lab.copy()
            for y in np.unique(years):
                idx = np.where(years == y)[0]; sh[idx] = rng_.permutation(sh[idx])
            Ts = [p for d, p in run(sh) if year(d) <= 2024]
            beat += (st.mean(Ts) if Ts else -9) < main
        return beat / SEEDS
    return T, ctrl

if which in ('london', 'both'):
    T, ctrl = london(); report('London Signal B proxy (15m 03:00-08:30, R0→R2, 60 min, stop 20 pts scaled)', T, ctrl)
    T2, _ = london(delay=1); report('  … one-bar delay (paper: sign flips)', T2, lambda: float('nan'))
    T3, _ = london(fixed_stop=True); report('  … literal 20-pt stop (only 2022-26 is comparable)', [x for x in T3 if year(x[0]) >= 2022], lambda: float('nan'))
if which in ('rth', 'both'):
    T, ctrl = rth_conf(); report('RTH Confluence proxy (5m, R1 + Markov + vol z, 2.42 ATR1 pullback, exit bar 13)', T, ctrl)
