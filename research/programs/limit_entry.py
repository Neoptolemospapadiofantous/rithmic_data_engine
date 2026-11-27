#!/usr/bin/env python3
"""limit_entry.py — research/preregistered/2026-11-03_cost_reduction.md part (b). Read-only.
Plan-leg walk-forward trades: market entry at the open of the entry bar (edge_lab) vs a limit d ticks better, filled only if price
trades THROUGH it by >= 1 tick within W minutes. Missed signals = 0. Scored at today's size (gross x 307 / day ATR - today's MNQ cost)."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
ATR_NOW, TICK = 307.0, 0.25
LEGS = {'pdm_mom': 'data/readiness/all/reports/pdm_mom__full.wf_trades.csv',
        'pdm_gap': 'data/readiness/all/reports/pdm_gap__full.wf_trades.csv',
        'gap_or_retest': 'data/readiness/all/reports/gap_or_retest__full.wf_trades.csv',
        'hw_gap_or_retest_rr075_s1': 'data/readiness/all/reports/hw_gap_or_retest_rr075_s1__full.wf_trades.csv',
        'so_cascade': 'data/readiness/reports/so_cascade__full.wf_trades.csv'}
A = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3], dtype={0: np.int64, 1: float, 2: float, 3: float}).to_numpy()
T = A[:, 0].astype(np.int64); O, H, L = A[:, 1], A[:, 2], A[:, 3]; del A
print(f'NQ 1m bars {len(T)}', flush=True)
ERAS = (('all', 0, 99999999), ('2011-22', 0, 20221231), ('2023-26', 20230101, 99999999))
out = []
for leg, path in LEGS.items():
    tr = pd.read_csv(f'{ROOT}/{path}')
    e = np.searchsorted(T, tr.entry_epoch.values); ok = (e < len(T)) & (T[np.minimum(e, len(T) - 1)] == tr.entry_epoch.values)
    tr = tr[ok].copy(); e = e[ok]; skipped = int((~ok).sum())
    x = np.searchsorted(T, tr.exit_epoch.values, side='right') - 1           # bar holding the exit
    dirn = tr.dir.values; g = tr.gross_pts.values; atr = tr.atr.values; stop = tr.stop_pts.values; d8 = tr.date.values
    hm = (tr.entry_epoch.values % 86400) // 60
    stopped = (stop > 0) & (g <= -0.95 * stop); k = np.where((hm == 600) | (hm == 601), 0.010, 0.002)
    C = 0.91 + 0.45 + k * ATR_NOW + np.where(stopped, 0.5, 0.0)            # today's MNQ cost (readiness v2)
    C2 = C - 0.225 - k * ATR_NOW                                           # resting order: no entry half-spread, no latency term
    gt = g * ATR_NOW / atr; mkt = gt - C
    en = O[e]
    print(f'\n=== {leg}: {len(tr)} trades ({skipped} without an entry bar skipped)', flush=True)
    for dt in (1, 2):
        lim = en - dirn * dt * TICK
        for W in (1, 2, 5):
            fb = np.full(len(tr), -1)
            for j in range(W):
                b = np.minimum(e + j, len(T) - 1); inwin = (T[b] < tr.entry_epoch.values + 60 * W) & (b >= e + j)
                hit = np.where(dirn > 0, L[b] <= lim - TICK, H[b] >= lim + TICK) & inwin & (fb < 0)
                fb[hit] = b[hit]
            filled = (fb >= 0) & ((fb < x) | ((fb == x) & (g <= 0)))
            lim_i = np.where(filled, gt + dt * TICK - C, 0.0); lim_ii = np.where(filled, gt + dt * TICK - C2, 0.0)
            for era, lo, hi in ERAS:
                m = (d8 >= lo) & (d8 <= hi)
                if m.sum() < 10: continue
                f = filled[m]
                row = dict(leg=leg, ticks=dt, W=W, era=era, n=int(m.sum()), fill=f.mean(),
                           gross_filled=gt[m][f].mean() if f.any() else np.nan, gross_missed=gt[m][~f].mean() if (~f).any() else np.nan,
                           win_filled=(g[m][f] > 0).mean() if f.any() else np.nan, win_missed=(g[m][~f] > 0).mean() if (~f).any() else np.nan,
                           mkt=mkt[m].mean(), lim_i=lim_i[m].mean(), lim_ii=lim_ii[m].mean())
                out.append(row)
                print(f'  {dt}t W{W} {era:7} n {row["n"]:4d} fill {100*row["fill"]:5.1f}% | gross today-size filled {row["gross_filled"]:+7.2f} '
                      f'missed {row["gross_missed"]:+7.2f} (win {100*row["win_filled"]:.0f}% / {100*row["win_missed"]:.0f}%) | net/signal market '
                      f'{row["mkt"]:+6.2f} limit(i) {row["lim_i"]:+6.2f} limit(ii) {row["lim_ii"]:+6.2f}', flush=True)
R = pd.DataFrame(out); R.to_csv(f'{ROOT}/research/programs/out/limit_entry.csv', index=False, float_format='%.4f')
print('\nverdict per leg (limit(i) beats market in BOTH 2011-22 and 2023-26):')
for leg in LEGS:
    best = []
    for (dt, W), s in R[R.leg == leg].groupby(['ticks', 'W']):
        a = s.set_index('era')
        if {'2011-22', '2023-26'} <= set(a.index):
            better = all(a.loc[p, 'lim_i'] > a.loc[p, 'mkt'] for p in ('2011-22', '2023-26'))
            best.append((dt, W, better, a.loc['2023-26', 'lim_i'] - a.loc['2023-26', 'mkt'], a.loc['2023-26', 'fill']))
    print(f'  {leg:28} ' + ' | '.join(f'{dt}t W{W}: {"BETTER" if b else "worse"} ({dd:+.2f} pts/signal 2023-26, fill {100*fr:.0f}%)' for dt, W, b, dd, fr in best))
