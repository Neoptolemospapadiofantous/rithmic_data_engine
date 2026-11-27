#!/usr/bin/env python3
"""flag_clusters2.py — amendment 2 of research/preregistered/2026-11-04_flag_clusters.md. Read-only.
More combinations of the 13 flag measurements: triples (terciles), quintile singles/pairs, a walk-forward cell rule and a ridge model,
and a shuffled-outcome chance check. Input: out/wick_flag_replay_A_feat.csv."""
import csv, itertools, math, random, statistics as st
import numpy as np
NAMES = ['tf', 'minute', 'pole_bars', 'flag_bars', 'pole_x_bar', 'pullback', 'flag_range', 'wick', 'close_pos', 'pole_up', 'straight',
         'vwap_dist', 'risk_x_bar']
rows = []
for a in csv.reader(open('/home/theone/Desktop/rithmic_engine/research/programs/out/wick_flag_replay_A_feat.csv')):
    stop = abs(float(a[4]) - float(a[5])); g = float(a[9]) / stop
    rows.append((int(a[0]), g - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / 20.8, [float(x) for x in a[12:25]]))
D = np.array([r[0] for r in rows]); Y0 = np.array([r[1] for r in rows]); X = np.array([r[2] for r in rows]); YR = D // 10000
disc = D < 20230101; conf = ~disc
def tstat(x): x = np.asarray(x); return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
def bins(q, mask):
    """cell index per trade per feature: tf as itself, others by quantiles cut on `mask`"""
    B = np.zeros(X.shape, dtype=int); C = {}
    for i in range(X.shape[1]):
        if NAMES[i] == 'tf': B[:, i] = X[:, i].astype(int); continue
        cut = np.quantile(X[mask, i], [k / q for k in range(1, q)]); C[i] = cut; B[:, i] = np.searchsorted(cut, X[:, i], side='right')
    return B, C
def search(B, Y, mask, k, min_n):
    out = []
    for combo in itertools.combinations(range(X.shape[1]), k):
        sub = B[:, combo]; keys = {}
        for idx in np.nonzero(mask)[0]: keys.setdefault(tuple(sub[idx]), []).append(idx)
        for key, idx in keys.items():
            if len(idx) >= min_n: out.append((tstat(Y[idx]), Y[idx].mean(), len(idx), combo, key))
    out.sort(key=lambda z: -z[0]); return out
def label(combo, key, C, q):
    names = {3: ['low', 'mid', 'high'], 5: ['q1', 'q2', 'q3', 'q4', 'q5']}[q]
    return ' & '.join(f'tf={v}m' if NAMES[i] == 'tf' else f'{NAMES[i]} {names[v]}' for i, v in zip(combo, key))
def confirm(cands, B, C, q, title):
    print(f'\n{title} — top 10 on 2010-22, read once on 2023-26 (bar: n ≥ 40, net > 0 at t ≥ 2, ≥ 0.1 R over the rest)')
    for tt, m, n, combo, key in cands[:10]:
        inn = conf & np.all(B[:, combo] == np.array(key), axis=1); out = conf & ~inn
        ok = inn.sum() >= 40 and Y0[inn].mean() > 0 and tstat(Y0[inn]) >= 2 and Y0[inn].mean() - Y0[out].mean() >= 0.1
        ci = f'{Y0[inn].mean():+.3f} n{inn.sum():3d} t{tstat(Y0[inn]):+.1f}' if inn.sum() > 2 else f'n{inn.sum()}'
        print(f'  {label(combo, key, C, q):78} disc {m:+.3f} n{n:4d} t{tt:+.1f} | conf {ci} vs rest {Y0[out].mean():+.3f} → {"PASS" if ok else "FAIL"}')
