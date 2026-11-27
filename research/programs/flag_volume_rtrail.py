#!/usr/bin/env python3
"""flag_volume_rtrail.py — research/preregistered/2026-11-09_flag_volume_rtrail.md. Read-only.
argv: NQ base trades CSV, ES base trades CSV, trail dir (nq_k<k>_a<a>_n<t>.csv / es_…, wick_flag_replay TRAIL_R/TRAIL_ARM/TRAIL_NOTGT).
A: arm F flags split by clock-normalised volume before the entry. B: R-distance trailing stop grid vs the base exit."""
import sys, os, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261109)
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
P = print

def load(path):
    T = pd.read_csv(path, header=None).iloc[:, :12]; T.columns = COLS
    T['m'] = T.hhmm.str[:2].astype(int) * 60 + T.hhmm.str[3:5].astype(int)
    T['dir'] = np.where(T.side == 'LONG', 1, -1); T['risk'] = (T.entry - T.stop).abs()
    T['year'] = T.date // 10000; T['per'] = np.where(T.year <= 2019, '2010-19', '2020-26')
    return T[T.risk > 0].reset_index(drop=True)

def vol_matrix(cache):
    A = pd.read_csv(f'{cache}/NQ.csv', header=None, usecols=[0, 5], names=['t', 'v'])
    d = pd.to_datetime(A.t, unit='s'); A['date'] = d.dt.strftime('%Y%m%d').astype(int); A['k'] = d.dt.hour * 60 + d.dt.minute - 570
    A = A[(A.k >= 0) & (A.k < 390)]
    M = A.pivot_table(index='date', columns='k', values='v', aggfunc='sum').reindex(columns=range(390))
    return M  # NaN where a minute is missing

def busy(T, M, L, lag=0):
    """window volume of bars [m-L-lag, m-lag) (from 09:30) ÷ the same window's mean over the prior 20 sessions (≥ 10)."""
    dates = M.index.values; pos = {d: i for i, d in enumerate(dates)}; V = M.fillna(0).values; C = np.cumsum(np.column_stack([np.zeros(len(V)), V]), 1)
    out = np.full(len(T), np.nan)
    for r, (d, m) in enumerate(zip(T.date.values, T.m.values)):
        if d not in pos: continue
        i = pos[d]; b = m - 570 - lag; a = max(b - L, 0)
        if b - a < 3 or i < 10: continue
        cur = C[i, b] - C[i, a]; prev = C[max(i - 20, 0):i, b] - C[max(i - 20, 0):i, a]
        prev = prev[prev > 0]
        if len(prev) >= 10: out[r] = cur / prev.mean()
    return out

def with_cost(T, cost):
    T = T.copy(); T['net'] = T.pts - cost; T['R'] = T.net / T.risk; return T

def part_a(N, E):
    P('=== A: flags only when volume is coming in (busy15 ≥ 1.0 = louder than normal for that minute) ===')
    ok = True
    for nm, T, cache in (('NQ', N, f'{ROOT}/data/edge_lab/cache'), ('ES', E, sys.argv[2].rsplit('/', 1)[0] + '/es')):
        M = vol_matrix(cache)
        T['b15'] = busy(T, M, 15); T['b30'] = busy(T, M, 30); T['bprev'] = busy(T, M, 15, lag=15)
        P(f'[{nm}] flags {len(T)}, with busy15 {T.b15.notna().sum()}; busy15 median {T.b15.median():.2f}, share ≥ 1.0 {np.mean(T.b15 >= 1):.0%}')
        for cost in (0.25, 1.0):
            X = with_cost(T[T.b15.notna()], cost)
            for per in ('2010-19', '2020-26'):
                L = X[X.per == per]; a = L.b15 >= 1.0
                d = L[a].R.mean() - L[~a].R.mean(); gain = -L[~a].net.sum()
                line = (f'  cost {cost} {per}: busy {a.sum():4d} R {L[a].R.mean():+.3f} net {L[a].net.sum():+7.0f} | quiet {(~a).sum():4d} R {L[~a].R.mean():+.3f}'
                        f' net {L[~a].net.sum():+7.0f} | diff {d:+.3f} | skip-quiet gain {gain:+.0f} pts')
                if nm == 'NQ' and cost == 0.25:
                    k = int((~a).sum()); draws = np.array([-L.net.values[rng.choice(len(L), k, replace=False)].sum() for _ in range(1000)])
                    beat = np.mean(gain > draws); line += f' | beats {beat:.0%} of random skips'
                    ok &= (d >= 0.10) and (gain > 0) and (beat >= 0.95)
                if nm == 'NQ' and cost == 1.0: ok &= (d >= 0.10) and (gain > 0)
                if nm == 'ES' and cost == 0.25: ok &= d > 0
                if nm == 'ES' and cost == 1.0: continue
                P(line)
        X = with_cost(T, 0.25)
        P(f'  [descriptive {nm}, 0.25 pt] R/flag by group, 2010-19 | 2020-26:')
        def show(lbl, msk):
            r = [X[msk & (X.per == p)].R for p in ('2010-19', '2020-26')]
            P(f'    {lbl:28s} n {len(r[0]):4d} R {r[0].mean():+.3f} | n {len(r[1]):4d} R {r[1].mean():+.3f}')
        for col in ('b15', 'b30'):
            for th in (0.8, 1.0, 1.25, 1.5):
                show(f'{col} ≥ {th}', X[col] >= th); show(f'{col} <  {th}', X[col] < th)
        q = X.b15.quantile([1 / 3, 2 / 3]).values
        show('b15 bottom third', X.b15 < q[0]); show('b15 middle third', (X.b15 >= q[0]) & (X.b15 < q[1])); show('b15 top third', X.b15 >= q[1])
        rising = X.b15 > X.bprev
        show('rising (last 15 > prior 15)', rising & X.bprev.notna()); show('falling', ~rising & X.bprev.notna())
    P(f'A VERDICT: {"PASS" if ok else "FAIL"}')

