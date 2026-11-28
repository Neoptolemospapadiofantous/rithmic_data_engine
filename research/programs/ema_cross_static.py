#!/usr/bin/env python3
"""ema_cross_static.py — research/preregistered/2026-11-27_ema_cross_static.md. Read-only. → out/ema_cross_static.txt
A 1m / 5m bar closes across EMA 9 / 20 / 50 / 200 → enter that way at the next 1m open; static stop f × ATR, target 1 R / 2 R, one position at a time,
entries 09:30 → 15:29, flat 15:55. Controls: random entries, the fade, overnight."""
import os, numpy as np, pandas as pd
from math import erf, sqrt
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/ema_cross_static.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'; L = []
def say(s=''): L.append(s); print(s, flush=True)
CH = [1, 5]; EM = [9, 20, 50, 200]; FS = [0.05, 0.10, 0.20]; KS = [1.0, 2.0]; PRIM = (5, 20, 0.10, 1.0)

class Mkt:
    def __init__(s, sym, cost):
        s.cost = cost; B = pd.read_csv(f'{C}/{sym}.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
        s.T = B.t.values.astype(np.int64); s.O, s.H, s.Lo, s.Cl = B.o.values, B.h.values, B.l.values, B.c.values
        s.M = ((s.T % 86400) // 60).astype(int); dk = pd.to_datetime(s.T // 86400, unit='D'); s.D = (dk.year * 10000 + dk.month * 100 + dk.day).values; s.wd = dk.weekday.values
        rth = np.where((s.M >= 570) & (s.M < 960) & (s.wd < 5))[0]; d = s.D[rth]; cut = np.r_[0, np.where(np.diff(d) != 0)[0] + 1, len(d)]; days = []
        for a, b in zip(cut[:-1], cut[1:]):
            if b - a >= 350 and s.M[rth[a]] == 570: days.append((int(d[a]), int(rth[a]), int(rth[b - 1]) + 1, s.H[rth[a]:rth[b - 1] + 1].max() - s.Lo[rth[a]:rth[b - 1] + 1].min()))
        atr = pd.Series([r for *_, r in days]).rolling(14).mean().shift(1).values
        s.days = [(dd, i0, i1, float(a)) for (dd, i0, i1, _), a in zip(days, atr) if np.isfinite(a)]
        s.sig = {}                                                    # (chart, ema) → per 1m index: +1 / −1 = enter at this bar's open, 0 = nothing
        for n in CH:
            if n == 1: cl = s.Cl; ent = np.arange(1, len(s.T) + 1)
            else:
                g = s.T // (n * 60); st = np.r_[0, np.where(np.diff(g) != 0)[0] + 1]; en = np.r_[st[1:], len(g)] - 1; cl = s.Cl[en]; ent = en + 1
            for e in EM:
                ema = pd.Series(cl).ewm(span=e, adjust=False).mean().values; ab = cl > ema; be = cl < ema
                up = np.r_[False, ab[1:] & ~ab[:-1]]; dn = np.r_[False, be[1:] & ~be[:-1]]; sg = np.zeros(len(s.T) + 1, np.int8)
                sg[ent[up]] = 1; sg[ent[dn]] = -1; ok = np.r_[s.T[1:] - s.T[:-1] <= 180, False]             # the entry bar follows the signal bar within 3 minutes
                s.sig[(n, e)] = sg[:len(s.T)] * np.r_[False, ok[:-1]]
    def stop_pts(s, f, atr): return max(1.0, round(f * atr / 0.25) * 0.25)
    def sim(s, ie, e2, side, R, k):
        E = s.O[ie]; h, l = s.H[ie:e2], s.Lo[ie:e2]; n = len(h)
        adv = (l <= E - R) if side > 0 else (h >= E + R); a = int(np.argmax(adv)) if adv.any() else n
        fav = (h >= E + k * R) if side > 0 else (l <= E - k * R); b = int(np.argmax(fav)) if fav.any() else n
        if a < n and a <= b: return (-R - s.cost) / R, ie + a
        if b < n: return (k * R - s.cost) / R, ie + b
        return (side * (s.Cl[e2 - 1] - E) - s.cost) / R, e2 - 1
    def seq(s, ents, e2, R, k, out, d):
        cur = -1; n = 0
        for ie, side in ents:
            if ie <= cur: continue
            r, cur = s.sim(ie, e2, side, R, k); out.append((d, r)); n += 1
        return n

def run(mk, cells, flip=False, night=False, rng=None, counts=None):
    out = {c: [] for c in cells}; cnt = {}
    for q, (d, i0, i1, atr) in enumerate(mk.days):
        if night:
            a0 = int(np.searchsorted(mk.T, mk.T[i0] - 930 * 60)); lo, hi, e2 = a0, i0 - 30, i0
            if i0 - a0 < 300: continue
        else: lo = i0; hi = i0 + int(np.searchsorted(mk.M[i0:i1], 930)); e2 = i0 + int(np.searchsorted(mk.M[i0:i1], 956))
        for c in cells:
            n, e, f, k = c
            if rng is not None:
                m = counts.get((d, c), 0)
                if m == 0: continue
                ix = np.sort(rng.choice(np.arange(lo, hi), min(m, hi - lo), replace=False)); ents = [(int(i), int(rng.choice((-1, 1)))) for i in ix]
            else:
                sg = mk.sig[(n, e)][lo:hi]; ix = np.nonzero(sg)[0]; ents = [(lo + int(i), int(sg[i]) * (-1 if flip else 1)) for i in ix]
            if ents: cnt[(d, c)] = mk.seq(ents, e2, mk.stop_pts(f, atr), k, out[c], d)
    return {c: pd.DataFrame(v, columns=['d', 'R']) for c, v in out.items()}, cnt

def st(x):
    n = len(x); m = x.mean() if n else np.nan; sd = x.std(ddof=1) if n > 2 else 0; return n, m, (m / sd * np.sqrt(n) if sd > 0 else np.nan)
def p1s(t): return 0.5 * (1 - erf(t / sqrt(2))) if np.isfinite(t) else 1.0
def per(X): return X.R[X.d <= 20191231].values, X.R[X.d >= 20200101].values, X.R[X.d >= 20241106].values
def row(lbl, X, nd=None):
    a, b, c = per(X); s = f'{lbl:<28}|'
    for x in (a, b):
        n, m, t = st(x); s += f' {n:>6} {m:>+6.3f} {t:>+5.1f} {100 * (x > 0).mean() if n else 0:>3.0f}% |'
    n, m, _ = st(c); return s + f' {n:>5} {m:>+6.3f}' + (f' | {len(X) / nd:>4.1f}' if nd else '')
HDR = 'cell                        | 2010-19  n     R     t  win | 2020-26  n     R     t  win | L2  n      R | a day'
CELLS = [(n, e, f, k) for n in CH for e in EM for f in FS for k in KS]; RES = {}; say(__doc__.strip().splitlines()[0])
for sym, cost in (('NQ', 0.25), ('ES', 0.10)):
    mk = Mkt(sym, cost); real, cnt = run(mk, CELLS); RES[sym] = real; nd = len(mk.days)
    say(); say(f'=== {sym} — close across the EMA, net R a trade (cost {cost} pt), RTH'); say(HDR)
    for c, X in real.items(): say(row(f'{c[0]}m EMA{c[1]:<3} stop {c[2]:.2f} {c[3]:.0f}R' + (' *' if c == PRIM else ''), X, nd))
    rnd, _ = run(mk, [PRIM], rng=np.random.default_rng(20261127), counts=cnt); fade, _ = run(mk, [PRIM], flip=True); ngt, _ = run(mk, [PRIM], night=True)
    RES[sym + 'rnd'] = rnd[PRIM]; say(row('C1 random entries (primary)', rnd[PRIM], nd)); say(row('fade the cross (primary)', fade[PRIM], nd)); say(row('primary rule overnight', ngt[PRIM], nd))

N = RES['NQ']; a, b, c = per(N[PRIM]); n1, m1, t1 = st(a); n2, m2, t2 = st(b); n3, m3, _ = st(c)
ps = {k: p1s(st(per(X)[0])[2]) for k, X in N.items()}; o = sorted(ps, key=ps.get); adj = 0.0
for r, kk in enumerate(o):
    adj = max(adj, min(1.0, (len(o) - r) * ps[kk]))
    if kk == PRIM: break
x, y = N[PRIM].R.values, RES['NQrnd'].R.values; pw = p1s((x.mean() - y.mean()) / sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)))
ea, eb, _ = per(RES['ES'][PRIM])
chk = [('1 trades ≥150 both', n1 >= 150 and n2 >= 150), (f'2 P1 R {m1:+.3f} t {t1:+.1f} Holm p {adj:.3f} · P2 R {m2:+.3f} t {t2:+.1f} · L2 R {m3:+.3f}', m1 > 0 and t1 >= 2 and adj <= 0.05 and m2 > 0 and t2 >= 1 and m3 >= 0),
       (f'3 above random (its R {y.mean():+.3f}, Welch p {pw:.3f})', pw <= 0.05), (f'4 ES P1 R {ea.mean():+.3f} · P2 R {eb.mean():+.3f}', ea.mean() > 0 and eb.mean() > 0)]
leads = [k for k, X in N.items() if k != PRIM and (lambda a_, b_: len(a_) >= 150 and len(b_) >= 150 and st(a_)[1] > 0 and st(a_)[2] >= 2 and st(b_)[1] > 0 and st(b_)[2] >= 1)(*per(X)[:2])]
say(); say('=== verdict (NQ primary, pre-registered): ' + ' ; '.join(f'[{"ok" if o_ else "NO"}] {t}' for t, o_ in chk)); say(f'other cells passing 1-2 before Holm: {leads if leads else "none"}')
pos = sum(1 for X in N.values() if X.R.mean() > 0)
say(); say(f'VERDICT: {"PASS" if all(o_ for _, o_ in chk) else "FAIL"} — price crosses the EMA, go that way, static stop / target; NQ 2010-26 at $5; {pos} of {len(N)} NQ cells have a positive mean R')
os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, 'w').write('\n'.join(L) + '\n')
