#!/usr/bin/env python3
"""small_box_validate.py — research/preregistered/2026-11-20_small_box_validate.md. Read-only. → out/small_box_validate.txt"""
import numpy as np, pandas as pd
from collections import deque
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
MKT = {'NQ': 0.25, 'ES': 0.10}; SIZES = {'S': (0.10, 10), 'M': (0.20, 20)}
P = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}
yrs = lambda lo, hi: (hi // 10000 - lo // 10000 + 1) - (0.15 if hi // 10000 == 2026 else 0) - (0.5 if lo // 10000 == 2010 else 0)
def ages(h, l, w):
    n = len(h); age = np.zeros(n, int); j = 0
    for i in range(n):
        while j < i and h[j:i + 1].max() - l[j:i + 1].min() > w: j += 1
        age[i] = i - j + 1
    return age
def unit(i0, side, stop, floor, cost, m, o, h, l, c):
    """the /flags bracket from the open of bar i0 → (net R, last bar index)"""
    p = o[i0]; R = max(side * (p - stop), floor); ps = side * p; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 954: break
        last = i; a = min(side * h[i], side * l[i]); f = max(side * h[i], side * l[i])
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
        if f >= ps + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = side * c[last] - ps
    return (((e if r1 is None else r1) + (e if r2 is None else r2)) / 2 - cost) / R, last
READS = ['V2', 'V2_07', 'V2_09', 'V2p', 'V2x', 'V3', 'V3x', 'F1', 'F2', 'F3']
T = {}
def run(mk):
    cost = MKT[mk]
    B = pd.read_csv(f'{CACHE}/{mk}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
    days = [(d, g[['m', 'o', 'h', 'l', 'c', 'v']].values.astype(float)) for d, g in B.groupby('d') if len(g) >= 350]; del B
    rs = np.random.RandomState(11); rng = []; pc = None; hist = deque(maxlen=20)
    for d, g in days:
        m, o, h, l, c, v = g.T; A = np.mean(rng[-14:]) if len(rng) >= 14 else None; rng.append(h.max() - l.min()); prev_close, pc = pc, c[-1]
        vm = np.full(390, np.nan); vm[(m - 570).astype(int)] = v
        ev = np.nanmean(np.array(hist), axis=0)[(m - 570).astype(int)] if len(hist) == 20 else None; hist.append(vm)   # clock expectation per bar
        if not A or prev_close is None or m[0] != 570 or ev is None or np.isnan(ev).any(): continue
        n = len(m); gap = int(np.sign(o[0] - prev_close)); hi_s = np.maximum.accumulate(h); lo_s = np.minimum.accumulate(l)
        vw = np.cumsum((h + l + c) / 3 * v) / np.maximum(np.cumsum(v), 1); floor = 0.05 * A
        def ctx(i):
            s = gap; r = hi_s[i] - lo_s[i]
            return s if s != 0 and r > 0 and (c[i] - o[0]) * s > 0 and abs(c[i] - o[0]) / r >= 0.30 and (c[i] - vw[i]) * s > 0 else 0
        ok = lambda i: i < n and 585 <= m[i] <= 900
        rand_i = rs.randint(1, n - 1, 20)
        for sz, (W, LMIN) in SIZES.items():
            a = ages(h, l, W * A); busy = {}
            def take(k, i0, side, stop):
                if not ok(i0) or i0 <= busy.get(k, -1): return
                r, last = unit(i0, side, stop, floor, cost, m, o, h, l, c); busy[k] = last; T.setdefault((mk, sz, k), []).append((d, r, side, m[i0]))
            for i in rand_i:
                s = ctx(i)
                if s and ok(i + 1): T.setdefault((mk, sz, 'TWIN'), []).append((d, unit(i + 1, s, o[i + 1] - s * W * A, floor, cost, m, o, h, l, c)[0], s, m[i + 1]))
            for i in range(1, n - 1):
                if not (a[i - 1] >= LMIN and a[i] < a[i - 1]): continue
                j0 = i - a[i - 1]; hi, lo = h[j0:i].max(), l[j0:i].min()
                if not (c[i] > hi or c[i] < lo): continue
                s = 1 if c[i] > hi else -1; edge = lo if s == 1 else hi; mid = (j0 + i) // 2
                rat = lambda x: x[mid:i].mean() / x[j0:mid].mean() if x[j0:mid].mean() > 0 else np.inf
                r2, rp = rat(v), rat(ev); vb = v[j0:i].mean(); v1 = vb > 0 and v[i] / vb >= 1.5
                k0 = max(0, j0 - 15); pole = s * (c[j0 - 1] - c[k0]) / A if j0 - k0 >= 15 else 0.0
                f1 = pole >= W; f2 = f1 and vb > 0 and v[k0 + 1:j0].mean() / vb >= 1.5
                rd = {'V2': r2 <= 0.8, 'V2_07': r2 <= 0.7, 'V2_09': r2 <= 0.9, 'V2p': rp <= 0.8, 'V2x': r2 / rp <= 0.8, 'V3': r2 <= 0.8 and v1, 'V3x': r2 / rp <= 0.8 and v1,
                      'F1': f1, 'F2': f2, 'F3': f2 and v1}
                take('BASE', i + 1, s, edge)
                for r in ('F1', 'F2', 'F3'): take('B_' + r + ('' if rd[r] else 'c'), i + 1, s, edge)
                if ctx(i) != s: continue
                take('T1', i + 1, s, edge)
                for r in READS: take('T1_' + r + ('' if rd[r] else 'c'), i + 1, s, edge)
                take('T1_FR' if pole <= -W else 'T1_F0' if not f1 else 'T1_Fx', i + 1, s, edge)
L = []
def say(s=''): L.append(s); print(s, flush=True)
def st(x): x = np.asarray(x, float); return (len(x), x.mean() if len(x) else np.nan, x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else 0.0)
def cell(mk, sz, k):
    X = pd.DataFrame(T.get((mk, sz, k), []), columns=['d', 'R', 'side', 'm']); return X, [X[(X.d >= lo) & (X.d <= hi)] for lo, hi in P.values()], X[X.d >= 20200101]
def twin_tm(mk, sz, late):
    """the context twin's 2020-26 mean re-weighted to the cell's entry half-hours"""
    tw = cell(mk, sz, 'TWIN')[2]; tb = tw.groupby(tw.m // 30).R.mean(); cb = (late.m // 30).value_counts()
    cb = cb[cb.index.isin(tb.index)]; return float((tb[cb.index] * cb).sum() / cb.sum()) if cb.sum() else np.nan
RES = {}
def line(mk, sz, k, name, comp=None, verdict=False):
    X, per, late = cell(mk, sz, k); s = [st(x.R) for x in per]; n_yr = [len(x) / yrs(*P[p]) for x, p in zip(per, P)]; tl = st(late.R)
    yp = X.groupby(X.d // 10000).R.mean(); tm = twin_tm(mk, sz, late)
    txt = f'  {mk} {sz} {name:34s} ' + ' | '.join(f'{a[1]:+.3f} (n {a[0]}, {y:.0f}/yr, win {100*(x.R>0).mean() if len(x) else 0:.0f} %)' for a, y, x in zip(s, n_yr, per)) + f' · 2020-26 {tl[1]:+.3f} t {tl[2]:+.2f}'
    txt += f' · long {late[late.side==1].R.mean():+.3f} short {late[late.side==-1].R.mean():+.3f} (2020-26) · yrs+ {(yp>0).sum()}/{len(yp)} · twin@time {tm:+.3f}'
    okp = all(a[1] > 0 for a in s) and tl[2] >= 2 and min(n_yr) >= 20 and tl[1] > tm; cm = np.nan
    if comp: cm = cell(mk, sz, comp)[2].R.mean(); txt += f' · {comp} {cm:+.3f}'; okp = okp and tl[1] > cm
    RES[(mk, sz, k)] = dict(late=tl[1], tm=tm, comp=cm, ok=okp)
    say(txt + (f'   {"PASS" if okp else "FAIL"}' if verdict else '')); return okp
for mk in MKT: run(mk)
say(__doc__.strip().splitlines()[0]); say('net R per trade (trades, per year, winners) in 2010-19 | 2020-24 | 2025-26 · break WITH THE DAY unless "every break" · c = the complement · twin@time = context twin at the cell\'s entry half-hours'); say('')
NM = {'V2': 'dry-up <= 0.8', 'V2_07': 'dry-up <= 0.7', 'V2_09': 'dry-up <= 0.9', 'V2p': 'CLOCK PLACEBO dry-up', 'V2x': 'EXCESS dry-up (vs clock)', 'V3': 'dry-up + loud break bar', 'V3x': 'EXCESS dry-up + loud break bar',
      'F1': 'FLAG: pole with the break', 'F2': 'FLAG + volume out', 'F3': 'FLAG + volume out then in'}
npB = 0
for mk in MKT:
    for sz in SIZES:
        say(f'--- {mk} {sz} ---'); line(mk, sz, 'TWIN', 'context twin (20 random min)'); line(mk, sz, 'T1', 'break with the day')
        say('  A. volume passes re-checked')
        for r in ('V2', 'V2_07', 'V2_09', 'V2p', 'V2x', 'V3', 'V3x'):
            line(mk, sz, 'T1_' + r, NM[r], 'T1_' + r + 'c', verdict=r in ('V2x', 'V3x') and mk == 'NQ'); line(mk, sz, 'T1_' + r + 'c', '   complement')
        say('  B. the box as a flag')
        for r in ('F1', 'F2', 'F3'):
            npB += bool(line(mk, sz, 'T1_' + r, NM[r], 'T1_' + r + 'c', verdict=mk == 'NQ')) and mk == 'NQ'; line(mk, sz, 'T1_' + r + 'c', '   complement')
        line(mk, sz, 'T1_FR', 'pole AGAINST the break'); line(mk, sz, 'T1_F0', 'no pole either way (incl. against)')
        for r in ('F1', 'F2', 'F3'): line(mk, sz, 'B_' + r, 'every break: ' + NM[r], 'B_' + r + 'c')
        say('')
say('PART A VERDICTS (original read above the time-matched twin on NQ · excess version passes on NQ · ES > 0 and above its complement)')
for sz, r, x in (('M', 'V2', 'V2x'), ('M', 'V3', 'V3x'), ('S', 'V3', 'V3x')):
    a, b, e = RES[('NQ', sz, 'T1_' + r)], RES[('NQ', sz, 'T1_' + x)], RES[('ES', sz, 'T1_' + r)]
    c1, c2, c3 = a['late'] > a['tm'], b['ok'], e['late'] > 0 and e['late'] > e['comp']
    say(f'  {sz} {NM[r]:26s} twin@time {"yes" if c1 else "NO"} ({a["late"]:+.3f} vs {a["tm"]:+.3f}) · excess {"yes" if c2 else "NO"} ({b["late"]:+.3f}) · ES {"yes" if c3 else "NO"} ({e["late"]:+.3f} vs {e["comp"]:+.3f})   {"VALIDATED" if c1 and c2 and c3 else "NOT VALIDATED"}')
say(f'PART B: {npB} of 6 flag cells pass on NQ (≈ 0.2 expected by chance)')
open(f'{ROOTP}/out/small_box_validate.txt', 'w').write('\n'.join(L) + '\n')
