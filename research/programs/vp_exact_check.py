#!/usr/bin/env python3
"""vp_exact_check.py — research/preregistered/2026-11-06_volume_profile_session.md, "Exact-data check". Read-only.
Exact NQ volume-at-price (Databento MBO trades 2023-03 → 2026-03, aggregated per session into morning M = 09:30-10:59 and afternoon A =
11:00-15:59 by build/dbn_tool ticks + gawk; files DIR/YYYY-MM.csv = day,M|A,price,volume) vs the 1-minute-bar approximation used by
vp_session.py; then V1-V4 re-run on the same sessions with both.   usage: vp_exact_check.py DIR"""
import glob, statistics as st, sys, time
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
ROOT = '/home/theone/Desktop/rithmic_engine'; TICK = 0.25

def va(prices, vols):   # POC, VAL, VAH from (price, volume) on a tick grid — the same expansion rule as vp_session.profile
    t = np.round(np.asarray(prices) / TICK).astype(int); t0 = t.min(); v = np.zeros(t.max() - t0 + 1)
    np.add.at(v, t - t0, vols)
    poc = int(np.argmax(v)); lo = hi = poc; tot = v.sum(); acc = v[poc]; n = len(v)
    while acc < 0.7 * tot and (lo > 0 or hi < n - 1):
        up = v[hi + 1] if hi < n - 1 else -1; dn = v[lo - 1] if lo > 0 else -1
        if up >= dn: hi += 1; acc += up
        else: lo -= 1; acc += dn
    return (t0 + poc) * TICK, (t0 + lo) * TICK, (t0 + hi) * TICK

# exact: day → part → {price: vol}
EX = {}
for f in glob.glob(f'{sys.argv[1]}/*.csv'):
    for line in open(f):
        d, part, px, v = line.rstrip().split(','); EX.setdefault(int(d), {}).setdefault(part, {})
        EX[int(d)][part][float(px)] = EX[int(d)][part].get(float(px), 0.0) + float(v)

