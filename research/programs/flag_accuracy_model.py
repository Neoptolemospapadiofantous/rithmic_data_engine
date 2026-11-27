#!/usr/bin/env python3
"""flag_accuracy_model.py — research/preregistered/2026-11-08_flag_accuracy_model.md. Read-only.
argv: 1R-target export (FEAT=1), pole-target export (FEAT=1). Gradient boosting / logistic / 30-minute shape kNN, strict split + walk-forward,
50 within-year label shuffles as the null."""
import sys, math, numpy as np, pandas as pd, warnings
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
ROOT = '/home/theone/Desktop/rithmic_engine'
FC = ['tf', 'reg_min', 'pole_bars', 'flag_bars', 'pole_x_bar', 'pull', 'flag_range', 'wick', 'close_pos', 'pole_up', 'straight', 'vwap_dist', 'risk_x_bar']
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason'] + FC
def load(p):
    T = pd.read_csv(p, header=None, names=COLS); T['dir'] = np.where(T.side == 'LONG', 1, -1); T['risk'] = (T.entry - T.stop).abs()
    T = T[T.risk > 0].copy(); T['entry_min'] = T.hhmm.str[:2].astype(int) * 60 + T.hhmm.str[3:].astype(int); return T.reset_index(drop=True)
T = load(sys.argv[1]); P = load(sys.argv[2])
T['y'] = (T.reason == 'target').astype(int)
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
d = pd.to_datetime(B.t, unit='s'); B['date'] = d.dt.strftime('%Y%m%d').astype(int); B['m'] = d.dt.hour * 60 + d.dt.minute
ATR = {int(a): float(b) for a, b in (l.strip().split(',') for l in open(f'{ROOT}/research/programs/inputs_20261106/nq_atr_edge_lab.csv'))}
rth = B[(B.m >= 570) & (B.m < 960)]; close16 = rth.groupby('date').c.last(); pc = close16.shift(1)
O = rth[rth.m < 585].groupby('date').agg(hi=('h', 'max'), lo=('l', 'min'), o=('o', 'first'))
dates = sorted(O.index); nxt = dict(zip(dates, dates[1:]))
ev = B[B.m >= 1080].copy(); ev['date'] = ev.date.map(nxt); onb = pd.concat([ev.dropna(subset=['date']), B[B.m < 570]]); onb['date'] = onb.date.astype(int)
ON = onb.groupby('date').agg(hi=('h', 'max'), lo=('l', 'min'))
DD = pd.DataFrame(index=O.index); DD['or15'] = (O.hi - O.lo) / O.o; DD['on'] = (ON.hi - ON.lo).reindex(DD.index) / O.o
for c in ('or15', 'on'): DD[c + '_n'] = DD[c] / DD[c].shift(1).rolling(60).median()
V = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); V['date'] = pd.to_datetime(V.DATE).dt.strftime('%Y%m%d').astype(int); V = V.set_index('date').CLOSE.sort_index()
vch = V.pct_change()
def prior(s, dd): i = s.index.searchsorted(dd) - 1; return s.iloc[i] if i >= 0 else np.nan
# per-day minute volume table for relative volume (same clock minutes, previous 20 sessions)
vol = rth.pivot_table(index='date', columns='m', values='v', aggfunc='sum').sort_index()
cumv = vol.cumsum(axis=1); base = cumv.shift(1).rolling(20, min_periods=10).mean()
Bidx = {dd: g for dd, g in B[B.date.isin(set(T.date))].groupby('date')}
def feats(X):
    out = {k: [] for k in ('stop_atr', 'gap_atr', 'open_move_atr', 'm60_atr', 'range_so_far_atr', 'or15_n', 'on_n', 'sess_rvol', 'vix_prev', 'vix_chg1', 'trade_no', 'weekday', 'shape')}
    X = X.copy(); X['trade_no'] = X.groupby('date').cumcount() + 1
    for r in X.itertuples():
        a = ATR.get(r.date, np.nan); g = Bidx.get(r.date); s = r.dir
        g2 = g[(g.m >= 570) & (g.m < r.entry_min)] if g is not None else None
        o930 = g2.o.iloc[0] if g2 is not None and len(g2) else np.nan; last = g2.c.iloc[-1] if g2 is not None and len(g2) else np.nan
        c60 = g2[g2.m <= r.entry_min - 60].c if g2 is not None else pd.Series(dtype=float)
        out['stop_atr'].append(r.risk / a); out['gap_atr'].append(s * (o930 - pc.get(r.date, np.nan)) / a)
        out['open_move_atr'].append(s * (last - o930) / a); out['m60_atr'].append(s * (last - (c60.iloc[-1] if len(c60) else o930)) / a)
        out['range_so_far_atr'].append((g2.h.max() - g2.l.min()) / a if g2 is not None and len(g2) else np.nan)
        out['or15_n'].append(DD.or15_n.get(r.date, np.nan)); out['on_n'].append(DD.on_n.get(r.date, np.nan))
        mm = r.entry_min - 1
        try: out['sess_rvol'].append(cumv.at[r.date, mm] / base.at[r.date, mm])
        except Exception: out['sess_rvol'].append(np.nan)
        out['vix_prev'].append(prior(V, r.date)); out['vix_chg1'].append(prior(vch, r.date)); out['trade_no'].append(r.trade_no)
        out['weekday'].append(pd.Timestamp(str(r.date)).dayofweek)
        prev = g[g.m < r.entry_min].c.values[-31:] if g is not None else []
        out['shape'].append(s * np.diff(prev) / a if len(prev) == 31 else np.full(30, np.nan))
    for k, v in out.items():
        if k != 'shape': X[k] = v
    return X, np.vstack(out['shape'])
