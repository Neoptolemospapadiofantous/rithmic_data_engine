#!/usr/bin/env python3
"""liquidity_gap.py — research/preregistered/2026-11-10_liquidity_gap.md (founder: "levels of liquidity. it seems like it
likes hitting those levels. and combine that with the gaps"). Read-only research.
Liquidity = untaken 5m (3/3) and 15m (5/5) swing highs / lows (confirmed, from the prior RTH open on), equal highs / lows
(EQ, ≤ 0.03 ATR apart), session extremes PDH/PDL/ONH/ONL (reference). Decisions every 15 min 09:45-15:30 ET.
Q1/Q2 touch probability vs matched same-day blank prices (0.05-ATR bins × side × decision time, standardised); Q3 gap-side
first reach vs other-day twins; gap fill with/without liquidity in the way; Q4 after the sweep (continuation vs blank,
trade framing). Controls: shifted levels (+0.2 ATR), shuffled labels, virgin blanks. Day-block Poisson bootstrap."""
import sys, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from bias_features import load, ROOT
OUT = f'{ROOT}/research/programs/out'
KS = list(range(15, 361, 15)); NK = len(KS); EOD = 385
HZ = (30, 60, None); HN = ('30m', '60m', 'close')
TICK = 0.25; BINW = 0.05; NB = 30
GRID = np.round(np.arange(0.075, 1.5001, 0.025), 4)
GROUPS = ['LIQ', 'EQ', 'S5', 'S15', 'SESS', 'SHIFT']
FOUNDER_K = np.array([k <= 120 or k >= 330 for k in KS])
rng = np.random.default_rng(11)

def swings(st, hh, ll, width, n):
    W = swv(hh, 2 * n + 1); c = W[:, n]; isH = (c > W[:, :n].max(1)) & (c > W[:, n + 1:].max(1))
    V = swv(ll, 2 * n + 1); cl = V[:, n]; isL = (cl < V[:, :n].min(1)) & (cl < V[:, n + 1:].min(1))
    i = np.arange(n, len(hh) - n)
    out = []
    for m, lev, side in ((isH, c, 1), (isL, cl, -1)):
        ii = i[m]; out.append(np.c_[lev[m], np.full(m.sum(), side), st[ii] + width, st[ii + n] + width])
    return np.concatenate(out)                     # level, side, form_end, confirm (epoch seconds, NY wall clock)

def bars(t, H, L, width):
    bid = t // width; u, idx = np.unique(bid, return_index=True)
    return u * width, np.maximum.reduceat(H, idx), np.minimum.reduceat(L, idx)

