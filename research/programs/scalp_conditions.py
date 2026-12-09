#!/usr/bin/env python3
"""scalp_conditions.py — research/preregistered/2026-12-09_scalp_conditions.md. Read-only research.
Which price-action conditions make a short ATR-scaled trade work: chosen on 2010-19, judged on 2020-26. → out/scalp_conditions.txt"""
import math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/scalp_conditions.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)
HOLD = 30; C4, C1 = 2.25, 0.75; SPLIT = 18262
A = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['ep', 'o', 'h', 'l', 'c', 'v']).sort_values('ep').reset_index(drop=True)
ep = A.ep.values; mod = (ep % 86400) // 60; tday = (ep + 6 * 3600) // 86400              # the trading day starts 18:00 ET
A['tday'] = tday; o, h, l, c, v = (A[k].values.astype(float) for k in ('o', 'h', 'l', 'c', 'v')); n = len(A)
pc = np.concatenate([[c[0]], c[:-1]]); tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
atr = pd.Series(tr).rolling(14).mean().values; ema = pd.Series(c).ewm(span=20, adjust=False).mean().values
d = np.abs(np.diff(c, prepend=c[0])); eff = np.abs(c - np.concatenate([np.full(10, np.nan), c[:-10]])) / pd.Series(d).rolling(10).sum().replace(0, np.nan).values
tp = (h + l + c) / 3; g = A.groupby('tday'); pv = (pd.Series(tp * v)).groupby(tday).cumsum().values; vv = pd.Series(v).groupby(tday).cumsum().values
vw = pv / np.where(vv > 0, vv, np.nan); dv = (tp - vw) ** 2 * v; sd = np.sqrt(pd.Series(dv).groupby(tday).cumsum().values / np.where(vv > 0, vv, np.nan))
rvol = v / pd.Series(v).rolling(20).mean().replace(0, np.nan).values
slot = np.full(n, -1)
for k in range(13): slot[(mod >= 570 + 30 * k) & (mod < 600 + 30 * k)] = k
slot[(mod >= 120) & (mod < 300)] = 13; slot[(mod >= 300) & (mod < 480)] = 14; slot[(mod >= 480) & (mod < 570)] = 15
slot[(mod >= 1080) & (mod < 1320)] = 16; slot[(mod >= 1320) | (mod < 120)] = 17
SL = [f'{(570+30*k)//60:02d}:{(570+30*k)%60:02d}' for k in range(13)] + ['London 02-05', 'London 05-08', 'pre-mkt 08-09:30', 'Asia 18-22', 'Asia 22-02']
tb = np.digitize((c - ema) / atr, [-1, 0, 1]); eb = np.digitize(eff, [0.3, 0.6]); vb = np.digitize((c - vw) / sd, [-1, 1]); rb = np.digitize(rvol, [0.8, 1.5])
TB = ['trend below −1', 'trend −1..0', 'trend 0..+1', 'trend above +1']; EB = ['choppy <0.3', 'mixed 0.3-0.6', 'straight >0.6']
VB = ['under VWAP −1 SD', 'near VWAP', 'over VWAP +1 SD']; RB = ['quiet <0.8', 'normal vol', 'busy >1.5']
# outcome from the next minute's open; the trade must stay inside its trading day and be contiguous
e = np.concatenate([o[1:], [np.nan]]); ok = np.isfinite(atr) & np.isfinite(eff) & np.isfinite(sd) & (sd > 0) & np.isfinite(rvol) & (slot >= 0) & (atr > 0)
idx = np.arange(n); last = np.minimum(idx + HOLD, n - 1); ok &= (tday[last] == tday) & (ep[last] - ep == 60 * (last - idx)) & (idx + 1 < n)
def outcome(side, tk, sk):
    """Result in points per bar for a trade entered at e[i] with target tk×ATR and stop sk×ATR."""
    tgt = e + side * tk * atr; stp = e - side * sk * atr; res = np.full(n, np.nan)
    for k in range(1, HOLD + 1):
        hh = np.concatenate([h[k:], np.full(k, np.nan)]); ll = np.concatenate([l[k:], np.full(k, np.nan)]); u = np.isnan(res)
        hit_s = (ll <= stp) if side > 0 else (hh >= stp); hit_t = (hh >= tgt) if side > 0 else (ll <= tgt)
        res[u & hit_s] = -sk * atr[u & hit_s]; u = np.isnan(res); res[u & hit_t] = tk * atr[u & hit_t]
    cl = np.concatenate([c[HOLD:], np.full(HOLD, np.nan)]); u = np.isnan(res); res[u] = side * (cl[u] - e[u]); return res
say('# Scalps under the best price-action conditions — research/preregistered/2026-12-09_scalp_conditions.md')
say(f'minutes {n:,} · usable {int(ok.sum()):,} · ATR14(1m) median: 2010-19 {np.nanmedian(atr[ok & (tday < SPLIT)]):.2f} pts, 2020-26 {np.nanmedian(atr[ok & (tday >= SPLIT)]):.2f} pts')
key = slot * 108 + tb * 27 + eb * 9 + vb * 3 + rb; rows = []
F = pd.DataFrame({'key': key[ok], 'tday': tday[ok], 'atr': atr[ok], 'te': (tday >= SPLIT)[ok]})
for shape, tk, sk in (('A', 1.5, 1.5), ('B', 1.0, 2.0)):
    for side, sn in ((1, 'long'), (-1, 'short')):
        r = outcome(side, tk, sk)[ok]; F['pts'] = r; F['R'] = r / (sk * F.atr.values); F['w'] = (r > 0).astype(float)
        say(f'  shape {shape} {sn}: every usable minute, gross {np.nanmean(r[F.te.values]):+.3f} pts a trade on 2020-26 · win {100*np.nanmean(F.w[F.te.values]):.1f}%')
        D = F.groupby(['key', 'te', 'tday']).agg(n=('pts', 'size'), pts=('pts', 'sum'), R=('R', 'sum'), w=('w', 'sum')).reset_index()
        for (k, te), G in D.groupby(['key', 'te']):
            nt = int(G.n.sum()); nd = len(G)
            def t(x, cost=0.0):
                y = x - cost * G.n.values; s_ = y.std(ddof=1); return y.mean() / (s_ / math.sqrt(len(y))) if len(y) > 2 and s_ > 0 else 0.0
            rows.append((shape, sn, int(k), bool(te), nt, nd, G.R.sum() / nt, t(G.R.values), G.pts.sum() / nt, t(G.pts.values, C4), t(G.pts.values, C1), 100 * G.w.sum() / nt))
