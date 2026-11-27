#!/usr/bin/env python3
"""orb_target.py — research/preregistered/2026-11-09_orb_target.md. Same ORB 15 gap-side entries and midpoint stop; exits: hold to 15:55
vs fixed / ATR / model (q50 excursion) targets, full or half at target. Read-only."""
import math, sys, numpy as np, pandas as pd
from numba import njit
from sklearn.ensemble import HistGradientBoostingRegressor
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
from bias_features import load, features, FEATS
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
NQ = load('NQ'); ES = load('ES'); M = NQ['M']; o, h, l, c = M['o'], M['h'], M['l'], M['c']; dates = NQ['dates']
dix = pd.Series(np.arange(len(dates)), index=dates)

O = pd.read_csv(f'{OUT}/orb_new_15_hold1555.csv')
agree = pd.read_csv(f'{OUT}/orb_path_book_trades.csv').set_index('date').agree
O = O[O.date.isin(dix.index)].reset_index(drop=True)
O['day'] = dix[O.date].values; O['ki'] = (O.entry_m - 570).astype(int); O['d'] = O.d.astype(int)
hi = np.array([h[d, :15].max() for d in O.day]); lo = np.array([l[d, :15].min() for d in O.day])
tl, ts = hi + 0.25, lo - 0.25; ob = o[O.day, O.ki]
O['e'] = np.where(O.d == 1, np.where(ob > tl, ob, tl), np.where(ob < ts, ob, ts))
O['st'] = (hi + lo) / 2 - 0.25 * O.d; O['rng'] = hi - lo; O['atr'] = NQ['atr'][O.day]; O['agree'] = O.date.map(agree).fillna(False).astype(bool)
O['year'] = O.date // 10000

# --- model targets: q50 favourable excursion (ATR units), trained on the 15-min grid of earlier years only -------------------------
DECS = list(range(15, 331, 15)); nd = len(dates)
G = features(NQ, ES, np.tile(np.arange(nd), len(DECS)), np.repeat(DECS, nd), (('close', None), ('60m', 60)))
G = G.dropna(subset=['atr', 'mv_open', 'gap', 'pdh']).reset_index(drop=True)
F = features(NQ, ES, O.day.values, O.ki.values)
for hn in ('close', '60m'):
    O[f'm_{hn}'] = np.nan
    for Y in range(2015, 2027):
        te = (O.year == Y).values
        if not te.any(): continue
        tr = (G.year < Y).values; X = G[FEATS].values[tr]
        prm = dict(loss='quantile', quantile=0.5, max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200, random_state=0)
        mu = HistGradientBoostingRegressor(**prm).fit(X, (G[f'up_{hn}'] / G.atr).values[tr])
        md = HistGradientBoostingRegressor(**prm).fit(X, (G[f'dn_{hn}'] / G.atr).values[tr])
        Xt = F[FEATS].values[te]
        O.loc[te, f'm_{hn}'] = np.where(O.d.values[te] == 1, mu.predict(Xt), md.predict(Xt)) * O.atr.values[te]
    print(f'model {hn} done', flush=True)

@njit(cache=True)
def sim(o, h, l, day, ki, e, d, st, T, mode):
    """mode 0 full at T · 1 half at T, rest held (stop unchanged) · 2 half at T, rest stop → entry. T NaN = hold. Returns pts / contract."""
    n = len(day); out = np.empty(n)
    for r in range(n):
        D = day[r]; s = st[r]; tg = e[r] + d[r] * T[r] if not np.isnan(T[r]) else np.nan
        half = 0.0; got = False; x = np.nan
        if (d[r] == 1 and l[D, ki[r]] <= s) or (d[r] == -1 and h[D, ki[r]] >= s): x = s
        j = ki[r] + 1
        while np.isnan(x) and j < 390:
            if j >= 385: x = o[D, j]; break
            if (d[r] == 1 and l[D, j] <= s) or (d[r] == -1 and h[D, j] >= s): x = s; break
            if not got and not np.isnan(tg) and ((d[r] == 1 and h[D, j] >= tg + 0.25) or (d[r] == -1 and l[D, j] <= tg - 0.25)):
                if mode == 0: x = tg; break
                got = True; half = d[r] * (tg - e[r])
                if mode == 2: s = e[r]
            j += 1
        if np.isnan(x): x = o[D, 389]
        full = d[r] * (x - e[r])
        out[r] = 0.5 * half + 0.5 * full if got else full
    return out

