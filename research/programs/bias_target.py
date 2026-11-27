#!/usr/bin/env python3
"""bias_target.py — research/preregistered/2026-11-09_bias_target.md. Short-term BIAS (probability NQ is higher H min later) and TARGET
(q50 favourable excursion) at 22 decision points a day, walk-forward 2015-2026, graded on B1-B4. Read-only."""
import math, sys, numpy as np, pandas as pd
from numba import njit
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from bias_features import load, features, FEATS
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
DECS = list(range(15, 331, 15))          # minute offsets from 09:30: 09:45 … 15:00
HORIZONS = (('30m', 30), ('60m', 60), ('close', None))

NQ = load('NQ'); ES = load('ES')
M = NQ['M']; o, h, l, c = M['o'], M['h'], M['l'], M['c']; dates = NQ['dates']
nd = len(dates)
D = features(NQ, ES, np.tile(np.arange(nd), len(DECS)), np.repeat(DECS, nd), HORIZONS)
D = D.dropna(subset=['atr', 'mv_open', 'gap', 'pdh']).sort_values(['day', 'k']).reset_index(drop=True)
print(f'decision rows {len(D):,} over {D.day.nunique():,} days ({dates[0]} → {dates[-1]})', flush=True)

@njit(cache=True)
def walk(h, l, c, day, k, e, dr, dist, flat):
    n = len(day); pts = np.full(n, np.nan); last_day = -1; last_exit = -1
    for r in range(n):
        if flat and day[r] == last_day and k[r] <= last_exit: continue
        d = day[r]; P = c[d, k[r] - 1]; tg = P + dr[r] * dist[r]; st = P - dr[r] * dist[r]; x = np.nan; xi = e[r]
        for j in range(k[r], e[r] + 1):
            if (dr[r] == 1 and l[d, j] <= st) or (dr[r] == -1 and h[d, j] >= st): x = st; xi = j; break
            if (dr[r] == 1 and h[d, j] >= tg) or (dr[r] == -1 and l[d, j] <= tg): x = tg; xi = j; break
        if np.isnan(x): x = c[d, e[r]]
        pts[r] = dr[r] * (x - P); last_day = d; last_exit = xi
    return pts

