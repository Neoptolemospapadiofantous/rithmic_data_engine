#!/usr/bin/env python3
"""range_after_range.py — research/preregistered/2026-11-19_range_after_range.md. Read-only. → out/range_after_range.txt"""
import numpy as np, pandas as pd, itertools, math
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'; OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/range_after_range.txt'
SPEC = {'NQ': (0.25, 0.25, 2.0), 'ES': (0.10, 0.25, 0.5)}          # cost pts, tick, profile bin
def load(sym):
    B = pd.read_csv(f'{C}/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
    return [(d, g[['m', 'o', 'h', 'l', 'c', 'v']].values) for d, g in B.groupby('d') if len(g) >= 350]
def value_area(g, binw):
    tp = np.round((g[:, 2] + g[:, 3] + g[:, 4]) / 3 / binw) * binw; s = pd.Series(g[:, 5]).groupby(tp).sum().sort_index()
    px = s.index.values; v = s.values; i = j = int(v.argmax()); tot = v.sum(); acc = v[i]
    while acc < 0.7 * tot and (i > 0 or j < len(v) - 1):
        lo = v[i - 1] if i > 0 else -1; hi = v[j + 1] if j < len(v) - 1 else -1
        if hi >= lo: j += 1; acc += v[j]
        else: i -= 1; acc += v[i]
    return px[j], px[i]                                           # VAH, VAL
def bars5(g):
    out = []
    for s in range(570, 960, 5):
        x = g[(g[:, 0] >= s) & (g[:, 0] < s + 5)]
        if len(x): out.append((s, x[0, 1], x[:, 2].max(), x[:, 3].min(), x[-1, 4]))
    return out
def run(days, sym):
    cost, tick, binw = SPEC[sym]; T = {}; rng = []; prev = None; hist = []
    def add(key, d, R): T.setdefault(key, []).append((d, R))
    for d, g in days:
        hi, lo = g[:, 2].max(), g[:, 3].min(); A = np.mean(rng[-14:]) if len(rng) >= 14 else None
        if A and prev is not None and len(hist) >= 2:
            f5 = bars5(g); cexit = g[g[:, 0] < 955][-1, 4]
            otf = {1: hist[-1][0] > hist[-2][0] and hist[-1][1] > hist[-2][1], -1: hist[-1][0] < hist[-2][0] and hist[-1][1] < hist[-2][1]}
            orr = g[g[:, 0] < 600]; bases = {'V': (prev[0], prev[1], 575), 'O': (orr[:, 2].max(), orr[:, 3].min(), 600)}
            def resolve(i0, side, e, stop, tgt):
                risk = abs(e - stop)
                if risk <= 0: return None
                for m, o, h, l, c, v in g[i0:]:
                    if m >= 955: break
                    if (l <= stop) if side > 0 else (h >= stop): return (-risk - cost) / risk
                    if tgt is not None and ((h >= tgt) if side > 0 else (l <= tgt)): return (abs(tgt - e) - cost) / risk
                return (side * (cexit - e) - cost) / risk
            for bname, (eh, el, start) in bases.items():
                for side, edge in ((1, eh), (-1, el)):
                    bi = next((i for i, b in enumerate(f5) if b[0] + 5 > start and b[0] < 780 and ((b[4] > edge) if side > 0 else (b[4] < edge)) and b[0] >= start - 0), None)
                    if bi is None: continue
                    bb = f5[bi]; i_be = int(np.searchsorted(g[:, 0], bb[0] + 5)); e0 = bb[4]; st0 = (bb[3] - tick) if side > 0 else (bb[2] + tick)
                    for ex in ('2R', 'hold'):
                        r = resolve(i_be, side, e0, st0, (e0 + side * 2 * abs(e0 - st0)) if ex == '2R' else None)
                        if r is not None:
                            for rg in ('none',) + (('OTF',) if otf[side] else ()): add((bname, 'CTRL', 'ctrl', ex, rg), d, r)
                    for K in (3, 6):
                        mr = f5[bi + 1: bi + 1 + K]
                        if len(mr) < K: continue
                        mh, ml = max(b[2] for b in mr), min(b[3] for b in mr)
                        if mh - ml > 0.20 * A: continue
                        if (ml < edge) if side > 0 else (mh > edge): continue
                        t0 = mr[-1][0] + 5; i0 = int(np.searchsorted(g[:, 0], t0)); sw = None; trig = {}
                        for i in range(i0, len(g)):
                            m, o, h, l, c, v = g[i]
                            if m >= t0 + 60 or m >= 950: break
                            if (c < edge) if side > 0 else (c > edge): break
                            if 'B' not in trig and ((c > mh) if side > 0 else (c < ml)): trig['B'] = (i + 1, c, (ml - tick) if side > 0 else (mh + tick))
                            if side > 0:
                                if l < ml: sw = (m, l) if sw is None or m - sw[0] > 5 else (sw[0], min(sw[1], l))
                                if 'A' not in trig and sw and m - sw[0] <= 5 and c > ml and l < ml + 1e-9 or ('A' not in trig and sw and 0 < m - sw[0] <= 5 and c > ml): trig['A'] = (i + 1, c, sw[1] - tick)
                            else:
                                if h > mh: sw = (m, h) if sw is None or m - sw[0] > 5 else (sw[0], max(sw[1], h))
                                if 'A' not in trig and sw and m - sw[0] <= 5 and c < mh: trig['A'] = (i + 1, c, sw[1] + tick)
                            if len(trig) == 2: break
                        if trig: trig['first'] = min(trig.values(), key=lambda x: x[0])
                        for plan, (ie, e, stp) in trig.items():
                            for ex in ('2R', 'hold'):
                                r = resolve(ie, side, e, stp, (e + side * 2 * abs(e - stp)) if ex == '2R' else None)
                                if r is not None:
                                    for rg in ('none',) + (('OTF',) if otf[side] else ()): add((bname, K, plan, ex, rg), d, r)
        rng.append(hi - lo); prev = value_area(g, binw); hist.append((hi, lo))
    return T
P = lambda d: 0 if d < 20200101 else 1 if d < 20250101 else 2
def st(xs):
    if len(xs) < 3: return None
    r = np.array([x[1] for x in xs]); per = [np.mean([x[1] for x in xs if P(x[0]) == k]) if any(P(x[0]) == k for x in xs) else float('nan') for k in range(3)]
    n = [sum(P(x[0]) == k for x in xs) for k in range(3)]; t = r.mean() / (r.std(ddof=1) / math.sqrt(len(r))) if r.std() > 0 else 0
    return len(r), r.mean(), t, per, n, 100 * np.mean(r > 0)
L = []
def say(s=''): L.append(s); print(s, flush=True)
say(__doc__.strip().splitlines()[0]); say('net R per trade, periods 2010-19 | 2020-24 | 2025-26 (n) · cost NQ 0.25 / ES 0.10 pt · every parameter is ours, the video gives none'); say('')
RES = {s: run(load(s), s) for s in ('NQ', 'ES')}
keys = [(b, 'CTRL', 'ctrl', ex, rg) for b in 'VO' for ex in ('2R', 'hold') for rg in ('none', 'OTF')] + [(b, K, pl, ex, rg) for b in 'VO' for K in (3, 6) for pl in ('A', 'B', 'first') for ex in ('2R', 'hold') for rg in ('none', 'OTF')]
passes = []
for k in keys:
    a = st(RES['NQ'].get(k, [])); e = st(RES['ES'].get(k, []))
    if not a: continue
    c = st(RES['NQ'].get((k[0], 'CTRL', 'ctrl', k[3], k[4]), []))
    ok = k[1] != 'CTRL' and all(x > 0 for x in a[3]) and a[2] >= 2.0 and c and all(x > y for x, y in zip(a[3], c[3])) and e and sum(x > 0 for x in e[3]) >= 2
    if ok: passes.append(k)
    name = f"base {k[0]} {'first breakout (control)' if k[1]=='CTRL' else f'K{k[1]} plan {k[2]:5s}'} {k[3]:4s} {k[4]:4s}"
    say(f"{name:46s} n {a[0]:4d} ({a[0]/16.35:4.0f}/yr) {a[1]:+.3f} R t {a[2]:+5.2f} win {a[5]:4.1f}% | " + "  ".join(f"{x:+.2f}({m})" for x, m in zip(a[3], a[4])) + (" | ES " + " ".join(f"{x:+.2f}" for x in e[3]) if e else "") + ("   PASS" if ok else ""))
prim = ('V', 3, 'first', '2R', 'none')
say(''); say(f"PRIMARY {prim}: {'PASS' if prim in passes else 'FAIL'} · cells clearing the same bar: {len(passes)} of 48 → {passes}")
open(OUT, 'w').write('\n'.join(L) + '\n')
