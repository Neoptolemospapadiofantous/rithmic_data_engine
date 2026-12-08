#!/usr/bin/env python3
"""m10_straight_optimize.py — research/preregistered/2026-12-08_m10_straight_optimize.md. Read-only research.
Walk-forward optimisation of the 10:00 straight-open trade over the engine's own path_dir knobs. → out/m10_straight_optimize.txt"""
import os, math, itertools, json, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/m10_straight_optimize.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)
COST = 2.25; WS = (30, 45); ES = (0.3, 0.4, 0.5, 0.6, 0.7); PS = (0.0, 0.4, 0.55, 0.7); SIDES = ('long', 'both'); KS = (0.15, 0.25, 0.35); XS = ('hold', '2R', '1R')
A = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['ep', 'o', 'h', 'l', 'c', 'v']).sort_values('ep').reset_index(drop=True)
ep, O, H, L, C, V = (A[k].values for k in ('ep', 'o', 'h', 'l', 'c', 'v')); day = ep // 86400; mod = (ep % 86400) // 60
rth = (mod >= 570) & (mod < 960); g = A[rth].groupby(day[rth]); DD = pd.DataFrame({'hi': g.h.max(), 'lo': g.l.min(), 'n': g.c.size()}); DD = DD[DD.n >= 200]
DD['atr'] = (DD.hi - DD.lo).rolling(14).mean().shift(1); ATR = DD.atr.dropna().to_dict()
i959 = np.where(mod == 599)[0]; rows = []
for i in i959:
    d = int(day[i])
    if d not in ATR or i + 1 >= len(ep) or day[i + 1] != d or mod[i + 1] != 600: continue
    j0 = i - 29
    if mod[j0] != 570 or day[j0] != d: continue                      # all 30 one-minute bars of 09:30-09:59 present
    atr = ATR[d]; op = O[j0]; hi = H[j0:i + 1].max(); lo = L[j0:i + 1].min(); tp = (H[j0:i + 1] + L[j0:i + 1] + C[j0:i + 1]) / 3; vv = V[j0:i + 1]
    vw = float((tp * vv).sum() / vv.sum()) if vv.sum() > 0 else float('nan'); c0 = C[i]; f = {'d': d, 'i': i, 'atr': atr, 'pe': abs(c0 - op) / max(hi - lo, 1.0)}
    for W in WS:
        w = C[i - W:i + 1]; path = np.abs(np.diff(w)).sum(); net = w[-1] - w[0]; f[f'eff{W}'] = abs(net) / path if path > 0 else 0.0; f[f'dir{W}'] = (1 if net > 0 else -1) if net != 0 else 0
    f['side_ok_long'] = (c0 > vw) and (c0 > op); f['side_ok_short'] = (c0 < vw) and (c0 < op)
    e = O[i + 1]; end = i + 1
    while end + 1 < len(ep) and day[end + 1] == d and mod[end + 1] < 955: end += 1
    for s in (1, -1):
        for K in KS:
            R = K * atr; st = e - s * R; res = {'hold': None, '2R': None, '1R': None}
            for k in range(i + 1, end + 1):
                if (L[k] <= st) if s > 0 else (H[k] >= st):
                    v = s * ((st if s * (O[k] - st) > 0 else O[k]) - e)
                    for x in res:
                        if res[x] is None: res[x] = v
                    break
                for x, m in (('2R', 2.0), ('1R', 1.0)):
                    if res[x] is None and ((H[k] >= e + m * R) if s > 0 else (L[k] <= e - m * R)): res[x] = m * R
            for x in res:
                if res[x] is None: res[x] = s * (C[end] - e)
                f[f'r_{"L" if s > 0 else "S"}_{K}_{x}'] = res[x] - COST
    rows.append(f)
D = pd.DataFrame(rows); D['yr'] = (pd.Timestamp('1970-01-01') + pd.to_timedelta(D.d, unit='D')).dt.year
say('# Optimising the 10:00 straight-open trade, walk-forward — research/preregistered/2026-12-08_m10_straight_optimize.md')
say(f'sessions with a full 09:30-10:00: {len(D)} ({D.yr.min()}-{D.yr.max()}) · cost {COST} pts a trade')

def trades(W, E, P, side, K, X):
    """Series of net points indexed like D for the days the setting trades (NaN elsewhere)."""
    dr = D[f'dir{W}']; ok = (D[f'eff{W}'] >= E) & (D.pe >= P)
    lg = ok & (dr > 0) & D.side_ok_long; sh = ok & (dr < 0) & D.side_ok_short & (side == 'both')
    out = pd.Series(np.nan, index=D.index); out[lg] = D.loc[lg, f'r_L_{K}_{X}']; out[sh] = D.loc[sh, f'r_S_{K}_{X}']; return out
GRID = list(itertools.product(WS, ES, PS, SIDES, KS, XS)); M = np.vstack([trades(*gk).values for gk in GRID]); yr = D.yr.values
def tstat(x): x = x[~np.isnan(x)]; return (x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) >= 2 and x.std(ddof=1) > 0 else -9.0), len(x)
def stats_line(lab, x, years):
    x = x[~np.isnan(x)]
    if len(x) < 3: return f'  {lab}: n {len(x)}'
    t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))); eq = np.cumsum(x); dd = (np.maximum.accumulate(eq) - eq).max()
    return f'  {lab}: n {len(x)} ({len(x)/years:.0f} a year) · mean {x.mean():+.2f} pts · total {x.sum():+.0f} pts · t {t:+.2f} · win {100*(x>0).mean():.0f}% · max drawdown {dd:.0f} pts'
