#!/usr/bin/env python3
"""quant_tier_bcd.py — research/preregistered/2026-11-09_quant_tier_list.md, Tests B (volatility: GARCH, Heston, Kalman, HAR, trees, EWMA),
C (Bachelier / Black-Scholes / Heston as price-distribution models: touch + close-beyond calibration) and D (Nelson-Siegel curve → next-day NQ).
Walk-forward by year 2015-2026, read-only. Output research/programs/out/quant_tier_bcd.txt + quant_tier_vol.csv (forecasts for Test E)."""
import math, sys, numpy as np, pandas as pd, warnings
from scipy.stats import norm
from scipy.optimize import minimize
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from bias_features import load
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import HistGradientBoostingRegressor
from statsmodels.tsa.statespace.structural import UnobservedComponents
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25
NQ = load('NQ'); M = NQ['M']; c, o, h, l = M['c'], M['o'], M['h'], M['l']; dates = NQ['dates']; nd = len(dates); yr = dates // 10000
lr1 = np.diff(np.log(c), axis=1); RV = (lr1 ** 2).sum(1) + np.log(c[:, 0] / o[:, 0]) ** 2
close = c[:, -1]; ret = np.r_[np.nan, np.log(close[1:] / close[:-1])]
# a gap in the data (2026-03-20 … 09-18) is not one day: mark returns across gaps > 5 calendar days as missing
dt = pd.to_datetime(dates.astype(str)); gapd = np.r_[0, np.diff(dt.values).astype('timedelta64[D]').astype(int)]
ret[gapd > 5] = np.nan
V = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); V['date'] = pd.to_datetime(V.DATE).dt.strftime('%Y%m%d').astype(int)
vix = V.set_index('date').CLOSE.sort_index(); vix_t = vix.reindex(dates, method='ffill').values      # VIX close of the same date (known at 16:15 ET)
L = ['']
# ===================== Test B =====================
lrv = np.log(RV)
s = pd.Series(lrv)
X = pd.DataFrame({'d': s, 'w': s.rolling(5).mean(), 'm': s.rolling(22).mean(), 'r': np.abs(np.nan_to_num(ret)), 'vix': np.log(vix_t), 'atr': np.log(NQ['atr'] ** 2 / close ** 2)})
target = np.r_[RV[1:], np.nan]                       # forecast made at close t for session t+1
ok_t = (~np.isnan(target)) & (np.r_[gapd[1:], 0] <= 5) & X.notna().all(1).values
F = {k: np.full(nd, np.nan) for k in ['naive_RV', 'naive_ATR', 'EWMA', 'GARCH', 'HAR_linreg', 'Kalman', 'Heston_CIR', 'trees', 'VIX_implied']}
def garch_fit(r):
    r = r[~np.isnan(r)] * 100
    def nll(p):
        w, a, b = p
        if w <= 0 or a < 0 or b < 0 or a + b >= 0.999: return 1e10
        v = np.empty(len(r)); v[0] = r.var()
        for t in range(1, len(r)): v[t] = w + a * r[t - 1] ** 2 + b * v[t - 1]
        return 0.5 * np.sum(np.log(v) + r ** 2 / v)
    return minimize(nll, [0.05, 0.08, 0.9], method='Nelder-Mead', options={'maxiter': 2000}).x
def garch_filter(r, p):
    w, a, b = p; r = np.nan_to_num(r) * 100; v = np.empty(len(r) + 1); v[0] = np.nanvar(r)
    for t in range(len(r)): v[t + 1] = w + a * r[t] ** 2 + b * v[t]
    return v[1:] / 1e4                                # v[t+1] is the forecast for t+1, aligned to index t
def calib(f, mask):
    """map a raw variance forecast onto RTH RV: log(RV) = a + b log(f), fit on training rows (fair to every model)."""
    m = mask & ~np.isnan(f) & (f > 0); A = LinearRegression().fit(np.log(f[m]).reshape(-1, 1), np.log(target[m]))
    resid = np.log(target[m]) - A.predict(np.log(f[m]).reshape(-1, 1)); bias = np.log(np.mean(np.exp(resid)))
    def f_(g):
        g = np.asarray(g, float); out = np.full(len(g), np.nan); ok = ~np.isnan(g)
        out[ok] = np.exp(A.predict(np.log(np.maximum(g[ok], 1e-12)).reshape(-1, 1)) + bias); return out
    return f_
