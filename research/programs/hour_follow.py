#!/usr/bin/env python3
"""hour_follow.py — research/preregistered/2026-11-09_hour_follow.md. Read-only.
T1 straight + busy window → follow at market (cadence hour / quarter), walk-forward, controls (unfiltered, random direction,
other-day twin), ES check, cost stress. T2 the T1 walk-forward signals entered with a resting limit (retrace f × move, fill only
through by a tick). T3 ES-leads-NQ on busy minutes (IC + walk-forward trades)."""
import sys, numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from bias_features import load, ROOT
TICK = 0.25
OUT = f'{ROOT}/research/programs/out'
rng = np.random.default_rng(20261109)

# ---------------------------------------------------------------- T1 / T2 simulation (one decision minute, all days)
@njit(cache=True)
def sim(o, h, l, c, k, L, H, side, stop_px, f_ret, win, start):
    """per day: market entry at o[k] (f_ret < 0) or limit at c[k-1] - side*f_ret*|move| working win bars. Stop stop_px (from the
    fill bar on; stop + exit in one bar → stop; a bar opening through the stop fills at its open). Exit at o[k+H] (index clipped
    to 385 = 15:55). Returns entry, exit, filled (0/1)."""
    n = o.shape[0]; ent = np.full(n, np.nan); ex = np.full(n, np.nan); fil = np.zeros(n)
    e = min(k + H, 385)
    for d in range(n):
        s = side[d]; sp = stop_px[d]
        if s == 0 or np.isnan(sp):
            continue
        if f_ret < 0:
            px = o[d, k]; j0 = k
            if (s > 0 and px <= sp) or (s < 0 and px >= sp):
                continue
        else:
            mv = abs(c[d, k - 1] - start[d])
            lim = c[d, k - 1] - s * f_ret * mv
            if (s > 0 and lim <= sp + TICK) or (s < 0 and lim >= sp - TICK):
                continue
            j0 = -1
            for j in range(k, min(k + win, e)):
                if (s > 0 and l[d, j] <= lim - TICK) or (s < 0 and h[d, j] >= lim + TICK):
                    j0 = j; break
            if j0 < 0:
                continue
            px = lim
            # stop in the fill bar → stopped (conservative)
            if (s > 0 and l[d, j0] <= sp) or (s < 0 and h[d, j0] >= sp):
                ent[d] = px; ex[d] = sp; fil[d] = 1; continue
            j0 += 1
        out = np.nan
        for j in range(j0, e):
            if s > 0 and l[d, j] <= sp:
                out = min(sp, o[d, j]); break
            if s < 0 and h[d, j] >= sp:
                out = max(sp, o[d, j]); break
        if np.isnan(out):
            out = o[d, e]
        ent[d] = px; ex[d] = out; fil[d] = 1
    return ent, ex, fil

def decisions(cad):
    if cad == 'hour':
        return [(30 + 60 * i, 60) for i in range(6)]                       # 10:00 … 15:00, hold to the next hour (15:00 → 15:55)
    return [(k, 15) for k in range(30, 361, 15)]                           # 10:00 … 15:30 every 15 min, hold 15

def precompute(S, L, k, H):
    M = S['M']; o, h, l, c, v = M['o'], M['h'], M['l'], M['c'], M['v']
    a, b = k - L, k                                                         # window bars a … b-1, move from c[a-1]
    # window start price: the previous bar's close, or the 09:30 open when the window starts at 09:30 (index a-1 = -1 would be
    # today's 15:59 close — look-ahead)
    start = o[:, 0] if a == 0 else c[:, a - 1]
    move = c[:, b - 1] - start
    path = np.abs(np.diff(np.column_stack([start, c[:, a:b]]), axis=1)).sum(1)
    eff = np.abs(move) / np.maximum(path, TICK)
    wv = v[:, a:b].sum(1)
    busy = wv / pd.Series(wv).rolling(20).mean().shift(1).values
    a0 = max(a - 1, 0)
    lo = l[:, a0:b].min(1) - TICK; hi = h[:, a0:b].max(1) + TICK
    D = dict(move=move, eff=eff, busy=busy, mvatr=np.abs(move) / S['atr'], k=k, H=H, L=L)
    for nm, sd, sp in (('L', 1, lo), ('S', -1, hi)):
        side = np.full(len(move), sd, dtype=np.int64)
        ent, ex, fil = sim(o, h, l, c, k, L, H, side, sp, -1.0, 0, start)
        D[f'pts_{nm}'] = sd * (ex - ent); D[f'risk_{nm}'] = np.abs(ent - sp)
        for f in (0.25, 0.5):
            e2, x2, f2 = sim(o, h, l, c, k, L, H, side, sp, f, 30 if H == 60 else 7, start)
            D[f'lpts_{nm}_{f}'] = np.where(f2 > 0, sd * (x2 - e2), np.nan); D[f'lrisk_{nm}_{f}'] = np.abs(e2 - sp)
    return D

