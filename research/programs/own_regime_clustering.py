#!/usr/bin/env python3
"""own_regime_clustering.py — research/preregistered/2026-11-27_own_regime_clustering.md. Do the trades' own results come in runs, and do two slow market
states (20-session trendiness, expanding volatility) separate them?"""
import os, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/own_regime_clustering.txt'; L = []
def say(s=''): print(s); L.append(s)
B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
B['d'] = pd.to_datetime(B.t, unit='s').dt.strftime('%Y%m%d').astype(int); B['m'] = (B.t % 86400) // 60
g = B[(B.m >= 570) & (B.m < 960)].groupby('d'); DAY = pd.DataFrame({'open': g.o.first(), 'close': g.c.last(), 'high': g.h.max(), 'low': g.l.min(), 'n': g.c.size()}); DAY = DAY[DAY.n >= 200]
eff = (DAY.close - DAY.open).abs() / (DAY.high - DAY.low).replace(0, np.nan); e20 = eff.rolling(20).mean()
pc = DAY.close.shift(1); tr = np.maximum(DAY.high - DAY.low, np.maximum((DAY.high - pc).abs(), (DAY.low - pc).abs()))
REG = pd.DataFrame({'E20': (e20 - e20.rolling(252).median()).shift(1), 'X20': (tr.rolling(20).mean() - tr.rolling(60).mean()).shift(1)})
def wf(path, atr=False):
    T = pd.read_csv(path); T = T[T.atr > 0] if atr else T[T.stop_pts > 0]
    return pd.DataFrame({'d': T.date.astype(int), 'R': (T.gross_pts - 0.25) / (T.atr if atr else T.stop_pts), 'usd': (T.gross_pts - 0.25) * 2.0})
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
RP = f'{C}/out_filled/reports'
LISTS = {'FLAGS': pd.DataFrame({'d': F.date.astype(int), 'R': (F.pts - 0.25) / (F.entry - F.stop).abs(), 'usd': (F.pts - 0.25) * 2.0}), 'HOLD': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'),
         'CASC': wf(f'{RP}/so_cascade__full.wf_trades.csv'), 'GAPR': wf(f'{RP}/gap_or_retest__full.wf_trades.csv'), 'WEAK': wf(f'{RP}/weak_day_long__full.wf_trades.csv', atr=True)}
rng = np.random.default_rng(20261127)
def pdrop(R, k):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
def ac1(v, n_sh=5000):
    v = np.asarray(v, float); a = np.corrcoef(v[:-1], v[1:])[0, 1]; sims = np.empty(n_sh)
    for q in range(n_sh): w = rng.permutation(v); sims[q] = np.corrcoef(w[:-1], w[1:])[0, 1]
    return a, float((np.abs(sims) >= abs(a)).mean())