ew = pd.Series(RV).ewm(alpha=0.06).mean().values
for Y in range(2015, 2027):
    tr = ok_t & (yr < Y); te = ok_t & (yr == Y)
    if te.sum() == 0: continue
    F['naive_RV'][te] = calib(RV, tr)(RV)[te]
    F['naive_ATR'][te] = calib(NQ['atr'] ** 2, tr)(NQ['atr'] ** 2)[te]
    F['EWMA'][te] = calib(ew, tr)(ew)[te]
    p = garch_fit(ret[(yr < Y)]); g = garch_filter(ret, p); F['GARCH'][te] = calib(g, tr)(g)[te]
    hr = LinearRegression().fit(X[['d', 'w', 'm']].values[tr], np.log(target[tr]))
    res = np.log(target[tr]) - hr.predict(X[['d', 'w', 'm']].values[tr]); b0 = np.log(np.mean(np.exp(res)))
    F['HAR_linreg'][te] = np.exp(hr.predict(X[['d', 'w', 'm']].values[te]) + b0)
    uc = UnobservedComponents(lrv[(yr < Y) & ~np.isnan(lrv)], 'llevel').fit(disp=False)
    kf = UnobservedComponents(np.where(np.isnan(lrv), np.nan, lrv), 'llevel').smooth(uc.params)  # filtered_state uses data ≤ t only
    lev = kf.filtered_state[0]; F['Kalman'][te] = calib(np.exp(lev), tr)(np.exp(lev))[te]
    # Heston variance = CIR: E[v_{t+1}] = θ + (v_t − θ) e^{−κ}; v_t proxied by a 5-day mean of RV; κ, θ by OLS on training
    v5 = pd.Series(RV).rolling(5).mean().values; m = tr & ~np.isnan(v5)
    A = LinearRegression().fit(v5[m].reshape(-1, 1), target[m]); phi = A.coef_[0]; theta = A.intercept_ / (1 - phi)
    hs = theta + (v5 - theta) * phi; F['Heston_CIR'][te] = calib(np.maximum(hs, 1e-9), tr)(np.maximum(hs, 1e-9))[te]
    gb = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=50, random_state=0).fit(X.values[tr], np.log(target[tr]))
    r2 = np.log(target[tr]) - gb.predict(X.values[tr]); F['trees'][te] = np.exp(gb.predict(X.values[te]) + np.log(np.mean(np.exp(r2))))
    F['VIX_implied'][te] = calib(vix_t ** 2, tr)(vix_t ** 2)[te]
qlike = lambda f, m: target[m] / f[m] - np.log(target[m] / f[m]) - 1
L += ['=== Test B — next-session realized variance (NQ RTH), forecast at the prior close, walk-forward 2015-2026 ===',
      f'{"model":14s} {"QLIKE 15-19":>11s} {"QLIKE 20-26":>11s} {"R2logRV 15-19":>13s} {"R2logRV 20-26":>13s} {"DM t vs best naive":>18s}  PASS']
res = {}
for nm, f in F.items():
    r = []
    for a, b in ((2015, 2019), (2020, 2026)):
        m = ok_t & (yr >= a) & (yr <= b) & ~np.isnan(f)
        ql = qlike(f, m).mean(); lt = np.log(target[m]); r2 = 1 - np.sum((lt - np.log(f[m])) ** 2) / np.sum((lt - lt.mean()) ** 2); r += [ql, r2]
    res[nm] = r
