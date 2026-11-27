#!/usr/bin/env python3
"""flag_win_vs_loss.py — research/preregistered/2026-11-08_flag_win_vs_loss.md. Read-only.
Arm D trades (wick_flag_replay FEAT=1 export, path in argv[1]) — which entry-time features separate winners from losers, found on
2010-2019 and confirmed on 2020-2026."""
import sys, math, csv, numpy as np, pandas as pd
from datetime import datetime
ROOT = '/home/theone/Desktop/rithmic_engine'
FC = ['tf', 'reg_min', 'pole_bars', 'flag_bars', 'pole_x_bar', 'pull', 'flag_range', 'wick', 'close_pos', 'pole_up', 'straight', 'vwap_dist', 'risk_x_bar']
T = pd.read_csv(sys.argv[1], header=None, names=['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason'] + FC)
T['dir'] = np.where(T.side == 'LONG', 1, -1); T['risk'] = (T.entry - T.stop).abs()
T = T[T.risk > 0].copy(); T['R'] = (T.pts - 0.5) / T.risk
T['entry_min'] = T.hhmm.str[:2].astype(int) * 60 + T.hhmm.str[3:].astype(int)
T['trade_no'] = T.groupby('date').cumcount() + 1
T['weekday'] = pd.to_datetime(T.date.astype(str)).dt.dayofweek
T['is_long'] = (T.dir > 0).astype(int)
ATR = dict(csv.reader(open(f'{ROOT}/research/programs/inputs_20261106/nq_atr_edge_lab.csv'))); ATR = {int(k): float(v) for k, v in ATR.items()}
T['atr'] = T.date.map(ATR); T = T.dropna(subset=['atr'])
# 1-minute bars (ET wall-clock epochs) for gap / move features — only the days we need
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
B['d'] = pd.to_datetime(B.t, unit='s'); B['date'] = B.d.dt.strftime('%Y%m%d').astype(int); B['m'] = B.d.dt.hour * 60 + B.d.dt.minute
rth = B[(B.m >= 570) & (B.m < 960)]
close16 = rth.groupby('date').c.last()
prev_close = close16.shift(1)
days = set(T.date)
G = {d: g for d, g in rth[rth.date.isin(days)].groupby('date')}
f_gap, f_open, f_m60, f_rng = [], [], [], []
for r in T.itertuples():
    g = G.get(r.date); a = r.atr
    if g is None or len(g) < 5: f_gap.append(np.nan); f_open.append(np.nan); f_m60.append(np.nan); f_rng.append(np.nan); continue
    o930 = g.o.iloc[0]; pc = prev_close.get(r.date, np.nan)
    before = g[g.m < r.entry_min]                       # completed minutes before the entry minute
    last = before.c.iloc[-1] if len(before) else o930
    c60 = before[before.m <= r.entry_min - 60].c
    f_gap.append(r.dir * (o930 - pc) / a); f_open.append(r.dir * (last - o930) / a)
    f_m60.append(r.dir * (last - (c60.iloc[-1] if len(c60) else o930)) / a)
    f_rng.append((before.h.max() - before.l.min()) / a if len(before) else np.nan)
T['gap_atr'] = f_gap; T['open_move_atr'] = f_open; T['m60_atr'] = f_m60; T['range_so_far_atr'] = f_rng; T['stop_atr'] = T.risk / T.atr
V = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); V['date'] = pd.to_datetime(V.DATE).dt.strftime('%Y%m%d').astype(int)
V = V.set_index('date').CLOSE.sort_index(); vix_prev = V.shift(0); vchg = V.pct_change()
def prior(series, d):
    i = series.index.searchsorted(d) - 1
    return series.iloc[i] if i >= 0 else np.nan
T['vix_prev'] = [prior(V, d) for d in T.date]; T['vix_chg1'] = [prior(vchg, d) for d in T.date]
FEATS = FC + ['entry_min', 'stop_atr', 'gap_atr', 'open_move_atr', 'm60_atr', 'range_so_far_atr', 'vix_prev', 'vix_chg1', 'trade_no', 'weekday', 'is_long']
DIS = T[T.date <= 20191231]; CON = T[T.date >= 20200101]
def welch(a, b):
    if len(a) < 10 or len(b) < 10: return np.nan, np.nan
    d = a.mean() - b.mean(); se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); t = d / se if se > 0 else 0
    return t, math.erfc(abs(t) / math.sqrt(2))
