#!/usr/bin/env python3
"""scalp_regime_system.py — research/preregistered/2026-12-09_scalp_regime_system.md. Read-only research.
Fixed 10 / 15 / 20-point scalps switched by day regime × slot × price action; chosen 2020-23H1, judged 2023H2-26. → out/scalp_regime_system.txt"""
import math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/scalp_regime_system.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)
HOLD = 30; FEE = 0.288; COSTS = {1: FEE + 0.5, 2: FEE + 1.0, 4: FEE + 2.0}; SPLIT = (pd.Timestamp('2023-07-01') - pd.Timestamp('1970-01-01')).days
A = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['ep', 'o', 'h', 'l', 'c', 'v']).sort_values('ep')
A = A[A.ep >= 1572566400].reset_index(drop=True)                      # 2019-11 on: warm-up for the 20-session average
ep = A.ep.values; mod = (ep % 86400) // 60; tday = (ep + 6 * 3600) // 86400; cal = ep // 86400
o, h, l, c, v = (A[k].values.astype(float) for k in ('o', 'h', 'l', 'c', 'v')); n = len(A)
pc = np.concatenate([[c[0]], c[:-1]]); tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
atr = pd.Series(tr).rolling(14).mean().values; ema = pd.Series(c).ewm(span=20, adjust=False).mean().values
d = np.abs(np.diff(c, prepend=c[0])); eff = np.abs(c - np.concatenate([np.full(10, np.nan), c[:-10]])) / pd.Series(d).rolling(10).sum().replace(0, np.nan).values
tp = (h + l + c) / 3; pv = pd.Series(tp * v).groupby(tday).cumsum().values; vv = pd.Series(v).groupby(tday).cumsum().values
vw = pv / np.where(vv > 0, vv, np.nan); sd = np.sqrt(pd.Series((tp - vw) ** 2 * v).groupby(tday).cumsum().values / np.where(vv > 0, vv, np.nan))
# day regime: the last COMPLETED regular session's range against its 20-session average, attached to the trading day that follows it
rth = (mod >= 570) & (mod < 960); g = A[rth].groupby(cal[rth]); R = (g.h.max() - g.l.min()); R = R[g.c.size() >= 200]
ratio = (R / R.rolling(20).mean()).dropna(); rd = ratio.index.values; rv = ratio.values
k = np.searchsorted(rd, tday, side='left') - 1                           # trading day T (starts 18:00 of calendar T−1) → last session with date < T
dr = np.where(k >= 0, rv[np.clip(k, 0, len(rv) - 1)], np.nan); vr = np.digitize(dr, [0.8, 1.2])
slot = np.full(n, -1)
for i in range(13): slot[(mod >= 570 + 30 * i) & (mod < 600 + 30 * i)] = i
slot[(mod >= 120) & (mod < 300)] = 13; slot[(mod >= 300) & (mod < 480)] = 14; slot[(mod >= 480) & (mod < 570)] = 15
slot[(mod >= 1080) & (mod < 1320)] = 16; slot[(mod >= 1320) | (mod < 120)] = 17
SL = [f'{(570+30*i)//60:02d}:{(570+30*i)%60:02d}' for i in range(13)] + ['London 02-05', 'London 05-08', 'pre-mkt 08-09:30', 'Asia 18-22', 'Asia 22-02']
tb = np.digitize((c - ema) / atr, [-1, 0, 1]); eb = np.digitize(eff, [0.3, 0.6]); vb = np.digitize((c - vw) / sd, [-1, 1])
TB = ['trend below −1', 'trend −1..0', 'trend 0..+1', 'trend above +1']; EB = ['choppy', 'mixed', 'straight']; VB = ['under VWAP −1 SD', 'near VWAP', 'over VWAP +1 SD']; VR = ['quiet day', 'normal day', 'volatile day']
e = np.concatenate([o[1:], [np.nan]]); idx = np.arange(n); last = np.minimum(idx + HOLD, n - 1)
ok = np.isfinite(atr) & np.isfinite(eff) & np.isfinite(sd) & (sd > 0) & (slot >= 0) & (atr > 0) & np.isfinite(dr) & (tday >= 18262) & (tday[last] == tday) & (ep[last] - ep == 60 * (last - idx)) & (idx + 1 < n)
def outcome(side, pts):
    tgt = e + side * pts; stp = e - side * pts; res = np.full(n, np.nan)
    for j in range(1, HOLD + 1):
        hh = np.concatenate([h[j:], np.full(j, np.nan)]); ll = np.concatenate([l[j:], np.full(j, np.nan)]); u = np.isnan(res)
        hs = (ll <= stp) if side > 0 else (hh >= stp); ht = (hh >= tgt) if side > 0 else (ll <= tgt)
        res[u & hs] = -pts; u = np.isnan(res); res[u & ht] = pts
    cl = np.concatenate([c[HOLD:], np.full(HOLD, np.nan)]); u = np.isnan(res); res[u] = side * (cl[u] - e[u]); return res
