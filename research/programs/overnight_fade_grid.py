#!/usr/bin/env python3
"""overnight_fade_grid.py — research/preregistered/2026-11-08_overnight_fade_grid_es.md. Read-only.
ES (decides) / NQ (confirms) overnight fade grid: 7 signals × 2 targets × 3 stops × 4 windows = 168 cells per market, 1-minute bars,
real per-market cost, discovery 2010-07..2019-12 → confirmation 2020-01..2026-11, other-day same-clock twins for the top cells."""
import math, sys, numpy as np, pandas as pd
from numba import njit
ROOT = '/home/theone/Desktop/rithmic_engine'
COST = {'ES': (0.10, 0.25), 'NQ': (0.25, 0.25)}          # (round-trip commission pts, extra on a stop exit)
PV = {'ES': 50.0, 'NQ': 20.0}
WIN = {'ASIA 20-23': (120, 300), 'LDN 03-06': (540, 720), 'ASIA 18-02': (0, 480), 'LDN 02-0930': (480, 930)}
SIG = [('vwap', 1.0), ('vwap', 1.5), ('vwap', 2.0), ('vwap', 2.5), ('stretch', 0.15), ('stretch', 0.25), ('stretch', 0.35)]
TGT = [1.0, 0.5]; STP = [1.0, 2.0, 0.0]

def load(sym):
    A = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    A = A[A.t >= 1277928000].reset_index(drop=True)
    m = (A.t.values % 86400) // 60; tm = (m - 1080) % 1440                       # minutes since 18:00 ET
    sess = (A.t.values + 6 * 3600) // 86400                                      # session day (18:00 → next calendar day)
    tp = (A.h.values + A.l.values + A.c.values) / 3.0; v = A.v.values.astype(float)
    df = pd.DataFrame({'s': sess, 'pv': tp * v, 'v': v, 'p2v': tp * tp * v})
    g = df.groupby('s'); cpv = g.pv.cumsum().values; cv = g.v.cumsum().values; cp2 = g.p2v.cumsum().values
    vw = np.where(cv > 0, cpv / np.maximum(cv, 1e-9), np.nan); var = np.where(cv > 0, cp2 / np.maximum(cv, 1e-9) - vw * vw, np.nan)
    sd = np.sqrt(np.maximum(var, 0))
    first = np.r_[True, sess[1:] != sess[:-1]]
    vwp = np.r_[np.nan, vw[:-1]]; sdp = np.r_[np.nan, sd[:-1]]; vwp[first] = np.nan; sdp[first] = np.nan      # previous minute, same session
    rth = (tm >= 930) & (tm < 1320)
    R = pd.DataFrame({'s': sess[rth], 'h': A.h.values[rth], 'l': A.l.values[rth]}).groupby('s').agg(h=('h', 'max'), l=('l', 'min'))
    rng = (R.h - R.l); atr = rng.shift(1).rolling(14, min_periods=10).mean()       # prior 14 RTH sessions, known before the night
    atr_bar = pd.Series(sess).map(atr).values
    starts = np.flatnonzero(first); ends = np.r_[starts[1:], len(sess)]
    day = pd.to_datetime((sess - 1) * 86400 + 86400, unit='s').strftime('%Y%m%d').astype(int).values   # session's calendar day (the 18:00 → day)
    return dict(o=A.o.values, h=A.h.values, l=A.l.values, c=A.c.values, tm=tm.astype(np.int64), vwp=vwp, sdp=sdp, atr=atr_bar.astype(float),
                starts=starts, ends=ends, sess=sess, day=day)

