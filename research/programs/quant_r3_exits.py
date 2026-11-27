#!/usr/bin/env python3
"""quant_r3_exits.py — round 3 T4 (target per entry-hour bucket from the empirical hit table, walk-forward) and T5 (HAR stops for flags).
Bar re-simulation on the 1m RTH matrix: checks from the bar after entry, stop before target on a bar that hits both, trail updated after
the bar is checked, flat at the 15:54 close. $5 a contract (0.25 pt). Read-only. Output out/quant_r3_exits.txt."""
import math, sys, numpy as np, pandas as pd
from numba import njit
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; C = 0.25; PV = 20
sys.path.insert(0, f'{ROOT}/research/programs'); from bias_features import load
NQ = load('NQ'); M = NQ['M']; h, l, c, o = M['h'], M['l'], M['c'], M['o']; dates = NQ['dates']; di = {d: i for i, d in enumerate(dates)}

@njit(cache=True)
def sim(h, l, c, d, j0, E, dr, sd, tk, trail):
    """sd = stop distance (pts); tk = target in R (0 = none); trail: stop follows best − 0.5R once best ≥ +0.5R."""
    st = E - dr * sd; tg = E + dr * tk * sd; best = E
    for j in range(j0, 385):
        if (dr > 0 and l[d, j] <= st) or (dr < 0 and h[d, j] >= st): return dr * (st - E)
        if tk > 0 and ((dr > 0 and h[d, j] >= tg) or (dr < 0 and l[d, j] <= tg)): return tk * sd
        if trail:
            best = max(best, h[d, j]) if dr > 0 else min(best, l[d, j])
            if dr * (best - E) >= 0.5 * sd:
                ns = best - dr * 0.5 * sd
                if dr * (ns - st) > 0: st = ns
    return dr * (c[d, 384] - E)
TK = [1.0, 1.5, 2.0, 3.0, 4.0, 0.0]; TKN = ['1R', '1.5R', '2R', '3R', '4R', 'hold']
L = [__doc__.strip().splitlines()[0], '']
def wf_choose(G, bucket, fixed_col, label_fixed, extra=None):
    """G: DataFrame with yr, bucket, and one column per target (pts net). Each year picks per bucket the best mean over earlier years."""
    pick = np.full(len(G), np.nan)
    for Y in sorted(G.yr.unique()):
        if Y < 2015: continue
        for b in G[bucket].unique():
            past = G[(G.yr < Y) & (G[bucket] == b)]; cur = ((G.yr == Y) & (G[bucket] == b)).values
            if len(past) < 30: col = fixed_col
            else: col = max(TKN, key=lambda k: past[k].mean())
            pick[cur] = G.loc[cur, col].values
    G['wf'] = pick; out = []
    for a, b in ((2015, 2019), (2020, 2026)):
        m = (G.yr >= a) & (G.yr <= b)
        row = f'   {a}-{b % 100:02d}: walk-forward {G.wf[m].mean() * PV:7.1f} $/tr | {label_fixed} {G[fixed_col][m].mean() * PV:7.1f}'
        if extra: row += f' | {extra[0]} {G[extra[1]][m].mean() * PV:7.1f}'
        row += ' | ' + ' '.join(f'{k}:{G[k][m].mean() * PV:.0f}' for k in TKN); out.append(row)
    return out
# ---------------- T4 cascade ----------------
atr = np.full(len(dates), np.nan); a = None; hi = h.max(1); lo = l.min(1); cl = c[:, -1]
for i in range(len(dates)):
    atr[i] = a if a is not None else np.nan
    tr = hi[i] - lo[i] if i == 0 else max(hi[i] - lo[i], abs(hi[i] - cl[i - 1]), abs(lo[i] - cl[i - 1])); a = tr if a is None else a + (tr - a) / 14