say('# A structured scalp system: day regime × time × price action, 10–20 point targets — research/preregistered/2026-12-09_scalp_regime_system.md')
say(f'usable minutes 2020-01 → 2026-12: {int(ok.sum()):,} · cost a trade: 1 tick a side {COSTS[1]:.2f} pts, 2 ticks {COSTS[2]:.2f}, 4 ticks {COSTS[4]:.2f} (fee {FEE} included)')
key = slot * 108 + vr * 36 + tb * 9 + eb * 3 + vb; rows = []
F = pd.DataFrame({'key': key[ok], 'tday': tday[ok], 'te': (tday >= SPLIT)[ok]})
for pts in (10.0, 15.0, 20.0):
    for side, sn in ((1, 'long'), (-1, 'short')):
        r = outcome(side, pts)[ok]; F['pts'] = r; F['w'] = (r > 0).astype(float); te = F.te.values
        say(f'  {pts:.0f}/{pts:.0f} {sn:<5}: every minute, 2023-07 on: gross {r[te].mean():+.3f} pts · win {100*F.w[te].mean():.1f}% · resolved inside 30 min {100*(np.abs(r[te]) == pts).mean():.0f}%')
        D = F.groupby(['key', 'te', 'tday']).agg(n=('pts', 'size'), pts=('pts', 'sum'), w=('w', 'sum')).reset_index()
        for (kk, t_), G in D.groupby(['key', 'te']):
            nt = int(G.n.sum())
            def t(cost):
                y = G.pts.values - cost * G.n.values; s_ = y.std(ddof=1); return y.mean() / (s_ / math.sqrt(len(y))) if len(y) > 2 and s_ > 0 else 0.0
            rows.append((int(pts), sn, int(kk), bool(t_), nt, len(G), G.pts.sum() / nt, 100 * G.w.sum() / nt, t(COSTS[1]), t(COSTS[2]), t(COSTS[4])))
T = pd.DataFrame(rows, columns=['tgt', 'side', 'key', 'te', 'n', 'days', 'gross', 'win', 't1', 't2', 't4'])
a_ = T[~T.te].set_index(['tgt', 'side', 'key']); b_ = T[T.te].set_index(['tgt', 'side', 'key']); J = a_.join(b_, lsuffix='_tr', rsuffix='_te', how='inner').reset_index()
J = J[(J.n_tr >= 300) & (J.days_tr >= 100) & (J.n_te >= 300) & (J.days_te >= 100)].copy()
for s_ in (1, 2, 4): J[f'net{s_}'] = J.gross_te - COSTS[s_]
def name(kk): return f'{SL[kk // 108]:<16} · {VR[(kk // 36) % 3]:<12} · {TB[(kk // 9) % 4]:<15} · {EB[(kk // 3) % 3]:<8} · {VB[kk % 3]}'
J['cell'] = J.key.map(name); J.to_csv(OUT.replace('.txt', '_cells.csv'), index=False)
say(f'\neligible cells: {len(J):,} · above zero on 2023-07 → 2026: gross {100*(J.gross_te>0).mean():.0f}% · at 1 tick {100*(J.net1>0).mean():.1f}% · at 2 ticks {100*(J.net2>0).mean():.1f}% · at 4 ticks {100*(J.net4>0).mean():.1f}%')
say(f'does the first period predict the second? rank correlation of gross points a trade {J.gross_tr.corr(J.gross_te, method="spearman"):+.2f}')
say('break-even win rate (trades that resolve): ' + ' · '.join(f'{p}/{p} pts: {100*(p+COSTS[1])/(2*p):.1f}% at 1 tick, {100*(p+COSTS[2])/(2*p):.1f}% at 2, {100*(p+COSTS[4])/(2*p):.1f}% at 4' for p in (10, 15, 20)))
top = J.sort_values('t1_tr', ascending=False).head(12)
say('\n## The 12 best on 2020-01 → 2023-06 (chosen without the later period), and what they did on 2023-07 → 2026-12')
for r in top.itertuples():
    say(f'  {r.tgt}/{r.tgt} {r.side:<5} {r.cell}\n      first period gross {r.gross_tr:+.2f} (t {r.t1_tr:+.1f}, n {r.n_tr:,}) | later: gross {r.gross_te:+.2f} pts, win {r.win_te:.0f}%, n {r.n_te:,} ({r.n_te/r.days_te:.1f} a day on {r.days_te} days) · net {r.net1:+.2f} / {r.net2:+.2f} / {r.net4:+.2f} at 1 / 2 / 4 ticks (t at 2 ticks {r.t2_te:+.1f})')