def table(S, cads):
    rows = []
    for cad in cads:
        for L in ((15, 30) if cad == 'hour' else (15,)):
            for k, H in decisions(cad):
                D = precompute(S, L, k, H)
                X = pd.DataFrame({kk: vv for kk, vv in D.items() if np.ndim(vv)})
                X['day'] = np.arange(len(X)); X['date'] = S['dates']; X['year'] = X.date // 10000
                X['k'] = k; X['L'] = L; X['cad'] = cad
                rows.append(X)
    T = pd.concat(rows, ignore_index=True)
    T['dir'] = np.sign(T.move).astype(int)
    T = T[(T.dir != 0) & T.mvatr.notna()]
    T['pts'] = np.where(T.dir > 0, T.pts_L, T.pts_S); T['risk'] = np.where(T.dir > 0, T.risk_L, T.risk_S)
    T = T[T.pts.notna() & (T.risk >= 1.0)]
    return T

CELLS = [(cad, L, e, v, m) for cad in ('hour', 'quarter') for L in ((15, 30) if cad == 'hour' else (15,))
         for e in (0.35, 0.5, 0.65) for v in (0.0, 1.25, 1.75) for m in (0.05, 0.10)]

def pick(T, cell, cost):
    cad, L, e, v, m = cell
    X = T[(T.cad == cad) & (T.L == L) & (T.eff >= e) & (T.mvatr >= m)]
    if v > 0:
        X = X[X.busy >= v]
    X = X.sort_values(['day', 'k'])
    if cad == 'hour':
        X = X.groupby('day').head(4)
    X = X.copy(); X['R'] = (X.pts - cost) / X.risk; X['net'] = X.pts - cost
    return X

def walk_forward(T, cost, years=range(2014, 2027)):
    chosen, out = {}, []
    for y in years:
        best, bc = 0.0, None
        for cell in CELLS:
            X = pick(T, cell, cost); P = X[(X.year >= y - 4) & (X.year < y)]
            if len(P) >= 60 and P.R.mean() > best:
                best, bc = P.R.mean(), cell
        chosen[y] = bc
        if bc is not None:
            X = pick(T, bc, cost); X = X[X.year == y].copy(); X['cell'] = str(bc); out.append(X)
    return chosen, (pd.concat(out) if out else pd.DataFrame())

def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 else np.nan

def per(W, col='R'):
    a = W[(W.year >= 2014) & (W.year <= 2019)][col]; b = W[W.year >= 2020][col]
    return len(W), W[col].mean(), tstat(W[col]), a.mean(), b.mean()