args = lambda T, mode: (o, h, l, O.day.values.astype(np.int64), O.ki.values.astype(np.int64), O.e.values, O.d.values.astype(np.int64), O.st.values, np.asarray(T, float), mode)
base = sim(*args(np.full(len(O), np.nan), 0))
mis = np.abs(base - O.pts.values) > 0.01
print(f'reproduction check: {len(O)} trades, {mis.sum()} differ from orb_new by > 0.01 pt (mean |diff| on those {np.abs(base - O.pts.values)[mis].mean() if mis.any() else 0:.2f})')
O['risk'] = O.d * (O.e - O.st)
TG = {'1R': O.risk, '2R': 2 * O.risk, '3R': 3 * O.risk, '1x range': O.rng, '2x range': 2 * O.rng, '0.5 ATR': 0.5 * O.atr, '1.0 ATR': O.atr,
      'model q50 close': O.m_close, 'model q50 60m': O.m_60m}
res = {'hold 15:55': base}
for tn, T in TG.items():
    for mode, mn in ((0, 'full'), (1, 'half+hold'), (2, 'half+BE')):
        res[f'{tn} · {mn}'] = sim(*args(T.values, mode))

def tstat(x): x = np.asarray(x); return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
PER = (('2015-19', 2015, 2019, 5.0), ('2020-26', 2020, 2026, 6.85))
rows = []
for name, pts in res.items():
    R = (pts - 0.25) / O.risk.values; dR = R - (base - 0.25) / O.risk.values
    row = dict(exit=name)
    for pn, a, b, yrs in PER:
        mk = ((O.year >= a) & (O.year <= b)).values; mka = mk & O.agree.values
        x = pts[mk]; eq = np.cumsum(20 * (x - 0.25))
        row.update({f'R {pn}': R[mk].mean(), f'dR {pn}': dR[mk].mean(), f'win {pn}': (x > 0.25).mean(), f'$/yr {pn}': 20 * (x - 0.25).sum() / yrs,
                    f'DD {pn}': (np.maximum.accumulate(eq) - eq).max(), f'R@1pt {pn}': ((x - 1.0) / O.risk.values[mk]).mean(), f'R agree {pn}': R[mka].mean()})
    mk = (O.year >= 2015).values; row['t dR'] = tstat(dR[mk])
    rows.append(row)
T = pd.DataFrame(rows)
T['pass'] = (T['dR 2015-19'] >= 0.03) & (T['dR 2020-26'] >= 0.03) & (T['t dR'] >= 2)
pd.set_option('display.width', 300); pd.set_option('display.max_columns', 40)
cols = ['exit', 'R 2015-19', 'R 2020-26', 'dR 2015-19', 'dR 2020-26', 't dR', 'win 2015-19', 'win 2020-26', '$/yr 2015-19', '$/yr 2020-26',
        'DD 2020-26', 'R@1pt 2020-26', 'R agree 2015-19', 'R agree 2020-26', 'pass']
print(f'ORB 15 gap side, midpoint stop, 1 NQ ($20/pt), cost 0.25 pt; trades 2015-19 {((O.year>=2015)&(O.year<=2019)).sum()}, 2020-26 {(O.year>=2020).sum()} '
      f'(agree {O[O.year>=2015].agree.sum()}). dR = R above hold, same trades. Median model target close {O.m_close.median():.0f} pts, 60m {O.m_60m.median():.0f}, risk {O.risk.median():.0f}')
print(T[cols].round(3).to_string(index=False))
print(f'variants passing: {int(T["pass"].sum())} of {len(T) - 1}')
T.to_csv(f'{OUT}/orb_target.csv', index=False)