print(f'arm D trades: {len(T)}  discovery 2010-19 n={len(DIS)} mean R {DIS.R.mean():+.3f} win {100*(DIS.R>0).mean():.0f}% | '
      f'confirmation 2020-26 n={len(CON)} mean R {CON.R.mean():+.3f} win {100*(CON.R>0).mean():.0f}%')
rows = []
for f in FEATS:
    x = DIS[f].dropna()
    if x.nunique() <= 3:   # binary / few values: compare the two extreme values
        lo_c, hi_c = x.min(), x.max(); lo = lambda s: s[f] == lo_c; hi = lambda s: s[f] == hi_c; cut = f'{lo_c:g} vs {hi_c:g}'
    else:
        q1, q2 = x.quantile(1 / 3), x.quantile(2 / 3); lo = lambda s, q1=q1: s[f] <= q1; hi = lambda s, q2=q2: s[f] > q2; cut = f'≤{q1:.3g} | >{q2:.3g}'
    t1, p1 = welch(DIS[hi(DIS)].R, DIS[lo(DIS)].R); t2, p2 = welch(CON[hi(CON)].R, CON[lo(CON)].R)
    wl = lambda S: (S[S.R > 0][f].mean() - S[S.R <= 0][f].mean()) / (S[f].std() or 1)
    rows.append(dict(f=f, cut=cut, dis_lo=DIS[lo(DIS)].R.mean(), dis_hi=DIS[hi(DIS)].R.mean(), t1=t1, p1=p1,
                     con_lo=CON[lo(CON)].R.mean(), con_hi=CON[hi(CON)].R.mean(), t2=t2, p2=p2, n_hi=int(hi(CON).sum()), n_lo=int(lo(CON).sum()),
                     wl_dis=wl(DIS), wl_con=wl(CON)))
R = pd.DataFrame(rows).sort_values('p1').reset_index(drop=True)
m = len(R); prev = 0
for i in R.index:   # Holm on discovery
    adj = min(1, max(prev, (m - i) * R.at[i, 'p1'])) if R.at[i, 'p1'] == R.at[i, 'p1'] else np.nan; R.at[i, 'holm'] = adj; prev = adj if adj == adj else prev
R['same_sign'] = np.sign(R.t1) == np.sign(R.t2); R['p2_one'] = np.where(R.same_sign, R.p2 / 2, 1 - R.p2 / 2)
R['survives'] = (R.holm < 0.05) & R.same_sign & (R.p2_one < 0.05)
pd.set_option('display.width', 250)
print('\nper feature: mean R of the bottom vs top tercile (discovery cut points), discovery 2010-19 → confirmation 2020-26')
print(f'{"feature":17s} {"cut (low | high)":22s} {"DIS low":>8s} {"DIS high":>8s} {"t":>5s} {"Holm":>6s} | {"CON low":>8s} {"CON high":>8s} {"t":>5s} {"p(1s)":>6s} | {"win−loss std diff DIS / CON":>27s}  verdict')
for r in R.itertuples():
    v = 'SURVIVES' if r.survives else ('flips' if not r.same_sign and r.holm < 0.2 else '')
    print(f'{r.f:17s} {r.cut:22s} {r.dis_lo:+8.3f} {r.dis_hi:+8.3f} {r.t1:+5.1f} {r.holm:6.3f} | {r.con_lo:+8.3f} {r.con_hi:+8.3f} {r.t2:+5.1f} {r.p2_one:6.3f} | {r.wl_dis:+12.2f} / {r.wl_con:+6.2f}       {v}')
S = R[R.survives]
print(f'\nSURVIVORS: {len(S)} of {m}')
for r in S.itertuples():
    keep = CON[(CON[r.f] > float(r.cut.split("|")[1].strip(" >"))) if "|" in r.cut else CON[r.f] == float(r.cut.split(" vs ")[1])] if r.t1 > 0 else None
    print(f'  {r.f}: {"higher" if r.t1 > 0 else "lower"} is better — confirmation low {r.con_lo:+.3f} vs high {r.con_hi:+.3f} (n {r.n_lo}/{r.n_hi})')
R.to_csv(f'{ROOT}/research/programs/out/flag_win_vs_loss.csv', index=False)
