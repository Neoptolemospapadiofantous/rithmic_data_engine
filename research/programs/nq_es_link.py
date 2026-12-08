#!/usr/bin/env python3
"""nq_es_link.py — research/preregistered/2026-12-07_nq_es_link.md. Read-only research.
Does an arm F flag do worse when NQ and ES stop moving together that morning? → out/nq_es_link.txt"""
import numpy as np, pandas as pd
from scipy import stats

ROOT = '/home/theone/Desktop/rithmic_engine'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/nq_es_link.txt'
WIN, Q = 250, 0.25
L = []
def say(s=''):
    print(s, flush=True); L.append(s)

F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['risk'] = (F.entry - F.stop).abs()
F['R'] = (F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop')) / F.risk
F['emin'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int)


def load(sym):
    B = pd.read_csv(f'{LIVE}/cache/{sym}.csv', header=None, usecols=[0, 2, 3, 4], names=['ep', 'h', 'l', 'c'])
    ts = pd.to_datetime(B.ep, unit='s')                       # ET wall-clock epochs
    B['date'] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).values
    B['min'] = (ts.dt.hour * 60 + ts.dt.minute).values
    B = B[(B['min'] >= 570) & (B['min'] < 960)]
    out = {}
    for d, g in B.groupby('date'):
        c = np.full(390, np.nan); h = np.full(390, np.nan); l = np.full(390, np.nan); i = g['min'].values - 570
        c[i] = g.c.values; h[i] = g.h.values; l[i] = g.l.values
        out[d] = (c, h, l)
    return out


NQ, ES = load('NQ'), load('ES')
es_days = np.array(sorted(ES))


def corr(a, b, lo, hi, need):
    """correlation of minute log returns over session minutes [lo, hi) (returns between consecutive present closes in both)."""
    x, y = a[lo:hi], b[lo:hi]; k = ~np.isnan(x) & ~np.isnan(y)
    if k.sum() < need + 1: return np.nan
    rx, ry = np.diff(np.log(x[k])), np.diff(np.log(y[k]))
    if len(rx) < need or rx.std() == 0 or ry.std() == 0: return np.nan
    return float(np.corrcoef(rx, ry)[0, 1])


def diverge(nq, es, m):
    c, h, l = nq; e = es[0]
    if m < 15 or np.isnan(c[0]) or np.isnan(e[0]): return np.nan
    kc = ~np.isnan(c[:m]); ke = ~np.isnan(e[:m])
    if not kc.any() or not ke.any(): return np.nan
    o_n, o_e = c[0], e[0]; cn, ce = c[:m][kc][-1], e[:m][ke][-1]
    rng = (np.nanmax(h[:m]) - np.nanmin(l[:m])) / o_n
    return abs((cn / o_n - 1) - (ce / o_e - 1)) / rng if rng > 0 else np.nan


rows = []
for t in F.itertuples():
    if t.date not in NQ or t.date not in ES: continue
    k = np.searchsorted(es_days, t.date)
    if k == 0: continue
    nq, es, esp = NQ[t.date], ES[t.date], ES[es_days[k - 1]]
    m = t.emin - 570                                          # session minute of the entry; bars [0, m) closed before it
    if m < 1: continue
    r = {'date': t.date, 'R': t.R, 'per': 0 if t.date < 20200101 else 1}
    for tag, e in (('', es), ('_tw', esp)):
        r['C_OPEN' + tag] = corr(nq[0], e[0], 0, m, 15)
        r['C_FIRST15' + tag] = corr(nq[0], e[0], 0, 15, 12) if m >= 15 else np.nan
        r['C_LAST15' + tag] = corr(nq[0], e[0], max(0, m - 16), m, 12)
        r['DIVERGE' + tag] = diverge(nq, e, m)
    rows.append(r)
