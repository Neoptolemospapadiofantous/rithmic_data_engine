#!/usr/bin/env python3
"""htf_bias_confirmation.py — research/preregistered/2026-11-27_htf_bias_confirmation.md. Daily / weekly / 4-hour / 60-minute bias known at 09:30 as a
confirmation on the current trade lists. SMOKE=1 prints counts only."""
import os, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/htf_bias_confirmation.txt'; SMOKE = os.environ.get('SMOKE') == '1'
L = []
def say(s=''): print(s); L.append(s)
B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
B['d'] = pd.to_datetime(B.t, unit='s').dt.strftime('%Y%m%d').astype(int); B['m'] = (B.t % 86400) // 60
rth = B[(B.m >= 570) & (B.m < 960)]; g = rth.groupby('d'); DAY = pd.DataFrame({'close': g.c.last(), 'n': g.c.size(), 't930': g.t.first(), 'm0': g.m.first(), 'open': g.o.first()})
DAY = DAY[(DAY.n >= 200) & (DAY.m0 == 570)]; pc = DAY.close.shift(1)
BIAS = pd.DataFrame(index=DAY.index)
for n in (20, 50, 200): BIAS[f'D{n}'] = np.sign(pc - DAY.close.rolling(n).mean().shift(1))
BIAS['W5'] = np.sign(pc - DAY.close.shift(6))
def ema_before(sec, name):      # 20-bar EMA of `sec`-second bar closes, value from bars COMPLETED before each 09:30
    k = B.t // sec; bars = B.groupby(k).agg(c=('c', 'last'), t0=('t', 'first')); bars['end'] = (bars.index + 1) * sec
    bars['ema'] = bars.c.ewm(span=20, adjust=False).mean()
    j = np.searchsorted(bars.end.values, DAY.t930.values, side='right') - 1      # last bar with end ≤ 09:30
    e = np.where(j >= 20, bars.ema.values[np.clip(j, 0, len(bars) - 1)], np.nan); BIAS[name] = np.sign(DAY.open.values - e)
ema_before(3600, 'H1'); ema_before(14400, 'H4')
BIAS['STACK'] = np.where((BIAS.D50 == BIAS.H4) & (BIAS.H4 == BIAS.H1) & (BIAS.D50 != 0), BIAS.D50, 0.0); BIAS.loc[BIAS[['D50', 'H4', 'H1']].isna().any(axis=1), 'STACK'] = np.nan
say(__doc__.strip().splitlines()[0]); say(f'sessions {len(DAY)} ({DAY.index[0]} → {DAY.index[-1]}) · share of days the bias is UP: ' + ' · '.join(f'{k} {100*(BIAS[k] > 0).mean():.0f}%' for k in BIAS.columns) + f' · STACK agrees on {100*(BIAS.STACK != 0).mean():.0f}% of days')
def wf(path, atr=False):
    T = pd.read_csv(path); T = T[T.atr > 0] if atr else T[T.stop_pts > 0]
    return pd.DataFrame({'d': T.date.astype(int), 's': T.dir.astype(int), 'R': (T.gross_pts - 0.25) / (T.atr if atr else T.stop_pts)})
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
RP = f'{C}/out_filled/reports'
LISTS = {'HOLD': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'CASC': wf(f'{RP}/so_cascade__full.wf_trades.csv'),
         'FLAGS': pd.DataFrame({'d': F.date.astype(int), 's': np.where(F.side == 'LONG', 1, -1), 'R': (F.pts - 0.25) / (F.entry - F.stop).abs()}),
         'GAPR': wf(f'{RP}/gap_or_retest__full.wf_trades.csv'), 'WEAK': wf(f'{RP}/weak_day_long__full.wf_trades.csv', atr=True)}
rng = np.random.default_rng(20261127)
def pdrop(R, k):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
ncand = 0; nread = 0; cands = []
for name, T in LISTS.items():
    X = T[T.d.isin(BIAS.index)].reset_index(drop=True).join(BIAS, on='d'); say(); say(f'{name} — {len(X)} trades')
    rows = []
    for b in BIAS.columns:
        Y = X[X[b].notna()]; Rv = Y.R.values; k = (Y[b] > 0).values if name == 'WEAK' else (Y[b] == Y.s).values
        P1 = (Y.d <= 20191231).values; P2 = (Y.d >= 20200101).values; L2 = (Y.d >= 20241106).values
        n = (int((k & P1).sum()), int((~k & P1).sum()), int((k & P2).sum()), int((~k & P2).sum()))
        if SMOKE: say(f'  {b:<6} kept/rest P1 {n[0]}/{n[1]} · P2 {n[2]}/{n[3]}'); continue
        d = lambda M: (Rv[k & M].mean() - Rv[~k & M].mean()) if (k & M).sum() and (~k & M).sum() else float('nan')
        rows.append(dict(b=b, n=n, d=(d(P1), d(P2), d(L2)), m=(Rv[k & P1].mean(), Rv[~k & P1].mean(), Rv[k & P2].mean(), Rv[~k & P2].mean()), p1=pdrop(Rv[P1], k[P1]), p2=pdrop(Rv[P2], k[P2])))
    if SMOKE: continue
    order = sorted(range(len(rows)), key=lambda i: rows[i]['p1']); run = 0.0
    for rank, i in enumerate(order): run = max(run, min(1.0, rows[i]['p1'] * (len(rows) - rank))); rows[i]['p1h'] = run
    for r in rows:
        nread += 1; c1 = min(r['n']) >= 30; c2 = all(np.isfinite(r['d'])) and (all(x > 0 for x in r['d']) or all(x < 0 for x in r['d'])); c3 = r['p1h'] <= 0.05; c4 = r['p2'] <= 0.10
        ok = c1 and c2 and c3 and c4; ncand += ok
        if ok: cands.append(f'{name} {r["b"]} ({"with" if r["d"][0] > 0 else "AGAINST"} the bias)')
        say(f'  {r["b"]:<6} kept/rest P1 {r["n"][0]}/{r["n"][1]} {r["m"][0]:+.2f}/{r["m"][1]:+.2f} R · P2 {r["n"][2]}/{r["n"][3]} {r["m"][2]:+.2f}/{r["m"][3]:+.2f} R · kept−rest {r["d"][0]:+.2f} / {r["d"][1]:+.2f} / L2 {r["d"][2]:+.2f} · p1 {r["p1"]:.3f} (Holm {r["p1h"]:.3f}) · p2 {r["p2"]:.3f} · {"CANDIDATE" if ok else "FAIL"} [{"n" if not c1 else ""}{"s" if not c2 else ""}{"1" if not c3 else ""}{"2" if not c4 else ""}]')
if SMOKE: open(OUT + '.smoke', 'w').write('\n'.join(L) + '\n'); raise SystemExit
say(); say(f'VERDICT: {"PASS" if ncand else "FAIL"} — {ncand} of {nread} reads are candidates' + (' (' + ', '.join(cands) + ')' if cands else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