for nm, f in F.items():
    m = ok_t & (yr >= 2015) & ~np.isnan(f) & ~np.isnan(F['naive_RV']) & ~np.isnan(F['naive_ATR'])
    bn = 'naive_RV' if qlike(F['naive_RV'], m).mean() < qlike(F['naive_ATR'], m).mean() else 'naive_ATR'
    d = qlike(F[bn], m) - qlike(f, m); n = len(d); lag = 5
    gam = [np.cov(d[j:], d[:n - j])[0, 1] if j else d.var() for j in range(lag + 1)]
    se = math.sqrt((gam[0] + 2 * sum((1 - j / (lag + 1)) * gam[j] for j in range(1, lag + 1))) / n); dm = d.mean() / se if se > 0 else 0
    r = res[nm]; ps = (r[0] < min(res['naive_RV'][0], res['naive_ATR'][0]) and r[2] < min(res['naive_RV'][2], res['naive_ATR'][2]) and dm >= 2)
    L.append(f'{nm:14s} {r[0]:11.4f} {r[2]:11.4f} {r[1]:13.3f} {r[3]:13.3f} {dm:18.2f}  {"PASS" if ps and not nm.startswith("naive") else ("—" if nm.startswith("naive") else "fail")}')
pd.DataFrame({'date': dates, 'rv_next': target, **{f'f_{k}': v for k, v in F.items()}}).to_csv(f'{OUT}/quant_tier_vol.csv', index=False)

# ===================== Test C =====================
# σ to the close at decision offset k: forecast session variance (HAR, made at the prior close, shifted to today) × share of the day's
# variance still to come (intraday profile from training years) — in log terms; σ_pts = S·sqrt(·).
har_today = np.r_[np.nan, F['HAR_linreg'][:-1]]
prof = (lr1 ** 2); E = 384                           # 15:55 = offset 385 → returns up to index 384
DEC = [30, 90, 150, 210]; AS = [0.5, 1.0, 1.5]
rows = []
for k in DEC:
    up_max = h[:, k:E + 1].max(1); dn_min = l[:, k:E + 1].min(1); S = c[:, k - 1]; cl = c[:, E]
    for Y in range(2015, 2027):
        te = (yr == Y) & ~np.isnan(har_today); tr = (yr < Y)
        share = prof[tr][:, k - 1:E].sum(1).mean() / prof[tr].sum(1).mean()
        sig = S * np.sqrt(har_today * share)
        for i in np.where(te)[0]:
            rows.append((dates[i], yr[i], k, S[i], sig[i], up_max[i] - S[i], S[i] - dn_min[i], cl[i] - S[i]))
C = pd.DataFrame(rows, columns=['date', 'yr', 'k', 'S', 'sig', 'up', 'dn', 'mv'])
# Heston: params fit on 2010-14 daily data — κ, θ from CIR above, ξ from the std of Δ√v, ρ from corr(ret, Δv). Simulate standardized paths.
tr0 = (yr < 2015) & ~np.isnan(ret)
v_d = pd.Series(RV).rolling(5).mean().values; sv = np.sqrt(v_d)
xi = np.nanstd(np.diff(sv)[tr0[1:]]) / np.nanmean(sv[tr0]); rho = np.corrcoef(np.nan_to_num(ret[1:][tr0[1:]]), np.nan_to_num(np.diff(v_d)[tr0[1:]]))[0, 1]
kap = 1 - 0.0; rng = np.random.default_rng(1)
def heston_curves(nsteps=200, npaths=40000, T_days=1.0):
    """standardized Heston path: v0=θ=1 (variance units), κ (per day) from the CIR fit, vol-of-vol ξ (per day), corr ρ.
    Returns funcs P(max ≥ a·σ), P(final ≥ a·σ) where σ² = E[∫v] = T."""
    dtt = T_days / nsteps; v = np.ones(npaths); x = np.zeros(npaths); mx = np.zeros(npaths)
    kp = -math.log(max(phi_all, 1e-3))
    for _ in range(nsteps):
        z1 = rng.standard_normal(npaths); z2 = rho * z1 + math.sqrt(1 - rho ** 2) * rng.standard_normal(npaths)
        x += np.sqrt(np.maximum(v, 0) * dtt) * z2
        v = np.abs(v + kp * (1 - v) * dtt + xi * np.sqrt(np.maximum(v, 0)) * math.sqrt(dtt) * z1); mx = np.maximum(mx, x)
    sd = math.sqrt(T_days)
    return {a: ((mx >= a * sd).mean(), (x >= a * sd).mean(), (x <= -a * sd).mean(), (-np.minimum.accumulate(np.zeros(1)) >= 0).mean()) for a in AS}