def run(sym, cost):
    S = load(sym); M = S['M']; h, l, c = M['h'], M['l'], M['c']; n = len(S['dates']); A = S['atr']; dates = S['dates']
    raw = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 2, 3], names=['t', 'h', 'l'])
    t = raw.t.values.astype(np.int64); Hc = raw.h.values; Lc = raw.l.values; del raw
    sw = []
    for width, nn, tf in ((300, 3, 5), (900, 5, 15)):
        st, hh, ll = bars(t, Hc, Lc, width); s = swings(st, hh, ll, width, nn); sw.append(np.c_[s, np.full(len(s), tf)])
    sw = np.concatenate(sw); sw = sw[np.argsort(sw[:, 2], kind='stable')]      # sort by formation end
    d0930 = (pd.to_datetime(dates.astype(str)).values.astype('datetime64[s]').astype(np.int64)) + 570 * 60
    # forward windows (bars k .. k+H-1), padded so a window past 15:55 is cut at 15:55
    hp = np.concatenate([h[:, :EOD + 1], np.full((n, 60), -np.inf)], 1); lp = np.concatenate([l[:, :EOD + 1], np.full((n, 60), np.inf)], 1)
    MH = {30: swv(hp, 30, axis=1).max(-1), 60: swv(hp, 60, axis=1).max(-1), None: np.maximum.accumulate(h[:, :EOD + 1][:, ::-1], 1)[:, ::-1]}
    ML = {30: swv(lp, 30, axis=1).min(-1), 60: swv(lp, 60, axis=1).min(-1), None: np.minimum.accumulate(l[:, :EOD + 1][:, ::-1], 1)[:, ::-1]}
    gap = (M['o'][:, 0] - S['prevc']) / A
    R = {g: [] for g in GROUPS + ['BL']}          # rows: day, cell, touched bits (30,60,close), virgin flag for BL
    Q3, Q4L, Q4B, GF = [], [], [], []
    import os
    smoke = int(os.environ.get('SMOKE', '0'))
    for i in (range(n - smoke, n) if smoke else range(1, n)):
        a = A[i]
        if not np.isfinite(a) or a <= 0: continue
        lo_e, hi_e = d0930[i - 1], d0930[i] + 390 * 60
        s0 = np.searchsorted(sw[:, 2], lo_e - 300); s1 = np.searchsorted(sw[:, 2], hi_e)
        W = sw[s0:s1]; W = W[W[:, 2] >= lo_e]
        j0 = np.searchsorted(t, lo_e); j1 = np.searchsorted(t, hi_e)
        tt = t[j0:j1]; HH = Hc[j0:j1]; LL = Lc[j0:j1]
        # first touch epoch of every swing after it formed (inf if not by today 16:00)
        if len(W):
            st_ix = np.searchsorted(tt, W[:, 2]); rel = np.arange(len(tt))[None, :] >= st_ix[:, None]
            hit = np.where(W[:, 1:2] > 0, HH[None, :] >= W[:, 0:1], LL[None, :] <= W[:, 0:1]) & rel
            any_ = hit.any(1); ft = np.where(any_, tt[np.argmax(hit, 1)], np.iinfo(np.int64).max)
        else: ft = np.zeros(0, np.int64)
        def first_touch_from(level, side, e_from):
            k0 = np.searchsorted(tt, e_from); hm = (HH[k0:] >= level) if side > 0 else (LL[k0:] <= level)
            return tt[k0 + np.argmax(hm)] if hm.any() else np.iinfo(np.int64).max
        sess = []
        for lev, side, e_from in ((S['pdh'][i], 1, d0930[i - 1] + 390 * 60), (S['pdl'][i], -1, d0930[i - 1] + 390 * 60),
                                  (S['onh'][i], 1, d0930[i]), (S['onl'][i], -1, d0930[i])):
            if np.isfinite(lev): sess.append((lev, side, first_touch_from(lev, side, e_from)))
        fixed = np.array([x for x in (S['pdh'][i], S['pdl'][i], S['onh'][i], S['onl'][i], S['prevc'][i]) if np.isfinite(x)])
        seen = set(); gapsgn = np.sign(gap[i]) if np.isfinite(gap[i]) else 0
        for kx, k in enumerate(KS):
            Dk = d0930[i] + 60 * k; P = c[i, k - 1]
            un = (W[:, 3] <= Dk) & (ft >= Dk) if len(W) else np.zeros(0, bool)
            U = W[un]
            # dedupe a 5m swing that is the same price as a 15m swing formed within 15 min
            if len(U):
                keep = np.ones(len(U), bool)
                f15 = U[U[:, 4] == 15]
                for r in np.where(U[:, 4] == 5)[0]:
                    if len(f15) and np.any((np.abs(f15[:, 0] - U[r, 0]) < 1e-9) & (np.abs(f15[:, 2] - U[r, 2]) <= 900) & (f15[:, 1] == U[r, 1])): keep[r] = False
                U = U[keep]
            lv = []                                        # (group, level, side)
            for side in (1, -1):
                X = U[U[:, 1] == side]
                if not len(X): continue
                o_ = np.argsort(X[:, 0]); X = X[o_]; cl_id = np.r_[0, np.cumsum(np.diff(X[:, 0]) > 0.03 * a)]
                for cid in np.unique(cl_id):
                    m = cl_id == cid; Xm = X[m]
                    if m.sum() >= 2: lv.append(('EQ', Xm[:, 0].max() if side > 0 else Xm[:, 0].min(), side))
                    else: lv.append(('S15' if Xm[0, 4] == 15 else 'S5', Xm[0, 0], side))
            for lev, side, ftt in sess:
                if ftt >= Dk and side * (lev - P) > 0: lv.append(('SESS', lev, side))
            allv = np.array([x[1] for x in lv] + list(U[:, 0]) + list(fixed)) if (lv or len(fixed)) else np.zeros(0)
            def touched(X, side):
                return np.stack([(MH[hz][i, k] >= X) if side > 0 else (ML[hz][i, k] <= X) for hz in HZ], -1)
            cellbase = kx * 2 * NB
            liq_rows = []
            for g, lev, side in lv:
                d = (lev - P) / a
                if not (0.05 < abs(d) <= 1.5) or np.sign(d) != side: continue
                b = min(int(abs(d) / BINW), NB - 1); cell = cellbase + (side > 0) * NB + b
                tb = touched(np.array([lev]), side)[0]
                R[g].append((i, cell, *tb))
                if g != 'SESS':
                    R['LIQ'].append((i, cell, *tb)); liq_rows.append((lev, side, d))
                    d2 = d + side * 0.2
                    if abs(d2) <= 1.5:
                        b2 = min(int(abs(d2) / BINW), NB - 1); R['SHIFT'].append((i, cellbase + (side > 0) * NB + b2, *touched(np.array([P + d2 * a]), side)[0]))
            # blank grid (same day, same decision)
            for side in (1, -1):
                X = P + side * GRID * a
                ok = np.ones(len(X), bool)
                if len(allv): ok &= np.abs(X[:, None] - allv[None, :]).min(1) > 0.05 * a
                if not ok.any(): continue
                Xo = X[ok]; dd = GRID[ok]; tb = touched(Xo, side)
                vir = (Xo > S['hmax'][i, k - 1]) if side > 0 else (Xo < S['lmin'][i, k - 1])
                b = np.minimum((dd / BINW).astype(int), NB - 1); cell = cellbase + (side > 0) * NB + b
                R['BL'].append(np.c_[np.full(len(Xo), i), cell, tb, vir].astype(np.int32))
                # Q4 blank events: up to 6 random grid prices per decision, first time seen
                pick = rng.choice(len(Xo), min(6, len(Xo)), replace=False)
                for p in pick:
                    key = ('B', side, round(Xo[p] / TICK))
                    if key in seen: continue
                    seen.add(key); Q4B.append(sweep(i, k, Xo[p], side, h, l, c))
            # Q4 liquidity events (first decision a level is seen)
            for lev, side, d in liq_rows:
                key = ('L', side, round(lev / TICK))
                if key in seen: continue
                seen.add(key); Q4L.append(sweep(i, k, lev, side, h, l, c))
            # Q3: nearest liquidity above / below (LIQ + SESS) on gap days
            if np.isfinite(gap[i]) and abs(gap[i]) >= 0.1:
                ups = [x[1] for x in lv if x[2] > 0 and 0.05 < (x[1] - P) / a <= 1.5]
                dns = [x[1] for x in lv if x[2] < 0 and 0.05 < (P - x[1]) / a <= 1.5]
                if ups and dns:
                    du = (min(ups) - P) / a; dd_ = (P - max(dns)) / a
                    Q3.append((i, kx, du, dd_, first_reach(h[i], l[i], k, min(ups), max(dns)), gapsgn))
                # gap fill rows while the gap is open
                pc = S['prevc'][i]; up = gap[i] > 0
                still = (S['lmin'][i, k - 1] > pc) if up else (S['hmax'][i, k - 1] < pc)
                if still:
                    df = abs(P - pc) / a
                    if df <= 1.5:
                        between = any((x[2] < 0 and pc < x[1] < P) if up else (x[2] > 0 and P < x[1] < pc) for x in lv if x[0] != 'SESS')
                        tbf = touched(np.array([pc]), -1 if up else 1)[0]
                        GF.append((i, kx, df, abs(gap[i]), between, *tbf))
    out = dict(S=S, n=n, gap=gap, MH=MH, ML=ML, d0930=d0930)
    for g in R:
        if g == 'BL': out[g] = np.concatenate(R[g]).astype(np.int32) if R[g] else np.zeros((0, 6), np.int32)
        else: out[g] = np.array(R[g], np.int32).reshape(-1, 5)
        R[g] = None
    out['Q3'] = np.array(Q3, float).reshape(-1, 6); out['GF'] = np.array(GF, float).reshape(-1, 8)
    out['Q4L'] = np.array([x for x in Q4L if x is not None], float).reshape(-1, 6); out['Q4B'] = np.array([x for x in Q4B if x is not None], float).reshape(-1, 6)
    out['cost'] = cost
    return out