@njit(cache=True)
def sim(o, h, l, c, tm, vwp, sdp, atr, starts, ends, sigtype, k, tfrac, smult, w0, w1, flat, cost, slip, out):
    n = 0
    for si in range(len(starts)):
        a = starts[si]; b = ends[si]; trades = 0; i = a
        anchor = np.nan
        while i < b and trades < 2:
            t = tm[i]
            if t < w0: i += 1; continue
            if t >= w1: break
            if sigtype == 1 and np.isnan(anchor): anchor = o[i]
            A = atr[i]
            if not (A > 0): i += 1; continue
            if sigtype == 0:
                if not (sdp[i] > 0): i += 1; continue
                lo = vwp[i] - k * sdp[i]; hi = vwp[i] + k * sdp[i]; mean = vwp[i]
            else:
                lo = anchor - k * A; hi = anchor + k * A; mean = anchor
            dl = l[i] <= lo; ds = h[i] >= hi
            if dl == ds: i += 1; continue
            d = 1 if dl else -1
            e = (lo if o[i] > lo else o[i]) if d == 1 else (hi if o[i] < hi else o[i])
            dist = abs(mean - e)
            if dist < 0.5: i += 1; continue
            tg = e + d * tfrac * dist
            st = e - d * smult * dist if smult > 0 else np.nan
            kind = 0; x = np.nan; j = i
            if smult > 0 and ((d == 1 and l[i] <= st) or (d == -1 and h[i] >= st)): kind = 1; x = st
            else:
                j = i + 1
                while j < b:
                    if tm[j] >= flat: kind = 3; x = o[j]; break
                    if smult > 0 and ((d == 1 and l[j] <= st) or (d == -1 and h[j] >= st)): kind = 1; x = st; break
                    if (d == 1 and h[j] >= tg + 0.25) or (d == -1 and l[j] <= tg - 0.25): kind = 2; x = tg; break
                    j += 1
                if kind == 0: kind = 3; x = c[b - 1]; j = b - 1
            pts = d * (x - e) - cost - (slip if kind == 1 else 0.0)
            out[n, 0] = si; out[n, 1] = t; out[n, 2] = d; out[n, 3] = e; out[n, 4] = x; out[n, 5] = pts; out[n, 6] = kind
            out[n, 7] = dist; out[n, 8] = A; out[n, 9] = (smult * dist if smult > 0 else dist)
            n += 1; trades += 1; i = j + 1
    return n

def run_cell(D, sym, sg, tf, sm, wn):
    w0, w1 = WIN[wn]; flat = min(w1 + 60, 925); cost, slip = COST[sym]
    out = np.zeros((len(D['starts']) * 2 + 10, 10))
    n = sim(D['o'], D['h'], D['l'], D['c'], D['tm'], D['vwp'], D['sdp'], D['atr'], D['starts'], D['ends'],
            0 if sg[0] == 'vwap' else 1, sg[1], tf, sm, w0, w1, flat, cost, slip, out)
    T = pd.DataFrame(out[:n], columns=['si', 'tm', 'dir', 'entry', 'exit', 'pts', 'kind', 'dist', 'atr', 'risk'])
    T['day'] = D['day'][D['starts'][T.si.astype(int)]]; return T

def tstat(x): return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
rows = []; TR = {}
for sym in ('ES', 'NQ'):
    D = load(sym); print(f'{sym}: {len(D["starts"])} sessions loaded', flush=True)
    for wn in WIN:
        for sg in SIG:
            for tf in TGT:
                for sm in STP:
                    T = run_cell(D, sym, sg, tf, sm, wn); key = (sym, wn, sg, tf, sm); TR[key] = T
                    dis = T[T.day <= 20191231]; con = T[T.day >= 20200101]
                    two = lambda X: (X.pts - COST[sym][0] - 0.25 * (X.kind == 1)).mean()   # 2x cost
                    rows.append(dict(sym=sym, win=wn, sig=f'{sg[0]} {sg[1]}', tgt='mean' if tf == 1 else 'half', stop={1.0: '1x', 2.0: '2x', 0.0: 'time'}[sm],
                                     n_dis=len(dis), dis=dis.pts.mean(), n_con=len(con), con=con.pts.mean(), t_con=tstat(con.pts), con2x=two(con),
                                     win_con=100 * (con.pts > 0).mean() if len(con) else np.nan, R_con=(con.pts / con.risk).mean() if len(con) else np.nan,
                                     usd_yr_con=PV[sym] * con.pts.sum() / 6.85 if len(con) else 0))
