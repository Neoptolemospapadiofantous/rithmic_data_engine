#!/usr/bin/env python3
"""bbo_2010_23.py — research/preregistered/2026-11-10_bbo_2010_23.md. Read-only.
Part A: arm F flags × top-of-book imbalance 2010-23 (book WITH the flag). Part B: opening book state → rest-of-day realised volatility."""
import subprocess, glob, numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{R}/research/programs/out/bbo_2010_23.txt'
rng = np.random.default_rng(20261110)
L = [__doc__.strip().splitlines()[0], '']

def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return (x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std() > 0 else np.nan

print('loading quotes…', flush=True)
f = glob.glob(f'{DB}/nq_bbo1m_2010_23/*.csv.zst')[0]
p = subprocess.Popen(['zstd', '-dc', f], stdout=subprocess.PIPE)
q = pd.read_csv(p.stdout, usecols=['ts_recv', 'bid_px_00', 'ask_px_00', 'bid_sz_00', 'ask_sz_00']); p.wait()
q['t'] = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)
q = q.dropna(subset=['bid_px_00', 'ask_px_00']).drop_duplicates('t', keep='last').set_index('t').sort_index()
q = q[(q.bid_sz_00 + q.ask_sz_00) > 0]
q['imb'] = q.bid_sz_00 / (q.bid_sz_00 + q.ask_sz_00)
q['tot'] = q.bid_sz_00 + q.ask_sz_00
q['spr'] = (q.ask_px_00 - q.bid_px_00) / 0.25
q = q[q.spr > 0]
L.append(f'quotes: {len(q):,} one-per-minute snapshots {q.index.min():%Y-%m-%d} → {q.index.max():%Y-%m-%d}; median spread {q.spr.median():.0f} tick, median size bid+ask {q.tot.median():.0f}')
rth = q[(q.index.hour * 60 + q.index.minute >= 570) & (q.index.hour * 60 + q.index.minute <= 960)].copy()
rth['day'] = rth.index.normalize(); rth['m'] = rth.index.hour * 60 + rth.index.minute
# total size vs its trailing 20-session median at the same clock minute (prior sessions only)
piv = rth.pivot(index='day', columns='m', values='tot')
relsz = (piv / piv.rolling(20, min_periods=10).median().shift(1))

# ── Part A ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
t = pd.read_csv(f'{R}/research/programs/out/flags_abkcfg_trades_filled.csv', header=None,
                names=['d', 'setup', 'side', 'tm', 'entry', 'stop', 'target', 'units', 'exit', 'pts', 'usd', 'reason'])
t = t[(t.d >= 20100701) & (t.d <= 20230228)].copy()
t['ts'] = pd.to_datetime(t.d.astype(str) + ' ' + t.tm)
t['sg'] = np.where(t.side == 'LONG', 1, -1)
t['R'] = (t.pts - 0.25) / (t.entry - t.stop).abs()
one = pd.Timedelta(minutes=1)
simb = lambda ts, s: s * (q.imb.get(ts, np.nan) - 0.5)
t['IMB1'] = [simb(ts, s) for ts, s in zip(t.ts, t.sg)]
t['IMB3'] = [np.mean([simb(ts - k * one, s) for k in range(3)]) for ts, s in zip(t.ts, t.sg)]
t['spr'] = [q.spr.get(ts, np.nan) for ts in t.ts]
t['rel'] = [relsz.at[ts.normalize(), ts.hour * 60 + ts.minute] if (ts.normalize() in relsz.index and ts.hour * 60 + ts.minute in relsz.columns) else np.nan for ts in t.ts]
disc = t[t.d <= 20161231]; judge = t[t.d >= 20170101]
yrs = {'disc': (pd.Timestamp('2016-12-31') - pd.Timestamp('2010-07-01')).days / 365.25, 'judge': (pd.Timestamp('2023-02-28') - pd.Timestamp('2017-01-01')).days / 365.25}
L.append('')
L.append(f'== Part A: arm F 1m flags × top-of-book snapshot — {len(t)} trades ({len(disc)} discovery 2010-07..2016-12, {len(judge)} judge 2017-01..2023-02)')
L.append(f'feature coverage: IMB1 {t.IMB1.notna().mean():.0%}, IMB3 {t.IMB3.notna().mean():.0%} | all trades: discovery {disc.R.mean():+.3f} R/trade, judge {judge.R.mean():+.3f} R/trade')
verd = {}
for name in ('IMB1', 'IMB3'):
    cut = disc[name].median(); res = {}
    L.append(f'-- {name}: split at the discovery median {cut:+.4f} — hypothesis: ABOVE (stacked on our side) is better')
    for per, d in (('disc', disc), ('judge', judge)):
        d = d[d[name].notna()]; lo, hi = d[d[name] < cut], d[d[name] >= cut]
        diff = hi.R.mean() - lo.R.mean(); allR = d.R.values; nhi = len(hi)
        perm = np.array([(lambda pm: allR[pm[:nhi]].mean() - allR[pm[nhi:]].mean())(rng.permutation(len(allR))) for _ in range(5000)])
        pv = (perm >= diff).mean()
        ua = ((d.pts - 0.25) * 20).sum() / yrs[per]; uh = ((hi.pts - 0.25) * 20).sum() / yrs[per]
        res[per] = (diff, pv, ua, uh)
        L.append(f'  {per:5s}: above n {len(hi):4d} {hi.R.mean():+.3f} R | below n {len(lo):4d} {lo.R.mean():+.3f} R | above−below {diff:+.3f} R (one-sided p {pv:.3f}) | $/yr per NQ: all {ua:+,.0f}, above-half only {uh:+,.0f}')
    dj, pj, ua, uh = res['judge']; dd = res['disc'][0]
    ok = dj >= 0.15 and pj < 0.05 and dd > 0 and uh >= ua; verd[name] = ok
    L.append(f'  VERDICT {name}: {"PASS" if ok else "FAIL"} — judge diff {dj:+.3f} R (needs ≥ +0.15, p {pj:.3f} < 0.05), discovery sign {"+" if dd > 0 else "−"}, $/yr above-half {uh:+,.0f} vs all {ua:+,.0f}')
