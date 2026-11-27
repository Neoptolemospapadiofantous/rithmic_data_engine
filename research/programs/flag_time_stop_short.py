#!/usr/bin/env python3
"""flag_time_stop_short.py — research/preregistered/2026-11-10_flag_time_stop_short.md. Read-only research.
Arm F flags: the binary's conditional time stop (EXIT_TIME=N, only trades not yet at +1R) and a plain re-sim time stop
(flat N minutes after the entry bar whatever the P&L), N = 5/10/15/30, vs the 2x-pole base."""
import os, io, math, subprocess
import numpy as np, pandas as pd

ROOT = '/home/theone/Desktop/rithmic_engine'
BIN = f'{ROOT}/data/flags_forward/wick_flag_replay'; CFG = f'{ROOT}/config/abk_flags_config.json'
OUT = f'{ROOT}/research/programs/out'
ESC = '/tmp/flag_exits_escache'
CACHE = {'NQ': f'{ROOT}/data/edge_lab/cache', 'ES': ESC}
PV = {'NQ': 20.0, 'ES': 50.0}; COST = {'NQ': 0.25, 'ES': 0.10}
COLS = ['date', 'why', 'dir', 'hm', 'entry', 'stop', 'target', 'units', 'exit', 'pts', 'usd', 'reason']
PER = {'2010-19': (20100701, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231), 'all': (20100701, 20261231)}
NS = (5, 10, 15, 30); EOD = 385   # 15:55 bar index from 09:30

def run(sym, env):
    if sym == 'ES' and not os.path.exists(f'{ESC}/NQ.csv'):
        os.makedirs(ESC, exist_ok=True); os.symlink(f'{CACHE["NQ"]}/ES.csv', f'{ESC}/NQ.csv')
    e = {k: v for k, v in os.environ.items() if not k.startswith(('EXIT_', 'TRAIL_', 'SPLIT_', 'TGT_'))}; e.update(env)
    r = subprocess.run([BIN, CFG, CACHE[sym], '20100701', '20261231'], capture_output=True, text=True, env=e)
    d = pd.read_csv(io.StringIO(r.stdout), header=None, names=COLS, usecols=range(12))
    d['key'] = d.date.astype(str) + d.hm + d.dir
    return d.drop_duplicates('key').set_index('key')

def day_mats(sym):
    raw = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 2, 3, 4], names=['t', 'h', 'l', 'c'])
    m = (raw.t % 86400) // 60 - 570; raw = raw[(m >= 0) & (m < 390)].copy(); raw['m'] = ((raw.t % 86400) // 60 - 570).astype(int)
    raw['d'] = pd.to_datetime(raw.t // 86400, unit='D').dt.strftime('%Y%m%d').astype(int)
    days = np.sort(raw.d.unique()); di = {d: i for i, d in enumerate(days)}
    H = np.full((len(days), 390), np.nan); L = H.copy(); C = H.copy()
    ii = raw.d.map(di).values; mm = raw.m.values
    H[ii, mm] = raw.h.values; L[ii, mm] = raw.l.values; C[ii, mm] = raw.c.values
    C = pd.DataFrame(C).ffill(axis=1).values   # a missing minute keeps the last close; H/L NaN never trigger
    return di, H, L, C

def resim(H, L, C, i, side, entry, stop, target, m, N=None):
    cl = C[i, m]
    if side * (stop - cl) >= 0: return stop, 'stop'
    if side * (cl - target) >= 0: return target, 'target'
    for j in range(m + 1, EOD + 1):
        if (L[i, j] <= stop) if side > 0 else (H[i, j] >= stop): return stop, 'stop'
        if (H[i, j] >= target) if side > 0 else (L[i, j] <= target): return target, 'target'
        if N is not None and j - m >= N: return C[i, j], 'time'
    return C[i, EOD], 'eod'

def tstat(a, b):
    k = a.index.intersection(b.index); dif = (b[k] - a[k]).values
    if len(dif) < 3 or dif.std(ddof=1) == 0: return 0.0, 0.0
    return dif.mean(), dif.mean() / (dif.std(ddof=1) / math.sqrt(len(dif)))

def yrs(lo, hi, dates):
    a = pd.Timestamp(str(lo)); b = min(pd.Timestamp(str(hi)), pd.Timestamp(str(int(dates.max()))))
    return max(1, len(pd.bdate_range(a, b))) / 252

L_ = [__doc__.strip().splitlines()[0], 'R = |entry - stop|; $ per 1 contract after $5; CTS = binary EXIT_TIME (only trades not at +1R); PTS = plain re-sim', '']
for sym in ('NQ', 'ES'):
    base = run(sym, {}); side = np.where(base.dir == 'LONG', 1, -1); risk = (base.entry - base.stop).abs().values
    R = {}; P = {}
    def put(name, exitpx):
        pts = side * (exitpx - base.entry.values) - COST[sym]
        R[name] = pd.Series(pts / risk, index=base.index); P[name] = pd.Series(pts * PV[sym], index=base.index)
    put('BASE binary', base.exit.values)
    for N in NS:   # binary conditional time stop: align by key, missing keys keep base (same entries by construction)
        d = run(sym, {'EXIT_TIME': str(N)}).reindex(base.index)
        put(f'CTS-{N}', np.where(d.exit.notna(), d.exit.values, base.exit.values))
    di, H, L, C = day_mats(sym)
    ex = {k: [] for k in ['RESIM base'] + [f'PTS-{N}' for N in NS]}; why = []
    for r, s in zip(base.itertuples(), side):
        i = di.get(int(r.date)); m = int(r.hm[:2]) * 60 + int(r.hm[3:]) - 570
        if i is None or not (0 <= m <= EOD):
            for k in ex: ex[k].append(r.exit)
            why.append(r.reason); continue
        e0, w0 = resim(H, L, C, i, s, r.entry, r.stop, r.target, m); ex['RESIM base'].append(e0); why.append(w0)
        for N in NS: ex[f'PTS-{N}'].append(resim(H, L, C, i, s, r.entry, r.stop, r.target, m, N)[0])
    for k, v in ex.items(): put(k, np.array(v))
    norm = lambda x: {'eod': 'close', 'close': 'close'}.get(x, x)
    match = np.mean([norm(a) == norm(b) for a, b in zip(base.reason.values, why)])
    L_.append(f'== {sym}: {len(base)} trades · re-sim base exit reason matches the binary on {100 * match:.1f} %')
    L_.append(f'{"variant":12s} | ' + ' | '.join(f'{p}: {"n":>4s} {"win":>4s} {"R/tr":>6s} {"$/tr":>7s} {"$/yr":>8s} {"dR":>6s} {"t":>5s}' for p in PER))
    for name in R:
        ref = 'RESIM base' if name.startswith(('PTS', 'RESIM')) else 'BASE binary'
        cells = []
        for p, (lo, hi) in PER.items():
            msk = (base.date >= lo) & (base.date <= hi); r = R[name][msk]; dpl = P[name][msk]
            dm, t = tstat(R[ref][msk], r) if name != ref else (0.0, 0.0)
            cells.append(f'{p}: {len(r):4d} {100 * (r > 0).mean():3.0f}% {r.mean():+6.3f} {dpl.mean():+7.1f} {dpl.sum() / yrs(lo, hi, base.date):+8.0f} {dm:+6.3f} {t:+5.2f}')
        L_.append(f'{name:12s} | ' + ' | '.join(cells))
    L_.append('')
open(f'{OUT}/flag_time_stop_short.txt', 'w').write('\n'.join(L_) + '\n'); print('\n'.join(L_))
