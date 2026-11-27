#!/usr/bin/env python3
"""nq_options_oi.py — research/preregistered/2026-11-10_nq_options_oi.md. Read-only.
NQ options open interest known at 09:00 ET: walls as levels (W), dealer-gamma sign (G1 volatility, G2 momentum), positioning (P1, P2)."""
import subprocess, glob, os, io, datetime as dt, numpy as np, pandas as pd
from scipy.special import ndtr
R = '/home/theone/Desktop/rithmic_engine'
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{R}/research/programs/out/nq_options_oi.txt'
rng = np.random.default_rng(20261110)
COST = 0.25
L = [__doc__.strip().splitlines()[0], '']

def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return (x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std() > 0 else np.nan
def third_friday(y, m):
    d = dt.date(y, m, 15)
    while d.weekday() != 4: d += dt.timedelta(days=1)
    return d
def front_code(day):
    """calendar front month: nearest quarterly third Friday ≥ day → e.g. NQH3"""
    d = pd.Timestamp(day).date(); y = d.year
    while True:
        for m, c in ((3, 'H'), (6, 'M'), (9, 'U'), (12, 'Z')):
            if third_friday(y, m) >= d: return f'NQ{c}{y % 10}'
        y += 1

# ── prices ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
print('prices…', flush=True)
c = pd.read_csv(f'{DB}/cache_filled/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
c['day'] = pd.to_datetime(c.t // 86400, unit='D'); c['m'] = (c.t % 86400) // 60
c = c[(c.m >= 570) & (c.m <= 959)]
c['r2'] = np.log(c.c).groupby(c.day).diff() ** 2
g = c.groupby('day')
px = pd.DataFrame({'o930': c[c.m <= 575].groupby('day').o.first(), 'c1030': c[c.m <= 629].groupby('day').c.last(),
                   'c1555': c[c.m <= 954].groupby('day').c.last(), 'c1530': c[c.m <= 929].groupby('day').c.last(), 'c1559': g.c.last(), 'hi': g.h.max(), 'lo': g.l.min(),
                   'n': g.size(), 'rv': np.sqrt(g.r2.sum())}).dropna()
px = px[px.n >= 350]
px['atr'] = (px.hi - px.lo).rolling(14).mean().shift(1)
px['pc'] = px.c1559.shift(1)
MIN = {d: (x.m.values, x.h.values, x.l.values) for d, x in c[c.day.isin(px.index)].groupby('day')}
sessions = px.index.values

# ── futures settlement (front contract), key K like the options ────────────────────────────────────────────────────────
fset = {}
ff = glob.glob(f'{DB}/nq_fut_stats/*.csv.zst')
if ff:
    p = subprocess.Popen(['zstd', '-dc', ff[0]], stdout=subprocess.PIPE)
    for ch in pd.read_csv(p.stdout, usecols=['ts_recv', 'price', 'stat_type', 'symbol'], chunksize=2_000_000, dtype={'symbol': str}):
        ch = ch[(ch.stat_type == 3) & ch.symbol.str.fullmatch(r'NQ[HMUZ]\d')]
        if len(ch) == 0: continue
        t = pd.to_datetime(ch.ts_recv, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
        K = (t + pd.Timedelta(hours=15)).dt.normalize()
        for k, s, pr in zip(K.values, ch.symbol.values, ch.price.values): fset[(k, s)] = pr     # rows are time-ordered → last wins
    p.wait()
L.append(f'futures settlement records (front-contract lookups available): {len(fset):,}')

# ── Black-76 ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def b76(F, K, T, s, call):
    v = s * np.sqrt(T); d1 = np.log(F / K) / v + v / 2; d2 = d1 - v
    return np.where(call, F * ndtr(d1) - K * ndtr(d2), K * ndtr(-d2) - F * ndtr(-d1))
def implied(F, K, T, price, call):
    lo = np.full(len(K), 0.01); hi = np.full(len(K), 3.0)
    ok = (price >= np.where(call, np.maximum(F - K, 0), np.maximum(K - F, 0)) + 0.25) & (price > b76(F, K, T, lo, call)) & (price < b76(F, K, T, hi, call))
    for _ in range(45):
        mid = (lo + hi) / 2; up = b76(F, K, T, mid, call) < price
        lo = np.where(up, mid, lo); hi = np.where(up, hi, mid)
    return np.where(ok, (lo + hi) / 2, np.nan)

# ── per-day option features, month by month ─────────────────────────────────────────────────────────────────────────────
print('options…', flush=True)
rows = []; WALL = {}          # WALL[day] = {'C': (wall, [controls]), 'P': (...)}
tail = None
for f in sorted(glob.glob(f'{DB}/opt_daily/*.csv.zst')):
    cur = pd.read_csv(f, dtype={'symbol': str, 'und': str}, parse_dates=['K'])
    if len(cur) == 0: continue
    cur['exp'] = pd.to_datetime(cur.exp, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
    df = cur if tail is None else pd.concat([tail, cur], ignore_index=True)
    first_new = cur.K.min()
    tail = cur[cur.K >= cur.K.max() - pd.Timedelta(days=7)]
    df = df.sort_values(['symbol', 'K']).drop_duplicates(['symbol', 'K'], keep='last')
    gs = df.groupby('symbol')
    df['oi'] = gs.oi.ffill(limit=3); df['settle'] = gs.settle.ffill(limit=3)
    nk = gs.K.shift(-1)
    end = np.minimum(nk.fillna(pd.Timestamp('2100-01-01')).values, (df.K + pd.Timedelta(days=5)).values)
    s0 = np.searchsorted(sessions, df.K.values, 'left'); s1 = np.searchsorted(sessions, end, 'left')
    cnt = np.maximum(s1 - s0, 0)
    rep = np.repeat(np.arange(len(df)), cnt)
    off = np.arange(len(rep)) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    e = df.iloc[rep].copy(); e['D'] = sessions[np.repeat(s0, cnt) + off]; e['own'] = (e.D.values == e.K.values)
    e = e[e.D >= first_new]
    for D, x in e.groupby('D'):
        D = pd.Timestamp(D)
        if D not in px.index: continue
        x = x[(x.und == front_code(D)) & (x.exp > D + pd.Timedelta(hours=9.5))]
        if len(x) == 0: continue
        atr, pc = px.at[D, 'atr'], px.at[D, 'pc']
        F = fset.get((np.datetime64(D), front_code(D)), np.nan)
        if not (F > 0) or (pc > 0 and abs(F / pc - 1) > 0.08): F = pc
        if not (F > 0) or not (atr > 0): continue
        call = (x.cls.values == 'C'); oi = np.nan_to_num(x.oi.values); K_ = x.strike.values.astype(float)
        putsh = oi[~call].sum() / oi.sum() if oi.sum() > 0 else np.nan
        near = (x.exp <= D + pd.Timedelta(days=35)).values
        n35 = int(((oi > 0) & near).sum())
        rec = {'D': D, 'F': F, 'n35': n35, 'oi35': oi[near].sum(), 'putsh': putsh,
               'fresh': bool((x.own.values & (x.oi_age_h.values <= 24)).any())}
        # implied vol / gamma for options expiring within 70 days
        T = np.maximum((x.exp - (D + pd.Timedelta(hours=9))).dt.total_seconds().values / 86400, 0.5) / 365
        w70 = (x.exp <= D + pd.Timedelta(days=70)).values & (x.settle.values > 0) & (K_ > 0)
        iv = np.full(len(x), np.nan)
        if w70.any(): iv[w70] = implied(F, K_[w70], T[w70], x.settle.values[w70], call[w70])
        expv = x.exp.values
        for ex in np.unique(expv[w70]):                      # fill invalid with the same expiry's nearest valid strike
            m_ = (expv == ex) & w70; good = m_ & ~np.isnan(iv)
            if good.any() and (m_ & np.isnan(iv)).any():
                bad = np.where(m_ & np.isnan(iv))[0]; gk = K_[good]; gv = iv[good]
                iv[bad] = gv[np.abs(K_[bad][:, None] - gk[None, :]).argmin(1)]
        gsel = near & ~np.isnan(iv) & (oi > 0)
        if gsel.any():
            v = iv[gsel] * np.sqrt(T[gsel]); d1 = np.log(F / K_[gsel]) / v + v / 2
            gam = np.exp(-d1 ** 2 / 2) / np.sqrt(2 * np.pi) / (F * v) * oi[gsel]
            cg, pg = gam[call[gsel]].sum(), gam[~call[gsel]].sum()
            rec['net'] = (cg - pg) / (cg + pg) if cg + pg > 0 else np.nan
        # skew: expiry nearest 30 days
        if w70.any():
            dte = (pd.to_datetime(np.unique(expv[w70])) - D).days.values; ex = np.unique(expv[w70])[np.abs(dte - 30).argmin()]
            m_ = (expv == ex) & ~np.isnan(iv)
            if m_.sum() >= 6:
                v = iv[m_] * np.sqrt(T[m_]); dl = ndtr(np.log(F / K_[m_]) / v + v / 2) - np.where(call[m_], 0, 1)
                cm, pm = call[m_], ~call[m_]
                if cm.any() and pm.any():
                    rec['skew'] = iv[m_][pm][np.abs(dl[pm] + 0.25).argmin()] - iv[m_][cm][np.abs(dl[cm] - 0.25).argmin()]
        # walls
        w = {}
        for side, msk, lo_, hi_ in (('C', call & near, F, F + 1.5 * atr), ('P', (~call) & near, F - 1.5 * atr, F)):
            s = pd.Series(oi[msk], index=K_[msk]).groupby(level=0).sum()
            s = s[(s.index > lo_) & (s.index <= hi_)] if side == 'C' else s[(s.index >= lo_) & (s.index < hi_)]
            if len(s) == 0 or s.max() <= 0: continue
            top = s[s == s.max()].index.values; wall = top[np.abs(top - F).argmin()]
            ctrl = [k for k in s.sort_values(ascending=False).index[3:]]
            w[side] = (float(wall), [float(k) for k in ctrl])
        if n35 >= 20: WALL[D] = w
        rows.append(rec)
    print(os.path.basename(f)[:6], len(rows), flush=True)
od = pd.DataFrame(rows).set_index('D').sort_index()
od = od[~od.index.duplicated(keep='last')]
d = px.join(od, how='left')
d['has'] = d.n35.fillna(0) >= 20

# ── step 0 + periods ────────────────────────────────────────────────────────────────────────────────────────────────────
L.append('== Step 0: coverage per year (sessions, share with data, median contracts with OI in the 35-day set, median OI, share fresh)')
share = {}
for y, x in d.groupby(d.index.year):
    h = x[x.has]; share[y] = x.has.mean()
    L.append(f'   {y}: {len(x)} sessions, data {100 * x.has.mean():3.0f}% | contracts {h.n35.median() if len(h) else 0:6.0f} | OI {h.oi35.median() if len(h) else 0:9,.0f} | fresh {100 * h.fresh.mean() if len(h) else 0:3.0f}%')
fit0 = min([y for y, s in share.items() if s >= 0.8] or [2019])
L.append(f'   FIT = {fit0}-01-01 → 2018-12-31; JUDGE = 2019-01-01 → 2026-11; 2025-26 separately')
d = d[d.has & d.atr.notna()].copy(); yr = d.index.year
PER = (('FIT', (yr >= fit0) & (yr <= 2018)), ('JUDGE', yr >= 2019), ('2025-26', yr >= 2025))
L.append('')

# ── Part W ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def event(D, level, side, stop_atr=None):
    m, h, l = MIN[D]; o, atr, ex = d.at[D, 'o930'], d.at[D, 'atr'], d.at[D, 'c1555']
    w = m <= 930
    if side == 'C':
        if not o < level - 0.05 * atr: return None
        hit = np.where(w & (h >= level))[0]
        if len(hit) == 0: return np.nan
        i = hit[0]; pts = level - ex
        if stop_atr:
            st = np.where((np.arange(len(m)) > i) & (m <= 954) & (h >= level + stop_atr * atr))[0]
            if len(st): pts = -stop_atr * atr
    else:
        if not o > level + 0.05 * atr: return None
        hit = np.where(w & (l <= level))[0]
        if len(hit) == 0: return np.nan
        i = hit[0]; pts = ex - level
        if stop_atr:
            st = np.where((np.arange(len(m)) > i) & (m <= 954) & (l <= level - stop_atr * atr))[0]
            if len(st): pts = -stop_atr * atr
    return 1e4 * (pts - COST) / level
print('walls…', flush=True)
wr = []; CT = {}
for D in d.index:
    for side, (wall, ctrl) in WALL.get(D, {}).items():
        r = event(D, wall, side)
        if r is None: continue
        wr.append((D, side, r, event(D, wall, side, 0.5) if not np.isnan(r) else np.nan))
        CT[(D, side)] = np.array([x for x in (event(D, k, side) for k in ctrl) if x is not None], float)
W = pd.DataFrame(wr, columns=['D', 'side', 'net', 'net_stop']).set_index('D')
L.append('== Part W: fade the first touch of the call wall (short) / put wall (long), exit 15:55, net of $5, bp of the level')
Wy = W.index.year; WPER = (('FIT', (Wy >= fit0) & (Wy <= 2018)), ('JUDGE', Wy >= 2019), ('2025-26', Wy >= 2025))
wst = {}
for nm, msk in WPER:
    x = W[msk]; tt = x.net.dropna()
    keys = [(D_, s_) for D_, s_ in zip(x.index, x.side)]
    runs = []
    for _ in range(500):
        v = [rng.choice(CT[k]) for k in keys if len(CT[k])]
        v = np.array(v, float); v = v[~np.isnan(v)]
        runs.append(v.mean() if len(v) else np.nan)
    runs = np.array(runs); ctouch = np.mean([np.mean(~np.isnan(CT[k])) for k in keys if len(CT[k])]) if keys else np.nan
    wst[nm] = (tt.mean() if len(tt) else np.nan, tstat(tt), np.nanmedian(runs), np.nanpercentile(runs, 95))
    sc = x[x.side == 'C'].net.dropna(); sp = x[x.side == 'P'].net.dropna(); ws = x.net_stop.dropna()
    L.append(f'   {nm:7s}: eligible wall-days {len(x)}, touched {len(tt)} ({100 * len(tt) / max(len(x), 1):.0f}%; control strikes {100 * ctouch:.0f}%) | pooled {wst[nm][0]:+6.2f} bp (t {wst[nm][1]:+5.2f}) | control median {wst[nm][2]:+6.2f} p95 {wst[nm][3]:+6.2f}'
             f' | call wall {sc.mean() if len(sc) else np.nan:+6.2f} (n {len(sc)}, t {tstat(sc):+4.1f}) · put wall {sp.mean() if len(sp) else np.nan:+6.2f} (n {len(sp)}, t {tstat(sp):+4.1f}) | with 0.5 ATR stop {ws.mean() if len(ws) else np.nan:+6.2f}')
a, b, r_ = wst['FIT'], wst['JUDGE'], wst['2025-26']
okW = a[0] > 0 and b[0] > 0 and r_[0] > 0 and a[1] >= 3 and a[0] > a[3] and b[0] > b[2]
L.append(f'   VERDICT W: {"PASS" if okW else "FAIL"} (needs net > 0 in all three, FIT t ≥ 3 and above control p95, JUDGE above control median)')
L.append('')

# ── Part G ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def ols(X, y):
    X = np.column_stack([np.ones(len(X))] + list(X.T)); b_, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b_
    return b_, b_ / np.sqrt(np.diag(np.linalg.inv(X.T @ X) * (e @ e) / (len(y) - X.shape[1])))
def pr(X, b_): return np.column_stack([np.ones(len(X))] + list(X.T)) @ b_
def nw_t(x, lags=5):
    x = np.asarray(x, float); n = len(x); u = x - x.mean(); v = u @ u / n
    for k in range(1, lags + 1): v += 2 * (1 - k / (lags + 1)) * (u[k:] @ u[:-k]) / n
    return x.mean() / np.sqrt(v / n)
lr = np.log(px.rv.where(px.rv > 0))
har = pd.DataFrame({'y': lr, 'h1': lr.shift(1), 'h5': lr.rolling(5).mean().shift(1), 'h22': lr.rolling(22).mean().shift(1)})
gdf = d[['net']].join(har).dropna(); gy = gdf.index.year
fitg = gdf[(gy >= fit0) & (gy <= 2018)]; jg = gdf[gy >= 2019]
L.append(f'== Part G: NET dealer gamma share (calls − puts, 35-day set) — sessions FIT {len(fitg)}, JUDGE {len(jg)}; NET median FIT {fitg.net.median():+.2f}, JUDGE {jg.net.median():+.2f}')
B = ['h1', 'h5', 'h22']; okG1 = okG2 = okG3 = False
if len(fitg) > 100 and len(jg) > 100:
    b0, _ = ols(fitg[B].values, fitg.y.values); b1, t1 = ols(fitg[B + ['net']].values, fitg.y.values); b2, t2 = ols(jg[B + ['net']].values, jg.y.values)
    e0 = jg.y.values - pr(jg[B].values, b0); e1 = jg.y.values - pr(jg[B + ['net']].values, b1); sst = ((jg.y.values - fitg.y.mean()) ** 2).sum()
    r0, r1, tt = 1 - (e0 ** 2).sum() / sst, 1 - (e1 ** 2).sum() / sst, nw_t(e0 ** 2 - e1 ** 2)
    okG1 = (r1 - r0) >= 0.01 and tt >= 2.5 and b1[4] < 0 and b2[4] < 0
    L.append(f'   G1 volatility: NET coefficient FIT {b1[4]:+.3f} (t {t1[4]:+.1f}), JUDGE refit {b2[4]:+.3f} (t {t2[4]:+.1f}) | out-of-sample R² HAR {r0:.4f} → + NET {r1:.4f} (gain {r1 - r0:+.4f}, t {tt:+.2f})')
    L.append(f'   VERDICT G1: {"PASS" if okG1 else "FAIL"} (needs gain ≥ +0.01, t ≥ 2.5, coefficient < 0 in both)')
    m2 = d[['net', 'o930', 'c1030', 'c1555']].dropna().copy()
    m2['sg'] = np.sign(m2.c1030 - m2.o930); m2 = m2[m2.sg != 0]
    m2['M'] = 1e4 * m2.sg * (m2.c1555 - m2.c1030) / m2.c1030; m2['netM'] = m2.M - 1e4 * COST / m2.c1030
    my = m2.index.year; fm = m2[(my >= fit0) & (my <= 2018)]; q1, q2 = fm.net.quantile([1 / 3, 2 / 3])
    res = {}
    for nm, msk in (('FIT', (my >= fit0) & (my <= 2018)), ('JUDGE', my >= 2019), ('2025-26', my >= 2025)):
        x = m2[msk]; lo_, hi_ = x[x.net <= q1], x[x.net >= q2]
        se = np.sqrt(lo_.M.var(ddof=1) / max(len(lo_), 1) + hi_.M.var(ddof=1) / max(len(hi_), 1)) if len(lo_) > 2 and len(hi_) > 2 else np.nan
        res[nm] = (lo_.M.mean() - hi_.M.mean(), (lo_.M.mean() - hi_.M.mean()) / se, lo_.netM.mean())
        L.append(f'   G2 {nm:7s}: follow the first hour 10:30 → 15:55, gross bp — bottom NET tercile {lo_.M.mean():+6.2f} (n {len(lo_)}, t {tstat(lo_.M):+4.1f}) | top tercile {hi_.M.mean():+6.2f} (n {len(hi_)}, t {tstat(hi_.M):+4.1f}) | bottom − top {res[nm][0]:+6.2f} (t {res[nm][1]:+4.2f}) | bottom-tercile trade net {res[nm][2]:+6.2f}')
    okG2 = res['FIT'][0] > 0 and res['JUDGE'][0] > 0 and res['JUDGE'][1] >= 2.5 and all(res[k][2] > 0 for k in res)
    L.append(f'   VERDICT G2: {"PASS" if okG2 else "FAIL"} (needs bottom − top > 0 in FIT and JUDGE, JUDGE t ≥ 2.5, bottom-tercile trade net > 0 in all three)')
    # G3 (addendum 2026-11-11): negative gamma → the last half hour continues the day
    m3 = d[['net', 'o930', 'c1530', 'c1555']].dropna().copy(); m3['sg'] = np.sign(m3.c1530 - m3.o930); m3 = m3[m3.sg != 0]
    m3['M'] = 1e4 * m3.sg * (m3.c1555 - m3.c1530) / m3.c1530; m3['netM'] = m3.M - 1e4 * COST / m3.c1530; y3 = m3.index.year; r3 = {}
    for nm, msk in (('FIT', (y3 >= fit0) & (y3 <= 2018)), ('JUDGE', y3 >= 2019), ('2025-26', y3 >= 2025)):
        x = m3[msk]; lo_, hi_ = x[x.net <= q1], x[x.net >= q2]
        se = np.sqrt(lo_.M.var(ddof=1) / max(len(lo_), 1) + hi_.M.var(ddof=1) / max(len(hi_), 1)) if len(lo_) > 2 and len(hi_) > 2 else np.nan
        r3[nm] = (lo_.M.mean() - hi_.M.mean(), (lo_.M.mean() - hi_.M.mean()) / se, lo_.netM.mean())
        L.append(f'   G3 {nm:7s}: follow the day 15:30 → 15:55, gross bp — bottom NET tercile {lo_.M.mean():+6.2f} (n {len(lo_)}, t {tstat(lo_.M):+4.1f}) | top tercile {hi_.M.mean():+6.2f} (n {len(hi_)}, t {tstat(hi_.M):+4.1f}) | bottom − top {r3[nm][0]:+6.2f} (t {r3[nm][1]:+4.2f}) | bottom-tercile trade net {r3[nm][2]:+6.2f}')
    okG3 = r3['FIT'][0] > 0 and r3['JUDGE'][0] > 0 and r3['JUDGE'][1] >= 2.5 and all(r3[k_][2] > 0 for k_ in r3)
    L.append(f'   VERDICT G3: {"PASS" if okG3 else "FAIL"} (needs bottom − top > 0 in FIT and JUDGE, JUDGE t ≥ 2.5, bottom-tercile trade net > 0 in all three)')
else:
    L.append('   not enough sessions with a NET value — G1, G2 NOT TESTABLE')
L.append('')

# ── Part P ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
pp = d[['putsh', 'o930', 'c1555', 'rv', 'skew']].copy()
pp['dP'] = pp.putsh.diff(); pp['z'] = pp.dP / np.sqrt((pp.dP ** 2).rolling(60).mean().shift(1))
idx = pp.index; bad = np.zeros(len(pp), bool)
for y in range(2010, 2027):
    for m in range(1, 13):
        p0 = idx.searchsorted(pd.Timestamp(third_friday(y, m))); bad[p0:min(len(pp), p0 + 6)] = True
pp['gross'] = 1e4 * (pp.c1555 - pp.o930) / pp.o930; pp['cost'] = 1e4 * COST / pp.o930
k = pp[(~bad) & pp.z.notna() & (pp.z.abs() >= 1)].copy(); k['dir'] = np.sign(k.z); k['net'] = k.dir * k.gross - k.cost; ky = k.index.year
L.append('== Part P1: put share of open interest jumped (z ≥ +1) → long 09:30 → 15:55; fell (z ≤ −1) → short; net of $5')
pst = {}
for nm, msk in (('FIT', (ky >= fit0) & (ky <= 2018)), ('JUDGE', ky >= 2019), ('2025-26', ky >= 2025)):
    x = k[msk]; runs = []
    for _ in range(1000):
        ds = x.dir.values.copy()
        for y_ in np.unique(x.index.year): i_ = np.where(x.index.year == y_)[0]; ds[i_] = rng.permutation(ds[i_])
        runs.append((ds * x.gross.values - x.cost.values).mean() if len(x) else np.nan)
    runs = np.array(runs); pst[nm] = (x.net.mean() if len(x) else np.nan, tstat(x.net), np.nanmedian(runs), np.nanpercentile(runs, 95))
    lg, sh = x[x.dir > 0].net, x[x.dir < 0].net
    L.append(f'   {nm:7s}: n {len(x)} net {pst[nm][0]:+6.2f} bp (t {pst[nm][1]:+5.2f}) | control median {pst[nm][2]:+6.2f} p95 {pst[nm][3]:+6.2f} | long side {lg.mean() if len(lg) else np.nan:+6.2f} (n {len(lg)}) · short side {sh.mean() if len(sh) else np.nan:+6.2f} (n {len(sh)})')
a, b, r_ = pst['FIT'], pst['JUDGE'], pst['2025-26']
okP = a[0] > 0 and b[0] > 0 and r_[0] > 0 and a[1] >= 3 and a[0] > a[3] and b[0] > b[2]
L.append(f'   VERDICT P1: {"PASS" if okP else "FAIL"} (needs net > 0 in all three, FIT t ≥ 3 and above control p95, JUDGE above control median)')
s = pp.dropna(subset=['skew']).copy(); s['dsk'] = s["skew"].diff(); s['lrv'] = np.log(s.rv.where(s.rv > 0))
L.append(f'== Part P2 (description): skew (25-delta put − call implied volatility, expiry nearest 30 days), {len(s)} sessions, median {s["skew"].median():+.3f}')
for nm, msk in (('FIT', (s.index.year >= fit0) & (s.index.year <= 2018)), ('JUDGE', s.index.year >= 2019)):
    x = s[msk]
    L.append(f'   {nm}: corr(skew level, open→close) {x["skew"].corr(x.gross):+.3f} | corr(1-day skew change, open→close) {x.dsk.corr(x.gross):+.3f} | corr(skew level, log realised vol) {x["skew"].corr(x.lrv):+.3f} | corr(change, log realised vol) {x.dsk.corr(x.lrv):+.3f}')
L.append('')
n_ok = sum([okW, okG1, okG2, okG3, okP])
L.append(f'VERDICT (pre-registered, 5 cells): W {"PASS" if okW else "FAIL"} · G1 {"PASS" if okG1 else "FAIL"} · G2 {"PASS" if okG2 else "FAIL"} · G3 {"PASS" if okG3 else "FAIL"} · P1 {"PASS" if okP else "FAIL"}  ⇒  {n_ok}/5')
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
