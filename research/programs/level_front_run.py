#!/usr/bin/env python3
"""level_front_run.py — research/preregistered/2026-11-10_level_front_run.md (founder: "test" — targets in front of liquidity,
stops past swings). Read-only research.
Part 1: touch profile P(price trades at level + k ticks) around liquidity levels vs matched blank prices (liquidity_gap.py's
levels, decisions and blank grid), DiD = [P(−2) − P(+1)]_liq − [P(−2) − P(+1)]_blank, day-block Poisson bootstrap.
Part 2: arm F's own trades re-simulated on 1m RTH bars: target moved in front of a liquidity level (T2 / T4 ticks), stop
widened past the wick (S3 / S5 / S8 ticks) at the same $ risk (R)."""
import os, sys, time, numpy as np, pandas as pd
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from bias_features import load, ROOT
from liquidity_gap import swings, bars, KS, NK, EOD, TICK, BINW, NB, GRID, PER, boot_w
OUT = f'{ROOT}/research/programs/out'
OFF = np.array([-8, -4, -2, -1, 0, 1, 2, 4, 8]); CLIP = 9
rng = np.random.default_rng(23)
from numpy.lib.stride_tricks import sliding_window_view as swv


def day_levels(i, Dk, P, a, W, ft, sess, side_filter=None):
    """Liquidity levels (group, level, side) untaken and confirmed at epoch Dk — the same rules as liquidity_gap.run."""
    un = (W[:, 3] <= Dk) & (ft >= Dk) if len(W) else np.zeros(0, bool)
    U = W[un]
    if len(U):
        keep = np.ones(len(U), bool); f15 = U[U[:, 4] == 15]
        for r in np.where(U[:, 4] == 5)[0]:
            if len(f15) and np.any((np.abs(f15[:, 0] - U[r, 0]) < 1e-9) & (np.abs(f15[:, 2] - U[r, 2]) <= 900) & (f15[:, 1] == U[r, 1])): keep[r] = False
        U = U[keep]
    lv = []
    for side in (1, -1):
        X = U[U[:, 1] == side]
        if not len(X): continue
        X = X[np.argsort(X[:, 0])]; cl_id = np.r_[0, np.cumsum(np.diff(X[:, 0]) > 0.03 * a)]
        for cid in np.unique(cl_id):
            Xm = X[cl_id == cid]
            if len(Xm) >= 2: lv.append(('EQ', Xm[:, 0].max() if side > 0 else Xm[:, 0].min(), side))
            else: lv.append(('S15' if Xm[0, 4] == 15 else 'S5', Xm[0, 0], side))
    for lev, side, ftt in sess:
        if ftt >= Dk and side * (lev - P) > 0: lv.append(('SESS', lev, side))
    return lv, U