# 1-minute bars (the approximation's input) for those days and the days before them
want = set(EX)
bars = {}
for line in open(f'{ROOT}/data/edge_lab/cache/NQ.csv'):
    p = line.split(','); ep = int(p[0]); m = (ep % 86400) // 60
    if not 570 <= m < 960: continue
    g = time.gmtime(ep); d = g.tm_year * 10000 + g.tm_mon * 100 + g.tm_mday
    if d < 20230201: continue
    bars.setdefault(d, []).append((m, float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
def approx(bs):
    pr, vo = [], []
    for _, o, h, l, c, v in bs:
        a, b = int(round(l / TICK)), int(round(h / TICK)); k = b - a + 1
        for t in range(a, b + 1): pr.append(t * TICK); vo.append(v / k)
    return va(pr, vo) if vo and sum(vo) > 0 else None
days = sorted(d for d in want if d in bars and 'M' in EX[d] and 'A' in EX[d] and bars[d][0][0] == 570 and bars[d][-1][0] >= 930)

# (1) agreement
rows, bad = [], 0
for d in days:
    full = {}
    for part in ('M', 'A'):
        for px, v in EX[d][part].items(): full[px] = full.get(px, 0.0) + v
    eh, el = max(full), min(full); bh = max(b[2] for b in bars[d]); bl = min(b[3] for b in bars[d])
    if abs(eh - bh) > 4 * TICK or abs(el - bl) > 4 * TICK: bad += 1; continue
    e = va(list(full), list(full.values())); a = approx(bars[d])
    mex = va(list(EX[d]['M']), list(EX[d]['M'].values())); mapx = approx([b for b in bars[d] if b[0] < 660])
    rows.append(dict(d=d, e=e, a=a, me=mex, ma=mapx, rng=bh - bl))
print(f'sessions compared {len(rows)}; excluded (exact vs bar high/low differ > 4 ticks: roll / data mismatch) {bad}')
for i, nm in enumerate(('POC', 'VAL', 'VAH')):
    dt_ = [abs(r['e'][i] - r['a'][i]) / TICK for r in rows]; dr = [abs(r['e'][i] - r['a'][i]) / r['rng'] for r in rows if r['rng'] > 0]
    print(f'  session {nm}: |exact − approx| median {st.median(dt_):.0f} ticks, p90 {np.percentile(dt_, 90):.0f} ticks; '
          f'as share of the session range median {100 * st.median(dr):.1f} %, p90 {100 * np.percentile(dr, 90):.1f} %; same tick {100 * float(np.mean([x == 0 for x in dt_])):.0f} %')
dm = [abs(r['me'][0] - r['ma'][0]) / TICK for r in rows]
print(f'  morning POC (09:30-10:59): median {st.median(dm):.0f} ticks, p90 {np.percentile(dm, 90):.0f} ticks')

# (2) V1-V4 with both profiles on the same sessions
order = [r['d'] for r in rows]; R = {r['d']: r for r in rows}
ranges = {}; prevfull = {}
all_d = sorted(bars)
for i, d in enumerate(all_d):
    ranges[d] = max(b[2] for b in bars[d]) - min(b[3] for b in bars[d])
def atr(d):
    i = all_d.index(d); prev = [ranges[x] for x in all_d[max(0, i - 14):i]]
    return st.mean(prev) if len(prev) >= 10 else None
def ols(y, X):
    X = np.column_stack([np.ones(len(y))] + X); y = np.asarray(y); b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b; n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X); cov = XtXi @ (X.T * e ** 2) @ X @ XtXi * n / (n - k); return b, b / np.sqrt(np.diag(cov))
for src, key, mkey in (('APPROX', 'a', 'ma'), ('EXACT', 'e', 'me')):
    v1 = [0, 0, 0]; v2 = {'above VAH': [], 'inside': [], 'below VAL': []}; X3 = []
    for j in range(1, len(order)):
        d, pd = order[j], order[j - 1]
        a_ = atr(d)
        if not a_: continue
        poc, val, vah = R[pd][key]; bs = bars[d]; o = bs[0][1]; c = bs[-1][4]; H = max(b[2] for b in bs); L = min(b[3] for b in bs)
        if abs(poc - o) >= TICK:
            mir = o - (poc - o); v1[0] += 1; v1[1] += L <= poc <= H; v1[2] += L <= mir <= H
        loc = 'above VAH' if o > vah else 'below VAL' if o < val else 'inside'; v2[loc].append((c - o) / a_)
        morning = [b for b in bs if b[0] < 660]; after = [b for b in bs if 660 <= b[0] <= 955]
        if morning and after:
            p11 = morning[-1][4]; mh = max(b[2] for b in morning); ml = min(b[3] for b in morning); mp = R[d][mkey][0]
            X3.append(((p11 - o) / a_, (mp - o) / a_, (mp - (mh + ml) / 2) / (mh - ml) if mh > ml else 0.0, (after[-1][4] - p11) / a_))
    print(f'\n{src} profiles (n sessions {v1[0]})')
    print(f'  V1 prior POC touched {100 * v1[1] / v1[0]:.0f} % vs mirror {100 * v1[2] / v1[0]:.0f} %')
    print('  V2 ' + ' | '.join(f'{k}: mean (close−open)/ATR {st.mean(v):+.3f} n {len(v)}' for k, v in v2.items() if v))
    P = [x[0] for x in X3]; M = [x[1] for x in X3]; SH = [x[2] for x in X3]; Y = [x[3] for x in X3]
    b, t = ols(Y, [P, M]); print(f'  V3 afternoon ~ P + M: M {b[2]:+.3f} (t {t[2]:+.2f})')
    b, t = ols(Y, [P, SH]); print(f'  V4 afternoon ~ P + SHAPE: SHAPE {b[2]:+.3f} (t {t[2]:+.2f})')