def sweep(i, k, lev, side, h, l, c):
    """First 1m bar at / after decision k trading ≥ 1 tick through lev; continuation (points, sweep direction) after
    15/30/60 min from that bar's close. None if not taken in time for the 60-min horizon (taken ≤ 15:55 − 15 kept for 15m)."""
    hit = (h[i, k:EOD + 1] >= lev + TICK) if side > 0 else (l[i, k:EOD + 1] <= lev - TICK)
    if not hit.any(): return None
    j = k + int(np.argmax(hit))
    r = [side * (c[i, j + H] - c[i, j]) if j + H <= EOD else np.nan for H in (15, 30, 60)]
    return (i, j, *r, side)

def first_reach(hr, lr, k, up, dn):
    a = hr[k:EOD + 1] >= up; b = lr[k:EOD + 1] <= dn
    fa = np.argmax(a) if a.any() else 10 ** 6; fb = np.argmax(b) if b.any() else 10 ** 6
    if fa == fb: return np.nan                    # tie in the same minute, or neither
    return 1.0 if fa < fb else 0.0

PER = {'2010-19': (0, 20200101), '2020-26': (20200101, 99999999), '2025-26': (20250101, 99999999), 'all': (0, 99999999)}
def dmask(S, p): lo, hi = PER[p]; return (S['dates'] >= lo) & (S['dates'] < hi)