say('\n## Walk-forward: the setting with the best t on all earlier years, traded the next year')
wf = np.full(len(D), np.nan); picks = {}
for Y in range(2015, int(yr.max()) + 2):
    tr = yr < Y; best = None
    for gi in range(len(GRID)):
        t, n = tstat(M[gi, tr])
        if n >= 80 and (best is None or t > best[0]): best = (t, gi, n)
    if best is None: continue
    picks[Y] = best
    if Y <= yr.max():
        te = yr == Y; wf[te] = M[best[1], te]; x = M[best[1], te]; x = x[~np.isnan(x)]
        say(f'  {Y}: W {GRID[best[1]][0]} E {GRID[best[1]][1]} P {GRID[best[1]][2]} {GRID[best[1]][3]:<4} K {GRID[best[1]][4]} {GRID[best[1]][5]:<4} (t {best[0]:+.2f} on {best[2]} earlier trades) → n {len(x):2d} · {x.sum() if len(x) else 0:+7.1f} pts')
nxt = picks[int(yr.max()) + 1]; say(f'  pick for {int(yr.max()) + 1}: W {GRID[nxt[1]][0]} E {GRID[nxt[1]][1]} P {GRID[nxt[1]][2]} {GRID[nxt[1]][3]} K {GRID[nxt[1]][4]} {GRID[nxt[1]][5]} (t {nxt[0]:+.2f}, n {nxt[2]})')
per = yr >= 2015; fa = trades(45, 0.3, 0.55, 'both', 0.25, '2R').values; fb = trades(30, 0.5, 0.55, 'long', 0.25, 'hold').values; ny = len(set(yr[per]))
say('\n## 2015-26, the same years for all three')
say(stats_line('WALK-FORWARD (optimised)', wf[per], ny)); say(stats_line('  … 2015-20', wf[(yr >= 2015) & (yr <= 2020)], 6)); say(stats_line('  … 2021-26', wf[yr >= 2021], 6))
say(stats_line('FIXED-A (paper default)  ', fa[per], ny)); say(stats_line('  … 2021-26', fa[yr >= 2021], 6))
say(stats_line('FIXED-B (grid cell, long)', fb[per], ny)); say(stats_line('  … 2015-20', fb[(yr >= 2015) & (yr <= 2020)], 6)); say(stats_line('  … 2021-26', fb[yr >= 2021], 6))
say('\n## Each knob\'s average effect (mean net points a trade over all settings that use the value, all years)')
G = pd.DataFrame(GRID, columns=['W', 'E', 'P', 'side', 'K', 'X']); G['mean'] = np.nanmean(M, axis=1); G['n'] = (~np.isnan(M)).sum(axis=1); G['t'] = [tstat(M[i])[0] for i in range(len(GRID))]
for k in ('W', 'E', 'P', 'side', 'K', 'X'): say(f'  {k}: ' + ' · '.join(f'{v} {m:+.2f}' for v, m in G[G.n >= 80].groupby(k)['mean'].mean().items()))
say(f'  settings with ≥ 80 trades: {(G.n >= 80).sum()} · above zero {100*(G[G.n >= 80]["mean"] > 0).mean():.0f}% · t ≥ 2 {100*(G[G.n >= 80].t >= 2).mean():.0f}%')
say('\n## HINDSIGHT (all years at once — not a result): the 5 best settings by t')
for r in G[G.n >= 80].sort_values('t', ascending=False).head(5).itertuples(): say(f'  W {r.W} E {r.E} P {r.P} {r.side:<4} K {r.K} {r.X:<4}: n {r.n} · mean {r.mean:+.2f} · t {r.t:+.2f}')
w = wf[per]; w = w[~np.isnan(w)]; tw = w.mean() / (w.std(ddof=1) / math.sqrt(len(w))) if len(w) > 2 else 0
a = wf[(yr >= 2015) & (yr <= 2020)]; b = wf[yr >= 2021]; ok = len(w) > 2 and w.mean() > 0 and tw >= 2.0 and np.nansum(a) > 0 and np.nansum(b) > 0 and np.nansum(w) > np.nansum(fa[per])
json.dump({'pick_next': dict(zip(('W', 'E', 'P', 'side', 'K', 'X'), [GRID[nxt[1]][0], GRID[nxt[1]][1], GRID[nxt[1]][2], GRID[nxt[1]][3], GRID[nxt[1]][4], GRID[nxt[1]][5]]))}, open(f'{ROOT}/research/programs/out/m10_straight_optimize_pick.json', 'w'))
say(f'\nVERDICT: {"PASS" if ok else "FAIL"} — walk-forward optimisation of the 10:00 straight-open trade against the paper default (walk-forward {np.nansum(w):+.0f} pts vs default {np.nansum(fa[per]):+.0f} pts, 2015-26)')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