def main():
    P = print
    NQ = load('NQ'); ES = load('ES')
    P(f'NQ sessions {len(NQ["dates"])} ({NQ["dates"][0]} → {NQ["dates"][-1]}), ES {len(ES["dates"])}')
    T = table(NQ, ('hour', 'quarter')); TE = table(ES, ('hour', 'quarter'))

    # ---------------- in-sample map (descriptive)
    P('\n[T1 map] every cell, cost 1.5 pts: n, trades/yr, R/trade 2010-13 | 2014-19 | 2020-26')
    for cell in CELLS:
        X = pick(T, cell, 1.5); yrs = X.year.nunique()
        r = [X[(X.year >= a) & (X.year <= b)].R.mean() for a, b in ((2010, 2013), (2014, 2019), (2020, 2026))]
        P(f'  {str(cell):34s} n={len(X):6d} {len(X)/max(yrs,1):6.1f}/yr  ' + '  '.join(f'{x:+.3f}' for x in r))

    # ---------------- walk-forward
    for cost in (1.5, 3.0):
        chosen, W = walk_forward(T, cost)
        P(f'\n[T1 walk-forward, cost {cost}] chosen cell per year:')
        for y, cc in chosen.items():
            sub = W[W.year == y] if len(W) else W
            P(f'  {y} {str(cc):34s} n={len(sub):4d} R={sub.R.mean() if len(sub) else float("nan"):+.3f} net pts={sub.net.sum() if len(sub) else 0:+.0f}')
        if len(W) == 0:
            P('  no trades'); continue
        n, mR, t, a, b = per(W)
        P(f'  POOLED n={n} ({n/13:.0f}/yr) R/trade {mR:+.3f} t={t:.2f} | 2014-19 {a:+.3f} | 2020-26 {b:+.3f} | net pts/trade {W.net.mean():+.2f}')
        if cost == 1.5:
            W15, chosen15 = W, chosen
    W = W15
    # controls
    unf = []
    for y, cc in chosen15.items():
        if cc is None:
            continue
        cad, L, e, v, m = cc
        X = pick(T, (cad, L, 0.0, 0.0, m), 1.5); unf.append(X[X.year == y])
    U = pd.concat(unf)
    P(f'\n[T1 controls, cost 1.5] walk-forward R {W.R.mean():+.3f}')
    P(f'  (a) unfiltered follow (same cadence/L/m, no eff/busy): n={len(U)} R {U.R.mean():+.3f}  → diff {W.R.mean()-U.R.mean():+.3f}')
    ptsL = np.where(True, W.pts_L.values, 0); ptsS = W.pts_S.values; rL = W.risk_L.values; rS = W.risk_S.values
    okb = (rL >= 1) & (rS >= 1) & ~np.isnan(ptsL) & ~np.isnan(ptsS)
    draws = []
    for _ in range(1000):
        sd = rng.integers(0, 2, okb.sum())
        draws.append(np.where(sd == 1, (ptsL[okb] - 1.5) / rL[okb], (ptsS[okb] - 1.5) / rS[okb]).mean())
    draws = np.array(draws); real = W.R.values[okb].mean()
    P(f'  (b) random direction: real {real:+.3f} vs draws mean {draws.mean():+.3f}, beats {np.mean(real > draws)*100:.1f} % of 1,000')
    tw = []
    for _ in range(20):
        Rt = []
        for y, G in W.groupby('year'):
            for (cell, k), g in G.groupby(['cell', 'k']):
                pool = T[(T.k == k) & (T.L == g.L.iloc[0]) & (T.cad == g.cad.iloc[0]) & (T.year == y)]
                if len(pool) < 5:
                    continue
                for _, r in g.iterrows():
                    q = pool[pool.day != r.day].sample(1, random_state=rng.integers(1 << 31)).iloc[0]
                    pt, rk = (q.pts_L, q.risk_L) if r.dir > 0 else (q.pts_S, q.risk_S)
                    if rk >= 1 and not np.isnan(pt):
                        Rt.append((pt - 1.5) / rk)
        tw.append(np.mean(Rt))
    P(f'  (c) other-day twin (same minute + side, random other session, 20 draws): {np.mean(tw):+.3f} (draw sd {np.std(tw):.3f})')
    mc = W.cell.value_counts().index[0]
    cell = eval(mc); XE = pick(TE, cell, 0.5); XE = XE[XE.year >= 2014]
    XE2 = pick(TE, cell, 1.0); XE2 = XE2[XE2.year >= 2014]
    P(f'  ES check, most-chosen cell {mc}: n={len(XE)} R {XE.R.mean():+.3f} (t {tstat(XE.R):.2f}) at 0.5 pt; {XE2.R.mean():+.3f} at 1.0')
    P('  by hour of entry (walk-forward trades): ' + ', '.join(f'{9 + (30 + k) // 60}:{(30 + k) % 60:02d} {g.R.mean():+.3f} ({len(g)})'
                                                           for k, g in W.groupby('k')))
    P('  by year: ' + ', '.join(f'{y} {g.R.mean():+.2f}' for y, g in W.groupby('year')))
    W.to_csv(f'{OUT}/hour_follow_t1_trades.csv', index=False)

    # ---------------- T2 limit entries on the T1 walk-forward signals
    P('\n[T2] limit entries on the T1 walk-forward signals (missed = 0); market entry at 1.5 / 3.0, limit fills at 1.0 / 2.0')
    mk = W.pts.values
    for f in (0.25, 0.5):
        lp = np.where(W.dir > 0, W[f'lpts_L_{f}'], W[f'lpts_S_{f}'])
        fill = ~np.isnan(lp)
        for cm, cl in ((1.5, 1.0), (3.0, 2.0)):
            m_net = mk - cm; l_net = np.where(fill, lp - cl, 0.0); dif = l_net - m_net
            a = (W.year <= 2019).values; b = ~a
            P(f'  f={f} cost {cm}/{cl}: fill {fill.mean()*100:.0f} %  pts/signal market {m_net.mean():+.2f} limit {l_net.mean():+.2f}'
              f'  diff {dif.mean():+.2f} (t {tstat(dif):.2f}) | 2014-19 {dif[a].mean():+.2f} | 2020-26 {dif[b].mean():+.2f}'
              f' | market net on MISSED signals {m_net[~fill].mean():+.2f} | limit net/fill {(lp[fill]-cl).mean():+.2f}')

    # ---------------- T3 ES leads NQ
    P('\n[T3] ES leads NQ on busy minutes')
    t3(NQ, ES, P)

