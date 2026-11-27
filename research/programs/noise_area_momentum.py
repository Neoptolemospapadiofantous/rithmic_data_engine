#!/usr/bin/env python3
"""noise_area_momentum.py — research/preregistered/2026-11-11_noise_area_momentum.md. Read-only.
Zarattini-Aziz-Barbon Noise Area intraday momentum as published, on NQ and ES 1-minute bars 2010-2026."""
import numpy as np, pandas as pd
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/noise_area_momentum.txt'
rng = np.random.default_rng(20261111)
COST = {'NQ': 0.25, 'ES': 0.10}; NMIN = 390
PER = (('2010-19', 2010, 2019), ('2020-26', 2020, 2026), ('2025-26', 2025, 2026), ('2010-26', 2010, 2026))
CHECK = [m for m in range(30, 361, 30)]            # minute index whose bar ENDS at 10:00, 10:30 … 15:30 → index 29, 59 … 359
L = [__doc__.strip().splitlines()[0], '']
def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else np.nan

def load(sym):
    d = pd.read_csv(f'{DB}/cache_filled/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    d['day'] = pd.to_datetime(d.t // 86400, unit='D'); d['m'] = (d.t % 86400) // 60 - 570
    d = d[(d.m >= 0) & (d.m < NMIN)]
    days = d.groupby('day').size(); days = days[days >= 350].index.values
    d = d[d.day.isin(days)]; di = np.searchsorted(days, d.day.values); n = len(days)
    C = np.full((n, NMIN), np.nan); C[di, d.m.values] = d.c.values
    O = np.full(n, np.nan); first = d.groupby('day').o.first(); O[:] = first.reindex(days).values
    tp = (d.h.values + d.l.values + d.c.values) / 3.0
    PV = np.zeros((n, NMIN)); V = np.zeros((n, NMIN)); PV[di, d.m.values] = tp * d.v.values; V[di, d.m.values] = d.v.values
    C = pd.DataFrame(C).ffill(axis=1).values
    with np.errstate(invalid='ignore', divide='ignore'): VW = np.cumsum(PV, 1) / np.cumsum(V, 1)
    return days, O, C, VW

def run(sym, minute_stop=False):
    days, O, C, VW = load(sym); n = len(days); cost = COST[sym]
    move = np.abs(C / O[:, None] - 1.0)
    sig = pd.DataFrame(move).rolling(14).mean().shift(1).values
    pc = np.concatenate([[np.nan], C[:-1, -1]])
    UB = np.maximum(O, pc)[:, None] * (1 + sig); LB = np.minimum(O, pc)[:, None] * (1 - sig)
    trades = []          # (day index, side, entry minute idx, exit minute idx, net bp)
    for j in range(15, n):
        if np.isnan(sig[j, 29]) or np.isnan(pc[j]): continue
        pos = 0; e = 0; ei = 0
        steps = range(29, 360) if minute_stop else [k - 1 for k in CHECK]
        for i in steps:
            c = C[j, i]; chk = ((i + 1) % 30 == 0)
            if pos != 0:
                stop = max(UB[j, i], VW[j, i]) if pos > 0 else min(LB[j, i], VW[j, i])
                if (c < stop) if pos > 0 else (c > stop):
                    trades.append((j, pos, ei, i, 1e4 * (pos * (c - e) - cost) / e)); pos = 0
            if pos == 0 and chk:
                if c > UB[j, i]: pos, e, ei = 1, c, i
                elif c < LB[j, i]: pos, e, ei = -1, c, i
        if pos != 0:
            c = C[j, -1]; trades.append((j, pos, ei, NMIN - 1, 1e4 * (pos * (c - e) - cost) / e))
    T = pd.DataFrame(trades, columns=['j', 'side', 'ei', 'xi', 'net']); T['yr'] = pd.to_datetime(days[T.j.values]).year
    yrs = pd.to_datetime(days).year.values
    daily = np.zeros(n); np.add.at(daily, T.j.values, T.net.values)
    # control 2: follow the move since the open at 10:00, hold to the close
    f = np.sign(C[:, 29] - O); foll = 1e4 * (f * (C[:, -1] - C[:, 29]) - cost) / C[:, 29]; foll[f == 0] = 0.0
    return dict(days=days, yrs=yrs, C=C, T=T, daily=daily, foll=foll, cost=cost)

def twins(R, lo, hi, runs=200):
    T = R['T']; T = T[(T.yr >= lo) & (T.yr <= hi)]; C = R['C']; yrs = R['yrs']; cost = R['cost']
    if len(T) == 0: return np.array([np.nan])
    pools = {y: np.where(yrs == y)[0] for y in np.unique(T.yr)}
    out = []
    side = T.side.values; ei = T.ei.values; xi = T.xi.values; ty = T.yr.values
    for _ in range(runs):
        jj = np.array([rng.choice(pools[y], 5) for y in ty])                  # (trades, 5) other sessions of the same year
        e = C[jj, ei[:, None]]; x = C[jj, xi[:, None]]
        out.append(np.nanmean(1e4 * (side[:, None] * (x - e) - cost) / e))
    return np.array(out)

RES = {}
for sym in ('NQ', 'ES'):
    R = run(sym); RES[sym] = R; T = R['T']
    L.append(f'== {sym}: {len(R["days"])} sessions, {len(T)} positions ({len(T) / len(R["days"]):.2f} per session), long share {100 * (T.side > 0).mean():.0f}%, win {100 * (T.net > 0).mean():.0f}%')
    for nm, lo, hi in PER:
        t = T[(T.yr >= lo) & (T.yr <= hi)]; m = (R['yrs'] >= lo) & (R['yrs'] <= hi); d = R['daily'][m]; fo = R['foll'][m]
        tw = twins(R, lo, hi) if nm != '2010-26' else np.array([np.nan])
        pts = (d / 1e4 * np.nanmean(R['C'][m][:, 0])).mean()
        L.append(f'   {nm}: positions {len(t)} net {t.net.mean():+6.2f} bp (win {100 * (t.net > 0).mean():.0f}%) | per session {d.mean():+6.2f} bp (t {tstat(d):+5.2f}, ≈ {pts:+.1f} pts) | twins median {np.nanmedian(tw):+6.2f} p95 {np.nanpercentile(tw, 95) if not np.isnan(tw).all() else np.nan:+6.2f} |'
                 f' follow-the-open at 10:00: per session {fo.mean():+6.2f} bp (t {tstat(fo):+5.2f})')
        RES[(sym, nm)] = (d.mean(), tstat(d), np.nanpercentile(tw, 95) if not np.isnan(tw).all() else np.nan, fo.mean(), t.net.mean())
    by = pd.Series(R['daily']).groupby(R['yrs']).sum()
    L.append('   by year (sum of daily net bp): ' + ' '.join(f'{y}:{v:+.0f}' for y, v in by.items()))
    R2 = run(sym, minute_stop=True); T2 = R2['T']
    L.append('   stop checked every minute (description): ' + ' | '.join(f'{nm} per session {R2["daily"][(R2["yrs"] >= lo) & (R2["yrs"] <= hi)].mean():+6.2f} bp' for nm, lo, hi in PER[:3]) + f' | positions {len(T2)}')
    L.append('')
q = RES
c1 = all(q[('NQ', p)][0] > 0 for p in ('2010-19', '2020-26', '2025-26')); c2 = q[('NQ', '2010-26')][1] >= 3
c3 = all(q[('NQ', p)][4] > q[('NQ', p)][2] for p in ('2010-19', '2020-26')); c4 = all(q[('NQ', p)][0] > q[('NQ', p)][3] for p in ('2010-19', '2020-26'))
c5 = q[('ES', '2010-26')][0] > 0
L.append(f'CHECKS (NQ): net per session > 0 in all three {"yes" if c1 else "NO"} · daily t ≥ 3 over 2010-26 {"yes" if c2 else "NO"} ({q[("NQ", "2010-26")][1]:+.2f}) · per-position net above twins p95 in both eras {"yes" if c3 else "NO"} · above follow-the-open in both eras {"yes" if c4 else "NO"} · ES net > 0 {"yes" if c5 else "NO"}')
L.append('VERDICT (pre-registered): ' + ('PASS' if all([c1, c2, c3, c4, c5]) else 'FAIL'))
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
