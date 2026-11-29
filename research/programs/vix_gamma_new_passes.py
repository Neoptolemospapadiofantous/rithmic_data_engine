#!/usr/bin/env python3
"""vix_gamma_new_passes.py — research/preregistered/2026-11-29_vix_gamma_new_passes.md. Read-only research.
VIX (4 reads) and dealer gamma (3 reads, the 2026-11-28 measure reused unchanged) as kept-vs-rest regimes on the combined book and the S4
day short with a stop. → out/vix_gamma_new_passes.txt"""
import os, sys, subprocess, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m10_validate import days_of, side, trade
from gap_retest_highwr import gap_signal

ROOT = '/home/theone/Desktop/rithmic_engine'; PR = f'{ROOT}/research/programs'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache'
ODIR = f'{PR}/out/vix_gamma_new_passes'; OUT = f'{PR}/out/vix_gamma_new_passes.txt'
L = []
def say(s=''): L.append(str(s)); print(s, flush=True)

# ---------- dealer gamma: the 2026-11-28 option-table code, executed unchanged (everything before its trade lists) ----------
src = open(f'{PR}/dealer_gamma_trades.py').read().split('# ---------- trade lists ----------')[0]
ns = {'__doc__': 'dealer gamma (reused from dealer_gamma_trades.py)'}
exec(compile(src, 'dealer_gamma_trades.py[option table]', 'exec'), ns)
for line in ns['L']: say('  [gamma] ' + line)
GDF = ns['DF']
GREADS = {'G1 short gamma': (GDF['G1 short gamma (NET in low third)'], lambda x: x >= 0),
          'G2 gamma falling 5d': (GDF['G2 gamma falling, 5 sessions'], lambda x: x > 0),
          'G3 small gamma': (GDF['G3 small gamma (below median)'], lambda x: x > 0)}

# ---------- VIX, the last close before session D ----------
def vix(path):
    v = pd.read_csv(f'{ROOT}/data/regime/{path}'); d = pd.to_datetime(v.DATE, format='%m/%d/%Y')
    return pd.Series(v.CLOSE.values.astype(float), index=(d.dt.year * 10000 + d.dt.month * 100 + d.dt.day).values).sort_index()
VX, V3M = vix('VIX_History.csv'), vix('VIX3M_History.csv')
VQ = VX.rolling(250, min_periods=120).quantile(2 / 3); VCH = VX.diff()
def prior(series, d):
    i = series.index.searchsorted(d, side='left') - 1
    return series.iloc[i] if i >= 0 else np.nan
def vreads(d):
    v = prior(VX, d); q = prior(VQ, d); ch = prior(VCH, d)
    j = VX.index.searchsorted(d, side='left') - 1; dd = VX.index[j] if j >= 0 else None
    m = V3M.get(dd, np.nan) if dd is not None else np.nan
    return {'V1 VIX >= 20': (v >= 20) if np.isfinite(v) else None, 'V2 VIX top third': (v >= q) if np.isfinite(q) else None,
            'V3 VIX rose prior day': (ch > 0) if np.isfinite(ch) else None, 'V4 VIX >= VIX3M': (v >= m) if np.isfinite(m) and np.isfinite(v) else None}

# ---------- trade lists ----------
def comb():
    D = days_of(f'{LIVE}/NQ.csv', 'NQ'); out = []; prev = None
    for d in D:
        g = gap_signal(prev, d); prev = d; m = side(d)[0]
        if g and (g[1] < 30 or not m): s, em = g[0], g[1]
        elif m: s, em = m, 30
        else: continue
        a = d['atr']; p = trade(d, s, 0.10 * a, 0.30 * a, entry_m=em, slip=1, pv=1.0, cost=0.25, tick=0.25)
        if p is not None: out.append((d['day'], p / (0.30 * a)))
    return pd.DataFrame(out, columns=['d', 'R'])
def s4():
    os.makedirs(ODIR, exist_ok=True)
    r = subprocess.run([f'{ROOT}/build-exp/edge_lab', 'run', f'{ROOT}/research/ideas/s4_short_stop.json', '--data', LIVE, '--out', ODIR,
                        '--threads', '8', '--trades'], capture_output=True, text=True)
    open(f'{ODIR}/edge_lab.log', 'w').write(r.stdout + r.stderr)
    T = pd.read_csv(f'{ODIR}/reports/s4_short_stop.wf_trades.csv'); T = T[T.stop_pts > 0]
    return pd.DataFrame({'d': T.date.astype(int), 'R': (T.gross_pts - 0.25) / T.stop_pts})

