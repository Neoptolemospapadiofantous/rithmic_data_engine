#!/usr/bin/env python3
"""impulse_grid.py — research/preregistered/2026-12-08_impulse_grid.md. Read-only research.
The "perfect move" over a grid of time × settings × exit, ranked on 2010-19 and judged on 2020-26. → out/impulse_grid.txt"""
import os, math, itertools, numpy as np, pandas as pd
from scipy import stats
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/impulse_grid.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)
C1, C4 = 0.75, 2.25; NS = (5, 8, 12); ES = (0.5, 0.6, 0.75); MS = (0.05, 0.10, 0.20); EXITS = ('E9', 'E20', 'R2', 'F10', 'F20'); SPLIT = 18262   # 2020-01-01 in days

A = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['ep', 'o', 'h', 'l', 'c']).sort_values('ep').reset_index(drop=True)
def frame(tf):
    if tf == 1: X = A.copy()
    else:
        k = A.ep // (60 * tf); g = A.groupby(k)
        X = pd.DataFrame({'ep': g.ep.first().values // (60 * tf) * 60 * tf, 'o': g.o.first().values, 'h': g.h.max().values, 'l': g.l.min().values, 'c': g.c.last().values})
    X['e9'] = X.c.ewm(span=9, adjust=False).mean(); X['e20'] = X.c.ewm(span=20, adjust=False).mean()
    X['day'] = X.ep // 86400; X['m'] = (X.ep % 86400) // 60
    return X[(X.m >= 570) & (X.m < 960)].reset_index(drop=True)
R1 = frame(1); g = R1.groupby('day'); DAYS = pd.DataFrame({'hi': g.h.max(), 'lo': g.l.min(), 'n': g.c.size()}); DAYS = DAYS[DAYS.n >= 200]
DAYS['atr'] = (DAYS.hi - DAYS.lo).rolling(14).mean().shift(1); ATR = DAYS.atr.dropna()

def outcomes(X, cand, side, tf):
    """for each candidate bar: net-of-nothing points for the 5 exits (nan = no trade), entry at the next open"""
    o, h, l, c, e9, e20, m, pos, nxt = (X[k].values for k in ('o', 'h', 'l', 'c', 'e9', 'e20', 'm', 'pos', 'left'))
    res = np.full((len(cand), 5), np.nan); last_m = 955 - tf
    for r, i in enumerate(cand):
        if nxt[i] < 1: continue
        s = side[r]; e = o[i + 1]; end = i + nxt[i]; sd = s * (e - e20[i])
        ok_r = sd >= 2.0; st = e - s * sd; t2 = e + s * 2 * sd
        done = [not ok_r, not ok_r, not ok_r, False, False]; left = 5 - sum(done)
        for k in range(i + 1, end + 1):
            hk, lk, ck, ok = h[k], l[k], c[k], o[k]
            if ok_r and not (done[0] and done[1] and done[2]):
                hit = (lk <= st) if s > 0 else (hk >= st)
                if hit:
                    px = st if s * (ok - st) > 0 else ok; v = s * (px - e)
                    for j in (0, 1, 2):
                        if not done[j]: res[r, j] = v; done[j] = True; left -= 1
                else:
                    if not done[2] and ((hk >= t2) if s > 0 else (lk <= t2)): res[r, 2] = 2 * sd; done[2] = True; left -= 1
                    for j, av in ((0, e9), (1, e20)):
                        if not done[j] and s * (ck - av[k]) < 0:
                            res[r, j] = s * ((o[k + 1] if k < end else ck) - e); done[j] = True; left -= 1
            for j, d in ((3, 10.0), (4, 20.0)):
                if not done[j]:
                    if (lk <= e - d) if s > 0 else (hk >= e + d): res[r, j] = -d; done[j] = True; left -= 1
                    elif (hk >= e + d) if s > 0 else (lk <= e - d): res[r, j] = d; done[j] = True; left -= 1
            if left == 0: break
            if m[k] >= last_m or k == end:
                for j in range(5):
                    if not done[j]: res[r, j] = s * (ck - e); done[j] = True
                break
    return res

cells = []
for tf in (1, 5):
    X = (R1 if tf == 1 else frame(tf)); X = X[X.day.isin(ATR.index)].reset_index(drop=True)
    X['atr'] = X.day.map(ATR).values; X['pos'] = X.groupby('day').cumcount(); X['left'] = X.groupby('day').cumcount(ascending=False)
    c, o, e9, e20, atr, pos = (X[k] for k in ('c', 'o', 'e9', 'e20', 'atr', 'pos')); dc = c.diff().abs()
    slope = {s: (s * (e9 - e20) > 0) & (s * (e9 - e9.shift(5)) > 0) & (s * (e20 - e20.shift(5)) > 0) for s in (1, -1)}
    Q = {}; union = np.zeros(len(X), bool); uside = np.zeros(len(X), int)
    for N in NS:
        valid = (pos >= N) & (X.left >= 1); path = dc.rolling(N).sum(); mv = c - c.shift(N); eff = (mv.abs() / path.replace(0, np.nan)).fillna(0)
        base = ((e9.shift(N) - e20.shift(N)).abs() <= 0.02 * atr)
        for s in (1, -1):
            above = (s * (c - e9)).rolling(N).min() > 0; ups = (s * (c - o) > 0).astype(float).rolling(N).sum() >= math.ceil(0.75 * N)
            core = (valid & slope[s] & above & ups & (s * mv > 0)).values
            Q[(N, s)] = (core, eff.values, (mv.abs() / atr).values, base.values)
            lo = core & (eff.values >= ES[0]) & ((mv.abs() / atr).values >= MS[0]); union |= lo; uside[lo] = s
    cand = np.where(union)[0]; say(f'{tf}-minute chart: {len(X):,} bars · candidate bars {len(cand):,}')
    res = np.full((len(X), 5), np.nan); res[cand] = outcomes(X, cand, uside[cand], tf)
    day = X.day.values; bucket = ((X.m.values - 570) // 30).astype(int)
    for N, E, M, BASE in itertools.product(NS, ES, MS, (1, 0)):
        for s in (1, -1):
            core, eff, mva, base = Q[(N, s)]; q = core & (eff >= E) & (mva >= M) & (base if BASE else True)
            prev = pd.Series(q.astype(int)).rolling(N).sum().shift(1).fillna(0).values > 0
            Q[('sig', N, E, M, BASE, s)] = np.where(q & ~prev)[0]
        for sd_lab, sides in (('long', (1,)), ('short', (-1,)), ('both', (1, -1))):
            idx = np.sort(np.concatenate([Q[('sig', N, E, M, BASE, s)] for s in sides]))
            for b in range(11):
                ii = idx[bucket[idx] == b]
                if len(ii) < 30: continue
                dd = day[ii]; keep = pd.Series(dd).groupby(dd).cumcount().values < 3; ii = ii[keep]; dd = dd[keep]; tr = dd < SPLIT
                for j, ex in enumerate(EXITS):
                    v = res[ii, j]; okv = ~np.isnan(v); a = v[okv & tr]; t = v[okv & ~tr]
                    if len(a) < 2 or len(t) < 2: continue
                    cells.append((tf, N, E, M, BASE, sd_lab, 570 + 30 * b, ex, len(a), a.mean() - C1, (a.mean() - C1) / (a.std(ddof=1) / math.sqrt(len(a)) + 1e-12),
                                  len(t), t.mean() - C1, t.mean() - C4, (t.mean() - C4) / (t.std(ddof=1) / math.sqrt(len(t)) + 1e-12), 100 * (t > 0).mean()))
G = pd.DataFrame(cells, columns=['tf', 'N', 'E', 'M', 'base', 'side', 'start', 'exit', 'n_tr', 'net_tr', 't_tr', 'n_te', 'net_te', 'net_te4', 't_te4', 'win_te'])
G.to_csv(f'{ROOT}/research/programs/out/impulse_grid_cells.csv', index=False)
hm = lambda x: f'{int(x)//60:02d}:{int(x)%60:02d}'
def row(r): return (f'  {r.tf}m N{r.N} eff≥{r.E} move≥{r.M} base {"on " if r.base else "off"} {r.side:<5} {hm(r.start)} {r.exit:<3} | 2010-19 n {r.n_tr:4d} {r.net_tr:+6.2f} t {r.t_tr:+5.2f} | '
                        f'2020-26 n {r.n_te:4d} {r.net_te:+6.2f} at 1 tick, {r.net_te4:+6.2f} at 4 ticks (t {r.t_te4:+5.2f}) win {r.win_te:3.0f}%')
say('# The perfect move by exact time and settings — research/preregistered/2026-12-08_impulse_grid.md')
E_ = G[G.n_tr >= 150].sort_values('t_tr', ascending=False).reset_index(drop=True)
say(f'cells with trades {len(G):,} · eligible (≥ 150 trades in 2010-19) {len(E_):,} · positive on 2010-19 at 1 tick: {100*(E_.net_tr>0).mean():.1f}% · positive on 2020-26 at 4 ticks: {100*(E_.net_te4>0).mean():.1f}%')
rho = stats.spearmanr(E_.net_tr, E_.net_te).correlation
say(f'does 2010-19 predict 2020-26 across cells? rank correlation {rho:+.2f} · cells above zero in both (1 tick) {100*((E_.net_tr>0)&(E_.net_te>0)).mean():.1f}% · of the cells above zero on 2010-19, above zero on 2020-26: {100*(E_.net_te[E_.net_tr>0]>0).mean() if (E_.net_tr>0).any() else float("nan"):.0f}% (1 tick), {100*(E_.net_te4[E_.net_tr>0]>0).mean() if (E_.net_tr>0).any() else float("nan"):.0f}% (4 ticks)')
say('\n## The 10 best cells on 2010-19 (chosen without looking at 2020-26), and what they did afterwards')
top = E_.head(10)
for r in top.itertuples(): say(row(r))
say('\n## Mean of all eligible cells by entry half-hour (net points a trade)')
for st, D in E_.groupby('start'): say(f'  {hm(st)}: cells {len(D):4d} · 2010-19 {D.net_tr.mean():+.2f} · 2020-26 {D.net_te.mean():+.2f} at 1 tick, {D.net_te4.mean():+.2f} at 4 ticks')
say('\n## By exit (mean of all eligible cells)')
for ex, D in E_.groupby('exit'): say(f'  {ex:<3}: cells {len(D):4d} · 2010-19 {D.net_tr.mean():+.2f} · 2020-26 {D.net_te.mean():+.2f} at 1 tick, {D.net_te4.mean():+.2f} at 4 ticks')
say('\n## HINDSIGHT, not usable: the 5 best cells on 2020-26 at 4 ticks (≥ 100 trades) — what luck looks like in a grid this size')
for r in G[G.n_te >= 100].sort_values('t_te4', ascending=False).head(5).itertuples(): say(row(r))
t1 = top.iloc[0] if len(top) else None
ok = t1 is not None and t1.n_te >= 100 and t1.net_te4 > 0 and t1.t_te4 >= 2.0 and (top.net_te4 > 0).sum() >= 5
say(f'\ntop 2010-19 cell on 2020-26 at 4 ticks: {"n/a" if t1 is None else f"{t1.net_te4:+.2f} pts, t {t1.t_te4:+.2f}, n {t1.n_te}"} · of the top 10, above zero on 2020-26 at 4 ticks: {int((top.net_te4 > 0).sum())}')
say(f'\nVERDICT: {"PASS" if ok else "FAIL"} — the perfect move with time and settings chosen on 2010-19, judged on 2020-26 at the slippage the bot pays')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