def run(sym, trades):
    S = load(sym); M = S['M']; h, l, c = M['h'], M['l'], M['c']; n = len(S['dates']); A = S['atr']; dates = S['dates']
    raw = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 2, 3], names=['t', 'h', 'l'])
    t = raw.t.values.astype(np.int64); Hc = raw.h.values; Lc = raw.l.values; del raw
    sw = []
    for width, nn, tf in ((300, 3, 5), (900, 5, 15)):
        st, hh, ll = bars(t, Hc, Lc, width); s = swings(st, hh, ll, width, nn); sw.append(np.c_[s, np.full(len(s), tf)])
    sw = np.concatenate(sw); sw = sw[np.argsort(sw[:, 2], kind='stable')]
    d0930 = (pd.to_datetime(dates.astype(str)).values.astype('datetime64[s]').astype(np.int64)) + 570 * 60
    hp = np.concatenate([h[:, :EOD + 1], np.full((n, 60), -np.inf)], 1); lp = np.concatenate([l[:, :EOD + 1], np.full((n, 60), np.inf)], 1)
    MH = {60: swv(hp, 60, axis=1).max(-1), None: np.maximum.accumulate(h[:, :EOD + 1][:, ::-1], 1)[:, ::-1]}
    ML = {60: swv(lp, 60, axis=1).min(-1), None: np.minimum.accumulate(l[:, :EOD + 1][:, ::-1], 1)[:, ::-1]}
    def exc(i, k, X, side):        # ticks past X (side of the level), clipped; 60-min and by-15:55
        r = []
        for hz in (60, None):
            e = (MH[hz][i, k] - X) / TICK if side > 0 else (X - ML[hz][i, k]) / TICK
            r.append(np.clip(np.floor(e + 1e-9), -CLIP, CLIP))
        return r
    LQ, SE, SH, BL = [], [], [], []
    tr_by_day = {}
    if trades is not None:
        di = pd.Series(np.arange(n), index=dates)
        for r in trades.itertuples():
            if r.date in di.index: tr_by_day.setdefault(int(di[r.date]), []).append(r)
    TL = []                                                   # per trade: qualifying target level (or nan)
    smoke = int(os.environ.get('SMOKE', '0'))
    for i in (range(n - smoke, n) if smoke else range(1, n)):
        a = A[i]
        if not np.isfinite(a) or a <= 0: continue
        lo_e, hi_e = d0930[i - 1], d0930[i] + 390 * 60
        s0 = np.searchsorted(sw[:, 2], lo_e - 300); s1 = np.searchsorted(sw[:, 2], hi_e)
        W = sw[s0:s1]; W = W[W[:, 2] >= lo_e]
        j0 = np.searchsorted(t, lo_e); j1 = np.searchsorted(t, hi_e)
        tt = t[j0:j1]; HH = Hc[j0:j1]; LL = Lc[j0:j1]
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
        fixed = [x for x in (S['pdh'][i], S['pdl'][i], S['onh'][i], S['onl'][i], S['prevc'][i]) if np.isfinite(x)]
        # Part 2: levels at each trade's entry minute
        for r in tr_by_day.get(i, []):
            m = int(r.time[:2]) * 60 + int(r.time[3:]) - 570
            side = 1 if r.side == 'LONG' else -1
            lv, _ = day_levels(i, d0930[i] + 60 * m, r.entry, a, W, ft, sess)
            dist = r.target - r.entry
            cand = [x[1] for x in lv if x[2] == side and (0.85 * abs(dist) <= side * (x[1] - r.entry) <= abs(dist) + 0.1 * a)]
            TL.append((r.Index, min(cand, key=lambda v: abs(v - r.entry)) if cand else np.nan))
        if trades is not None and os.environ.get('PART2_ONLY'): continue
        for kx, k in enumerate(KS):
            Dk = d0930[i] + 60 * k; P = c[i, k - 1]
            lv, U = day_levels(i, Dk, P, a, W, ft, sess)
            allv = np.array([x[1] for x in lv] + list(U[:, 0]) + fixed) if (lv or fixed) else np.zeros(0)
            cellbase = kx * 2 * NB
            for g, lev, side in lv:
                d = (lev - P) / a
                if not (0.05 < abs(d) <= 1.5) or np.sign(d) != side: continue
                b = min(int(abs(d) / BINW), NB - 1); cell = cellbase + (side > 0) * NB + b
                e60, ec = exc(i, k, lev, side)
                (SE if g == 'SESS' else LQ).append((i, cell, e60, ec))
                if g != 'SESS':
                    d2 = d + side * 0.2
                    if abs(d2) <= 1.5:
                        b2 = min(int(abs(d2) / BINW), NB - 1); e60, ec = exc(i, k, P + d2 * a, side)
                        SH.append((i, cellbase + (side > 0) * NB + b2, e60, ec))
            for side in (1, -1):
                X = P + side * GRID * a
                ok = np.ones(len(X), bool)
                if len(allv): ok &= np.abs(X[:, None] - allv[None, :]).min(1) > 0.05 * a
                if not ok.any(): continue
                Xo = X[ok]; dd = GRID[ok]
                e60, ec = exc(i, k, Xo, side)
                b = np.minimum((dd / BINW).astype(int), NB - 1); cell = cellbase + (side > 0) * NB + b
                BL.append(np.c_[np.full(len(Xo), i), cell, e60, ec].astype(np.int32))
    f = lambda R: np.array(R, np.int32).reshape(-1, 4)
    return dict(S=S, n=n, LQ=f(LQ), SE=f(SE), SH=f(SH), BL=np.concatenate(BL).astype(np.int32) if BL else np.zeros((0, 4), np.int32),
                TL=dict(TL), h=h, l=l, c=c, A=A, dates=dates)


