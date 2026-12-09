#!/usr/bin/env python3
"""open_scalp_exits.py — research/preregistered/2026-12-09_open_scalp_exits.md. Read-only research.
Trail / break-even / other targets on the open scalp's entries, tape fills, honest stop fills. → out/open_scalp_exits.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/open_scalp_limit.py').read()
exec(src[:src.index("AUD = []; res =")])                              # data, signals S, files, helpers (FEE, TICK, LAT)
OUT = f'{ROOT}/research/programs/out/open_scalp_exits.txt'; LN.clear()
MIN = 60_000_000
def run_exit(T, qts, qbid, i0, e, R, kind, hold_min):
    """One trade from trade index i0 at entry price e. Returns (points, exit kind)."""
    t_end = T[0][i0 - 1] + hold_min * MIN if i0 > 0 else T[0][i0] + hold_min * MIN
    i1 = int(np.searchsorted(T[0], t_end)); px = T[1][i0:i1]
    if len(px) == 0: return None
    best = np.maximum.accumulate(np.concatenate([[e], px]))[:-1]         # the best price BEFORE each trade
    tgt = None
    if kind == 'E1': stop = np.full(len(px), e - R); tgt = e + R
    elif kind == 'E2': stop = np.full(len(px), e - R); tgt = e + 0.5 * R
    elif kind == 'E3': stop = np.full(len(px), e - R); tgt = e + 2 * R
    elif kind == 'E4': stop = np.full(len(px), e - R)
    elif kind in ('T1', 'T4'): stop = best - R
    elif kind == 'T2': stop = np.where(best >= e + 0.5 * R, best - 0.5 * R, e - R)
    elif kind == 'T3': stop = np.where(best >= e + 0.5 * R, e, e - R); tgt = e + R
    hs = np.flatnonzero(px <= stop); ht = np.flatnonzero(px > tgt) if tgt is not None else np.array([], int)
    a_ = hs[0] if len(hs) else 10**9; b_ = ht[0] if len(ht) else 10**9
    if a_ == 10**9 and b_ == 10**9:
        q = int(np.searchsorted(qts, t_end)) - 1; return (qbid[q] if q >= 0 else px[-1]) - e, 'time'
    if a_ <= b_: return px[a_] - e, 'stop'                                # honest: the triggering trade's price
    return tgt - e, 'target'
KINDS = [('E1', 'target 1 R, stop 1 R (as it is)', 30), ('E2', 'target 0.5 R, stop 1 R', 30), ('E3', 'target 2 R, stop 1 R', 30), ('E4', 'no target, stop 1 R', 30),
         ('T1', 'trail 1 R, no target', 30), ('T2', 'trail 0.5 R after +0.5 R', 30), ('T3', 'break-even at +0.5 R, target 1 R', 30), ('T4', 'trail 1 R, no target, 60 min', 60)]
rows = []
for f in files:
    D = pd.read_csv(io.BytesIO(subprocess.run(['zstd', '-dc', f], capture_output=True).stdout), header=None, names=['k', 'ts', 'a', 'b', 'c', 'd'], dtype={'k': str})
    if D.empty: continue
    Q = D[D.k == 'Q']; Tt = D[D.k == 'T']; qts, qbid, qask = Q.ts.values, Q.a.values.astype(float), Q.c.values.astype(float)
    T = (Tt.ts.values, Tt.a.values.astype(float))
    if len(qts) == 0 or len(T[0]) == 0: continue
    for s in S[(S.t0 >= qts[0]) & (S.t0 <= qts[-1] - 65 * MIN)].itertuples():
        tE = s.t0 + LAT; q = int(np.searchsorted(qts, tE, side='right')) - 1
        if q < 0 or tE - qts[q] > 5_000_000: continue
        ask = qask[q]; R = 1.5 * s.atr; i0 = int(np.searchsorted(T[0], tE, side='right'))
        if i0 <= 0 or i0 >= len(T[0]) or T[0][i0] - tE > 60 * MIN: continue
        r = {'day': s.day, 't0': s.t0, 'R': R}
        for k, _, hm in KINDS:
            x = run_exit(T, qts, qbid, i0, ask, R, k, hm)
            if x is None: r = None; break
            r[k] = x[0] - FEE; r[k + '_kind'] = x[1]
        if r: rows.append(r)
    del D, Q, Tt
X = pd.DataFrame(rows); X.to_csv(OUT.replace('.txt', '_trades.csv'), index=False)
say('# The open scalp: trail, break-even, or a different target — research/preregistered/2026-12-09_open_scalp_exits.md')
say(f'entries: {len(X):,} signals on {X.day.nunique()} days, 2023-03 → 2026-03 · every signal on its own · net of the {FEE}-pt fee · R = 1.5 × ATR14(1m), median {X.R.median():.1f} pts')
def dt(v):
    d_ = v.groupby(X.day).sum(); return d_.mean() / (d_.std(ddof=1) / math.sqrt(len(d_))) if len(d_) > 2 and d_.std(ddof=1) > 0 else 0.0
say('\n## Result by exit (points and R a trade; paired difference from E1 on the same entries)')
ok = []
for k, nm, hm in KINDS:
    v = X[k]; kd = X[k + '_kind'].value_counts(normalize=True); d = v - X['E1']
    say(f'  {k}  {nm:<33} {v.mean():+6.2f} pts · {(v / X.R).mean():+.3f} R · win {100*(v>0).mean():2.0f}% · t {dt(v):+.2f} · vs E1 {d.mean():+.2f} pts (t {dt(d):+.2f}) · '
        f'target {100*kd.get("target",0):.0f}% stop {100*kd.get("stop",0):.0f}% time {100*kd.get("time",0):.0f}% · worst {v.min():+.0f}')
    if k != 'E1' and dt(d) >= 2.7 and v.mean() > 0 and dt(v) >= 2.0: ok.append(k)
e1 = X[X.E1_kind == 'stop']; say(f'\nhonest stop fills: a 1 R stop filled {(-(e1.E1 + FEE) - e1.R).mean():.2f} pts beyond the stop on average (worst {(-(e1.E1 + FEE) - e1.R).max():.2f}), {len(e1)} stops')
say(f'\nVERDICT: {"PASS " + ", ".join(ok) if ok else "FAIL"} — a trail, break-even or different target on the open scalp, against target 1 R / stop 1 R')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
