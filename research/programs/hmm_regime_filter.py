#!/usr/bin/env python3
"""hmm_regime_filter.py — research/preregistered/2026-11-27_hmm_regime_filter.md. A walk-forward 2-state Gaussian HMM on NQ daily closes (the LSEG
article's regime) as a filter and as a side on the current trade lists. SMOKE=1 prints counts only."""
import os, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from hmmlearn.hmm import GaussianHMM
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/hmm_regime_filter.txt'; SMOKE = os.environ.get('SMOKE') == '1'
L = []
def say(s=''): print(s); L.append(s)
B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
B['d'] = pd.to_datetime(B.t, unit='s').dt.strftime('%Y%m%d').astype(int); B['m'] = (B.t % 86400) // 60
R_ = B[(B.m >= 570) & (B.m <= 960)]; g = R_.groupby('d')
DAY = pd.DataFrame({'open': g.o.first(), 'close': g.c.last(), 'high': g.h.max(), 'low': g.l.min(), 'n': g.c.size()}); DAY = DAY[DAY.n >= 200]
DAY['prev'] = DAY.close.shift(1); tr = np.maximum(DAY.high - DAY.low, np.maximum((DAY.high - DAY.prev).abs(), (DAY.low - DAY.prev).abs()))
DAY['atr'] = tr.rolling(14).mean().shift(1); ma = DAY.close.rolling(7).mean(); DAY['x'] = np.log(ma / ma.shift(1))
X = DAY.x.dropna(); xv = X.values.reshape(-1, 1); days = X.index.values
def filtered_last(model, obs):          # P(state | obs[0..T]) at T, by the forward pass only
    from scipy.stats import norm
    mu = model.means_.ravel(); sd = np.sqrt(np.array([c.ravel()[0] for c in model.covars_])); a = model.startprob_.copy()
    for o in obs.ravel():
        b = norm.pdf(o, mu, sd) + 1e-300; a = a * b; a /= a.sum(); last = a.copy(); a = a @ model.transmat_
    return last
state = {}; model = None; stress = None; FIRST = 500
for i in range(FIRST, len(days)):        # state for trading day days[i] from data up to days[i-1]
    if model is None or (i - FIRST) % 20 == 0:
        m = GaussianHMM(n_components=2, covariance_type='full', n_iter=200, random_state=20261127)
        try: m.fit(xv[:i]); model = m; stress = int(np.argmax([c.ravel()[0] for c in m.covars_]))
        except Exception: pass
    if model is None: continue
    p = filtered_last(model, xv[max(0, i - 250):i])      # forward pass over the last 250 sessions (the prior washes out long before)
    state[int(days[i])] = int(np.argmax(p) == stress)    # 1 = STRESS