J15 = J[J.tgt == 15]
say('\n## Effect of each switch (15/15, later period, gross points a trade, trade-weighted; long | short)')
for lab, f, names in (('day regime', lambda kk: (kk // 36) % 3, VR), ('trend', lambda kk: (kk // 9) % 4, TB), ('straight', lambda kk: (kk // 3) % 3, EB), ('vwap', lambda kk: kk % 3, VB)):
    out = []
    for i_, nm in enumerate(names):
        L_ = J15[(J15.key.map(f) == i_) & (J15.side == 'long')]; S_ = J15[(J15.key.map(f) == i_) & (J15.side == 'short')]
        out.append(f'{nm} {np.average(L_.gross_te, weights=L_.n_te) if len(L_) else float("nan"):+.2f} | {np.average(S_.gross_te, weights=S_.n_te) if len(S_) else float("nan"):+.2f}')
    say(f'  {lab:<10}: ' + ' · '.join(out))
say('\n## When to enable: for every slot × day regime, the cell that was best on the FIRST period (15/15), and its later result at 2 ticks')
for s_ in range(18):
    parts = []
    for v_ in range(3):
        G = J15[(J15.key // 108 == s_) & ((J15.key // 36) % 3 == v_)]
        if not len(G): parts.append(f'{VR[v_]}: —'); continue
        b = G.sort_values('t1_tr', ascending=False).iloc[0]; parts.append(f'{VR[v_]}: {b.net2:+.2f} ({b.side}, win {b.win_te:.0f}%, {b.n_te/b.days_te:.1f}/day)')
    say(f'  {SL[s_]:<17} ' + ' · '.join(parts))
say('\n## HINDSIGHT, not usable: the 6 best cells on the later period at 2 ticks')
for r in J.sort_values('t2_te', ascending=False).head(6).itertuples():
    say(f'  {r.tgt}/{r.tgt} {r.side:<5} {r.cell}\n      later net at 2 ticks {r.net2:+.2f} (t {r.t2_te:+.1f}, win {r.win_te:.0f}%, n {r.n_te:,}) | first period gross {r.gross_tr:+.2f} (t {r.t1_tr:+.1f})')
ok_ = len(top) > 0 and top.net2.iloc[0] > 0 and top.t2_te.iloc[0] >= 2.0 and int((top.head(10).net2 > 0).sum()) >= 5
say(f'\ntop first-period cell later at 2 ticks: {top.net2.iloc[0]:+.2f} pts (t {top.t2_te.iloc[0]:+.1f}) · of the top 10 above zero: {int((top.head(10).net1 > 0).sum())} at 1 tick, {int((top.head(10).net2 > 0).sum())} at 2 ticks, {int((top.head(10).net4 > 0).sum())} at 4 ticks')
say(f'\nVERDICT: {"PASS" if ok_ else "FAIL"} — a scalp system switched by day regime, time and price action for 10–20 point targets')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
