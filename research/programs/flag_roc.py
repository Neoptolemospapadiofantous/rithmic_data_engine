#!/usr/bin/env python3
"""flag_roc.py — research/preregistered/2026-11-08_flag_roc.md. Read-only. argv[1] = arm F FEAT=1 export."""
import sys, math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
FC = ['tf', 'reg_min', 'pole_bars', 'flag_bars', 'pole_x_bar', 'pull', 'flag_range', 'wick', 'close_pos', 'pole_up', 'straight', 'vwap_dist', 'risk_x_bar']
T = pd.read_csv(sys.argv[1], header=None, names=['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason'] + FC)
T['dir'] = np.where(T.side == 'LONG', 1, -1); T['risk'] = (T.entry - T.stop).abs(); T = T[T.risk > 0].copy(); T['R'] = T.pts / T.risk
T['m'] = T.hhmm.str[:2].astype(int) * 60 + T.hhmm.str[3:].astype(int)
ATR = {int(a): float(b) for a, b in (l.strip().split(',') for l in open(f'{ROOT}/research/programs/inputs_20261106/nq_atr_edge_lab.csv'))}
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
d = pd.to_datetime(B.t, unit='s'); B['date'] = d.dt.strftime('%Y%m%d').astype(int); B['m'] = d.dt.hour * 60 + d.dt.minute
G = {dd: g.set_index('m') for dd, g in B[B.date.isin(set(T.date)) & (B.m >= 570) & (B.m < 960)].groupby('date')}
F = {k: [] for k in ('roc5', 'roc10', 'roc30', 'accel', 'roc_open', 'vel_pct', 'pole_speed')}
for r in T.itertuples():
    g = G.get(r.date); a = ATR.get(r.date, np.nan); s = r.dir
    def c(mm): return g.c.get(mm, np.nan) if g is not None else np.nan
    t1 = r.m - 1; o = g.o.get(570, np.nan) if g is not None else np.nan
    F['roc5'].append(s * (c(t1) - c(t1 - 5)) / a); F['roc10'].append(s * (c(t1) - c(t1 - 10)) / a); F['roc30'].append(s * (c(t1) - c(t1 - 30)) / a)
    F['accel'].append(s * ((c(t1) - c(t1 - 5)) - (c(t1 - 5) - c(t1 - 10))) / a); F['roc_open'].append(s * (c(t1) - o) / a)
    w = g.loc[(g.index > t1 - 10) & (g.index <= t1)] if g is not None else None
    F['vel_pct'].append(abs(c(t1) - c(t1 - 10)) / (w.h.max() - w.l.min()) if w is not None and len(w) and w.h.max() > w.l.min() else np.nan)
    F['pole_speed'].append(r.pole_x_bar * r.risk_x_bar * 0 + (r.pole_x_bar / max(1, r.pole_bars)))   # pole in average-bar units per bar
for k, v in F.items(): T[k] = v
T = T.dropna(subset=list(F)); DIS = T[T.date <= 20191231]; CON = T[T.date >= 20200101]
def welch(a, b):
    if len(a) < 10 or len(b) < 10: return np.nan, np.nan
    dm = a.mean() - b.mean(); se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); t = dm / se if se > 0 else 0; return t, math.erfc(abs(t) / math.sqrt(2))
rows = []
for f in F:
    q1, q2 = DIS[f].quantile([1 / 3, 2 / 3])
    lo = lambda X: X[X[f] <= q1]; hi = lambda X: X[X[f] > q2]
    t1, p1 = welch(hi(DIS).R, lo(DIS).R); t2, p2 = welch(hi(CON).R, lo(CON).R)
    rows.append(dict(f=f, cut=f'≤{q1:.3f} | >{q2:.3f}', dis_lo=lo(DIS).R.mean(), dis_mid=DIS[(DIS[f] > q1) & (DIS[f] <= q2)].R.mean(), dis_hi=hi(DIS).R.mean(), t1=t1, p1=p1,
                     con_lo=lo(CON).R.mean(), con_mid=CON[(CON[f] > q1) & (CON[f] <= q2)].R.mean(), con_hi=hi(CON).R.mean(), t2=t2, p2=p2, n_hi=len(hi(CON)), n_lo=len(lo(CON))))
R = pd.DataFrame(rows).sort_values('p1').reset_index(drop=True); prev = 0
for i in R.index: adj = min(1, max(prev, (len(R) - i) * R.at[i, 'p1'])); R.at[i, 'holm'] = adj; prev = adj
R['p2_one'] = np.where(np.sign(R.t1) == np.sign(R.t2), R.p2 / 2, 1 - R.p2 / 2); R['survives'] = (R.holm < 0.05) & (R.p2_one < 0.05) & (np.sign(R.t1) == np.sign(R.t2))
print(f'arm F flags with features: {len(T)} (discovery {len(DIS)}, confirmation {len(CON)}); R = pts / risk')
print(f'{"feature":11s} {"cut":22s} | {"DIS low/mid/high":>22s} {"t":>5s} {"Holm":>6s} | {"CON low/mid/high":>22s} {"t":>5s} {"p1s":>6s}  verdict')
for r in R.itertuples():
    print(f'{r.f:11s} {r.cut:22s} | {r.dis_lo:+6.3f} {r.dis_mid:+6.3f} {r.dis_hi:+6.3f} {r.t1:+5.1f} {r.holm:6.3f} | {r.con_lo:+6.3f} {r.con_mid:+6.3f} {r.con_hi:+6.3f} {r.t2:+5.1f} {r.p2_one:6.3f}  {"SURVIVES" if r.survives else ("same sign, weak" if np.sign(r.t1)==np.sign(r.t2) else "flips")}')
# size variant for the strongest same-sign feature: full size top third, half below, equal average size
best = R[np.sign(R.t1) == np.sign(R.t2)].sort_values('p1').head(2)
for r in best.itertuples():
    q2 = DIS[r.f].quantile(2 / 3) if r.t1 > 0 else DIS[r.f].quantile(1 / 3)
    for lab, X in (('2010-19', DIS), ('2020-26', CON)):
        w = np.where((X[r.f] > q2) if r.t1 > 0 else (X[r.f] <= q2), 1.0, 0.5); w = w / w.mean(); dlt = (w - 1) * X.R
        t = dlt.mean() / (dlt.std(ddof=1) / math.sqrt(len(dlt)))
        print(f'  size by {r.f} (full in the {"top" if r.t1 > 0 else "bottom"} third, half elsewhere, equal avg size) {lab}: gain {dlt.mean():+.3f} R/flag, t {t:+.1f}')
