#!/usr/bin/env python3
"""oi_down_bounce.py — research/preregistered/2026-11-11_oi_down_bounce.md. Read-only. POST-HOC hypothesis: best verdict = candidate.
Down day + rising open interest → long the next session 09:30 → 15:55."""
import numpy as np, pandas as pd
R0 = '/home/theone/Desktop/rithmic_engine'
exec(open(f'{R0}/research/programs/futures_oi_price.py').read().split("print('loading…'")[0])
OUT = f'{R0}/research/programs/out/oi_down_bounce.txt'
L[:] = [__doc__.strip().splitlines()[0], '']
def welch(a, b):
    return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)) if len(a) > 2 and len(b) > 2 else np.nan
def ibs(sym):
    d = pd.read_csv(f'{DB}/cache_filled/{sym}.csv', header=None, usecols=[0, 2, 3, 4], names=['t', 'h', 'l', 'c'])
    d['day'] = pd.to_datetime(d.t // 86400, unit='D'); d['m'] = (d.t % 86400) // 60; x = d[(d.m >= 570) & (d.m <= 959)]; g = x.groupby('day')
    hi, lo, cl = g.h.max(), g.l.min(), g.c.last(); return ((cl - lo) / (hi - lo)).shift(1)
P = {s: build(s, n) for s, n in (('ES', 'es_fut_stats'), ('NQ', 'nq_fut_stats'))}
K = {}
for s in P:
    k = P[s][P[s].keep].copy(); k['ret'] = 1e4 * (k.c1555 - k.o930) / k.o930; k['net'] = k.ret - 1e4 * COST[s] / k.o930
    k['yr'] = k.index.year; k['down'] = k.rprev < 0; k['up_oi'] = k.doi > 0; k['weak'] = ibs(s).reindex(k.index) <= 0.3; K[s] = k
ER = (('2010-19', 2010, 2019), ('2020-26', 2020, 2026), ('2025-26', 2025, 2026))
L.append(''); L.append('== Rule: previous session down AND open interest rose → long 09:30 → 15:55, net of $5 (bp)')
st = {}
for s in ('ES', 'NQ'):
    k = K[s]
    for nm, a, b in ER:
        m = (k.yr >= a) & (k.yr <= b); q = k[m & k.down & k.up_oi]; o = k[m & k.down & ~k.up_oi]
        runs = []
        dn = k[m & k.down]; lab = dn.up_oi.values; r = dn.net.values; y = dn.yr.values
        for _ in range(1000):
            l2 = lab.copy()
            for yy in np.unique(y): i_ = np.where(y == yy)[0]; l2[i_] = rng.permutation(l2[i_])
            runs.append(r[l2].mean() if l2.any() else np.nan)
        runs = np.array(runs); st[(s, nm)] = (q.net.mean(), tstat(q.net), welch(q.ret.values, o.ret.values), np.nanpercentile(runs, 95), len(q))
        L.append(f'   {s} {nm}: n {len(q)} ({len(q) / (b - a + 1):.0f}/yr) net {q.net.mean():+6.2f} bp (t {tstat(q.net):+5.2f}) | down + OI FELL: n {len(o)} gross {o.ret.mean():+6.2f} | difference {q.ret.mean() - o.ret.mean():+6.2f} (Welch t {welch(q.ret.values, o.ret.values):+5.2f}) | shuffle p95 {np.nanpercentile(runs, 95):+6.2f}, real beats {100 * np.mean(runs < q.net.mean()):.0f}%'
                 f' | all down days gross {dn.ret.mean():+6.2f}')
k = K['ES']; q = k[k.down & k.up_oi & (k.yr >= 2011)]; yy = q.groupby('yr').net.mean()
L.append(f'   ES by year 2011-26 (net bp): ' + ' '.join(f'{y}:{v:+.0f}' for y, v in yy.items()) + f' → positive {int((yy > 0).sum())}/{len(yy)}')
L.append('== Overlap with the weak-day long (ES qualifying days)')
c5 = {}
for nm, a, b in ER[:2]:
    q = k[k.down & k.up_oi & (k.yr >= a) & (k.yr <= b)]; w = q[q.weak == True]; nw = q[q.weak != True]
    c5[nm] = nw.net.mean()
    L.append(f'   {nm}: weak-close days {100 * len(w) / max(len(q), 1):.0f}% of qualifying | weak-close n {len(w)} net {w.net.mean():+6.2f} (t {tstat(w.net):+4.1f}) | NOT weak-close n {len(nw)} net {nw.net.mean():+6.2f} (t {tstat(nw.net):+4.1f})')
c1 = all(st[('ES', e)][0] > 0 for e in ('2010-19', '2020-26', '2025-26')) and all(st[('NQ', e)][0] > 0 for e in ('2010-19', '2020-26'))
c2 = all(st[('ES', e)][2] >= 2 for e in ('2010-19', '2020-26'))
c3 = all(st[('ES', e)][0] > st[('ES', e)][3] for e in ('2010-19', '2020-26'))
c4 = (yy > 0).mean() >= 0.6; c5ok = all(v > 0 for v in c5.values())
L.append('')
L.append(f'CHECKS: 1 net > 0 everywhere {"yes" if c1 else "NO"} · 2 open interest matters (Welch t ≥ 2 both eras) {"yes" if c2 else "NO"} · 3 above shuffle p95 both eras {"yes" if c3 else "NO"} · 4 ≥ 60 % of years {"yes" if c4 else "NO"} · 5 positive outside weak-close days {"yes" if c5ok else "NO"}')
L.append('VERDICT (post-hoc, pre-registered checks): ' + ('CANDIDATE — forward data only' if all([c1, c2, c3, c4, c5ok]) else 'FAIL — not a rule'))
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