rows = []
for i in range(1, len(dates)):
    U = atr[i]
    if not np.isfinite(U): continue
    for at, kk in ((590, 0.2), (630, 0.35), (660, 0.35), (690, 0.35)):
        px = c[i, at - 571]
        if abs(px - o[i, 0]) > kk * U:
            dr = 1 if px > o[i, 0] else -1
            rows.append([dates[i] // 10000, at] + [sim(h, l, c, i, at - 570, px, dr, 0.25 * U, t, False) - C for t in TK]); break
K = pd.DataFrame(rows, columns=['yr', 'bucket'] + TKN)
L.append(f'=== T4 cascade: target per entry time (09:50 / 10:30 / 11:00 / 11:30) chosen walk-forward from {TKN}; live = 3R. {len(K)} trades')
L += wf_choose(K, 'bucket', '3R', 'fixed 3R (live)')
# ---------------- flags ----------------
F = pd.read_csv(f'{OUT}/flags_armF_k2.0_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
F = F[F.date.isin(di)].copy(); F['off'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int) - 570; F = F[(F.off >= 0) & (F.off < 384)]
F['dr'] = np.where(F.side == 'LONG', 1, -1); F['sd'] = (F.entry - F.stop).abs(); F = F[F.sd > 0]; F['yr'] = F.date // 10000; F['bucket'] = (F.off + 570) // 60
F['rec'] = F.pts - C
for t, n in zip(TK, TKN): F[n] = [sim(h, l, c, di[r.date], r.off + 1, r.entry, r.dr, r.sd, t, False) - C for r in F.itertuples()]
F['trail'] = [sim(h, l, c, di[r.date], r.off + 1, r.entry, r.dr, r.sd, 0.0, True) - C for r in F.itertuples()]
L += ['', f'=== T4 flags: target per entry hour chosen walk-forward; compared with the recorded arm-F result (2×pole target + 0.5R trail). {len(F)} trades']
L += wf_choose(F, 'bucket', '2R', 'fixed 2R sim', extra=('recorded arm F', 'rec'))
L.append(f'   (simulator check — 0.5R trail, no target: 15-19 {F.trail[(F.yr >= 2015) & (F.yr <= 2019)].mean() * PV:.1f}, 20-26 {F.trail[F.yr >= 2020].mean() * PV:.1f} $/tr)')
# ---------------- T5 HAR stops ----------------
VOL = pd.read_csv(f'{OUT}/quant_tier_vol.csv').set_index('date'); har = VOL['f_HAR_linreg'].shift(1)
F['sig'] = F.date.map(har) ** 0.5 * F.date.map(lambda d: o[di[d], 0])
G = F[F.sig.notna()].copy(); G['sdh'] = np.nan
for Y in range(2016, 2027):
    past = G[G.yr < Y]
    if len(past) < 100: continue
    cfac = (past.sd / past.sig).median(); G.loc[G.yr == Y, 'sdh'] = G.loc[G.yr == Y, 'sig'] * cfac
G = G[G.sdh.notna()]
for lab, sdcol in (('pole', 'sd'), ('HAR', 'sdh')):
    G[f'{lab}_2R'] = [sim(h, l, c, di[r.date], r.off + 1, r.entry, r.dr, getattr(r, sdcol), 2.0, False) - C for r in G.itertuples()]
    G[f'{lab}_tr'] = [sim(h, l, c, di[r.date], r.off + 1, r.entry, r.dr, getattr(r, sdcol), 0.0, True) - C for r in G.itertuples()]
L += ['', f'=== T5 flags: HAR stop (c·σ_session, median matched to the pole stop on earlier years) vs pole stop, same entries 2016-26, {len(G)} trades']
for ex in ('2R', 'tr'):
    for a, b in ((2016, 2019), (2020, 2026)):
        m = (G.yr >= a) & (G.yr <= b)
        pr = (G[f'pole_{ex}'] / G.sd)[m].mean(); hr = (G[f'HAR_{ex}'] / G.sdh)[m].mean()
        L.append(f'   exit {"2R target" if ex == "2R" else "0.5R trail"} {a}-{b % 100:02d}: pole {G[f"pole_{ex}"][m].mean() * PV:7.1f} $/tr ({pr:+.3f} R) | '
                 f'HAR {G[f"HAR_{ex}"][m].mean() * PV:7.1f} $/tr ({hr:+.3f} R)  median stop pole {G.sd[m].median():.1f} HAR {G.sdh[m].median():.1f} pts')
open(f'{OUT}/quant_r3_exits.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
