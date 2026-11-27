#!/usr/bin/env python3
"""databento_flows.py — research/preregistered/2026-11-10_databento_flows.md. Read-only.
T1 index-rebalance close (NQ.c.1 / ES.c.1), T2 bonds (ZN) lead NQ, T3 GC / RTY data quality + RTY 10:00 path row."""
import subprocess, io, datetime as dt, numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{R}/research/programs/out/databento_flows.txt'
rng = np.random.default_rng(20261110)
M0, M1 = 510, 959            # 08:30 .. 15:59 NY minute-of-day grid
NC = M1 - M0 + 1
COST = {'NQ': 0.25, 'ES': 0.10}
L = [__doc__.strip().splitlines()[0], '']

def load_db(name):
    import glob
    f = glob.glob(f'{DB}/{name}/*.csv.zst')[0]
    raw = subprocess.run(['zstd', '-dc', f], capture_output=True, check=True).stdout
    d = pd.read_csv(io.BytesIO(raw), usecols=['ts_event', 'open', 'close'])
    t = pd.to_datetime(d.ts_event, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
    return pd.DataFrame({'day': t.dt.normalize().values, 'm': (t.dt.hour * 60 + t.dt.minute).values, 'o': d.open.values, 'c': d.close.values})

def load_cache(sym):
    d = pd.read_csv(f'{R}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 4], names=['t', 'o', 'c'])
    return pd.DataFrame({'day': pd.to_datetime(d.t // 86400, unit='D').values, 'm': ((d.t % 86400) // 60).values, 'o': d.o.values, 'c': d.c.values})

class Grid:
    """day × minute (08:30..15:59) closes, forward-filled inside the day; raw = unfilled (bar presence)."""
    def __init__(self, df):
        x = df[(df.m >= M0) & (df.m <= M1)]
        dv = x.day.values.astype('datetime64[ns]'); self.days = np.unique(dv); di = np.searchsorted(self.days, dv)
        self.raw = np.full((len(self.days), NC), np.nan); self.raw[di, x.m.values - M0] = x.c.values
        self.op = np.full((len(self.days), NC), np.nan); self.op[di, x.m.values - M0] = x.o.values
        self.c = pd.DataFrame(self.raw).ffill(axis=1).values
        self.nrth = (~np.isnan(self.raw[:, 60:])).sum(1)
        self.ix = {int(d.astype('int64')): i for i, d in enumerate(self.days)}
    def px(self, i, minute): return self.c[i, minute - M0]
    def open930(self, i):
        for k in range(60, 66):
            if not np.isnan(self.op[i, k]): return self.op[i, k]
        return np.nan

def third_friday(y, mth):
    d = dt.date(y, mth, 15)
    while d.weekday() != 4: d += dt.timedelta(days=1)
    return np.datetime64(d)

def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return (x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std() > 0 else np.nan

print('loading…', flush=True)
C = {s: Grid(load_cache(s)) for s in ('NQ', 'ES')}
C1 = {'NQ': Grid(load_db('nq_c1_1m')), 'ES': Grid(load_db('es_c1_1m'))}

# ── T1 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
L.append('== T1 index-rebalance close: quarterly third Fridays on the .c.1 contract vs monthly-opex third Fridays and other Fridays (.c.0 caches)')
L.append('   net bp per trade of hypothesis (a) CONTINUE the day\'s move (b = −a − 2·cost); cost in bp of price')
quarterly = {third_friday(y, m) for y in range(2010, 2027) for m in (3, 6, 9, 12)}
monthly = {third_friday(y, m) for y in range(2010, 2027) for m in range(1, 13)} - quarterly
def window_rows(g, days, sym, w0):
    out = []
    for d in days:
        i = g.ix.get(int(np.datetime64(d, 'ns').astype('int64')))
        if i is None or g.nrth[i] < 200: continue
        o, p0, p1 = g.open930(i), g.px(i, w0 - 1), g.px(i, 959)
        if np.isnan([o, p0, p1]).any() or p0 == o: continue
        s = np.sign(p0 - o); cb = 1e4 * COST[sym] / p0
        out.append((pd.Timestamp(d).year, 1e4 * s * (p1 - p0) / p0, cb))
    return np.array(out) if out else np.zeros((0, 3))
T1 = {}
for sym in ('NQ', 'ES'):
    g1, g0 = C1[sym], C[sym]
    third = {int(np.datetime64(x, 'ns').astype('int64')) for x in quarterly | monthly}
    fri_other = [d for d in g0.days if pd.Timestamp(d).weekday() == 4 and int(d.astype('int64')) not in third]
    for w0, wn in ((900, '15:00→15:59'), (930, '15:30→15:59')):
        q = window_rows(g1, sorted(quarterly), sym, w0); mo = window_rows(g0, sorted(monthly), sym, w0); of = window_rows(g0, fri_other, sym, w0)
        T1[(sym, w0)] = (q, mo)
        def line(name, a):
            if len(a) == 0: return f'     {name:22s} n 0'
            gross = a[:, 1]; ca = gross - a[:, 2]; rb = -gross - a[:, 2]
            e1 = a[:, 0] <= 2017; e2 = a[:, 0] >= 2018
            return (f'     {name:22s} n {len(a):4d} | continue net: all {ca.mean():+6.2f} (t {tstat(ca):+5.2f}) 2010-17 {ca[e1].mean():+6.2f} (n {e1.sum()}) 2018-26 {ca[e2].mean():+6.2f} (n {e2.sum()})'
                    f' | reverse net: all {rb.mean():+6.2f} (t {tstat(rb):+5.2f}) 2010-17 {rb[e1].mean():+6.2f} 2018-26 {rb[e2].mean():+6.2f}')
        L.append(f'   {sym} {wn}')
        L.append(line('quarterly rebalance', q)); L.append(line('monthly opex Fridays', mo)); L.append(line('other Fridays', of))
        if len(q) and len(mo):
            bs = [rng.choice(q[:, 1], len(q)).mean() - rng.choice(mo[:, 1], len(mo)).mean() for _ in range(4000)]
            L.append(f'     quarterly − monthly opex, gross continue bp: {q[:, 1].mean() - mo[:, 1].mean():+6.2f}  95 % CI [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}]')
v1 = []
for w0 in (900, 930):
    for hyp, sg in (('continue', 1), ('reverse', -1)):
        ok = True; det = []
        for sym in ('NQ', 'ES'):
            q, mo = T1[(sym, w0)]
            if len(q) == 0: ok = False; continue
            net = sg * q[:, 1] - q[:, 2]; e1 = q[:, 0] <= 2017; e2 = q[:, 0] >= 2018
            if sym == 'NQ':
                bs = [sg * (rng.choice(q[:, 1], len(q)).mean() - rng.choice(mo[:, 1], len(mo)).mean()) for _ in range(4000)]
                c_ok = np.percentile(bs, 2.5) > 0 or np.percentile(bs, 97.5) < 0
                ok &= net[e1].mean() > 0 and net[e2].mean() > 0 and tstat(net) >= 2.5 and c_ok
                det.append(f'NQ {net[e1].mean():+.1f}/{net[e2].mean():+.1f} t {tstat(net):+.2f} differs from opex {c_ok}')
            else:
                ok &= net.mean() > 0; det.append(f'ES {net.mean():+.1f}')
        v1.append(ok); L.append(f'   cell {hyp} {"15:00" if w0 == 900 else "15:30"}: {"PASS" if ok else "fail"} ({"; ".join(det)})')
L.append(f'   VERDICT T1: {"PASS" if any(v1) else "FAIL"} ({sum(v1)}/4 cells)'); L.append('')
print('T1 done', flush=True)

# ── T2 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
ZN = Grid(load_db('zn_1m'))
def align(a, b):
    days = np.intersect1d(a.days, b.days); ia = np.searchsorted(a.days, days); ib = np.searchsorted(b.days, days)
    ok = (a.nrth[ia] >= 300) & (b.nrth[ib] >= 200)
    return days[ok], a.c[ia[ok]], b.c[ib[ok]]
def trailing_corr_sign(P, Z):
    r = slice(60, NC, 5); x = np.diff(np.log(P[:, r]), axis=1); y = np.diff(Z[:, r], axis=1)
    x = np.nan_to_num(x); y = np.nan_to_num(y)
    S = np.stack([x.sum(1), y.sum(1), (x * y).sum(1), (x * x).sum(1), (y * y).sum(1), np.full(len(x), x.shape[1])], 1)
    cs = np.vstack([np.zeros(6), np.cumsum(S, 0)]); out = np.zeros(len(x)); corr = np.full(len(x), np.nan)
    for d in range(20, len(x)):
        sx, sy, sxy, sxx, syy, n = cs[d] - cs[d - 20]
        cov = sxy - sx * sy / n; vx = sxx - sx * sx / n; vy = syy - sy * sy / n
        if vx > 0 and vy > 0: corr[d] = cov / np.sqrt(vx * vy); out[d] = np.sign(corr[d])
    return out, corr
def ols_cluster(y, X, g):
    ok = ~np.isnan(y) & ~np.isnan(X).any(1); y, X, g = y[ok], X[ok], g[ok]
    XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y; e = y - X @ b
    ug, gi = np.unique(g, return_inverse=True); sc = np.zeros((len(ug), X.shape[1])); np.add.at(sc, gi, X * e[:, None])
    V = XtXi @ (sc.T @ sc) @ XtXi
    return b, b / np.sqrt(np.diag(V)), len(y)
PER = {'2010-19': (2010, 2019), '2020-26': (2020, 2026), '2025-26': (2025, 2026)}
L.append('== T2 bonds lead NQ (ZN.c.0 1m)')
res_trade = {}
for sym in ('NQ', 'ES'):
    days, P, Z = align(C[sym], ZN); yrs = pd.DatetimeIndex(days).year.values
    sgn, corr = trailing_corr_sign(P, Z)
    if sym == 'NQ':
        L.append(f'   days {len(days)} ({pd.Timestamp(days[0]).date()} → {pd.Timestamp(days[-1]).date()}); trailing 20-session corr(NQ, ZN 5m): mean 2010-19 {np.nanmean(corr[yrs <= 2019]):+.2f}, 2020-26 {np.nanmean(corr[yrs >= 2020]):+.2f}; share of sessions with corr > 0: {np.nanmean(corr[yrs <= 2019] > 0):.0%} / {np.nanmean(corr[yrs >= 2020] > 0):.0%}')
        L.append('   (a) regression NQ next-h return (bp) on ZN last-L return (bp of price) + NQ last-L return; β_ZN (day-clustered t) raw | × trailing corr sign')
        lp = np.log(P) * 1e4; lz = np.log(Z) * 1e4
        for win, c0, c1 in (('RTH 09:30-15:59', 60, NC), ('08:30-09:29', 0, 60)):
            L.append(f'   {win}')
            for Lg in ((1, 5, 15) if c0 == 60 else (5,)):
                for h in (1, 5, 15, 30):
                    cols = np.arange(c0 + Lg, c1 - h, h)
                    if len(cols) < 1: continue
                    y = (lp[:, cols + h] - lp[:, cols]); xz = (lz[:, cols] - lz[:, cols - Lg]); xn = (lp[:, cols] - lp[:, cols - Lg])
                    g = np.repeat(np.arange(len(days)), len(cols)); yr = np.repeat(yrs, len(cols)); sg = np.repeat(sgn, len(cols))
                    row = f'     L {Lg:2d} h {h:2d} |'
                    for pn, (lo, hi) in PER.items():
                        m = (yr >= lo) & (yr <= hi)
                        Xr = np.column_stack([np.ones(m.sum()), xz.ravel()[m], xn.ravel()[m]])
                        Xc = np.column_stack([np.ones(m.sum()), (xz.ravel() * sg)[m], xn.ravel()[m]])
                        b1, t1, n1 = ols_cluster(y.ravel()[m], Xr, g[m]); b2, t2, _ = ols_cluster(y.ravel()[m], Xc, g[m])
                        row += f' {pn}: raw {b1[1]:+.3f} (t {t1[1]:+5.1f}) cond {b2[1]:+.3f} (t {t2[1]:+5.1f}) |'
                    L.append(row)
    # (b) trade
    mv = np.full_like(Z, np.nan); mv[:, 5:] = Z[:, 5:] - Z[:, :-5]
    bucket = (np.arange(NC) + M0 - 570) // 30                       # RTH 30-minute buckets 0..12 (negative before 09:30)
    ss = np.zeros((len(days), 13)); nn = np.zeros((len(days), 13))
    for b in range(13):
        cols = np.where(bucket == b)[0]; v = mv[:, cols]; ss[:, b] = np.nansum(v * v, 1); nn[:, b] = (~np.isnan(v)).sum(1)
    css = np.vstack([np.zeros(13), np.cumsum(ss, 0)]); cnn = np.vstack([np.zeros(13), np.cumsum(nn, 0)])
    tr = {15: [], 30: []}
    for d in range(20, len(days)):
        if sgn[d] == 0: continue
        sd = np.sqrt((css[d] - css[d - 20]) / np.maximum(cnn[d] - cnn[d - 20], 1))
        for hold in (15, 30):
            free = 0
            for col in range(65, 416):                                # 09:35 .. 15:25
                if col < free: continue
                m = mv[d, col]; s_ = sd[bucket[col]]
                if np.isnan(m) or s_ <= 0 or abs(m) < 2 * s_: continue
                p0, p1 = P[d, col], P[d, col + hold]
                if np.isnan(p0) or np.isnan(p1): continue
                dirn = sgn[d] * np.sign(m); tr[hold].append((d, col, dirn, 1e4 * dirn * (p1 - p0) / p0 - 1e4 * COST[sym] / p0, dirn * (p1 - p0) - COST[sym]))
                free = col + hold
    L.append(f'   (b) trade on {sym}: |ZN 5-min move| ≥ 2 sd → {sym} in the direction of the trailing correlation; net of ${5} cost')
    for hold in (15, 30):
        a = np.array(tr[hold]); ty = yrs[a[:, 0].astype(int)]
        row = f'     hold {hold} min |'; ctl_txt = ''
        for pn, (lo, hi) in PER.items():
            m = (ty >= lo) & (ty <= hi); x = a[m]
            if len(x) == 0: row += f' {pn}: n 0 |'; continue
            ctl = []
            di = x[:, 0].astype(int); dr = x[:, 2]
            for _ in range(200):
                cols = rng.integers(65, 416, len(x)); p0 = P[di, cols]; p1 = P[di, cols + hold]
                ctl.append(np.nanmean(1e4 * dr * (p1 - p0) / p0 - 1e4 * COST[sym] / p0))
            ctl = np.array(ctl); res_trade[(sym, hold, pn)] = (x[:, 3].mean(), tstat(x[:, 3]), np.percentile(ctl, 50), np.percentile(ctl, 95), len(x))
            nyr = (hi - lo + 1) if pn != '2010-19' else 9.5
            row += f' {pn}: n {len(x)} ({len(x) / nyr:.0f}/yr) net {x[:, 3].mean():+.2f} bp (t {tstat(x[:, 3]):+.2f}) {x[:, 4].mean():+.2f} pts | control median {np.percentile(ctl, 50):+.2f} p95 {np.percentile(ctl, 95):+.2f} |'
        allx = a[:, 3]; res_trade[(sym, hold, 'all')] = allx.mean()
        L.append(row + f' 2010-26 net {allx.mean():+.2f} bp')
v2 = []
for hold in (15, 30):
    r = {pn: res_trade.get(('NQ', hold, pn)) for pn in PER}
    ok = all(r[pn] is not None and r[pn][0] > 0 for pn in PER) and r['2010-19'][1] >= 3 and r['2010-19'][0] > r['2010-19'][3] \
        and r['2020-26'][0] > r['2020-26'][2] and r['2025-26'][0] > r['2025-26'][2] and res_trade.get(('ES', hold, 'all'), -1) > 0
    v2.append(ok)
L.append(f'   VERDICT T2: {"PASS" if any(v2) else "FAIL"} (hold 15: {"pass" if v2[0] else "fail"}, hold 30: {"pass" if v2[1] else "fail"})'); L.append('')
print('T2 done', flush=True)

# ── T3 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
L.append('== T3 description: GC.c.0 and RTY.c.0 coverage; 10:00 path direction on RTY next to NQ / ES')
G3 = {'GC': Grid(load_db('gc_1m')), 'RTY': Grid(load_db('rty_1m'))}
for s, g in G3.items():
    yrs = pd.DatetimeIndex(g.days).year.values; row = f'   {s}: '
    for y in sorted(set(yrs)):
        m = yrs == y; row += f'{y} {m.sum()}d/{int(np.median(g.nrth[m]))}b/{(g.nrth[m] < 300).mean():.0%}<300  '
    L.append(row)
L.append('   (per year: RTH days / median bars per RTH day of 390 / share of days under 300 bars). GC.c.0 follows the calendar front month, which for gold is often an illiquid serial month — use GC.v.0 or the active months for real tests.')
def path_rows(g):
    out = []; prev = None
    for i in range(len(g.days)):
        if g.nrth[i] < 300: prev = None; continue
        o = g.open930(i); c10 = g.c[i, 599 - M0]; pe = g.c[i, 954 - M0]; hi = np.nanmax(g.raw[i, 60:90]); lo = np.nanmin(g.raw[i, 60:90])
        pc, prev = prev, g.c[i, NC - 1]
        if pc is None or np.isnan([o, c10, pe, hi, lo]).any() or o == pc: continue
        gs = np.sign(o - pc); eff = abs(c10 - o) / max(hi - lo, 1e-9)
        out.append((pd.Timestamp(g.days[i]).year, 1e4 * gs * (pe - c10) / c10, eff >= 0.55 and np.sign(c10 - o) == gs))
    return np.array(out, float)
for s, g in (('NQ', C['NQ']), ('ES', C['ES']), ('RTY', G3['RTY'])):
    a = path_rows(g); a = a[a[:, 0] >= 2017]; sel = a[:, 2] == 1
    L.append(f'   {s} 2017-26, signed return 10:00 → 15:55 on the gap side (gross bp): every gap day {a[:, 1].mean():+.1f} (n {len(a)}, t {tstat(a[:, 1]):+.2f}) | gap side + path ≥ 0.55 at 10:00 {a[sel, 1].mean():+.1f} (n {sel.sum()}, t {tstat(a[sel, 1]):+.2f}) | other gap days {a[~sel, 1].mean():+.1f}')
L.append('')
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