T, SH = feats(T)
FEATS = FC + ['entry_min', 'stop_atr', 'gap_atr', 'open_move_atr', 'm60_atr', 'range_so_far_atr', 'or15_n', 'on_n', 'sess_rvol', 'vix_prev', 'vix_chg1', 'trade_no', 'weekday', 'dir']
ok = ~np.isnan(SH).any(axis=1) & T[FEATS].notna().all(axis=1).values
T = T[ok].reset_index(drop=True); SH = SH[ok]; X = T[FEATS].values; y = T.y.values; yr = (T.date // 10000).values
print(f'flags with complete features: {len(T)} (1R target, win rate {100*y.mean():.1f}%)')
def m_gb(): return HistGradientBoostingClassifier(max_depth=3, max_iter=150, learning_rate=0.05, min_samples_leaf=30, random_state=0)
def m_lr(): return make_pipeline(StandardScaler(), LogisticRegression(C=0.3, max_iter=2000))
def knn_p(tr, te, ytr, k=50):
    d = ((SH[te][:, None, :] - SH[tr][None, :, :]) ** 2).sum(-1); nn = np.argsort(d, axis=1)[:, :k]; return ytr[nn].mean(1)
def predict(kind, tr, te, ytr):
    if kind == 'knn': return knn_p(tr, te, ytr)
    m = m_gb() if kind == 'gb' else m_lr(); m.fit(X[tr], ytr); return m.predict_proba(X[te])[:, 1]
def schemes(yy):
    yield 'strict', [(np.where(T.date <= 20191231)[0], np.where(T.date >= 20200101)[0])]
    yield 'walk-fwd', [(np.where(yr < Y)[0], np.where(yr == Y)[0]) for Y in range(2016, 2027)]
def run(kind, yy):
    res = {}
    for nm, splits in schemes(yy):
        ps, idx = [], []
        for tr, te in splits: ps.append(predict(kind, tr, te, yy[tr])); idx.append(te)
        res[nm] = (np.concatenate(ps), np.concatenate(idx))
    return res
rng = np.random.default_rng(20261108)
def shuffled():
    yy = y.copy()
    for Y in np.unique(yr): m = yr == Y; yy[m] = rng.permutation(yy[m])
    return yy
pts = (T.pts - 0.25).values
pole = (P.groupby(['date', 'side', 'entry']).pts.first() - 0.25)
print('\nkind      scheme    AUC   | p≥0.60: n  win%  $1R(1NQ)  null95 win% | p≥0.65: n  win%  null95 | verdict')
for kind in ('gb', 'lr', 'knn'):
    R = run(kind, y)
    nulls = [run(kind, shuffled()) for _ in range(50 if kind != 'knn' else 20)]
    for nm, (p, idx) in R.items():
        auc = roc_auc_score(y[idx], p); line = f'{kind:8s}  {nm:8s}  {auc:.3f} |'
        passes = []
        for th in (0.60, 0.65):
            sel = idx[p >= th]; wr = 100 * y[sel].mean() if len(sel) else float('nan')
            nw = []
            for Rn in nulls:
                pn, ixn = Rn[nm]; s2 = ixn[pn >= th]
                if len(s2) >= 10: nw.append(100 * y[s2].mean())
            n95 = np.percentile(nw, 95) if nw else float('nan')
            usd = 20 * pts[sel].sum() if len(sel) else 0
            line += f' {len(sel):4d} {wr:5.1f} {usd:+9.0f} {n95:6.1f} |' if th == 0.60 else f' {len(sel):4d} {wr:5.1f} {n95:6.1f} |'
            passes.append(len(sel) >= 80 and wr >= 62 and (not nw or wr > n95))
        print(line + (' PASS' if any(passes) else ' fail'))
    # same filter applied to the normal pole-target trades (strict split), for $ effect
    p, idx = R['strict']; keep = set(map(tuple, T.loc[idx[p >= 0.6], ['date', 'side', 'entry']].values))
    allc = T.loc[idx, ['date', 'side', 'entry']].apply(tuple, axis=1)
    pk = [pole.get(k) for k in allc]; pk_keep = [pole.get(k) for k in allc if k in keep]
    tot = 20 * np.nansum([x for x in pk if x is not None]); tk = 20 * np.nansum([x for x in pk_keep if x is not None])
    print(f'          pole-target trades 2020-26 (matched): all ${tot:+.0f} vs p≥0.60 only ${tk:+.0f}')
