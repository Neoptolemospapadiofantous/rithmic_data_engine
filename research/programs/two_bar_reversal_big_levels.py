#!/usr/bin/env python3
"""two_bar_reversal_big_levels.py — research/preregistered/2026-11-26_two_bar_reversal_big_levels.md. Read-only. → out/two_bar_reversal_big_levels.txt
First test of a big level (prior-day / overnight / prior-week / prior-month high or low) followed by a 2-bar reversal on 1m or 5m bars;
entry next 1m open, stop past the 2-bar extreme, 1 R / 2 R / hold to 15:55; controls: the pattern away from levels, shifted levels.
SMOKE=1: event counts only."""
import os, numpy as np, pandas as pd
from math import erf, sqrt
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/two_bar_reversal_big_levels.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'; SMOKE = os.environ.get('SMOKE') == '1'; L = []
def say(s=''): L.append(s); print(s, flush=True)
FAM = ['PD', 'ON', 'PW', 'PM']; EXITS = [('1R', 1.0), ('2R', 2.0), ('hold', None)]; CH = [1, 5]; PAT = ['OPEN', 'MID']; SHIFTS = [0.5, -0.5, 1.0, -1.0]

class Mkt:
    def __init__(s, sym, cost):
        s.sym = sym; s.cost = cost; B = pd.read_csv(f'{C}/{sym}.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
        s.T = B.t.values.astype(np.int64); s.O, s.H, s.Lo, s.Cl = B.o.values, B.h.values, B.l.values, B.c.values
        s.M = ((s.T % 86400) // 60).astype(int); dk = pd.to_datetime(s.T // 86400, unit='D'); s.D = (dk.year * 10000 + dk.month * 100 + dk.day).values; wd = dk.weekday.values
        rth = np.where((s.M >= 570) & (s.M < 960) & (wd < 5))[0]; d = s.D[rth]; cut = np.r_[0, np.where(np.diff(d) != 0)[0] + 1, len(d)]; s.days = []
        for a, b in zip(cut[:-1], cut[1:]):
            i0, i1 = rth[a], rth[b - 1] + 1
            if b - a >= 350 and s.M[i0] == 570 and i1 - i0 == b - a: s.days.append((int(d[a]), i0, i1))
        hi = np.array([s.H[a:b].max() for _, a, b in s.days]); lo = np.array([s.Lo[a:b].min() for _, a, b in s.days]); dd = np.array([x[0] for x in s.days])
        atr = pd.Series(hi - lo).rolling(14).mean().shift(1).values; iso = pd.to_datetime(pd.Series(dd).astype(str), format='%Y%m%d').dt.isocalendar(); wk = (iso.year * 100 + iso.week).values; mo = dd // 100
        s.info = []
        for q, (d_, i0, i1) in enumerate(s.days):
            if q == 0 or not np.isfinite(atr[q]): s.info.append(None); continue
            lv = {'PD': (hi[q - 1], lo[q - 1])}; n0 = np.searchsorted(s.T, s.T[i0] - 930 * 60)
            if i0 - n0 >= 200: lv['ON'] = (s.H[n0:i0].max(), s.Lo[n0:i0].min())
            pw = np.where(wk[:q] != wk[q])[0]
            if len(pw): m_ = wk[:q] == wk[pw[-1]]; lv['PW'] = (hi[:q][m_].max(), lo[:q][m_].min())
            pm = np.where(mo[:q] != mo[q])[0]
            if len(pm): m_ = mo[:q] == mo[pm[-1]]; lv['PM'] = (hi[:q][m_].max(), lo[:q][m_].min())
            s.info.append((lv, float(atr[q])))
    def bars(s, i0, i1, n):                                    # chart bars 09:30 → 15:29; last = global index of the bar's last 1m bar
        e = i0 + int(np.searchsorted(s.M[i0:i1], 930))
        if n == 1: ix = np.arange(i0, e); return s.O[ix], s.H[ix], s.Lo[ix], s.Cl[ix], ix
        grp = (s.M[i0:e] - 570) // n; st = np.r_[0, np.where(np.diff(grp) != 0)[0] + 1]; en = np.r_[st[1:], len(grp)] - 1
        return s.O[i0 + st], np.maximum.reduceat(s.H[i0:e], st), np.minimum.reduceat(s.Lo[i0:e], st), s.Cl[i0 + en], i0 + en
    def sim(s, ie, i1, side, stop, k):
        """net R of a trade entered at the open of 1m bar ie; None when the entry is at or past the stop"""
        E = s.O[ie]; R = side * (E - stop)
        if R <= 0: return None
        e2 = ie + int(np.searchsorted(s.M[ie:i1], 956)); h, l = s.H[ie:e2], s.Lo[ie:e2]
        hs = (l <= stop) if side > 0 else (h >= stop); a = int(np.argmax(hs)) if hs.any() else -1
        if k is not None:
            tg = E + side * k * R; ht = (h >= tg) if side > 0 else (l <= tg); b = int(np.argmax(ht)) if ht.any() else -1
        else: b = -1
        if a >= 0 and (b < 0 or a <= b): pts = -R
        elif b >= 0: pts = k * R
        else: pts = side * (s.Cl[e2 - 1] - E)
        return (pts - s.cost) / R

def pattern(o, h, l, c, j, side, pat):                          # bars j (bar 1) and j + 1 (bar 2); side = trade direction
    if j < 0 or j + 1 >= len(o): return False
    if side < 0: return c[j] > o[j] and c[j + 1] < o[j + 1] and c[j + 1] < (o[j] if pat == 'OPEN' else (h[j] + l[j]) / 2)
    return c[j] < o[j] and c[j + 1] > o[j + 1] and c[j + 1] > (o[j] if pat == 'OPEN' else (h[j] + l[j]) / 2)

def run(mk, shift=0.0, control=False, rng=None, real_days=None):
    """→ {(chart, pat, exit): rows of (date, net R, family, side)}"""
    out = {(n, p, x): [] for n in CH for p in PAT for x, _ in EXITS}
    for (d, i0, i1), inf in zip(mk.days, mk.info):
        if inf is None: continue
        lv, atr = inf; op = mk.O[i0]; levels = [(f, v + shift * atr) for f, pr in lv.items() for v in pr]
        for n in CH:
            o, h, l, c, last = mk.bars(i0, i1, n)
            if len(o) < 3: continue
            for pat in PAT:
                ev = {}
                if not control:
                    for f, Lv in levels:
                        side = -1 if Lv > op else 1 if Lv < op else 0
                        if side == 0: continue
                        hit = (h >= Lv) if side < 0 else (l <= Lv)
                        if not hit.any(): continue
                        k = int(np.argmax(hit))
                        for j in (k, k - 1):
                            if pattern(o, h, l, c, j, side, pat) and (c[j + 1] < Lv if side < 0 else c[j + 1] > Lv): ev.setdefault((j, side), f); break
                else:
                    if (d, n, pat) not in real_days: continue
                    cand = []
                    for side in (-1, 1):
                        up = (c[:-1] > o[:-1]) & (c[1:] < o[1:]) & (c[1:] < (o[:-1] if pat == 'OPEN' else (h[:-1] + l[:-1]) / 2)) if side < 0 else \
                             (c[:-1] < o[:-1]) & (c[1:] > o[1:]) & (c[1:] > (o[:-1] if pat == 'OPEN' else (h[:-1] + l[:-1]) / 2))
                        ext = np.maximum(h[:-1], h[1:]) if side < 0 else np.minimum(l[:-1], l[1:])
                        far = np.ones(len(ext), bool)
                        for _, Lv in levels: far &= np.abs(ext - Lv) > 0.25 * atr
                        cand += [(int(j), side) for j in np.where(up & far)[0]]
                    if len(cand) > 10: cand = [cand[q] for q in rng.choice(len(cand), 10, replace=False)]
                    ev = {cj: 'C1' for cj in cand}
                for (j, side), f in ev.items():
                    ie = int(last[j + 1]) + 1
                    if ie >= i1 or mk.M[ie] > 955: continue
                    stop = (max(h[j], h[j + 1]) + 0.25) if side < 0 else (min(l[j], l[j + 1]) - 0.25)
                    for x, k in EXITS:
                        r = mk.sim(ie, i1, side, stop, k)
                        if r is not None: out[(n, pat, x)].append((d, r, f, side))
    return {k: pd.DataFrame(v, columns=['d', 'R', 'fam', 'side']) for k, v in out.items()}

def st(x):
    n = len(x); m = x.mean() if n else np.nan; sd = x.std(ddof=1) if n > 2 else 0; return n, m, (m / sd * np.sqrt(n) if sd > 0 else np.nan)
def p1s(t): return 0.5 * (1 - erf(t / sqrt(2))) if np.isfinite(t) else 1.0
PRIM = (5, 'OPEN', '2R'); say(__doc__.strip().splitlines()[0]); RES = {}
for sym, cost in (('NQ', 0.25), ('ES', 0.10)):
    mk = Mkt(sym, cost); real = run(mk); RES[sym] = real; yrs = len(set(d // 10000 for d, _, _ in mk.days))
    say(); say(f'=== {sym} — first test of a big level + 2-bar reversal; net R a trade (cost {cost} pt)')
    if SMOKE:
        for k, X in real.items():
            if k[2] == '2R': print(f'  {k[0]}m {k[1]:<4}: P1 {int((X.d <= 20191231).sum()):>5} · P2 {int((X.d >= 20200101).sum()):>5} · {len(X) / yrs:.0f} a year')
        continue
    say('cell            | 2010-19  n    R     t   win | 2020-26  n    R     t   win | L2   n    R   | a year')
    for k, X in real.items():
        a, b, c = X[X.d <= 20191231], X[X.d >= 20200101], X[X.d >= 20241106]; (n1, m1, t1), (n2, m2, t2), (n3, m3, _) = st(a.R), st(b.R), st(c.R)
        say(f"{k[0]}m {k[1]:<4} {k[2]:<4}{' *' if k == PRIM else '  '} | {n1:>5} {m1:+.3f} {t1:+.2f} {100 * (a.R > 0).mean():3.0f}% | {n2:>5} {m2:+.3f} {t2:+.2f} {100 * (b.R > 0).mean():3.0f}% | {n3:>4} {m3:+.3f} | {len(X) / yrs:.0f}")
    if sym == 'NQ':
        X = real[PRIM]; say(); say('primary cell (5m, OPEN, 2 R) by level family and side (n, R, 2010-19 · 2020-26):')
        for f in FAM: g = X[X.fam == f]; say(f"  {f}: " + ' · '.join(f'{len(q)} {q.R.mean():+.3f}' for q in (g[g.d <= 20191231], g[g.d >= 20200101])))
        for sd, nm in ((-1, 'short at resistance'), (1, 'long at support')): g = X[X.side == sd]; say(f"  {nm}: " + ' · '.join(f'{len(q)} {q.R.mean():+.3f}' for q in (g[g.d <= 20191231], g[g.d >= 20200101])))
        rng = np.random.default_rng(20261126); rd = {(int(d), PRIM[0], PRIM[1]) for d in X.d}; C1 = run(mk, control=True, rng=rng, real_days=rd)[PRIM]
        SH = [run(mk, shift=s_)[PRIM] for s_ in SHIFTS]; NQX, NQC1, NQSH = X, C1, SH
if SMOKE: raise SystemExit
X = NQX; a, b, c = X[X.d <= 20191231].R, X[X.d >= 20200101].R, X[X.d >= 20241106].R; (n1, m1, t1), (n2, m2, t2), (n3, m3, _) = st(a), st(b), st(c)
ps = sorted((p1s(st(V[V.d <= 20191231].R)[2]), k) for k, V in RES['NQ'].items()); holm = {}; run_ = 0.0
for rank, (p, k) in enumerate(ps): run_ = max(run_, min(1.0, (len(ps) - rank) * p)); holm[k] = run_
se = sqrt(X.R.var(ddof=1) / len(X) + NQC1.R.var(ddof=1) / len(NQC1)); tw = (X.R.mean() - NQC1.R.mean()) / se; above = sum(X.R.mean() > s_.R.mean() for s_ in NQSH)
E = RES['ES'][PRIM]; e1, e2 = E[E.d <= 20191231].R.mean(), E[E.d >= 20200101].R.mean()
chk = [(f'1 enough trades ({n1} / {n2}, need 150)', n1 >= 150 and n2 >= 150),
       (f'2 P1 {m1:+.3f} R t {t1:+.2f} (Holm p {holm[PRIM]:.3f}); P2 {m2:+.3f} t {t2:+.2f}; L2 {m3:+.3f}', m1 > 0 and t1 >= 2 and holm[PRIM] <= 0.05 and m2 > 0 and t2 >= 1 and m3 >= 0),
       (f'3 vs the same pattern away from levels: {X.R.mean():+.3f} vs {NQC1.R.mean():+.3f} R (n {len(NQC1)}), Welch p {p1s(tw):.3f}', X.R.mean() > NQC1.R.mean() and p1s(tw) <= 0.05),
       (f'4 vs shifted levels: above {above} of 4 (' + ' '.join(f'{s_.R.mean():+.3f}' for s_ in NQSH) + ')', above == 4),
       (f'5 ES primary cell {e1:+.3f} / {e2:+.3f} R', e1 > 0 and e2 > 0)]
say(); say('checks on the NQ primary cell (5m, OPEN, 2 R):')
for nm, ok in chk: say(f'  {"ok  " if ok else "FAIL"} {nm}')
leads = [f'{k[0]}m {k[1]} {k[2]}' for k, V in RES['NQ'].items() if k != PRIM and holm[k] <= 0.05 and st(V[V.d >= 20200101].R)[1] > 0]
ok = all(o for _, o in chk)
say(); say(f'VERDICT: {"PASS" if ok else "FAIL"} — 2-bar reversal at the first test of a big level, 5m, 2 R: {m1:+.3f} R (t {t1:+.2f}) 2010-19, {m2:+.3f} R (t {t2:+.2f}) 2020-26, {len(X)} trades; '
           f'pattern away from levels {NQC1.R.mean():+.3f} R; other NQ cells clearing Holm with 2020-26 > 0: {", ".join(leads) if leads else "none"}')
open(OUT, 'w').write('\n'.join(L) + '\n')
