#!/usr/bin/env python3
"""video_session_open_revert.py — research/preregistered/2026-11-27_video_session_open_revert.md. Read-only. → out/video_session_open_revert.txt
The YouTube video's day (-lxNWJGWtbg): A one continuation trade of the first candle at every session open, B up to 3 trades back toward the
pre-open price after a consolidation breaks toward it, C an 11:00 trade held to 14:00; static stop / target in ATR fractions.
Controls: breakout mirror, false opens. SMOKE=1: trade counts only."""
import os, numpy as np, pandas as pd
from math import erf, sqrt
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/video_session_open_revert.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'; SMOKE = os.environ.get('SMOKE') == '1'; L = []
def say(s=''): L.append(s); print(s, flush=True)
SESS = [('08:30', 510, 55, 60), ('09:30', 570, 89, 150), ('14:00', 840, 89, 116), ('18:00', 1080, 89, 120), ('20:00', 1200, 89, 120)]   # name, T, last-entry offset, flat offset (min)
FALSE = [(f'{t // 60:02d}:{t % 60:02d}', t, 89, 120) for t in (460, 645, 750, 1150, 1275)]
FS = [0.05, 0.10, 0.20]; KS = [1.0, 2.0]; NBOX = 10; PRIM = ('09:30', 0.10, 1.0)