D = pd.DataFrame(rows).reset_index(drop=True)
say('# The NQ–ES link weakening, on the evaluation\'s flags — research/preregistered/2026-12-07_nq_es_link.md')
say(f'\n{len(D)} flags with both markets, {int(D.date.min())} → {int(D.date.max())}. All flags: 2010-19 {D[D.per == 0].R.mean():+.3f} R (n {(D.per == 0).sum()}), '
    f'2020-26 {D[D.per == 1].R.mean():+.3f} R (n {(D.per == 1).sum()}). Win rate {100 * (D.R > 0).mean():.0f} %.')
say(f'Median link: since the open {D.C_OPEN.median():.2f}, first 15 min {D.C_FIRST15.median():.2f}, last 15 min {D.C_LAST15.median():.2f}; '
    f'with the previous day\'s ES {D.C_OPEN_tw.median():+.2f}. Median divergence {D.DIVERGE.median():.2f} of NQ\'s range.\n')

READS = [('Link since the open (C_OPEN)', 'C_OPEN', False), ('Link in the first 15 minutes (C_FIRST15)', 'C_FIRST15', False),
         ('Link in the last 15 minutes (C_LAST15)', 'C_LAST15', False), ('Divergence since the open (DIVERGE)', 'DIVERGE', True)]


def classify(col, high):
    """WEAK (1) / REST (0) / unclassified (nan), against the previous WIN flags' values of the same measure."""
    d = D.dropna(subset=[col]); v = d[col].values; w = np.full(len(v), np.nan)
    for i in range(WIN, len(v)):
        p = v[i - WIN:i]
        w[i] = float(v[i] > np.quantile(p, 1 - Q)) if high else float(v[i] < np.quantile(p, Q))
    d = d.assign(weak=w).dropna(subset=['weak'])
    return d


def diff(d):
    a, b = d[d.weak == 0].R, d[d.weak == 1].R                 # REST, WEAK
    if len(a) < 3 or len(b) < 3: return np.nan, 1.0, len(a), len(b), np.nan, np.nan
    tt = stats.ttest_ind(a, b, equal_var=False)
    p = tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2
    return a.mean() - b.mean(), p, len(a), len(b), a.mean(), b.mean()


res = []
for nm, col, high in READS:
    d = classify(col, high); tw = classify(col + '_tw', high)
    res.append((nm, [diff(d[d.per == k]) for k in (0, 1)], diff(d), diff(tw), [d[(d.per == k) & (d.weak == 1)].R.sum() for k in (0, 1)]))
order = sorted(range(4), key=lambda i: res[i][2][1]); holm = {}
for rank, i in enumerate(order): holm[i] = res[i][2][1] <= 0.05 / (4 - rank)
npass = 0
for i, (nm, per, pool, tw, skip) in enumerate(res):
    ch = [all(p[2] >= 100 and p[3] >= 100 for p in per),
          all(p[0] > 0 and p[1] < 0.05 for p in per) and holm[i],
          pool[0] > tw[0],
          all(s <= 0 for s in skip)]
    ok = all(bool(x) for x in ch); npass += ok
    say(f'## {nm} — {"PASS" if ok else "FAIL"} [{"".join("Y" if x else "n" for x in ch)}]')
    for k, p in zip(('2010-19', '2020-26'), per):
        say(f'  {k}: REST {p[4]:+.3f} R (n {p[2]})  WEAK {p[5]:+.3f} R (n {p[3]})  difference {p[0]:+.3f}, p {p[1]:.3f}')
    say(f'  pooled difference {pool[0]:+.3f} R (p {pool[1]:.3f}); twin with the previous day\'s ES {tw[0]:+.3f} R (p {tw[1]:.3f})')
    say(f'  total R of the WEAK flags a skip would drop: 2010-19 {skip[0]:+.1f}, 2020-26 {skip[1]:+.1f}\n')
say('Checks: [enough flags | worse in both periods + Holm | beats the previous-day-ES twin | the skip does not lower total R]')
say(f'VERDICT: {"PASS" if npass else "FAIL"} {npass} of 4 — the NQ–ES link weakening before an arm F flag')
open(OUT, 'w').write('\n'.join(L) + '\n')