say(__doc__.strip().splitlines()[0]); ncand = 0; nread = 0; cands = []
NAMES = {'O20': 'O20 own last 20 trades > 0', 'O50': 'O50 own last 50 trades > 0', 'E20': 'E20 trending market (20 sessions)', 'X20': 'X20 volatility expanding'}
for name, T in LISTS.items():
    X = T.sort_values('d', kind='stable').reset_index(drop=True)
    dsum = X.groupby('d').R.agg(['sum', 'count'])            # own record from trades of EARLIER days only
    for n_ in (20, 50):
        cs = dsum['sum'].cumsum().shift(1); cc = dsum['count'].cumsum().shift(1); idx = dsum.index.values; cnt = cc.values; tot = cs.values; out = np.full(len(dsum), np.nan)
        for i in range(len(dsum)):
            if not np.isfinite(cnt[i]) or cnt[i] < n_: continue
            j = np.searchsorted(cnt[:i + 1], cnt[i] - n_, side='right') - 1     # last day whose cumulative count ≤ cnt − n
            base_s = tot[j + 1] if j + 1 <= i and np.isfinite(tot[j + 1]) else 0.0; base_c = cnt[j + 1] if j + 1 <= i and np.isfinite(cnt[j + 1]) else 0.0
            if cnt[i] - base_c > 0: out[i] = (tot[i] - base_s) / (cnt[i] - base_c)
        X[f'O{n_}'] = X.d.map(pd.Series(out, index=idx))
    X = X.join(REG, on='d'); mo = X.groupby(X.d // 100).R.sum(); a, p = ac1(mo.values)
    say(); say(f'{name} — {len(X)} trades · monthly R lag-1 autocorrelation {a:+.2f} (shuffle p {p:.3f}, {len(mo)} months)'); rows = []
    for b in ('O20', 'O50', 'E20', 'X20'):
        Y = X[X[b].notna()]; Rv = Y.R.values; k = (Y[b] > 0).values; P1 = (Y.d <= 20191231).values; P2 = (Y.d >= 20200101).values; L2 = (Y.d >= 20241106).values
        d = lambda M: (Rv[k & M].mean() - Rv[~k & M].mean()) if (k & M).sum() and (~k & M).sum() else float('nan'); mm = lambda M: Rv[M].mean() if M.sum() else float('nan')
        rows.append(dict(b=b, n=(int((k & P1).sum()), int((~k & P1).sum()), int((k & P2).sum()), int((~k & P2).sum())), d=(d(P1), d(P2), d(L2)), m=(mm(k & P1), mm(~k & P1), mm(k & P2), mm(~k & P2)), p1=pdrop(Rv[P1], k[P1]), p2=pdrop(Rv[P2], k[P2])))
    order = sorted(range(len(rows)), key=lambda i: rows[i]['p1']); run = 0.0
    for rank, i in enumerate(order): run = max(run, min(1.0, rows[i]['p1'] * (len(rows) - rank))); rows[i]['p1h'] = run
    for r in rows:
        nread += 1; c1 = min(r['n']) >= 30; c2 = all(np.isfinite(r['d'])) and (all(x > 0 for x in r['d']) or all(x < 0 for x in r['d'])); c3 = r['p1h'] <= 0.05; c4 = r['p2'] <= 0.10; ok = c1 and c2 and c3 and c4; ncand += ok
        if ok: cands.append(f'{name} {NAMES[r["b"]]} ({"kept better" if r["d"][0] > 0 else "kept WORSE"})')
        say(f'  {NAMES[r["b"]]:<34} kept/rest P1 {r["n"][0]}/{r["n"][1]} {r["m"][0]:+.2f}/{r["m"][1]:+.2f} R · P2 {r["n"][2]}/{r["n"][3]} {r["m"][2]:+.2f}/{r["m"][3]:+.2f} R · kept−rest {r["d"][0]:+.2f} / {r["d"][1]:+.2f} / L2 {r["d"][2]:+.2f} · p1 {r["p1"]:.3f} (Holm {r["p1h"]:.3f}) · p2 {r["p2"]:.3f} · {"CANDIDATE" if ok else "FAIL"} [{"n" if not c1 else ""}{"s" if not c2 else ""}{"1" if not c3 else ""}{"2" if not c4 else ""}]')
bk = pd.Series(dtype=float)
for k_ in ('FLAGS', 'HOLD', 'CASC', 'WEAK'): bk = bk.add(LISTS[k_].groupby('d').usd.sum(), fill_value=0)
bm = bk.groupby(bk.index // 100).sum(); say()
for lab, M in (('2011-08 → 2019', (bm.index >= 201108) & (bm.index <= 201912)), ('2020 → 2026-11', bm.index >= 202001)):
    v = bm[M]; a, p = ac1(v.values); top = v.sort_values(ascending=False)
    say(f'BOOK (four legs, 1 micro each) {lab}: monthly $ lag-1 autocorrelation {a:+.2f} (shuffle p {p:.3f}, {len(v)} months) · positive months {100*(v > 0).mean():.0f}% · best 6 months = {100*top.iloc[:6].sum()/v.sum():.0f}% of the profit')
say(); say(f'VERDICT: {"PASS" if ncand else "FAIL"} — {ncand} of {nread} reads are candidates' + (' (' + '; '.join(cands) + ')' if cands else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