L.append('-- description (no PASS)')
for per, d in (('disc', disc), ('judge', judge)):
    a, b = d[d.spr <= 1], d[d.spr > 1]; c, e = d[d.rel >= 1], d[d.rel < 1]
    L.append(f'  {per:5s}: spread ≤ 1 tick n {len(a)} {a.R.mean():+.3f} R | wider n {len(b)} {b.R.mean() if len(b) else np.nan:+.3f} R || size ≥ its 20-session median n {len(c)} {c.R.mean():+.3f} R | thinner n {len(e)} {e.R.mean():+.3f} R')
na = sum(verd.values())
L.append(f'VERDICT Part A (pre-registered): {"PASS" if na == 2 else "candidate (1 of 2)" if na == 1 else "FAIL"} ({na}/2 features)')

# ── Part B ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
print('part B…', flush=True)
c = pd.read_csv(f'{DB}/cache_filled/NQ.csv', header=None, usecols=[0, 4], names=['t', 'c'])
c['day'] = pd.to_datetime(c.t // 86400, unit='D'); c['m'] = (c.t % 86400) // 60
c = c[(c.m >= 570) & (c.m <= 959) & (c.day >= '2010-06-01') & (c.day <= '2023-02-28')]
c['r2'] = np.log(c.c).groupby(c.day).diff() ** 2
g = c.groupby('day')
dd = pd.DataFrame({'n': g.size(), 'rv_day': np.sqrt(g.r2.sum()),
                   'rv_open': np.sqrt(c[c.m <= 584].groupby('day').r2.sum()), 'rv_rest': np.sqrt(c[c.m >= 585].groupby('day').r2.sum())})
dd = dd[(dd.n >= 350) & (dd.rv_open > 0) & (dd.rv_rest > 0)]
lrv = np.log(dd.rv_day)
dd['h1'] = lrv.shift(1); dd['h5'] = lrv.rolling(5).mean().shift(1); dd['h22'] = lrv.rolling(22).mean().shift(1)
dd['lo'] = np.log(dd.rv_open); dd['y'] = np.log(dd.rv_rest)
ob = rth[(rth.m >= 571) & (rth.m <= 585)].groupby('day').agg(tot=('tot', 'mean'), spr=('spr', 'mean'), k=('tot', 'size'))
ob = ob[ob.k >= 10]
dd = dd.join(np.log(ob[['tot', 'spr']]), how='inner')
dd['SIZE'] = dd.tot - dd.tot.rolling(20, min_periods=10).mean().shift(1)
dd['SPRD'] = dd.spr - dd.spr.rolling(20, min_periods=10).mean().shift(1)
dd = dd.dropna(subset=['h1', 'h5', 'h22', 'lo', 'y', 'SIZE', 'SPRD'])
BASE = ['h1', 'h5', 'h22', 'lo']; FULL = BASE + ['SIZE', 'SPRD']
def ols(d, cols):
    X = np.column_stack([np.ones(len(d))] + [d[k].values for k in cols]); y = d.y.values
    b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b
    cov = np.linalg.inv(X.T @ X) * (e @ e) / (len(y) - X.shape[1])
    return b, b / np.sqrt(np.diag(cov))
def pred(d, cols, b): return np.column_stack([np.ones(len(d))] + [d[k].values for k in cols]) @ b
def nw_t(x, lags=5):
    x = np.asarray(x, float); n = len(x); m = x.mean(); u = x - m; v = u @ u / n
    for k in range(1, lags + 1): v += 2 * (1 - k / (lags + 1)) * (u[k:] @ u[:-k]) / n
    return m / np.sqrt(v / n)
fit = dd[dd.index <= '2016-12-31']; jd = dd[dd.index >= '2017-01-01']
L.append('')
L.append(f'== Part B: opening book (09:31-09:45 snapshots) → rest-of-day realised volatility (09:45-15:59) — fit {len(fit)} sessions 2010-16, judge {len(jd)} sessions 2017-01..2023-02')
bb, tb = ols(fit, BASE); bf, tf = ols(fit, FULL); bj, tj = ols(jd, FULL)
L.append('  fit-period coefficients (t): ' + ', '.join(f'{k} {b:+.3f} ({t_:+.1f})' for k, b, t_ in zip(['const'] + FULL, bf, tf)))
L.append('  judge-period refit (signs only): ' + ', '.join(f'{k} {b:+.3f} ({t_:+.1f})' for k, b, t_ in zip(['const'] + FULL, bj, tj)))
def oos(eb, ef, y, ybar):
    sst = ((y - ybar) ** 2).sum()
    return 1 - (eb ** 2).sum() / sst, 1 - (ef ** 2).sum() / sst, nw_t(eb ** 2 - ef ** 2)
eb = jd.y.values - pred(jd, BASE, bb); ef = jd.y.values - pred(jd, FULL, bf)
r2b, r2f, tt = oos(eb, ef, jd.y.values, fit.y.mean())
L.append(f'  frozen fit, out of sample: R² baseline {r2b:.4f} | + SIZE + SPRD {r2f:.4f} | gain {r2f - r2b:+.4f} | squared-error difference t (NW 5) {tt:+.2f}')
for one_f in ('SIZE', 'SPRD'):
    b1, _ = ols(fit, BASE + [one_f]); e1 = jd.y.values - pred(jd, BASE + [one_f], b1)
    L.append(f'     baseline + {one_f} only: R² {1 - (e1 ** 2).sum() / ((jd.y.values - fit.y.mean()) ** 2).sum():.4f} (gain {1 - (e1 ** 2).sum() / ((jd.y.values - fit.y.mean()) ** 2).sum() - r2b:+.4f}, t {nw_t(eb ** 2 - e1 ** 2):+.2f})')
EB, EF, Y = [], [], []
for y_ in range(2017, 2024):
    tr = dd[dd.index.year < y_]; te = dd[dd.index.year == y_]
    if len(te) == 0: continue
    b0, _ = ols(tr, BASE); b1, _ = ols(tr, FULL)
    EB.append(te.y.values - pred(te, BASE, b0)); EF.append(te.y.values - pred(te, FULL, b1)); Y.append(te.y.values)
EB, EF, Y = map(np.concatenate, (EB, EF, Y))
x2b, x2f, xt = oos(EB, EF, Y, fit.y.mean())
L.append(f'  refit yearly (expanding), out of sample: R² baseline {x2b:.4f} | + SIZE + SPRD {x2f:.4f} | gain {x2f - x2b:+.4f} | t {xt:+.2f}')
sz_ok = bf[5] < 0 and bj[5] < 0; sp_ok = bf[6] > 0 and bj[6] > 0
okB = (r2f - r2b) >= 0.01 and tt >= 2.5 and (sz_ok or sp_ok)
L.append(f'VERDICT Part B (pre-registered): {"PASS" if okB else "FAIL"} — out-of-sample R² gain {r2f - r2b:+.4f} (needs ≥ +0.01), t {tt:+.2f} (needs ≥ 2.5); hypothesised sign on both periods: SIZE<0 {"yes" if sz_ok else "no"}, SPRD>0 {"yes" if sp_ok else "no"}')
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