def profile(Lr, Br, n, dm, hzc, W):
    """Standardised P(k) for liquidity and blank rows, and the DiD with bootstrap CI. hzc = 2 (60m) or 3 (close)."""
    NC = NK * 2 * NB
    def mats(rows):
        r = rows[dm[rows[:, 0]]]; idx = r[:, 0] * NC + r[:, 1]
        N = np.bincount(idx, minlength=n * NC).reshape(n, NC).astype(np.float32)
        T = {k: np.bincount(idx, weights=(r[:, hzc] >= k), minlength=n * NC).reshape(n, NC).astype(np.float32) for k in OFF}
        return N, T
    NL, TL = mats(Lr); NBm, TB = mats(Br)
    def est(w):
        nl = w @ NL; nb = w @ NBm; ok = (nl > 0) & (nb > 0); wt = np.where(ok, nl, 0); s = np.maximum(wt.sum(-1), 1)
        pl = {k: (np.where(ok, w @ TL[k], 0)).sum(-1) / s for k in OFF}
        pb = {k: (wt * np.where(ok, (w @ TB[k]) / np.maximum(nb, 1), 0)).sum(-1) / s for k in OFF}
        did = 100 * ((pl[-2] - pl[1]) - (pb[-2] - pb[1]))
        return pl, pb, did
    pl, pb, did = est(np.ones(n, np.float32))
    bd = est(W.astype(np.float32))[2]
    return pl, pb, float(did), float(np.percentile(bd, 2.5)), float(np.percentile(bd, 97.5)), int(NL[dm].sum())


def shuffled(Lr, Br, dm, hzc):
    m1 = dm[Lr[:, 0]]; m2 = dm[Br[:, 0]]
    if m1.sum() == 0 or m2.sum() == 0: return float('nan')
    cell = np.r_[Lr[m1, 1], Br[m2, 1]]; e = np.r_[Lr[m1, hzc], Br[m2, hzc]]
    o = np.lexsort((rng.random(len(cell)), cell)); cell, e = cell[o], e[o]
    nLc = np.bincount(Lr[m1, 1], minlength=cell.max() + 1); start = np.r_[0, np.cumsum(np.bincount(cell, minlength=cell.max() + 1))[:-1]]
    lab = (np.arange(len(cell)) - start[cell]) < nLc[cell]
    NC = cell.max() + 1
    def P(mask, k):
        nn = np.bincount(cell[mask], minlength=NC); tt = np.bincount(cell[mask], weights=e[mask] >= k, minlength=NC); return nn, tt
    nl, _ = P(lab, 0); nb, _ = P(~lab, 0); ok = (nl > 0) & (nb > 0)
    def std(k):
        _, tl = P(lab, k); _, tb = P(~lab, k)
        return (tl[ok].sum() / nl[ok].sum(), (nl[ok] * tb[ok] / nb[ok]).sum() / nl[ok].sum())
    (l2, b2), (l1, b1) = std(-2), std(1)
    return 100 * ((l2 - l1) - (b2 - b1))


# ---------------------------------------------------------------- Part 2: trade re-sim
def resim(R, h, l, c, di, side, entry, stop, target, m):
    """One trade on 1m RTH bars from entry bar m (index from 09:30). Entry bar: stop counts if the bar closes beyond it, target
    if the close is beyond it (the fill was inside the bar; the order of the rest of the bar is unknown); later bars: stop first.
    Flat at the 15:55 bar close (index 385)."""
    i = di
    cl = c[i, m]
    if side * (stop - cl) >= 0: return stop, 'stop'
    if side * (cl - target) >= 0: return target, 'target'
    for j in range(m + 1, EOD + 1):
        if (l[i, j] <= stop) if side > 0 else (h[i, j] >= stop): return stop, 'stop'
        if (h[i, j] >= target) if side > 0 else (l[i, j] <= target): return target, 'target'
    return c[i, EOD], 'close'