G = pd.DataFrame(rows); G.to_csv(f'{ROOT}/research/programs/out/overnight_fade_grid.csv', index=False)
pd.set_option('display.width', 260); pd.set_option('display.max_columns', 30)
for sym in ('ES', 'NQ'):
    X = G[G.sym == sym]; v = X.dropna(subset=['dis', 'con'])
    print(f'\n######## {sym}: {len(X)} cells — confirmation > 0 in {100*(v.con > 0).mean():.0f}% of cells; rank corr discovery→confirmation {v.dis.rank().corr(v.con.rank()):+.2f}')
    for wn in WIN:
        w = v[v.win == wn]; print(f'   {wn:12s} cells {len(w):3d}: discovery mean {w.dis.mean():+.3f} pts, confirmation mean {w.con.mean():+.3f} pts, conf>0 {100*(w.con>0).mean():.0f}%')
E = G[(G.sym == 'ES') & (G.n_dis >= 150)].sort_values('dis', ascending=False)
print('\nES top-10 by DISCOVERY (2010-19) → judged on CONFIRMATION (2020-26), pts per trade after cost; NQ same cell for confirmation')
print(E.head(10)[['win', 'sig', 'tgt', 'stop', 'n_dis', 'dis', 'n_con', 'con', 't_con', 'con2x', 'win_con', 'R_con', 'usd_yr_con']].round(3).to_string(index=False))
# twins for the top-10 ES cells (confirmation only)
D = load('ES'); rng = np.random.default_rng(20261108)
sess_by_month = {}
for si, st in enumerate(D['starts']):
    sess_by_month.setdefault(D['day'][st] // 100, []).append(si)
def twin_r(T):
    out = []
    o, h, l, tm = D['o'], D['h'], D['l'], D['tm']
    for r in T.itertuples():
        pool = [s for s in sess_by_month.get(int(r.day) // 100, []) if s != int(r.si)]
        if not pool: continue
        vals = []
        for s in rng.choice(pool, size=min(5, len(pool)), replace=False):
            a, b = D['starts'][s], D['ends'][s]; idx = np.flatnonzero(tm[a:b] == int(r.tm))
            if not len(idx) or not (D['atr'][a] > 0): continue
            i = a + idx[0]; scale = D['atr'][a] / r.atr; d = int(r.dir); e = o[i]
            tgt_d = abs((r.exit if r.kind == 2 else np.nan) - r.entry) if r.kind == 2 else None
            dist = r.dist * scale; tg = e + d * dist * (1.0 if KEYTF == 1 else 0.5); st = e - d * KEYSM * dist if KEYSM > 0 else np.nan
            x = None; j = i + 1; kind = 3
            while j < b:
                if tm[j] >= FLAT: x = o[j]; break
                if KEYSM > 0 and ((d == 1 and l[j] <= st) or (d == -1 and h[j] >= st)): x = st; kind = 1; break
                if (d == 1 and h[j] >= tg + 0.25) or (d == -1 and l[j] <= tg - 0.25): x = tg; kind = 2; break
                j += 1
            if x is None: x = D['c'][b - 1]
            risk = (KEYSM * dist if KEYSM > 0 else dist)
            vals.append((d * (x - e) - COST['ES'][0] - (COST['ES'][1] if kind == 1 else 0)) / risk)
        if vals: out.append(((r.pts / r.risk) - np.mean(vals)))
    return np.array(out)
print('\nES top-10: flag-free control — rule R minus other-day same-clock twin R (confirmation 2020-26)')
for _, r in E.head(10).iterrows():
    sg = r.sig.split(); key = ('ES', r.win, (sg[0], float(sg[1])), 1.0 if r.tgt == 'mean' else 0.5, {'1x': 1.0, '2x': 2.0, 'time': 0.0}[r.stop])
    KEYTF, KEYSM = key[3], key[4]; FLAT = min(WIN[r.win][1] + 60, 925)
    T = TR[key]; T = T[T.day >= 20200101]
    d = twin_r(T)
    p = 0.5 * math.erfc(d.mean() / (d.std(ddof=1) / math.sqrt(len(d))) / math.sqrt(2)) if len(d) > 2 else float('nan')
    nq = G[(G.sym == 'NQ') & (G.win == r.win) & (G.sig == r.sig) & (G.tgt == r.tgt) & (G.stop == r.stop)].iloc[0]
    print(f'   {r.win:12s} {r.sig:13s} tgt {r.tgt:4s} stop {r.stop:4s}: rule−twin {d.mean():+.3f} R (p {p:.3f}, n {len(d)}) | NQ conf {nq.con:+.3f} pts t {nq.t_con:+.1f}')