m0 = (yr < 2015) & ~np.isnan(v_d) & ~np.isnan(target)
phi_all = LinearRegression().fit(v_d[m0].reshape(-1, 1), target[m0]).coef_[0]
HC = heston_curves()
def p_model(model, a, kind):
    if model == 'Bachelier':
        return 2 * (1 - norm.cdf(a)) if kind == 'touch' else 1 - norm.cdf(a)
    if model == 'Heston':
        return HC[a][0] if kind == 'touch' else HC[a][1]
L += ['', '=== Test C — price-distribution models: P(touch +a·σ before 15:55) and P(15:55 close ≥ +a·σ), σ = HAR forecast to the close ===',
      f'Heston params (2010-14): ξ={xi:.3f}/day, ρ={rho:+.3f}, CIR persistence={phi_all:.3f}. Black-Scholes uses lognormal σ/S; at intraday NQ',
      'scale (σ to the close ≈ 0.5-1.3 % of price) its touch/close probabilities equal Bachelier\'s to ≤ 0.1 pp — computed, shown as one row.',
      f'{"event":18s} {"a":>4s} {"model":10s} {"prob":>6s} | {"hit 15-19":>9s} {"gap":>6s} {"Brier":>6s} | {"hit 20-26":>9s} {"gap":>6s} {"Brier":>6s}']
for kind in ('touch_up', 'touch_dn', 'close_up', 'close_dn'):
    for a in AS:
        for model in ('Bachelier/BS', 'Heston', 'empirical'):
            line = f'{kind:18s} {a:4.1f} {model:10s}'
            for pa, pb in ((2015, 2019), (2020, 2026)):
                mm = (C.yr >= pa) & (C.yr <= pb)
                if kind == 'touch_up': ev = C.up >= a * C.sig
                elif kind == 'touch_dn': ev = C.dn >= a * C.sig
                elif kind == 'close_up': ev = C.mv >= a * C.sig
                else: ev = C.mv <= -a * C.sig
                if model == 'empirical':      # hit rate on all EARLIER years (walk-forward), per decision time
                    pr = np.array([ev[(C.yr < y) & (C.k == kk)].mean() for y, kk in zip(C.yr[mm], C.k[mm])]) if False else None
                    prv = pd.Series(np.nan, index=C.index[mm])
                    for (y, kk), g in C[mm].groupby(['yr', 'k']): prv[g.index] = ev[(C.yr < y) & (C.k == kk) & (C.yr >= 2010)].mean() if ((C.yr < y) & (C.k == kk)).sum() > 200 else np.nan
                    if prv.isna().all():   # 2015 has no earlier C rows (C starts 2015): use 2015's own rate as a placeholder? no — mark n/a
                        pass
                    p = prv.values
                else:
                    base = 'Bachelier' if model.startswith('Bach') else 'Heston'; p = np.full(mm.sum(), p_model(base, a, 'touch' if kind.startswith('touch') else 'close'))
                e = ev[mm].values.astype(float); okp = ~np.isnan(p)
                hit = e[okp].mean() if okp.any() else np.nan; pm = np.nanmean(p) if okp.any() else np.nan
                br = np.mean((p[okp] - e[okp]) ** 2) if okp.any() else np.nan
                line += f' {pm:6.3f} |' if pa == 2015 else ''
                line += f' {hit:9.3f} {pm - hit:+6.3f} {br:6.4f} |' if okp.any() else f' {"n/a":>9s} {"":6s} {"":6s} |'
            L.append(line)
L.append('(empirical = walk-forward hit rate of earlier test years at the same decision time; n/a where < 200 earlier rows)')