def part2(sym, tr, res, cost):
    dates = res['dates']; di = pd.Series(np.arange(len(dates)), index=dates)
    h, l, c, A = res['h'], res['l'], res['c'], res['A']
    rows = []
    for r in tr.itertuples():
        if r.date not in di.index: continue
        i = int(di[r.date]); m = int(r.time[:2]) * 60 + int(r.time[3:]) - 570
        if not (0 <= m <= EOD): continue
        side = 1 if r.side == 'LONG' else -1
        ex, why = resim(None, h, l, c, i, side, r.entry, r.stop, r.target, m)
        out = dict(date=r.date, csv_exit=r.exit, csv_reason=r.reason, base_exit=ex, base_reason=why)
        lev = res['TL'].get(r.Index, np.nan); out['qual'] = np.isfinite(lev)
        risk0 = abs(r.entry - r.stop)
        def R_of(exit_px, stop_px):
            rk = abs(r.entry - stop_px); return (side * (exit_px - r.entry) - cost) / rk
        out['S1'] = R_of(ex, r.stop)
        for x in (3, 5, 8):
            st = r.stop - side * (x - 1) * TICK; e2, _ = resim(None, h, l, c, i, side, r.entry, st, r.target, m); out[f'S{x}'] = R_of(e2, st)
        for x in (2, 4):
            if np.isfinite(lev):
                tg = lev - side * x * TICK
                if side * (tg - r.entry) <= 0: tg = r.target
                e2, _ = resim(None, h, l, c, i, side, r.entry, r.stop, tg, m); out[f'T{x}'] = R_of(e2, r.stop)
            else: out[f'T{x}'] = out['S1']
        # wick touch profile within the trade's life ignoring the target (base exit time = end; here: to 15:55)
        wick = r.stop + side * TICK
        far = (l[i, m:EOD + 1].min() if side > 0 else h[i, m:EOD + 1].max())
        out['wick_past'] = np.clip(np.floor(side * (wick - far) / TICK + 1e-9), -CLIP, CLIP)
        rows.append(out)
    return pd.DataFrame(rows)