print(f'trades {len(rows)}: discovery 2010-22 {disc.sum()} ({Y0[disc].mean():+.3f} R), confirmation 2023-26 {conf.sum()} ({Y0[conf].mean():+.3f} R)')
B3, C3 = bins(3, disc); B5, C5 = bins(5, disc)
tri = search(B3, Y0, disc, 3, 40)
print(f'\nC1 TRIPLES: {len(tri)} cells with ≥ 40 trades; discovery t ≥ 3: {sum(z[0] >= 3 for z in tri)}, ≥ 4: {sum(z[0] >= 4 for z in tri)}')
confirm(tri, B3, C3, 3, 'C1 TRIPLES')
q = search(B5, Y0, disc, 1, 40) + search(B5, Y0, disc, 2, 40); q.sort(key=lambda z: -z[0])
print(f'\nC2 QUINTILES: {len(q)} cells; discovery t ≥ 3: {sum(z[0] >= 3 for z in q)}')
confirm(q, B5, C5, 5, 'C2 QUINTILES')
# C3 walk-forward
def ridge_fit(Xt, Yt, lam):
    mu, sd = Xt.mean(0), Xt.std(0) + 1e-9; Z = (Xt - mu) / sd; Z = np.hstack([Z, np.ones((len(Z), 1))])
    A = Z.T @ Z + lam * np.eye(Z.shape[1]); A[-1, -1] -= lam; w = np.linalg.solve(A, Z.T @ Yt); return mu, sd, w
def ridge_pred(m, Xs): mu, sd, w = m; Z = (Xs - mu) / sd; return np.hstack([Z, np.ones((len(Z), 1))]) @ w
def walk(Y, verbose):
    res = {'cell': [], 'ridge': []}; per = []
    for y in range(2016, 2027):
        tr = YR < y; te = YR == y
        if te.sum() == 0: continue
        Bt, _ = bins(3, tr); best = search(Bt, Y, tr, 2, 60)[0]; _, _, _, combo, key = best
        sel_c = te & np.all(Bt[:, combo] == np.array(key), axis=1)
        m = ridge_fit(X[tr], Y[tr], 10.0 * tr.sum()); sel_r = te & (ridge_pred(m, X) > 0)
        res['cell'].append((y, Y[sel_c], Y[te])); res['ridge'].append((y, Y[sel_r], Y[te]))
        per.append((y, te.sum(), Y[te].mean(), sel_c.sum(), Y[sel_c].mean() if sel_c.sum() else float('nan'), sel_r.sum(),
                    Y[sel_r].mean() if sel_r.sum() else float('nan')))
    if verbose:
        print('\nC3 WALK-FORWARD (each year judged by rules learned only from earlier years)')
        print('  year  all flags        best-pair cell    ridge (pred > 0)')
        for y, n, a, nc, mc, nr, mr in per: print(f'  {y}  {a:+.3f} n{n:4d}    {mc:+.3f} n{nc:4d}    {mr:+.3f} n{nr:4d}')
    out = {}
    for k, L in res.items():
        took = np.concatenate([s for _, s, _ in L]); allv = np.concatenate([a for _, _, a in L])
        late_t = np.concatenate([s for y, s, _ in L if y >= 2023]); late_a = np.concatenate([a for y, _, a in L if y >= 2023])
        # difference taken − all, t by a bootstrap-free approximation: taken vs not-taken within the same years
        nt = np.concatenate([np.setdiff1d(a, s, assume_unique=False) if False else a[~np.isin(np.arange(len(a)), [])] for _, s, a in L])
        out[k] = (took.mean() - allv.mean(), late_t.mean() - late_a.mean() if len(late_t) else float('nan'), len(took), len(allv), tstat(took) )
    return out
real = walk(Y0, True)
for k, (d, dl, n, na, tt) in real.items():
    print(f'  pooled {k:6}: taken {n} of {na} flags; taken − all {d:+.3f} R (2023-26 {dl:+.3f}); taken alone t {tt:+.1f}')
# CHANCE
print('\nCHANCE CHECK — 20 shuffles of the outcomes within each year')
rng = np.random.default_rng(20261104); best_tri = []; wf = {'cell': [], 'ridge': []}
for s in range(20):
    Ys = Y0.copy()
    for y in np.unique(YR): idx = np.nonzero(YR == y)[0]; Ys[idx] = rng.permutation(Ys[idx])
    best_tri.append(search(B3, Ys, disc, 3, 40)[0][0])
    o = walk(Ys, False)
    for k in wf: wf[k].append(o[k][0])
print(f'  best discovery TRIPLE t on shuffled data: median {np.median(best_tri):+.1f}, max {max(best_tri):+.1f}  (real best {tri[0][0]:+.1f})')
for k in wf:
    beat = sum(real[k][0] > v for v in wf[k])
    print(f'  walk-forward {k:6} taken − all on shuffles: median {np.median(wf[k]):+.3f}, max {max(wf[k]):+.3f}  (real {real[k][0]:+.3f}; beats {beat}/20)')
