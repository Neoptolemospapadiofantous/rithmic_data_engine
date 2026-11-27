#!/usr/bin/env python3
"""hold_h1_bias_es_confirm.py — research/preregistered/2026-11-27_hold_h1_bias_es_confirm.md. The 10:00 hold on ES with / against the 60-minute trend
and the 50-session trend (both from ES bars, known at 09:30)."""
import os, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/hold_h1_bias_es_confirm.txt'; L = []
def say(s=''): print(s); L.append(s)
B = pd.read_csv(f'{C}/cache/ES.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
B['d'] = pd.to_datetime(B.t, unit='s').dt.strftime('%Y%m%d').astype(int); B['m'] = (B.t % 86400) // 60
rth = B[(B.m >= 570) & (B.m < 960)]; g = rth.groupby('d'); DAY = pd.DataFrame({'close': g.c.last(), 'n': g.c.size(), 't930': g.t.first(), 'm0': g.m.first(), 'open': g.o.first()})
DAY = DAY[(DAY.n >= 200) & (DAY.m0 == 570)]
BIAS = pd.DataFrame(index=DAY.index); BIAS['D50'] = np.sign(DAY.close.shift(1) - DAY.close.rolling(50).mean().shift(1))
k = B.t // 3600; bars = B.groupby(k).agg(c=('c', 'last')); bars['end'] = (bars.index + 1) * 3600; bars['ema'] = bars.c.ewm(span=20, adjust=False).mean()
j = np.searchsorted(bars.end.values, DAY.t930.values, side='right') - 1
BIAS['H1'] = np.sign(DAY.open.values - np.where(j >= 20, bars.ema.values[np.clip(j, 0, len(bars) - 1)], np.nan))
T = pd.read_csv(f'{PO}/hold_es_edge_lab/reports/hold_es.wf_trades.csv'); T = T[T.stop_pts > 0]
X = pd.DataFrame({'d': T.date.astype(int), 's': T.dir.astype(int), 'R': (T.gross_pts - 0.10) / T.stop_pts})
X = X[X.d.isin(BIAS.index)].reset_index(drop=True).join(BIAS, on='d')
say(__doc__.strip().splitlines()[0]); say(f'ES 10:00 hold trades {len(X)} ({X.d.min()} → {X.d.max()}) · mean {X.R.mean():+.2f} R · P1 {X.R[X.d <= 20191231].mean():+.2f} R (n {int((X.d <= 20191231).sum())}) · P2 {X.R[X.d >= 20200101].mean():+.2f} R (n {int((X.d >= 20200101).sum())})')
rng = np.random.default_rng(20261127)
def pdrop(R, kk, n_sims=5000):
    n = int(kk.sum()); obs = abs(R[kk].mean() - R[~kk].mean()); tot = R.sum(); N = len(R); sims = np.empty(n_sims)
    for q in range(n_sims): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
rows = []
for b in ('H1', 'D50'):
    Y = X[X[b].notna() & (X[b] != 0)]; Rv = Y.R.values; kk = (Y[b] == Y.s).values
    P1 = (Y.d <= 20191231).values; P2 = (Y.d >= 20200101).values; L2 = (Y.d >= 20241106).values
    d = lambda M: Rv[kk & M].mean() - Rv[~kk & M].mean() if (kk & M).sum() and (~kk & M).sum() else float('nan')
    rows.append(dict(b=b, n=(int((kk & P1).sum()), int((~kk & P1).sum()), int((kk & P2).sum()), int((~kk & P2).sum())), d=(d(P1), d(P2), d(L2)), all=Rv[kk].mean() - Rv[~kk].mean(),
                     m=(Rv[kk & P1].mean(), Rv[~kk & P1].mean(), Rv[kk & P2].mean(), Rv[~kk & P2].mean()), p=pdrop(Rv, kk)))
rows.sort(key=lambda r: r['p']); run = 0.0
for i, r in enumerate(rows): run = max(run, min(1.0, r['p'] * (len(rows) - i))); r['ph'] = run
nok = 0; names = []
for r in sorted(rows, key=lambda r: r['b'], reverse=True):
    c1 = min(r['n']) >= 30; c2 = all(np.isfinite(r['d'])) and all(x > 0 for x in r['d']); c3 = r['ph'] <= 0.05; ok = c1 and c2 and c3; nok += ok
    if ok: names.append(r['b'])
    say(f'  {r["b"]:<4} kept/rest P1 {r["n"][0]}/{r["n"][1]} {r["m"][0]:+.2f}/{r["m"][1]:+.2f} R · P2 {r["n"][2]}/{r["n"][3]} {r["m"][2]:+.2f}/{r["m"][3]:+.2f} R · kept−rest {r["d"][0]:+.2f} / {r["d"][1]:+.2f} / L2 {r["d"][2]:+.2f} · all {r["all"]:+.2f} R · p {r["p"]:.3f} (Holm {r["ph"]:.3f}) → {"CONFIRMED" if ok else "NOT CONFIRMED"} [{"n" if not c1 else ""}{"s" if not c2 else ""}{"p" if not c3 else ""}]')
say(); say(f'VERDICT: {"PASS" if nok else "FAIL"} — {nok} of 2 reads confirmed on ES' + (' (' + ', '.join(names) + ')' if names else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