def main():
    L = [__doc__.strip().splitlines()[0], 'Pre-registration: research/preregistered/2026-11-10_level_front_run.md. pp = percentage points; CI = 95 % day-block bootstrap.', '']
    TR = {}
    cols = ['date', 'id', 'side', 'time', 'entry', 'stop', 'target', 'qty', 'exit', 'pts', 'usd', 'reason']
    TR['NQ'] = pd.read_csv(f'{OUT}/flags_abkcfg_trades.csv', header=None, names=cols)
    TR['ES'] = pd.read_csv(f'{OUT}/flags_abkcfg_trades_ES.csv', header=None, names=cols)
    res = {}
    for sym in ('NQ', 'ES'):
        t0 = time.time(); res[sym] = run(sym, TR[sym]); print(f'{sym} built {time.time() - t0:.0f}s', {k: len(res[sym][k]) for k in ('LQ', 'SE', 'SH', 'BL')}, flush=True)
    PASS1 = []
    L.append('PART 1 — touch profile: P(price trades at level + k ticks), negative k = in front of the level (standardised blank)')
    L.append(f'  k ticks: {" ".join(f"{k:>6d}" for k in OFF)}')
    for sym in ('NQ', 'ES'):
        r = res[sym]; n = r['n']; W = boot_w(n, B=300)
        pers = ['2010-19', '2020-26', '2025-26'] if sym == 'NQ' else ['all', '2010-19', '2020-26', '2025-26']
        for p in pers:
            lo, hi = PER[p]; dm = (r['S']['dates'] >= lo) & (r['S']['dates'] < hi)
            for hzc, hn in ((2, '60m'), (3, 'close')):
                pl, pb, did, clo, chi, nl = profile(r['LQ'], r['BL'], n, dm, hzc, W)
                L.append(f'{sym} {p:8s} {hn:5s} liq   {" ".join(f"{100 * pl[k]:6.1f}" for k in OFF)}  n={nl}')
                L.append(f'{sym} {p:8s} {hn:5s} blank {" ".join(f"{100 * pb[k]:6.1f}" for k in OFF)}')
                L.append(f'{sym} {p:8s} {hn:5s} DiD [P(-2)-P(+1)] liq − blank = {did:+.2f} pp  CI [{clo:+.2f}, {chi:+.2f}]')
                if hzc == 2 and (sym == 'NQ' or p == 'all'): PASS1.append((sym, p, did >= 1.5 and clo > 0))
                if hzc == 2:
                    ps, _, dids, slo, shi, _ = profile(r['SE'], r['BL'], n, dm, hzc, W)
                    L.append(f'{sym} {p:8s} {hn:5s} SESS (PDH/PDL/ONH/ONL) DiD {dids:+.2f} pp CI [{slo:+.2f}, {shi:+.2f}]')
                    _, _, didh, _, _, _ = profile(r['SH'], r['BL'], n, dm, hzc, W[:2])
                    L.append(f'{sym} {p:8s} {hn:5s} controls: shifted +0.2 ATR DiD {didh:+.2f} pp · shuffled labels DiD {shuffled(r["LQ"], r["BL"], dm, hzc):+.2f} pp (≈ 0 expected)')
            L.append('')
    L.append('PART 1 verdict (DiD ≥ 1.5 pp, CI > 0, 60m): ' + ' '.join(f'{s}/{p}:{"ok" if ok else "no"}' for s, p, ok in PASS1) + f'  → {"PASS" if all(ok for *_, ok in PASS1) else "FAIL"}')
    L.append('')
    # Part 2
    L.append('PART 2 — arm F trades re-simulated (R net of $5/contract; $/yr at $130 risk)')
    P2 = {}
    for sym, cost in (('NQ', 0.25), ('ES', 0.10)):
        D = part2(sym, TR[sym], res[sym], cost); P2[sym] = D
        match = (np.abs(D.base_exit - D.csv_exit) < 1e-6).mean()
        L.append(f'{sym}: {len(D)} trades re-simulated, base exit = CSV exit on {100 * match:.1f} % (reason match {100 * (D.base_reason == D.csv_reason.replace({"eod": "close"})).mean():.1f} %); target-qualifying trades {int(D.qual.sum())} ({100 * D.qual.mean():.1f} %)')
    L.append(f'{"sym":3s} {"period":8s} {"var":4s} {"n":>5s} {"R/trade":>8s} {"base":>7s} {"diff":>7s} {"t":>6s} {"R/yr":>7s} {"$/yr":>8s}  (T rows: qualifying trades only shown in brackets)')
    PASS2 = {v: [] for v in ('T2', 'T4', 'S3', 'S5', 'S8')}
    for sym in ('NQ', 'ES'):
        D = P2[sym]; pers = ['2010-19', '2020-26', '2025-26'] if sym == 'NQ' else ['all', '2010-19', '2020-26', '2025-26']
        for p in pers:
            lo, hi = PER[p]; X = D[(D.date >= lo) & (D.date < hi)]
            yrs = max(len(set(X.date)) / 252 * (252 / max(1, len(set(X.date)))) * (len(set(X.date // 10000))), 1e-9)
            yrs = (pd.to_datetime(str(X.date.max())) - pd.to_datetime(str(X.date.min()))).days / 365.25 if len(X) else 1
            for v in ('S1', 'T2', 'T4', 'S3', 'S5', 'S8'):
                d = X[v] - X['S1']; t = d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if d.std() > 0 else 0.0
                q = X[X.qual]; dq = q[v] - q['S1'] if v.startswith('T') else None
                extra = f'  [qual n={len(q)} {q[v].mean():+.3f} vs {q["S1"].mean():+.3f}]' if v.startswith('T') else ''
                L.append(f'{sym:3s} {p:8s} {v:4s} {len(X):5d} {X[v].mean():+8.3f} {X["S1"].mean():+7.3f} {d.mean():+7.3f} {t:+6.2f} {X[v].sum() / yrs:+7.1f} {130 * X[v].sum() / yrs:+8.0f}{extra}')
                if v != 'S1':
                    if sym == 'NQ' and p == '2010-19': PASS2[v].append(d.mean() > 0 and t >= 3)
                    elif sym == 'NQ' or p == 'all': PASS2[v].append(d.mean() >= 0)
        # wick touch profile
        L.append(f'{sym} wick profile (share of trades where price later trades k ticks past the wick, to 15:55): ' +
                 ' '.join(f'k={k}:{100 * (D.wick_past >= k).mean():.1f}%' for k in (-2, -1, 0, 1, 2, 4, 8)))
        L.append('')
    for v, oks in PASS2.items():
        L.append(f'PART 2 {v}: ' + ' '.join('ok' if o else 'no' for o in oks) + f'  → {"PASS" if oks and all(oks) else "FAIL"}  (NQ 2010-19 t≥3 · NQ 2020-26 · NQ 2025-26 · ES)')
    open(f'{OUT}/level_front_run.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