ST = pd.Series(state); say(__doc__.strip().splitlines()[0])
say(f'daily closes {len(DAY)} ({DAY.index[0]} → {DAY.index[-1]}) · regime days {len(ST)} ({ST.index[0]} → {ST.index[-1]}) · STRESS {100*ST.mean():.0f}% of days · flips {int((ST.diff().abs() > 0).sum())} ({(ST.diff().abs() > 0).sum() / (len(ST) / 252):.0f} a year)')
say('STRESS share by year: ' + ' '.join(f'{y}:{100*v:.0f}%' for y, v in ST.groupby(ST.index // 10000).mean().items()))
def wf(path, atr=False):
    T = pd.read_csv(path); T = T[T.atr > 0] if atr else T[T.stop_pts > 0]
    return pd.DataFrame({'d': T.date.astype(int), 's': T.dir.astype(int), 'R': (T.gross_pts - 0.25) / (T.atr if atr else T.stop_pts)})
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
RP = f'{C}/out_filled/reports'
LISTS = {'HOLD': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'CASC': wf(f'{RP}/so_cascade__full.wf_trades.csv'),
         'FLAGS': pd.DataFrame({'d': F.date.astype(int), 's': np.where(F.side == 'LONG', 1, -1), 'R': (F.pts - 0.25) / (F.entry - F.stop).abs()}),
         'WEAK': wf(f'{RP}/weak_day_long__full.wf_trades.csv', atr=True), 'GAPR': wf(f'{RP}/gap_or_retest__full.wf_trades.csv')}
rng = np.random.default_rng(20261127)
def pdrop(R, k):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
ncand = 0; nread = 0; cands = []
for name, T in LISTS.items():
    Xl = T[T.d.isin(ST.index)].reset_index(drop=True); Xl['st'] = Xl.d.map(ST).values; Rv = Xl.R.values
    P1 = (Xl.d <= 20191231).values; P2 = (Xl.d >= 20200101).values; L2 = (Xl.d >= 20241106).values
    reads = [('H1 CALM', (Xl.st == 0).values)]
    if name != 'WEAK': reads.append(('H2 with the article\'s side', ((Xl.s == 1) & (Xl.st == 0)).values | ((Xl.s == -1) & (Xl.st == 1)).values))
    say(); say(f'{name} — {len(Xl)} trades with a regime ({int(P1.sum())} P1, {int(P2.sum())} P2, {int(L2.sum())} L2)')
    if SMOKE:
        for lab, k in reads: say(f'  {lab}: kept {int((k & P1).sum())}/{int((k & P2).sum())} · rest {int((~k & P1).sum())}/{int((~k & P2).sum())} (P1/P2)')
        continue
    rows = []
    for lab, k in reads:
        d = lambda M: (Rv[k & M].mean() - Rv[~k & M].mean()) if (k & M).sum() and (~k & M).sum() else float('nan')
        rows.append(dict(lab=lab, k=k, n=(int((k & P1).sum()), int((~k & P1).sum()), int((k & P2).sum()), int((~k & P2).sum())), d=(d(P1), d(P2), d(L2)),
                         m=(Rv[k & P1].mean(), Rv[~k & P1].mean(), Rv[k & P2].mean(), Rv[~k & P2].mean()), p1=pdrop(Rv[P1], k[P1]), p2=pdrop(Rv[P2], k[P2])))
    order = sorted(range(len(rows)), key=lambda i: rows[i]['p1']); run = 0.0
    for rank, i in enumerate(order): run = max(run, min(1.0, rows[i]['p1'] * (len(rows) - rank))); rows[i]['p1h'] = run
    for r in rows:
        nread += 1; c1 = min(r['n']) >= 30; c2 = all(np.isfinite(r['d'])) and (all(x > 0 for x in r['d']) or all(x < 0 for x in r['d'])); c3 = r['p1h'] <= 0.05; c4 = r['p2'] <= 0.10
        ok = c1 and c2 and c3 and c4; ncand += ok
        if ok: cands.append(f'{name} {r["lab"]}')
        say(f'  {r["lab"]:<26} kept/rest P1 {r["n"][0]}/{r["n"][1]} {r["m"][0]:+.2f}/{r["m"][1]:+.2f} R · P2 {r["n"][2]}/{r["n"][3]} {r["m"][2]:+.2f}/{r["m"][3]:+.2f} R · kept−rest {r["d"][0]:+.2f} / {r["d"][1]:+.2f} / L2 {r["d"][2]:+.2f} · p1 {r["p1"]:.3f} (Holm {r["p1h"]:.3f}) · p2 {r["p2"]:.3f} · {"CANDIDATE" if ok else "FAIL"} [{"n" if not c1 else ""}{"s" if not c2 else ""}{"1" if not c3 else ""}{"2" if not c4 else ""}]')
if SMOKE: open(OUT + '.smoke', 'w').write('\n'.join(L) + '\n'); raise SystemExit
say(); say('NQ own day by state (no verdict; ATR units, mean and t):')
Z = DAY.join(ST.rename('st'), how='inner'); Z['cc'] = (Z.close - Z.prev) / Z.atr; Z['oc'] = (Z.close - Z.open) / Z.atr
for lab, M in (('P1 → 2019', Z.index <= 20191231), ('P2 2020 →', Z.index >= 20200101)):
    parts = []
    for s, sn in ((0, 'CALM'), (1, 'STRESS')):
        z = Z[M & (Z.st == s)]
        for col, cn in (('cc', 'close→close'), ('oc', '09:30→close')):
            v = z[col].dropna(); parts.append(f'{sn} {cn} {v.mean():+.3f} (t {v.mean() / (v.std() / np.sqrt(len(v))):+.1f}, n {len(v)})')
    say(f'  {lab}: ' + ' · '.join(parts))
pos = np.where(Z.st == 0, 1, -1); pts = pos * (Z.close - Z.prev).values; flips = np.abs(np.diff(pos, prepend=pos[0])) > 0; net = pts - 0.25 * flips
for lab, M in (('P1 → 2019', Z.index <= 20191231), ('P2 2020 →', Z.index >= 20200101)):
    say(f'  article rule (long CALM / short STRESS, close to close, $5 a flip) {lab}: {net[M].sum():+,.0f} pts vs buy and hold {(Z.close - Z.prev)[M].sum():+,.0f} pts')
say(); say(f'VERDICT: {"PASS" if ncand else "FAIL"} — {ncand} of {nread} reads are candidates' + (' (' + ', '.join(cands) + ')' if cands else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