def daily(T, days):
    return T.groupby('date').net.sum().reindex(days, fill_value=0.0)

def part_b(N, E, tdir):
    P('\n=== B: R-distance trailing stop vs the base exit (wick stop + measured-move target) ===')
    days = np.array(sorted(set(pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0]).iloc[:, 0]
                               .pipe(lambda s: pd.to_datetime(s, unit='s').dt.strftime('%Y%m%d').astype(int)))))
    days = days[(days >= 20100701) & (days <= 20261106)]
    per_of = lambda d: np.where(d // 10000 <= 2019, '2010-19', '2020-26')
    def stats(T, cost):
        X = with_cost(T, cost); out = {}
        for per in ('2010-19', '2020-26'):
            L = X[X.per == per]; out[per] = (len(L), L.R.mean(), L.net.sum(), (L.reason == 'target').mean(), (L.net > 0).mean())
        return X, out
    bN = {c: stats(N, c) for c in (0.25, 1.0)}; bE = stats(E, 0.25)
    for c in (0.25, 1.0):
        o = bN[c][1]
        P(f'BASE NQ cost {c}: ' + ' | '.join(f'{p} n {o[p][0]} R {o[p][1]:+.3f} net {o[p][2]:+.0f} win {o[p][4]:.0%}' for p in o))
    P(f'BASE ES cost 0.25: ' + ' | '.join(f'{p} R {bE[1][p][1]:+.3f}' for p in bE[1]))
    P('cell (k R trail, arm a R, target)      NQ 0.25 pt: n R net win 2010-19 | 2020-26 | day-diff t 2010-19 / 2020-26 | 1.0 pt ahead? | ES R diff | PASS')
    for k in ('0.5', '1', '1.5', '2'):
        for a in ('0', '1'):
            for t in ('0', '1'):
                f = f'{tdir}/nq_k{k}_a{a}_n{t}.csv'; fe = f'{tdir}/es_k{k}_a{a}_n{t}.csv'
                if not (os.path.exists(f) and os.path.getsize(f) > 0): P(f'  missing {f}'); continue
                C = load(f); CE = load(fe)
                X, o = stats(C, 0.25); X1, o1 = stats(C, 1.0); _, oe = stats(CE, 0.25)
                dd = daily(X, days) - daily(bN[0.25][0], days); pp = per_of(dd.index.values)
                ts = {p: dd[pp == p].mean() / dd[pp == p].std() * np.sqrt((pp == p).sum()) for p in ('2010-19', '2020-26')}
                ahead1 = all(o1[p][2] > bN[1.0][1][p][2] and o1[p][1] > bN[1.0][1][p][1] for p in o1)
                ediff = [oe[p][1] - bE[1][p][1] for p in oe]
                ok = (all(o[p][2] > bN[0.25][1][p][2] and o[p][1] > bN[0.25][1][p][1] for p in o)
                      and ts['2020-26'] >= 2.0 and ts['2010-19'] > 0 and ahead1 and all(e > 0 for e in ediff))
                P(f'  k {k:>3s} arm {a} {"no tgt" if t == "1" else "tgt   "}  '
                  + ' | '.join(f'{o[p][0]:4d} {o[p][1]:+.3f} {o[p][2]:+6.0f} {o[p][4]:.0%}' for p in o)
                  + f' | t {ts["2010-19"]:+.1f} / {ts["2020-26"]:+.1f} | {"yes" if ahead1 else "no "} | {ediff[0]:+.3f} {ediff[1]:+.3f} | {"PASS" if ok else "-"}')

def main():
    N = load(sys.argv[1]); E = load(sys.argv[2])
    part_a(N, E)
    part_b(N, E, sys.argv[3])

if __name__ == '__main__':
    main()