rng = np.random.default_rng(20261129)
def pdrop(R, k):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())

ncand = 0; nread = 0; cands = []
for name, T in (('COMB', comb()), ('S4', s4())):
    T = T.sort_values('d').reset_index(drop=True); Rv = T.R.values; dd = T.d.values
    P1 = dd <= 20191231; P2 = dd >= 20200101; L2 = dd >= 20241106
    reads = {}
    VR = [vreads(int(x)) for x in dd]
    for k in VR[0]:
        u = np.array([r[k] is not None for r in VR]); reads[k] = (np.array([bool(r[k]) if r[k] is not None else False for r in VR]), u)
    for k, (col, f) in GREADS.items():
        x = col.reindex(dd).values; u = np.isfinite(x); reads[k] = (np.where(u, f(np.nan_to_num(x, nan=-1e9)), False), u)
    say(); say(f'=== {name}: {len(T)} trades {dd.min()} → {dd.max()} · all {Rv[P1].mean():+.3f} R (P1 {P1.sum()}) · {Rv[P2].mean():+.3f} R (P2 {P2.sum()}) · '
               f'{Rv[L2].mean() if L2.any() else float("nan"):+.3f} R (L2 {L2.sum()})')
    def cell(k, u, per):
        q = u & per; kk = k[q]; r = Rv[q]
        return int(kk.sum()), int((~kk).sum()), (r[kk].mean() if kk.any() else np.nan), (r[~kk].mean() if (~kk).any() else np.nan), r, kk
    res = []
    for nm, (k, u) in reads.items():
        n1, m1, k1, r1, ra, ka = cell(k, u, P1); n2, m2, k2, r2, rb, kb = cell(k, u, P2); n3, m3, k3, r3, _, _ = cell(k, u, L2)
        res.append(dict(nm=nm, n1=n1, m1=m1, k1=k1, r1=r1, n2=n2, m2=m2, k2=k2, r2=r2, n3=n3, k3=k3, r3=r3, unk=int((~u).sum()),
                        p1=pdrop(ra, ka), p2=pdrop(rb, kb)))
    run = 0.0
    for rank, j in enumerate(np.argsort([r['p1'] for r in res])): run = max(run, min(1.0, (len(res) - rank) * res[j]['p1'])); res[j]['holm'] = run
    say('read                  | P1 kept n  R      rest n  R      p (Holm)    | P2 kept n  R      rest n  R      p     | L2 kept n  R     rest R  | unknown | verdict')
    for r in res:
        d1, d2, d3 = r['k1'] - r['r1'], r['k2'] - r['r2'], r['k3'] - r['r3']
        same = bool(np.isfinite([d1, d2, d3]).all() and (np.sign(d1) == np.sign(d2) == np.sign(d3)) and d1 != 0)
        ok = bool(min(r['n1'], r['m1'], r['n2'], r['m2']) >= 30 and same and r['holm'] <= 0.05 and r['p2'] <= 0.10); nread += 1
        if ok: ncand += 1; cands.append(f"{name} {r['nm']} ({'take only' if d1 > 0 else 'skip'})")
        say(f"{r['nm']:<21} | {r['n1']:>4} {r['k1']:+.3f} {r['m1']:>5} {r['r1']:+.3f}  {r['p1']:.3f} ({r['holm']:.2f}) | {r['n2']:>4} {r['k2']:+.3f} {r['m2']:>5} {r['r2']:+.3f}  {r['p2']:.3f} | "
            f"{r['n3']:>3} {r['k3']:+.3f} {r['r3']:+.3f} | {r['unk']:>5}   | {'CANDIDATE ' + ('take only' if d1 > 0 else 'skip') if ok else 'FAIL'}")
say()
say(f'VERDICT: {"PASS" if ncand else "FAIL"} — {ncand} of {nread} VIX / gamma reads are candidates on the combined book and the S4 short'
    + (': ' + '; '.join(cands) if cands else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
