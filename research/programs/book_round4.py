#!/usr/bin/env python3
"""book_round4.py — research/preregistered/2026-11-10_book_round4.md: per-period tables of the round-4 edge_lab runs (gap retest filter stack,
ES check, order flow) and the flag fresh-cross test on the arm F list + NQ/ES replays. Read-only. Output out/book_round4.txt."""
import sys, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; R = f'{ROOT}/research/programs/specs_20261110_round4/out/reports'
SP = sys.argv[1] if len(sys.argv) > 1 else None
L = [__doc__.strip().splitlines()[0], '']
def wf(name, cost):
    t = pd.read_csv(f'{R}/{name}.wf_trades.csv'); t['p'] = t.gross_pts - cost; t['y'] = t.date // 10000; return t
def row(lab, t, periods):
    s = f'  {lab:22s} n {len(t):5d} {t.p.mean():7.2f}'
    for a, b in periods: m = (t.y >= a) & (t.y <= b); s += f' | {a}-{b % 100:02d} {t.p[m].mean():7.2f} ({m.sum():4d})'
    return s
P = ((2010, 2019), (2020, 2024), (2025, 2026))
L.append('== 2. gap retest filter stack (NQ, walk-forward pts/trade at 0.25 pt; 2025-26 SEEN)')
G = {n: wf(f'{n}__full', 0.25) for n in ('g_base', 'g_side5', 'g_eff', 'g_nofomc', 'g_side5_eff', 'g_side5_nofomc', 'g_side5_eff_nofomc')}
for n, t in G.items(): L.append(row(n, t, P))
L.append('== 3. ES check of side5 (pts/trade at 0.10 pt)')
for n in ('es_g_base', 'es_g_side5', 'es_g_side5_not'): L.append(row(n, wf(f'{n}__full', 0.10), P))
L.append('== 4. order flow (cumulative delta agrees), walk-forward from 2023-09 (6 training months after 2023-03)')
for a, b in (('casc_flow_r4', 'casc_flow_twin_r4'), ('gor_flow_r4', 'gor_flow_twin_r4')):
    f, tw = wf(a, 0.25), wf(b, 0.25)
    rem = tw[~tw.date.isin(f.date)]
    L.append(f'  {a:18s} n {len(f):4d} {f.p.mean():7.2f} | twin n {len(tw):4d} {tw.p.mean():7.2f} | twin days the filter removed n {len(rem):3d} {rem.p.mean():7.2f}'
             f' | dates {f.date.min()}–{f.date.max()}')
    for lo, hi in ((20230101, 20260319), (20260320, 20261231)):
        m1 = (f.date >= lo) & (f.date <= hi); m2 = (rem.date >= lo) & (rem.date <= hi)
        L.append(f'     {lo}–{hi}: flow {f.p[m1].mean():7.2f} ({m1.sum()})  removed {rem.p[m2].mean() if m2.any() else float("nan"):7.2f} ({m2.sum()})')
# ---- 1. flags fresh cross ----
sys.path.insert(0, f'{ROOT}/research/programs'); from bias_features import load
L.append(''); L.append('== 1. flags: skip when the 1m close 5 min before entry was on the wrong side of the 09:30 open ($ per 1 contract)')
rng = np.random.default_rng(3)
def flag_test(path, sym, pv, cost, label):
    T = pd.read_csv(path, header=None).iloc[:, :12]; T.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
    X = load(sym); c = X['M']['c']; o = X['M']['o']; di = {d: i for i, d in enumerate(X['dates'])}
    T = T[T.date.isin(di)].copy(); T['off'] = T.hhmm.str[:2].astype(int) * 60 + T.hhmm.str[3:].astype(int) - 570; T = T[T.off > 5]
    i = T.date.map(di).values; dr = np.where(T.side == 'LONG', 1, -1)
    T['keep'] = np.sign(c[i, T.off.values - 6] - o[i, 0]) == dr; T['p'] = (T.pts - cost) * pv; T['y'] = T.date // 10000
    L.append(f'  {label}: {len(T)} trades, skip rate {1 - T.keep.mean():.0%}')
    ok = True; neg = 0
    for a, b in ((2010, 2014), (2015, 2019), (2020, 2026)):
        m = (T.y >= a) & (T.y <= b); g = T[m]; kr = g.keep.mean()
        r95 = np.quantile([g.p[rng.random(len(g)) < kr].mean() for _ in range(2000)], 0.95)
        al, kp, sk = g.p.mean(), g.p[g.keep].mean(), g.p[~g.keep].mean(); ok &= kp > al; neg += sk <= 0
        L.append(f'     {a}-{b % 100:02d}: all {al:7.1f}  kept {kp:7.1f} ({g.keep.sum():4d})  skipped {sk:7.1f} ({(~g.keep).sum():3d})  rand95 {r95:7.1f}')
    yy = T.groupby('y').apply(lambda g: g.p[g.keep].mean() - g.p.mean())
    L.append(f'     kept beats all in {(yy > 0).sum()} of {len(yy)} years · kept > all in every period: {ok} · skipped ≤ 0 in {neg}/3 periods')
flag_test(f'{OUT}/flags_armF_k2.0_trades.csv', 'NQ', 20, 0.25, 'NQ arm F list')
if SP:
    flag_test(f'{SP}/nq.csv', 'NQ', 20, 0.25, 'NQ replay cfg_k2.0')
    flag_test(f'{SP}/es.csv', 'ES', 50, 0.10, 'ES replay cfg_k2.0')
open(f'{OUT}/book_round4.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
