#!/usr/bin/env python3
"""flag_counter_candle.py — research/preregistered/2026-12-06_flag_counter_candle.md. Read-only research.
The largest 1-minute candle against the trade in the five bars before a flag entry, on the current arm F list. → out/flag_counter_candle.txt"""
import numpy as np, pandas as pd
from scipy import stats
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/flag_counter_candle.txt'; L = []
def say(s=''): print(s, flush=True); L.append(s)
F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['dir'] = np.where(F.side == 'LONG', 1, -1); F['risk'] = (F.entry - F.stop).abs()
F['R'] = (F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop')) / F.risk
F['emin'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int)
B = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['ep', 'o', 'h', 'l', 'c'])
ts = pd.to_datetime(B.ep, unit='s'); B['date'] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).values; B['min'] = (ts.dt.hour * 60 + ts.dt.minute).values
B = B[(B['min'] >= 570) & (B['min'] < 960)]
DAYS = {d: g[['min', 'o', 'h', 'l', 'c']].values for d, g in B.groupby('date')}
rows = []
for t in F.itertuples():
    a = DAYS.get(t.date)
    if a is None: continue
    m = a[:, 0]; k = (m >= t.emin - 5) & (m < t.emin); pre = m < t.emin
    if k.sum() < 3 or pre.sum() < 5: continue
    w = a[k]; body = (w[:, 4] - w[:, 1]) * t.dir                       # + with the trade, − against it
    avg = (a[pre][:, 2] - a[pre][:, 3]).mean()
    cb = float(max(0.0, (-body).max())); wb = float(max(0.0, body.max()))
    rows.append(dict(date=t.date, hhmm=t.hhmm, side=t.side, entry=t.entry, R=t.R, per=0 if t.date < 20200101 else 1,
                     ca=cb / avg if avg > 0 else np.nan, cr=cb / t.risk, wa=wb / avg if avg > 0 else np.nan, wr=wb / t.risk))
D = pd.DataFrame(rows).dropna()
say('# A big candle against the trade before a flag entry — research/preregistered/2026-12-06_flag_counter_candle.md')
say(f'\n{len(D)} flags. All: 2010-19 {D[D.per == 0].R.mean():+.3f} R (n {(D.per == 0).sum()}), 2020-26 {D[D.per == 1].R.mean():+.3f} R (n {(D.per == 1).sum()}).')
say(f'Largest counter candle of the five bars: median {D.ca.median():.2f} × the average bar, {D.cr.median():.2f} × the stop distance.\n')
def gap(col, thr, d):
    a, b = d[d[col] >= thr].R, d[d[col] < thr].R
    if len(a) < 3 or len(b) < 3: return np.nan, np.nan, len(a), np.nan, np.nan, 0.0
    tt = stats.ttest_ind(a, b, equal_var=False); p = tt.pvalue / 2 if tt.statistic < 0 else 1 - tt.pvalue / 2
    return a.mean() - b.mean(), p, len(a), a.mean(), b.mean(), a.sum()
READS = [('counter candle ≥ 2 × the average bar', 'ca', 'wa', 2.0), ('counter candle ≥ 3 × the average bar', 'ca', 'wa', 3.0),
         ('counter candle ≥ 0.75 × the stop', 'cr', 'wr', 0.75), ('counter candle ≥ 1.0 × the stop', 'cr', 'wr', 1.0)]
res = [(nm, [gap(c, th, D[D.per == k]) for k in (0, 1)], gap(c, th, D), gap(w, th, D), [gap(w, th, D[D.per == k]) for k in (0, 1)]) for nm, c, w, th in READS]
order = sorted(range(4), key=lambda i: res[i][2][1] if res[i][2][1] == res[i][2][1] else 1)
holm = {i: (res[i][2][1] if res[i][2][1] == res[i][2][1] else 1) <= 0.05 / (4 - r) for r, i in enumerate(order)}
npass = 0
for i, (nm, per, pool, ctl, ctlper) in enumerate(res):
    ch = [all(p[2] >= 100 for p in per), all(p[0] < 0 and p[1] < 0.05 for p in per) and holm[i], all(p[5] <= 0 for p in per), not (ctl[0] <= pool[0])]
    ok = all(bool(x) for x in ch); npass += ok
    say(f'## {nm} — {"PASS" if ok else "FAIL"} [{"".join("Y" if x else "n" for x in ch)}]')
    for k, p, q in zip(('2010-19', '2020-26'), per, ctlper):
        say(f'  {k}: BIG {p[3]:+.3f} R (n {p[2]})  rest {p[4]:+.3f} R  gap {p[0]:+.3f}, p {p[1]:.3f}  | skip would drop {p[5]:+.1f} R  | control (big WITH-trade candle): {q[3]:+.3f} R (n {q[2]}) vs {q[4]:+.3f}, gap {q[0]:+.3f}')
    say(f'  pooled gap {pool[0]:+.3f} R (p {pool[1]:.3f}); control pooled gap {ctl[0]:+.3f} R\n')
say('The founder\'s chart (short flags entered between 27,100 and 27,199):')
for r in D[(D.side == 'SHORT') & (D.entry >= 27100) & (D.entry < 27200)].itertuples():
    say(f'  {r.date} {r.hhmm} short {r.entry:.2f}: R {r.R:+.2f}, largest counter candle {r.ca:.2f} × the average bar, {r.cr:.2f} × the stop')
say(f'\nVERDICT: {"PASS" if npass else "FAIL"} {npass} of 4 — a big candle against the trade in the five bars before a flag entry')
open(OUT, 'w').write('\n'.join(L) + '\n')
