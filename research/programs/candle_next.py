#!/usr/bin/env python3
"""candle_next.py — 2026-11-10, Part 2 of research/preregistered/2026-11-10_level_next_candle.md (candle patterns → next candle).
Read-only; 1m NQ + ES. Output out/candle_next.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; NS = (1, 5, 15)
PAT = ('COLOR1', 'RUN3', 'ENGULF', 'INSIDE', 'BIGBAR', 'VOLSPK', 'CLOSEX')
def run(sym, cost):
    B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    dt = pd.to_datetime(B.t, unit='s'); d = dt.dt.strftime('%Y%m%d').astype(int).values; m = (dt.dt.hour * 60 + dt.dt.minute).values; wd = dt.dt.weekday.values
    o, h, l, c, v = (B[k].values.astype(float) for k in 'ohlcv')
    rth = (m >= 570) & (m < 960) & (wd < 5); rows = []
    df = pd.DataFrame({'d': d, 'm': m, 'o': o, 'h': h, 'l': l, 'c': c, 'v': v})[rth]
    for day, g in df.groupby('d'):
        if len(g) < 350: continue
        O, H, L, C, V, M = (g[k].values for k in ('o', 'h', 'l', 'c', 'v', 'm')); n = len(C)
        col = np.sign(C - O); rng = H - L
        ar = pd.Series(rng).rolling(20).mean().shift(1).values; av = pd.Series(V).rolling(20).mean().shift(1).values
        win = ((M >= 571) & (M <= 690)) | ((M >= 900) & (M <= 950))
        sig = {}
        sig['COLOR1'] = col.copy()
        r3 = np.zeros(n); r3[2:] = np.where((col[2:] == col[1:-1]) & (col[1:-1] == col[:-2]), col[2:], 0); sig['RUN3'] = r3
        en = np.zeros(n); bt, bb = np.maximum(O, C), np.minimum(O, C)
        en[1:] = np.where((col[1:] * col[:-1] < 0) & (bt[1:] >= bt[:-1]) & (bb[1:] <= bb[:-1]) & (bt[1:] - bb[1:] > bt[:-1] - bb[:-1]), col[1:], 0); sig['ENGULF'] = en
        ins = np.zeros(n); ib = np.zeros(n, bool); ib[2:] = (H[1:-1] <= H[:-2]) & (L[1:-1] >= L[:-2])
        ins[2:] = np.where(ib[2:] & (C[2:] > H[1:-1]), 1, np.where(ib[2:] & (C[2:] < L[1:-1]), -1, 0)); sig['INSIDE'] = ins
        sig['BIGBAR'] = np.where(rng >= 2 * ar, col, 0); sig['VOLSPK'] = np.where(V >= 3 * av, col, 0)
        pos = np.where(rng > 0, (C - L) / np.where(rng > 0, rng, 1), 0.5)
        sig['CLOSEX'] = np.where(rng >= ar, np.where(pos >= 0.9, 1, np.where(pos <= 0.1, -1, 0)), 0)
        for N in NS:
            f = np.r_[C[N:] - C[:-N], np.full(N, np.nan)]; ok = win & ~np.isnan(f)
            cc = ok & (col != 0); rows.append((day, 'CTL', N, cc.sum(), (col[cc] * f[cc] - cost).sum(), ((col[cc] * f[cc] - cost) ** 2).sum()))
            for p in PAT:
                s = sig[p]; k = ok & (s != 0) & ~np.isnan(s)
                x = s[k] * f[k] - cost; rows.append((day, p, N, k.sum(), x.sum(), (x * x).sum()))
    return pd.DataFrame(rows, columns=['d', 'p', 'N', 'n', 's', 'ss'])
P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231), 'all': (20100101, 20261231)}
def agg(R, p, N, per):
    lo, hi = P[per]; k = R[(R.p == p) & (R.N == N) & (R.d >= lo) & (R.d <= hi)]; n = k.n.sum()
    mu = k.s.sum() / n; var = k.ss.sum() / n - mu * mu; return n, mu, var
NQ = run('NQ', 0.25); ES = run('ES', 0.10)
L = [__doc__.strip().splitlines()[0], 'net pts per trade after cost; ctl = continuation of every bar\'s own colour; fade = −net − 2·cost; t = (pattern − ctl) 2010-19', '']
passes = []
for p in PAT:
    for N in NS:
        z = {}; zc = {}
        for per in ('2010-19', '2020-26', '2025-26'): z[per] = agg(NQ, p, N, per); zc[per] = agg(NQ, 'CTL', N, per)
        e, ec = agg(ES, p, N, 'all'), agg(ES, 'CTL', N, 'all')
        cost = 0.25
        for way, sgn in (('with', 1), ('fade', -1)):
            net = {k: (z[k][1] if sgn > 0 else -z[k][1] - 2 * cost) for k in z}; ctl = {k: (zc[k][1] if sgn > 0 else -zc[k][1] - 2 * cost) for k in zc}
            esn = e[1] if sgn > 0 else -e[1] - 0.2; esc = ec[1] if sgn > 0 else -ec[1] - 0.2
            t = (net['2010-19'] - ctl['2010-19']) / np.sqrt(z['2010-19'][2] / z['2010-19'][0] + zc['2010-19'][2] / zc['2010-19'][0])
            ok = net['2010-19'] > 0 and net['2010-19'] > ctl['2010-19'] and t >= 3 and net['2020-26'] > 0 and net['2020-26'] > ctl['2020-26'] and net['2025-26'] >= 0 and esn > 0 and esn > esc
            if ok: passes.append(f'{p} {way} N={N}')
            L.append(f'{p:6s} {way:4s} N={N:2d} | ' + ' | '.join(f'{k}: n {z[k][0]:7d} net {net[k]:+6.2f} ctl {ctl[k]:+6.2f}' for k in z) + f' | t {t:+5.1f} | ES net {esn:+6.2f} ctl {esc:+6.2f} | {"PASS" if ok else ""}')
L += ['', f'PASS: {len(passes)} of {len(PAT) * len(NS) * 2}: ' + (', '.join(passes) if passes else 'none')]
open(f'{OUT}/candle_next.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