class Mkt:
    def __init__(s, sym, cost):
        s.sym = sym; s.cost = cost; B = pd.read_csv(f'{C}/{sym}.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
        s.T = B.t.values.astype(np.int64); s.O, s.H, s.Lo, s.Cl = B.o.values, B.h.values, B.l.values, B.c.values
        s.M = ((s.T % 86400) // 60).astype(int); dk = pd.to_datetime(s.T // 86400, unit='D'); s.D = (dk.year * 10000 + dk.month * 100 + dk.day).values; s.wd = dk.weekday.values
        tk = pd.to_datetime((s.T + 6 * 3600) // 86400, unit='D'); s.TD = (tk.year * 10000 + tk.month * 100 + tk.day).values       # trading day 18:00 → 17:00
        rth = np.where((s.M >= 570) & (s.M < 960) & (s.wd < 5))[0]; d = s.D[rth]; cut = np.r_[0, np.where(np.diff(d) != 0)[0] + 1, len(d)]; days = []
        for a, b in zip(cut[:-1], cut[1:]):
            if b - a >= 350 and s.M[rth[a]] == 570: days.append((int(d[a]), s.H[rth[a]:rth[b - 1] + 1].max() - s.Lo[rth[a]:rth[b - 1] + 1].min()))
        atr = pd.Series([r for _, r in days]).rolling(14).mean().shift(1).values
        s.atr = {dd: float(a) for (dd, _), a in zip(days, atr) if np.isfinite(a)}
        s.RH = pd.Series(s.H).rolling(NBOX).max().shift(1).values; s.RL = pd.Series(s.Lo).rolling(NBOX).min().shift(1).values
        s.span = np.r_[np.full(NBOX, 10 ** 9), s.T[NBOX - 1:-1] - s.T[:-NBOX]]                       # seconds from box bar 1 to box bar 10 for a box ending at j-1
    def stop_pts(s, f, atr): return max(1.0, round(f * atr / 0.25) * 0.25)
    def sim(s, ie, e2, side, R, k, be=False):
        """trade entered at the open of bar ie, bars ie..e2-1, static stop R points, target k R (None = none); → (net R, exit index)"""
        E = s.O[ie]; h, l = s.H[ie:e2], s.Lo[ie:e2]; n = len(h)
        adv = (l <= E - R) if side > 0 else (h >= E + R); a = int(np.argmax(adv)) if adv.any() else n
        if k is not None:
            fav = (h >= E + k * R) if side > 0 else (l <= E - k * R); b = int(np.argmax(fav)) if fav.any() else n
        else: b = n
        if be:
            one = (h >= E + R) if side > 0 else (l <= E - R); c = int(np.argmax(one)) if one.any() else n
            if c < a and c < n:                                                                   # +1 R seen before the stop: stop to entry from the next bar
                back = ((l[c + 1:] <= E) if side > 0 else (h[c + 1:] >= E)); a2 = c + 1 + int(np.argmax(back)) if back.any() else n
                if a2 <= b and a2 < n: return (0.0 - s.cost) / R, ie + a2
                a = n
        if a < n and a <= b: return (-R - s.cost) / R, ie + a
        if b < n: return (k * R - s.cost) / R, ie + b
        return (side * (s.Cl[e2 - 1] - E) - s.cost) / R, e2 - 1
    def opens(s, T0):
        """every usable open at minute T0 → (i, date, F, atr)"""
        ev = s.wd < 5 if T0 < 1080 else (s.wd <= 3) | (s.wd == 6); out = []
        for i in np.where((s.M == T0) & ev)[0]:
            if i < NBOX + 1 or i + 2 >= len(s.T): continue
            gap = s.T[i] - s.T[i - 1]
            if gap > (3700 if T0 == 1080 else 300): continue
            a = s.atr.get(int(s.TD[i]))
            if a is None or a <= 0: continue
            out.append((int(i), int(s.TD[i]), float(s.Cl[i - 1]), a))
        return out

def run_A(mk, sess, news=False):
    out = {(nm, f, k): [] for nm, *_ in sess for f in FS for k in KS}
    for nm, T0, last, flat in sess:
        for i, d, F, atr in mk.opens(T0):
            side = 1 if mk.Cl[i] > mk.O[i] else -1 if mk.Cl[i] < mk.O[i] else 0
            if side == 0 or mk.T[i + 1] - mk.T[i] > 180: continue
            if news and mk.H[i] - mk.Lo[i] < 0.10 * atr: continue
            e2 = int(np.searchsorted(mk.T, mk.T[i] + min(60, flat) * 60))
            if e2 <= i + 1: continue
            for f in FS:
                R = mk.stop_pts(f, atr)
                for k in KS: out[(nm, f, k)].append((d, mk.sim(i + 1, e2, side, R, k)[0]))
    return {k: pd.DataFrame(v, columns=['d', 'R']) for k, v in out.items()}

def cands_B(mk, i, F, atr, last, away=False, cbox=0.10, xext=0.10):
    t0 = mk.T[i]; j1 = int(np.searchsorted(mk.T, t0 + last * 60)); js = np.arange(i + NBOX, j1)
    if len(js) == 0: return []
    rh, rl, cl = mk.RH[js], mk.RL[js], mk.Cl[js]; ok = (rh - rl <= cbox * atr) & (mk.span[js] <= (NBOX + 2) * 60)
    up, dn = ok & (rl - F >= xext * atr), ok & (F - rh >= xext * atr)
    if not away: sh, lg = up & (cl < rl), dn & (cl > rh)
    else: lg, sh = up & (cl > rh), dn & (cl < rl)
    res = [(int(j), -1, float(rh[q] if not away else rl[q])) for q, j in enumerate(js) if sh[q]] + [(int(j), 1, float(rl[q] if not away else rh[q])) for q, j in enumerate(js) if lg[q]]
    return sorted(res)

def run_B(mk, sess, away=False, cbox=0.10, xext=0.10, mode='static'):
    """mode static: cells (session, f, k); chart: (session, 'chart', k) with the stop 1 tick past the box's far edge; be: primary f with 2 R and break-even"""
    cells = [(f, k, False) for f in FS for k in KS] if mode == 'static' else [('chart', k, False) for k in KS] if mode == 'chart' else [(PRIM[1], 2.0, True)]
    out = {(nm, f, k): [] for nm, *_ in sess for f, k, _ in cells}
    for nm, T0, last, flat in sess:
        for i, d, F, atr in mk.opens(T0):
            cs = cands_B(mk, i, F, atr, last, away, cbox, xext)
            if not cs: continue
            e2 = int(np.searchsorted(mk.T, mk.T[i] + flat * 60))
            for f, k, be in cells:
                cur = -1; n = 0
                for j, side, edge in cs:
                    if j <= cur or n >= 3: continue
                    ie = j + 1
                    if ie >= e2 or mk.T[ie] - mk.T[j] > 180: continue
                    R = mk.stop_pts(f, atr) if f != 'chart' else side * (mk.O[ie] - (edge - side * 0.25))
                    if R <= 0: continue
                    r, cur = mk.sim(ie, e2, side, R, k, be); out[(nm, f, k)].append((d, r)); n += 1
    return {k: pd.DataFrame(v, columns=['d', 'R']) for k, v in out.items()}

def run_C(mk, flip=False):
    out = {'hold': [], '2R': []}
    for i in np.where((mk.M == 660) & (mk.wd < 5))[0]:
        a = mk.atr.get(int(mk.TD[i])); q = int(np.searchsorted(mk.T, mk.T[i] - 91 * 60))
        if a is None or mk.T[q] != mk.T[i] - 91 * 60: continue
        F = mk.Cl[q]; E = mk.O[i]
        if abs(E - F) < 0.05 * a: continue
        side = (1 if F > E else -1) * (-1 if flip else 1); e2 = int(np.searchsorted(mk.T, mk.T[i] + 180 * 60)); R = mk.stop_pts(0.20, a)
        out['hold'].append((int(mk.TD[i]), mk.sim(i, e2, side, R, None)[0])); out['2R'].append((int(mk.TD[i]), mk.sim(i, e2, side, R, 2.0)[0]))
    return {k: pd.DataFrame(v, columns=['d', 'R']) for k, v in out.items()}

def st(x):
    n = len(x); m = x.mean() if n else np.nan; sd = x.std(ddof=1) if n > 2 else 0; return n, m, (m / sd * np.sqrt(n) if sd > 0 else np.nan)
def p1s(t): return 0.5 * (1 - erf(t / sqrt(2))) if np.isfinite(t) else 1.0
def per(X): return X.R[X.d <= 20191231].values, X.R[X.d >= 20200101].values, X.R[X.d >= 20241106].values
def row(lbl, X):
    a, b, c = per(X); s = f'{lbl:<24}|'
    for x in (a, b):
        n, m, t = st(x); s += f' {n:>6} {m:>+6.3f} {t:>+5.1f} {100 * (x > 0).mean() if n else 0:>3.0f}% |'
    n, m, _ = st(c); return s + f' {n:>5} {m:>+6.3f}'
HDR = 'cell                    | 2010-19  n     R     t  win | 2020-26  n     R     t  win | L2  n      R'
def holm(ps, key):
    o = sorted(ps, key=ps.get); m = len(o); adj = 0.0
    for r, kk in enumerate(o):
        adj = max(adj, min(1.0, (m - r) * ps[kk]))
        if kk == key: return adj
def welch(x, y):
    if len(x) < 3 or len(y) < 3: return 1.0
    se = sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)); return p1s((x.mean() - y.mean()) / se) if se > 0 else 1.0
def verdict(name, cells, prim, es_cells, ctrl=None, mirror=None):
    a, b, c = per(cells[prim]); n1, m1, t1 = st(a); n2, m2, t2 = st(b); n3, m3, _ = st(c)
    ph = holm({k: p1s(st(per(X)[0])[2]) for k, X in cells.items()}, prim)
    chk = [('1 trades ≥150 both', n1 >= 150 and n2 >= 150), (f'2 P1 R {m1:+.3f} t {t1:+.1f} Holm p {ph:.3f} · P2 R {m2:+.3f} t {t2:+.1f} · L2 R {m3:+.3f}',
           m1 > 0 and t1 >= 2 and ph <= 0.05 and m2 > 0 and t2 >= 1 and (n3 == 0 or m3 >= 0))]
    if ctrl is not None:
        pw = welch(cells[prim].R.values, ctrl); chk.append((f'3 above false opens (their R {ctrl.mean():+.3f}, Welch p {pw:.3f})', pw <= 0.05))
    if mirror is not None: chk.append((f'3b above the breakout mirror (its R {mirror.mean():+.3f})', cells[prim].R.mean() > mirror.mean()))
    ea, eb, _ = per(es_cells[prim]); chk.append((f'4 ES P1 R {ea.mean() if len(ea) else float("nan"):+.3f} · P2 R {eb.mean() if len(eb) else float("nan"):+.3f}', len(ea) > 0 and len(eb) > 0 and ea.mean() > 0 and eb.mean() > 0))
    leads = [k for k, X in cells.items() if k != prim and (lambda a_, b_: len(a_) >= 150 and len(b_) >= 150 and st(a_)[1] > 0 and st(a_)[2] >= 2 and st(b_)[1] > 0 and st(b_)[2] >= 1)(*per(X)[:2])]
    say(f'--- {name}: ' + ' ; '.join(f'[{"ok" if o else "NO"}] {t}' for t, o in chk)); say(f'    other cells passing 1-2 before Holm: {leads if leads else "none"}')
    return all(o for _, o in chk)

say(__doc__.strip().splitlines()[0]); RES = {}
for sym, cost in (('NQ', 0.25), ('ES', 0.10)):
    mk = Mkt(sym, cost); R = {}; RES[sym] = R
    R['A'] = run_A(mk, SESS); R['B'] = run_B(mk, SESS)
    if SMOKE:
        yrs = 16.4
        for k in (('09:30', 0.10, 1.0), ('08:30', 0.10, 1.0), ('14:00', 0.10, 1.0), ('18:00', 0.10, 1.0), ('20:00', 0.10, 1.0)):
            print(f'{sym} {k[0]}: A {len(R["A"][k]) / yrs:.0f} a year · B {len(R["B"][k]) / yrs:.0f} a year (P1 {int((R["B"][k].d <= 20191231).sum())}, P2 {int((R["B"][k].d >= 20200101).sum())})')
        continue
    R['Anews'] = run_A(mk, SESS[:1], news=True); R['Afalse'] = run_A(mk, FALSE); R['Bfalse'] = run_B(mk, FALSE); R['Baway'] = run_B(mk, SESS, away=True)
    R['Bc15'] = run_B(mk, SESS[1:2], cbox=0.15); R['Bx20'] = run_B(mk, SESS[1:2], xext=0.20); R['Bchart'] = run_B(mk, SESS[1:2], mode='chart'); R['Bbe'] = run_B(mk, SESS[1:2], mode='be')
    R['C'] = run_C(mk); R['Cflip'] = run_C(mk, flip=True)
    say(); say(f'=== {sym} — net R a trade, cost {cost} pt; static stop f × ATR14, target k R')
    for idea, ttl in (('A', 'A open continuation (first candle, next open, flat ≤ 60 min)'), ('B', 'B revert to the pre-open price (box break toward it, ≤ 3 a session)')):
        say(); say(ttl); say(HDR)
        for k, X in R[idea].items(): say(row(f'{k[0]} stop {k[1]:.2f} {k[2]:.0f}R' + (' *' if k == PRIM else ''), X))
        Xf = pd.concat([R[idea + 'false'][(nm, PRIM[1], PRIM[2])] for nm, *_ in FALSE]); say(row('false opens pooled .10 1R', Xf))
        for nm, *_ in FALSE: say(row(f'  false {nm} .10 1R', R[idea + 'false'][(nm, PRIM[1], PRIM[2])]))
    say(); say('A, 08:30 only when the first candle is ≥ 0.10 ATR (news candle)'); say(HDR)
    for k, X in R['Anews'].items(): say(row(f'08:30 news {k[1]:.2f} {k[2]:.0f}R', X))
    say(); say('B variants at 09:30 (no verdict)'); say(HDR)
    say(row('breakout mirror .10 1R', R['Baway'][PRIM])); say(row('breakout mirror .10 2R', R['Baway'][('09:30', 0.10, 2.0)]))
    say(row('box ≤ 0.15 ATR .10 1R', R['Bc15'][PRIM])); say(row('extension ≥ 0.20 .10 1R', R['Bx20'][PRIM]))
    say(row('chart stop 1R', R['Bchart'][('09:30', 'chart', 1.0)])); say(row('chart stop 2R', R['Bchart'][('09:30', 'chart', 2.0)]))
    say(row('static .10 2R', R['B'][('09:30', 0.10, 2.0)])); say(row('static .10 2R + BE at 1R', R['Bbe'][('09:30', 0.10, 2.0)]))
    say(); say('C 11:00 → 14:00, stop 0.20 ATR'); say(HDR)
    for k, X in R['C'].items(): say(row(f'toward 09:29 price {k}' + (' *' if k == 'hold' else ''), X))
    for k, X in R['Cflip'].items(): say(row(f'with the morning move {k}', X))
    allA = sum(len(X) for k, X in R['A'].items() if k[1:] == PRIM[1:]); allB = sum(len(X) for k, X in R['B'].items() if k[1:] == PRIM[1:]); nd = len(mk.atr)
    say(); say(f'trades a day by these rules (stop .10, 1R): A {allA / nd:.1f} + B {allB / nd:.1f} + C {len(R["C"]["hold"]) / nd:.1f} (the video: 20-30)')

if not SMOKE:
    N, E = RES['NQ'], RES['ES']; say(); say('=== verdicts (NQ primary cells; pre-registered)')
    fa = pd.concat([N['Afalse'][(nm, PRIM[1], PRIM[2])] for nm, *_ in FALSE]).R.values; fb = pd.concat([N['Bfalse'][(nm, PRIM[1], PRIM[2])] for nm, *_ in FALSE]).R.values
    vA = verdict('A open continuation', N['A'], PRIM, E['A'], ctrl=fa)
    vB = verdict('B revert to pre-open price', N['B'], PRIM, E['B'], ctrl=fb, mirror=N['Baway'][PRIM].R.values)
    vC = verdict('C 11:00 → 14:00', N['C'], 'hold', E['C'])
    say(); say(f'VERDICT: A {"PASS" if vA else "FAIL"} · B {"PASS" if vB else "FAIL"} · C {"PASS" if vC else "FAIL"} — video session-open continuation / revert to the pre-open price / 11:00 hold, static stops, NQ 2010-26 at $5')
    os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, 'w').write('\n'.join(L) + '\n')