def t3(NQ, ES, P):
    common = np.intersect1d(NQ['dates'], ES['dates'])
    iN = np.searchsorted(NQ['dates'], common); iE = np.searchsorted(ES['dates'], common)
    N, E = NQ['M'], ES['M']; aN = NQ['atr'][iN]; aE = ES['atr'][iE]
    vN = N['v'][iN]; vE = E['v'][iE]
    mvN = pd.DataFrame(vN).rolling(20).mean().shift(1).values; mvE = pd.DataFrame(vE).rolling(20).mean().shift(1).values
    yr = common // 10000
    cN, oN = N['c'][iN], N['o'][iN]; cE = E['c'][iE]
    recs = []
    for k in range(15, 381):                                                # 09:45 … 15:50
        bN = vN[:, k - 1] / mvN[:, k - 1]; bE = vE[:, k - 1] / mvE[:, k - 1]
        for j in (1, 2, 3):
            lead = (cE[:, k - 1] - cE[:, k - 1 - j]) / aE - (cN[:, k - 1] - cN[:, k - 1 - j]) / aN
            for hh in (1, 3, 5):
                if k + hh - 1 > 389:
                    continue
                fwd = cN[:, k + hh - 1] - oN[:, k]
                for v in (1.5, 2.0):
                    ok = (bN >= v) & (bE >= v) & ~np.isnan(lead) & ~np.isnan(aN)
                    if ok.any():
                        recs.append(pd.DataFrame(dict(day=np.nonzero(ok)[0], year=yr[ok], k=k, j=j, h=hh, v=v, lead=lead[ok], fwd=fwd[ok])))
    R = pd.concat(recs, ignore_index=True)
    P(f'  busy-minute rows: {len(R):,}')
    P('  IC (Spearman lead vs NQ fwd) by cell, mean over years [t over years] 2014-19 | 2020-26:')
    for (j, hh, v), g in R.groupby(['j', 'h', 'v']):
        ics = g.groupby('year').apply(lambda z: z.lead.rank().corr(z.fwd.rank()) if len(z) > 30 else np.nan).dropna()
        a = ics[(ics.index >= 2014) & (ics.index <= 2019)]; b = ics[ics.index >= 2020]
        P(f'    j={j} h={hh} v={v}: {a.mean():+.4f} [{tstat(a):+.2f}] | {b.mean():+.4f} [{tstat(b):+.2f}]  n={len(g):,}')

    def trades(g, thr, cost=1.5):
        X = g[np.abs(g.lead) >= thr].sort_values(['day', 'k'])
        keep, last_day, last_exit, hour_n = [], -1, -1, {}
        for r in X.itertuples():
            if r.day != last_day:
                last_day, last_exit, hour_n = r.day, -1, {}
            hr = (r.k + 30) // 60
            if r.k < last_exit or hour_n.get(hr, 0) >= 4:
                continue
            keep.append(r.Index); last_exit = r.k + r.h; hour_n[hr] = hour_n.get(hr, 0) + 1
        X = X.loc[keep].copy(); X['net'] = np.sign(X.lead) * X.fwd - cost
        return X
    out, chosen = [], {}
    cells = list(R.groupby(['j', 'h', 'v']).groups.keys())
    G = {c: R[(R.j == c[0]) & (R.h == c[1]) & (R.v == c[2])] for c in cells}
    for y in range(2014, 2027):
        best, bc, bthr = 0.0, None, None
        for c in cells:
            g = G[c]; tr = g[(g.year >= y - 4) & (g.year < y)]
            if len(tr) < 200:
                continue
            thr = np.quantile(np.abs(tr.lead), 0.9); X = trades(tr, thr)
            if len(X) >= 60 and X.net.mean() > best:
                best, bc, bthr = X.net.mean(), c, thr
        chosen[y] = bc
        if bc is not None:
            g = G[bc]; X = trades(g[g.year == y], bthr); X['cell'] = str(bc); out.append(X)
    for y, c in chosen.items():
        P(f'  {y} chosen {c}')
    if not out:
        P('  T3 walk-forward: no cell positive in any training window → no trades. T3 FAIL'); return
    W = pd.concat(out)
    a = W[W.year <= 2019].net; b = W[W.year >= 2020].net
    P(f'  T3 walk-forward trades n={len(W)} net pts/trade {W.net.mean():+.2f} (t {tstat(W.net):.2f}) | 2014-19 {a.mean():+.2f} ({len(a)})'
      f' | 2020-26 {b.mean():+.2f} ({len(b)}) | gross {(W.net + 1.5).mean():+.2f}')

if __name__ == '__main__':
    main()