def tstat(x): x = np.asarray(x); return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
PER = (('2015-19', 2015, 2019), ('2020-26', 2020, 2026))
rng = np.random.default_rng(20261109)
report = []; preds_all = []
for hn, H in HORIZONS:
    y = (D[f'fwd_{hn}'] > 0).astype(int).values; upa = (D[f'up_{hn}'] / D.atr).values; dna = (D[f'dn_{hn}'] / D.atr).values
    X = D[FEATS].values
    P_hgb = np.full(len(D), np.nan); P_lr = np.full(len(D), np.nan); P_sh = np.full(len(D), np.nan)
    TU = np.full(len(D), np.nan); TD = np.full(len(D), np.nan); NU = np.full(len(D), np.nan); ND = np.full(len(D), np.nan); THR = np.full(len(D), np.nan)
    for Y in range(2015, 2027):
        tr = (D.year < Y).values; te = (D.year == Y).values
        if te.sum() == 0: continue
        clf = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0, random_state=0)
        clf.fit(X[tr], y[tr]); P_hgb[te] = clf.predict_proba(X[te])[:, 1]
        THR[te] = np.quantile(np.abs(clf.predict_proba(X[tr])[:, 1] - 0.5), 0.90)
        Xi = np.nan_to_num(X); sc = StandardScaler().fit(Xi[tr]); lr = LogisticRegression(max_iter=500).fit(sc.transform(Xi[tr]), y[tr])
        P_lr[te] = lr.predict_proba(sc.transform(Xi[te]))[:, 1]
        # leakage check: labels shuffled by whole day
        dd = D.day.values[tr]; ud = np.unique(dd); perm = dict(zip(ud, rng.permutation(ud)))
        ymap = pd.Series(y[tr], index=[D.day.values[tr], D.k.values[tr]])
        ysh = ymap.reindex(list(zip([perm[x] for x in dd], D.k.values[tr]))).fillna(0).astype(int).values
        P_sh[te] = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0, random_state=0).fit(X[tr], ysh).predict_proba(X[te])[:, 1]
        for arr, tgt in ((TU, upa), (TD, dna)):
            q = HistGradientBoostingRegressor(loss='quantile', quantile=0.5, max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200, random_state=0)
            arr[te] = q.fit(X[tr], tgt[tr]).predict(X[te])
        med = pd.DataFrame({'k': D.k.values[tr], 'u': upa[tr], 'd': dna[tr]}).groupby('k').median()
        NU[te] = med.u.reindex(D.k.values[te]).values; ND[te] = med.d.reindex(D.k.values[te]).values
        print(f'  {hn} {Y} done', flush=True)
    W = D[['date', 'day', 'k', 'year', 'P', 'atr', 'mv_open', 'vwap_d', f'fwd_{hn}', f'up_{hn}', f'dn_{hn}', f'e_{hn}']].copy()
    W['p'] = P_hgb; W['p_lr'] = P_lr; W['p_sh'] = P_sh; W['tu'] = TU; W['td'] = TD; W['nu'] = NU; W['nd'] = ND; W['thr'] = THR; W['y'] = y
    W = W[W.p.notna()].reset_index(drop=True)
    W['dir'] = np.where(W.p >= 0.5, 1, -1)
    W['tgt_atr'] = np.where(W.dir == 1, W.tu, W.td); W['dist'] = np.maximum(W.tgt_atr * W.atr, 2.0)
    W['hit'] = np.where(W.dir == 1, W[f'up_{hn}'], W[f'dn_{hn}']) >= W.dist
    sig = W[np.abs(W.p - 0.5) >= W.thr].reset_index(drop=True)
    pts = walk(h, l, c, sig.day.values.astype(np.int64), sig.k.values.astype(np.int64), sig[f'e_{hn}'].values.astype(np.int64),
               sig.dir.values.astype(np.int64), sig.dist.values, True)
    sig['pts'] = pts; tk = sig[sig.pts.notna()].reset_index(drop=True)
    rd = rng.choice([-1, 1], len(tk)).astype(np.int64)
    tk['pts_rand'] = walk(h, l, c, tk.day.values.astype(np.int64), tk.k.values.astype(np.int64), tk[f'e_{hn}'].values.astype(np.int64), rd, tk.dist.values, False)
    for pn, a, b in PER:
        w = W[(W.year >= a) & (W.year <= b)]; t = tk[(tk.year >= a) & (tk.year <= b)]
        auc = roc_auc_score(w.y, w.p); auc_lr = roc_auc_score(w.y, w.p_lr); auc_sh = roc_auc_score(w.y, w.p_sh)
        auc_mom = roc_auc_score(w.y, w.mv_open); auc_vw = roc_auc_score(w.y, w.vwap_d)
        conf = np.abs(w.p - 0.5); top = w[conf >= conf.quantile(0.9)]
        cal_gap = (top.y.mean() - top.p.mean()) if True else 0
        # calibration in the bias direction: realised share in the predicted direction vs mean predicted confidence
        top_dir = np.where(top.p >= 0.5, top.y, 1 - top.y).mean(); top_conf = np.maximum(top.p, 1 - top.p).mean()
        upw = w[f'up_{hn}'] / w.atr; dnw = w[f'dn_{hn}'] / w.atr
        pin_m = 0.5 * (np.abs(upw - w.tu).mean() + np.abs(dnw - w.td).mean()); pin_n = 0.5 * (np.abs(upw - w.nu).mean() + np.abs(dnw - w.nd).mean())
        R1 = (t.pts - 1.0) / t.dist; R25 = (t.pts - 0.25) / t.dist; Rr = (t.pts_rand - 1.0) / t.dist
        report.append(dict(h=hn, period=pn, auc=auc, auc_lr=auc_lr, auc_shuffled=auc_sh, auc_mom=auc_mom, auc_vwap=auc_vw,
                           top_dec_conf=top_conf, top_dec_real=top_dir, tgt_hit=w.hit.mean(), tgt_pts=w.dist.mean(), pin_model=pin_m, pin_naive=pin_n,
                           trades=len(t), tr_per_day=len(t) / max(w.day.nunique(), 1), win=(t.pts > 1.0).mean(), R_1pt=R1.mean(), t_1pt=tstat(R1),
                           R_025=R25.mean(), R_rand=Rr.mean(), pts_avg=t.pts.mean()))
    preds_all.append(W.assign(h=hn)[['h', 'date', 'k', 'P', 'atr', 'p', 'p_lr', 'tu', 'td', 'nu', 'nd', 'y', 'dir', 'dist', 'hit']])
    tk.to_csv(f'{OUT}/bias_target_trades_{hn}.csv', index=False)
    # calibration table, all test years
    W['bin'] = pd.cut(W.p, [0, .4, .45, .48, .5, .52, .55, .6, 1])
    print(f'\n[{hn}] calibration (test years 2015-26): predicted bin → n, mean p, realised up-rate, mean signed fwd move (pts)')
    print(W.groupby('bin', observed=True).agg(n=('y', 'size'), p=('p', 'mean'), up=('y', 'mean'), fwd=(f'fwd_{hn}', 'mean')).round(3).to_string())
    if hn == 'close':
        X_all = np.nan_to_num(D[FEATS].values); sc = StandardScaler().fit(X_all); lr = LogisticRegression(max_iter=500).fit(sc.transform(X_all), (D['fwd_close'] > 0).astype(int))
        print('logistic coefficients (all years, to-close, standardized): ' + ', '.join(f'{n} {v:+.3f}' for n, v in sorted(zip(FEATS, lr.coef_[0]), key=lambda z: -abs(z[1]))))

Rp = pd.DataFrame(report)
pd.set_option('display.width', 260); pd.set_option('display.max_columns', 40)
print('\n' + Rp.round(3).to_string(index=False))
print('\nGRADES (preregistered/2026-11-09_bias_target.md)')
for hn, g in Rp.groupby('h', sort=False):
    b1 = all((g.auc >= 0.53) & (g.auc - g.auc_mom >= 0.01)); b2 = all(np.abs(g.top_dec_real - g.top_dec_conf) <= 0.03)
    b3 = all((g.tgt_hit >= 0.45) & (g.tgt_hit <= 0.55) & (g.pin_model <= g.pin_naive))
    c2 = g[g.period == '2020-26'].iloc[0]; b4 = all((g.R_1pt >= 0.10) & (g.R_1pt > g.R_rand)) and c2.t_1pt >= 2
    print(f'  {hn:6s} B1 {"PASS" if b1 else "fail"}  B2 {"PASS" if b2 else "fail"}  B3 {"PASS" if b3 else "fail"}  B4 {"PASS" if b4 else "fail"}  → {"PASS" if b1 and b2 and b3 and b4 else "FAIL"}')
Rp.to_csv(f'{OUT}/bias_target_report.csv', index=False)
pd.concat(preds_all).to_csv(f'{OUT}/bias_target_preds.csv.gz', index=False, compression='gzip')