T = pd.DataFrame(rows, columns=['shape', 'side', 'key', 'te', 'n', 'days', 'R', 'tR', 'pts', 't4', 't1', 'win'])
tr_ = T[~T.te].set_index(['shape', 'side', 'key']); te_ = T[T.te].set_index(['shape', 'side', 'key']); J = tr_.join(te_, lsuffix='_tr', rsuffix='_te', how='inner').reset_index()
J = J[(J.n_tr >= 400) & (J.days_tr >= 150) & (J.n_te >= 400) & (J.days_te >= 150)].copy(); J['net4'] = J.pts_te - C4; J['net1'] = J.pts_te - C1
def name(k): return f'{SL[k // 108]:<16} · {TB[(k // 27) % 4]:<15} · {EB[(k // 9) % 3]:<14} · {VB[(k // 3) % 3]:<17} · {RB[k % 3]}'
J['cell'] = J.key.map(name); J.to_csv(OUT.replace('.txt', '_cells.csv'), index=False)
say(f'\neligible cells (≥ 400 trades on ≥ 150 days in both periods): {len(J):,} · above zero on 2020-26: gross {100*(J.pts_te>0).mean():.0f}%, at 0.75 pts {100*(J.net1>0).mean():.1f}%, at 2.25 pts {100*(J.net4>0).mean():.1f}%')
say(f'does 2010-19 predict 2020-26? rank correlation of R a trade {J.R_tr.corr(J.R_te, method="spearman"):+.2f}')
top = J.sort_values('tR_tr', ascending=False).head(10)
say('\n## The 10 best on 2010-19 (chosen without 2020-26), and what they did afterwards')
for r in top.itertuples():
    say(f'  {r.shape} {r.side:<5} {r.cell}\n      2010-19 {r.R_tr:+.3f} R (t {r.tR_tr:+.1f}, n {r.n_tr:,}) | 2020-26 gross {r.pts_te:+.2f} pts, win {r.win_te:.0f}%, n {r.n_te:,} ({r.n_te/r.days_te:.1f} a day on {r.days_te} days) · net {r.net1:+.2f} ideal / {r.net4:+.2f} at our fills (t {r.t4_te:+.1f})')
say('\n## Average effect of each condition value (mean 2020-26 gross points a trade over eligible cells, long and short apart, shape A)')
JA = J[J['shape'] == 'A']
for lab, f, names in (('trend', lambda k: (k // 27) % 4, TB), ('straight', lambda k: (k // 9) % 3, EB), ('vwap', lambda k: (k // 3) % 3, VB), ('activity', lambda k: k % 3, RB)):
    for sd_ in ('long', 'short'):
        G = JA[JA.side == sd_]; m = G.groupby(G.key.map(f)).apply(lambda x: np.average(x.pts_te, weights=x.n_te))
        say(f'  {lab:<9} {sd_:<5}: ' + ' · '.join(f'{names[int(i)]} {val:+.2f}' for i, val in m.items()))
say('\n## By slot (shape A, the better side of each cell, 2020-26 gross points a trade, trade-weighted)')
for s_ in range(18):
    G = JA[JA.key // 108 == s_]
    if len(G): say(f'  {SL[s_]:<17} long {np.average(G[G.side=="long"].pts_te, weights=G[G.side=="long"].n_te) if (G.side=="long").any() else float("nan"):+.2f} · short {np.average(G[G.side=="short"].pts_te, weights=G[G.side=="short"].n_te) if (G.side=="short").any() else float("nan"):+.2f} · best cell {G.pts_te.max():+.2f} · cells above 2.25: {int((G.pts_te > C4).sum())} of {len(G)}')
say('\n## HINDSIGHT, not usable: the 6 best cells on 2020-26 at our fills')
for r in J.sort_values('t4_te', ascending=False).head(6).itertuples():
    say(f'  {r.shape} {r.side:<5} {r.cell}\n      2020-26 net {r.net4:+.2f} pts (t {r.t4_te:+.1f}, win {r.win_te:.0f}%, n {r.n_te:,}, {r.n_te/r.days_te:.1f} a day) | 2010-19 {r.R_tr:+.3f} R (t {r.tR_tr:+.1f})')
ok_ = len(top) > 0 and top.net4.iloc[0] > 0 and top.t4_te.iloc[0] >= 2.0 and int((top.net4 > 0).sum()) >= 5
say(f'\ntop 2010-19 cell on 2020-26 at our fills: {top.net4.iloc[0]:+.2f} pts (t {top.t4_te.iloc[0]:+.1f}) · of the top 10, above zero at our fills: {int((top.net4 > 0).sum())}; at ideal cost: {int((top.net1 > 0).sum())}')
say(f'\nVERDICT: {"PASS" if ok_ else "FAIL"} — scalps chosen by price-action conditions on 2010-19 and judged on 2020-26 at the fills the bot pays')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