def boot_w(n, B=400, seed=5): return np.random.default_rng(seed).poisson(1.0, (B, n)).astype(float)

def std_diff(Lr, Br, n, hz, dm, W, virgin=False, founder=False):
    """Standardised liquidity − blank touch probability (pp) + 95 % CI. Rows: day, cell, t30, t60, tclose[, virgin]."""
    NC = NK * 2 * NB
    def mats(rows, val):
        m = dm[rows[:, 0]]
        if founder: m &= FOUNDER_K[rows[:, 1] // (2 * NB)]
        r = rows[m]; idx = r[:, 0] * NC + r[:, 1]
        N = np.bincount(idx, minlength=n * NC).reshape(n, NC); T = np.bincount(idx, weights=r[:, 2 + hz], minlength=n * NC).reshape(n, NC)
        return N, T
    if virgin: Br = Br[Br[:, 5] == 1]
    NL, TL = mats(Lr, None); NB_, TB = mats(Br, None)
    def est(w):
        nl = w @ NL; tl = w @ TL; nb = w @ NB_; tb = w @ TB
        ok = (nl > 0) & (nb > 0); pl = np.where(ok, tl / np.maximum(nl, 1), 0); pb = np.where(ok, tb / np.maximum(nb, 1), 0)
        wt = np.where(ok, nl, 0); s = wt.sum(-1)
        return 100 * (wt * (pl - pb)).sum(-1) / np.maximum(s, 1), 100 * (wt * pl).sum(-1) / np.maximum(s, 1), 100 * (wt * pb).sum(-1) / np.maximum(s, 1), s
    d, pl, pb, s = est(np.ones(n)); bd = est(W)[0]
    return d, pl, pb, int(s), np.percentile(bd, 2.5), np.percentile(bd, 97.5)

def shuffled(Lr, Br, n, dm, hz=1):
    m1 = dm[Lr[:, 0]]; m2 = dm[Br[:, 0]]
    if m1.sum() == 0 or m2.sum() == 0: return float('nan')
    cell = np.r_[Lr[m1, 1], Br[m2, 1]]; y = np.r_[Lr[m1, 2 + hz], Br[m2, 2 + hz]]; lab = np.r_[np.ones(m1.sum()), np.zeros(m2.sum())]
    o = np.lexsort((rng.random(len(cell)), cell)); cell, y = cell[o], y[o]
    # within each cell the first nL rows (random order) are relabelled "liquidity"
    nLc = np.bincount(Lr[m1, 1], minlength=cell.max() + 1); start = np.r_[0, np.cumsum(np.bincount(cell, minlength=cell.max() + 1))[:-1]]
    pos = np.arange(len(cell)) - start[cell]; lab = pos < nLc[cell]
    NC = cell.max() + 1
    nl = np.bincount(cell[lab], minlength=NC); tl = np.bincount(cell[lab], weights=y[lab], minlength=NC)
    nb = np.bincount(cell[~lab], minlength=NC); tb = np.bincount(cell[~lab], weights=y[~lab], minlength=NC)
    ok = (nl > 0) & (nb > 0)
    return 100 * (nl[ok] * (tl[ok] / nl[ok] - tb[ok] / nb[ok])).sum() / nl[ok].sum()

def main():
    L = [__doc__.strip().splitlines()[0], 'Pre-registration: research/preregistered/2026-11-10_liquidity_gap.md. pp = percentage points. CI = 95 % day-block bootstrap.', '']
    res = {}
    for sym, cost in (('NQ', 0.25), ('ES', 0.10)):
        import time; t0 = time.time(); print('building', sym, flush=True); res[sym] = run(sym, cost); print(f'{sym} built in {time.time() - t0:.0f}s', flush=True); print(sym, {g: len(res[sym][g]) for g in GROUPS + ['BL', 'Q3', 'GF', 'Q4L', 'Q4B']}, flush=True)
    PASS = {}
    def periods(sym): return ['2010-19', '2020-26', '2025-26'] if sym == 'NQ' else ['all', '2010-19', '2020-26', '2025-26']
    # Q1 / Q2
    L.append('Q1/Q2 — touch probability, liquidity vs matched same-day blank prices (standardised on distance bin × side × time)')
    L.append(f'{"sym":3s} {"period":8s} {"group":6s} {"hz":5s} {"liq %":>6s} {"blank %":>7s} {"diff pp":>8s} {"95% CI":>16s} {"n":>8s} {"virgin diff":>11s} {"founder diff":>12s}')
    for sym in ('NQ', 'ES'):
        r = res[sym]; n = r['n']; W = boot_w(n)
        for p in periods(sym):
            dm = dmask(r['S'], p)
            for g in GROUPS:
                for hz in (0, 1, 2):
                    if g not in ('LIQ', 'SHIFT') and hz != 1: continue
                    d, pl, pb, s, lo, hi = std_diff(r[g], r['BL'], n, hz, dm, W)
                    dv = std_diff(r[g], r['BL'], n, hz, dm, W[:2], virgin=True)[0]; dfh = std_diff(r[g], r['BL'], n, hz, dm, W[:2], founder=True)[0]
                    L.append(f'{sym:3s} {p:8s} {g:6s} {HN[hz]:5s} {pl:6.1f} {pb:7.1f} {d:+8.2f} [{lo:+6.2f},{hi:+6.2f}] {s:8d} {dv:+11.2f} {dfh:+12.2f}')
                    if hz == 1 and g != 'SHIFT' and (sym == 'NQ' or p == 'all'): PASS.setdefault(('Q1' if g == 'LIQ' else 'Q2', g), []).append((sym, p, d >= 3 and lo > 0))
            L.append(f'    shuffled-label control {sym} {p}: {shuffled(r["LIQ"], r["BL"], n, dm):+.2f} pp (≈ 0 expected)')
    L.append('')
    # Q3
    L.append('Q3 — gap days (|gap| ≥ 0.1 ATR): P(gap-side liquidity reached first) vs other-day twin prices at the same distances')
    L.append(f'{"sym":3s} {"period":8s} {"liq %":>6s} {"twin %":>7s} {"diff pp":>8s} {"95% CI":>16s} {"pairs":>7s} {"founder diff":>12s}')
    for sym in ('NQ', 'ES'):
        r = res[sym]; S = r['S']; n = r['n']; Q = r['Q3']; gap = r['gap']; h, l = S['M']['h'], S['M']['l']; c = S['M']['c']; A = S['atr']
        gb = np.digitize(np.abs(gap), [0.1, 0.25, 0.5, 1.0])
        tw = np.full(len(Q), np.nan)
        for p in ('2010-19', '2020-26'):
            dm = dmask(S, p); pool = {}
            for sg in (-1, 1):
                for b in (1, 2, 3, 4): pool[(sg, b)] = np.where(dm & (np.sign(gap) == sg) & (gb == b) & np.isfinite(A))[0]
            for q in np.where(dm[Q[:, 0].astype(int)])[0]:
                i, kx, du, dd, y, sg = Q[q]; i = int(i); k = KS[int(kx)]; cand = pool[(int(sg), gb[i])]; cand = cand[cand != i]
                if len(cand) < 5: continue
                vals = []
                for j in rng.choice(cand, 5, replace=False):
                    P = c[j, k - 1]; fr = first_reach(h[j], l[j], k, P + du * A[j], P - dd * A[j])
                    if np.isfinite(fr): vals.append(fr if sg > 0 else 1 - fr)
                if vals: tw[q] = np.mean(vals)
        ys = np.where(Q[:, 5] > 0, Q[:, 4], 1 - Q[:, 4])          # 1 = gap side reached first
        ok = np.isfinite(ys) & np.isfinite(tw)
        W = boot_w(n)
        for p in periods(sym):
            dm = dmask(S, p); m = ok & dm[Q[:, 0].astype(int)]
            if p == 'all': m = ok
            di = Q[m, 0].astype(int); diff = ys[m] - tw[m]
            sd = np.bincount(di, weights=diff, minlength=n); cnt = np.bincount(di, minlength=n)
            b = (W @ sd) / np.maximum(W @ cnt, 1)
            fm = m & FOUNDER_K[np.clip(Q[:, 1].astype(int), 0, NK - 1)]
            L.append(f'{sym:3s} {p:8s} {100 * ys[m].mean():6.1f} {100 * tw[m].mean():7.1f} {100 * diff.mean():+8.2f} [{100 * np.percentile(b, 2.5):+6.2f},{100 * np.percentile(b, 97.5):+6.2f}] {m.sum():7d} {100 * (ys[fm] - tw[fm]).mean():+12.2f}')
            if sym == 'NQ' or p == 'all': PASS.setdefault(('Q3', 'gap side first'), []).append((sym, p, 100 * diff.mean() >= 3 and np.percentile(b, 2.5) > 0))
    L.append('')
    # gap fill
    L.append('Gap fill — P(prior close touched) while the gap is still open, by gap size × decision time (NQ 2010-26, %: 30m / 60m / close)')
    r = res['NQ']; G = r['GF']
    tb = np.digitize(G[:, 1], [np.searchsorted(KS, 121), np.searchsorted(KS, 330)])
    for gi, (a_, b_) in enumerate(((0.1, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, 99))):
        row = []
        for ti, tn in enumerate(('09:45-11:30', '11:45-14:45', '15:00-15:30')):
            m = (G[:, 3] >= a_) & (G[:, 3] < b_) & (tb == ti)
            row.append(f'{tn} {100 * G[m, 5].mean():4.0f}/{100 * G[m, 6].mean():3.0f}/{100 * G[m, 7].mean():3.0f} (n {m.sum()})' if m.any() else f'{tn} -')
        L.append(f'  gap {a_:.2f}-{b_:.2f} ATR: ' + ' | '.join(row))
    L.append('Gap fill by 15:55 — liquidity BETWEEN price and the fill vs none (standardised on distance-to-fill 0.05 bin × time)')
    for sym in ('NQ', 'ES'):
        r = res[sym]; G = r['GF']; n = r['n']; W = boot_w(n)
        for p in periods(sym):
            dm = dmask(r['S'], p); m = dm[G[:, 0].astype(int)]; g = G[m]
            cell = (g[:, 1] * NB + np.minimum(g[:, 2] / BINW, NB - 1)).astype(int); di = g[:, 0].astype(int); NC = NK * NB
            def mat(sel): idx = di[sel] * NC + cell[sel]; return np.bincount(idx, minlength=n * NC).reshape(n, NC), np.bincount(idx, weights=g[sel, 7], minlength=n * NC).reshape(n, NC)
            Nw, Tw = mat(g[:, 4] == 1); No, To = mat(g[:, 4] == 0)
            def est(w):
                a1 = w @ Nw; b1 = w @ Tw; a0 = w @ No; b0 = w @ To; ok = (a1 > 0) & (a0 > 0)
                wt = np.where(ok, a1, 0); return 100 * (wt * (np.where(ok, b1 / np.maximum(a1, 1), 0) - np.where(ok, b0 / np.maximum(a0, 1), 0))).sum(-1) / np.maximum(wt.sum(-1), 1), wt.sum(-1)
            d, s = est(np.ones(n)); bd = est(W)[0]
            L.append(f'  {sym} {p:8s} with − without liquidity in the way: {d:+6.2f} pp [{np.percentile(bd, 2.5):+.2f},{np.percentile(bd, 97.5):+.2f}] (n with {int(s)})')
            if sym == 'NQ' or p == 'all': PASS.setdefault(('GF', 'liquidity in the way'), []).append((sym, p, abs(d) >= 3 and (np.percentile(bd, 2.5) > 0 or np.percentile(bd, 97.5) < 0)))
    L.append('')
    # Q4
    L.append('Q4 — after a liquidity level is taken (≥ 1 tick through): continuation in points (sweep direction), liquidity vs blank (blank standardised to the liquidity take-hour mix)')
    dirn = None
    for sym in ('NQ', 'ES'):
        r = res[sym]; S = r['S']; n = r['n']; cost = r['cost']; A = S['atr']
        QL, QB = r['Q4L'], r['Q4B']
        for p in periods(sym):
            dm = dmask(S, p); ml = dm[QL[:, 0].astype(int)]; mb = dm[QB[:, 0].astype(int)]
            row = []
            for hi_, hn in ((2, '15m'), (3, '30m'), (4, '60m')):
                xl = QL[ml, hi_]; xb = QB[mb, hi_]; okl = np.isfinite(xl); okb = np.isfinite(xb)
                hl = (QL[ml, 1][okl] // 60).astype(int); hb = (QB[mb, 1][okb] // 60).astype(int)
                wl = np.bincount(hl, minlength=7) / max(okl.sum(), 1); mbh = np.array([xb[okb][hb == q].mean() if (hb == q).any() else 0 for q in range(7)])
                bstd = (wl * mbh).sum()
                row.append(f'{hn}: liq {xl[okl].mean():+6.2f} blank {bstd:+6.2f} (n {okl.sum()})')
            L.append(f'  {sym} {p:8s} ' + ' | '.join(row))
        # trade framing at 30m
        if sym == 'NQ':
            m0 = dmask(S, '2010-19')[QL[:, 0].astype(int)] & np.isfinite(QL[:, 3]); dirn = 1.0 if QL[m0, 3].mean() > 0 else -1.0
            L.append(f'  trade direction fixed on NQ 2010-19 30m: {"CONTINUATION" if dirn > 0 else "REVERSAL"}')
        for p in periods(sym):
            dm = dmask(S, p); m = dm[QL[:, 0].astype(int)] & np.isfinite(QL[:, 3])
            net = dirn * QL[m, 3] - cost; di = QL[m, 0].astype(int)
            Sd = np.bincount(di, weights=net, minlength=n); Nd = np.bincount(di, minlength=n); mu = Sd.sum() / max(Nd.sum(), 1)
            se = np.sqrt(((Sd - mu * Nd) ** 2).sum()) / max(Nd.sum(), 1); tstat = mu / se if se > 0 else 0
            L.append(f'  trade {sym} {p:8s}: net {mu:+.3f} pts/trade ({mu / np.nanmedian(A[A > 0]):+.4f} ATR), t {tstat:+.2f}, trades {m.sum()} ({m.sum() / max((Nd > 0).sum(), 1):.1f}/day)')
            if sym == 'NQ' and p == '2010-19': PASS.setdefault(('Q4', 'trade 30m'), []).append((sym, p, mu > 0 and tstat >= 3))
            elif (sym == 'NQ' and p in ('2020-26', '2025-26')) or (sym == 'ES' and p == 'all'): PASS.setdefault(('Q4', 'trade 30m'), []).append((sym, p, mu > 0))
    L.append('')
    L.append('PASS table (pre-registered rules; every listed sym/period must hold):')
    for key, v in PASS.items():
        L.append(f'  {key[0]} {key[1]:22s} ' + ' '.join(f'{s}/{p}:{"ok" if ok else "no"}' for s, p, ok in v) + f'  → {"PASS" if all(ok for _, _, ok in v) else "FAIL"}')
    open(f'{OUT}/liquidity_gap.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

if __name__ == '__main__':
    main()