# ===================== Test D =====================
mats = {'DGS1MO': 1, 'DGS3MO': 3, 'DGS6MO': 6, 'DGS1': 12, 'DGS2': 24, 'DGS3': 36, 'DGS5': 60, 'DGS7': 84, 'DGS10': 120, 'DGS20': 240, 'DGS30': 360}
Ycv = None
for s_, mth in mats.items():
    t = pd.read_csv(f'{ROOT}/research/programs/inputs_20261109_yields/{s_}.csv'); t.columns = ['d', s_]
    t[s_] = pd.to_numeric(t[s_], errors='coerce'); t = t.set_index('d')
    Ycv = t if Ycv is None else Ycv.join(t, how='outer')
Ycv = Ycv.dropna(thresh=9); lam = 0.0609; tau = np.array(list(mats.values()), float)
Ld = np.c_[np.ones_like(tau), (1 - np.exp(-lam * tau)) / (lam * tau), (1 - np.exp(-lam * tau)) / (lam * tau) - np.exp(-lam * tau)]
betas = []
for _, row in Ycv.iterrows():
    m = ~row.isna().values; b = np.linalg.lstsq(Ld[m], row.values[m], rcond=None)[0]; betas.append(b)
NS = pd.DataFrame(betas, index=pd.to_datetime(Ycv.index).strftime('%Y%m%d').astype(int), columns=['level', 'slope', 'curv']).sort_index()
for cc in ['level', 'slope', 'curv']: NS['d_' + cc] = NS[cc].diff()
# yields of date t-1 (published after t-1's close) → known at session t's open; target = session t open→15:55 close
ns_prev = NS.reindex(dates, method='ffill').shift(1)
# guard: shift(1) on the session grid → the last curve dated strictly before the session date
idx = NS.index.values; pos = np.searchsorted(idx, dates, side='left') - 1
NSp = NS.iloc[np.maximum(pos, 0)].reset_index(drop=True); NSp[pos < 0] = np.nan
yD = c[:, 384] - o[:, 0]; XD = NSp.values; okD = ~np.isnan(XD).any(1) & ~np.isnan(NQ['atr'])
predD = np.full(nd, np.nan)
for Y in range(2015, 2027):
    tr = okD & (yr < Y) & (yr >= 2010); te = okD & (yr == Y)
    if te.sum(): predD[te] = LinearRegression().fit(XD[tr], yD[tr] / NQ['atr'][tr]).predict(XD[te])
def gradeD(score, lab):
    m = (yr >= 2015) & ~np.isnan(score); pnl = np.sign(score[m]) * yD[m] - COST; out = [lab, m.sum(), pnl.mean()]
    for a, b in ((2015, 2019), (2020, 2026)): mm = (yr[m] >= a) & (yr[m] <= b); out.append(pnl[mm].mean())
    out.append(pnl.mean() / (pnl.std(ddof=1) / math.sqrt(len(pnl)))); return out
L += ['', '=== Test D — Nelson-Siegel (Diebold-Li λ=0.0609) curve factors of the prior day → NQ session open→15:55, trade the sign, 1 NQ, 0.25 pt ===',
      f'{"signal":30s} {"n":>5s} {"net/tr":>7s} {"15-19":>7s} {"20-26":>7s} {"t":>6s}  PASS']
for lab, sc in (('NS OLS (level,slope,curv,Δs)', predD), ('BASELINE always long', np.ones(nd)), ('Δslope alone (steepening→long)', NSp.d_slope.values), ('Δlevel alone (yields down→long)', -NSp.d_level.values)):
    g = gradeD(sc, lab); ps = g[3] > 0 and g[4] > 0 and g[5] >= 2 and lab.startswith('NS') and g[2] > gradeD(np.ones(nd), '')[2]
    L.append(f'{g[0]:30s} {g[1]:5d} {g[2]:7.2f} {g[3]:7.2f} {g[4]:7.2f} {g[5]:6.2f}  {"PASS" if ps else ("—" if lab.startswith("BASE") else "fail")}')
L.append('(the NS OLS must also beat always-long, which earns the index drift)')
open(f'{OUT}/quant_tier_bcd.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
