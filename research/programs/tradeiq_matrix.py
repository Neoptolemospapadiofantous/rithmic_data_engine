#!/usr/bin/env python3
"""tradeiq_matrix.py — research/preregistered/2026-12-06_tradeiq_matrix.md. Read-only research.
1,440 variations of the TradeIQ trend rule on NQ: chosen on 2010-07 → 2021-12, judged on 2022-01 → 2026-12 + random-entry twin + ES.
→ out/tradeiq_matrix.txt"""
import itertools, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tradeiq_three_tools import load15, build, wilder, trail_dir, roll_epochs, ROOT, WARM

OUT = f'{ROOT}/research/programs/out/tradeiq_matrix.txt'
TFS = {'15m': 1, '30m': 2, '1h': 4, '2h': 8, '4h': 16}
SESS, SIDES, GATES, VOLS, LINES, STOPS = ('all', 'day'), ('both', 'long'), ('full', 'ema', 'daily', 'none'), (True, False), (2.0, 3.0, 4.0), (1.0, 2.0, 3.0)
SPLIT, NDRAW, POOL = 2022, 500, 12000
rng = np.random.default_rng(20261206)


class Mkt:
    def __init__(self, sym, cost):
        self.cost = cost; self.d15 = load15(sym); self.tf = {}

    def get(self, tf):
        if tf in self.tf: return self.tf[tf]
        k = TFS[tf]; b = build(self.d15, 'fut', k)
        A = {x: b[x].values.astype(float) for x in 'tohlcv'}
        n = len(b); h, l, c = A['h'], A['l'], A['c']
        pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
        A['atr14'] = wilder(tr, 14); atr10 = wilder(tr, 10)
        e13 = pd.Series(c).ewm(span=13, adjust=False).mean().values; e34 = pd.Series(c).ewm(span=34, adjust=False).mean().values
        A['eup'], A['edn'] = e13 > e34, e13 < e34
        A['dup'], A['ddn'] = b.dup.values, b.ddn.values
        A['volok'] = A['v'] >= 1.2 * pd.Series(A['v']).rolling(20).mean().shift(1).values
        brk = np.zeros(n, bool); brk[1:] = np.diff(A['t']) > 4 * 86400
        for r in roll_epochs():
            i = np.searchsorted(A['t'], r)
            if 0 < i < n: brk[i] = True
        last = np.maximum.accumulate(np.where(brk | (np.arange(n) == 0), np.arange(n), 0))
        A['brk'] = brk; A['ok'] = (np.arange(n) - last) >= WARM
        sm = (18 * 60 + b.slot.values * 15 * k) % 1440
        A['rth'] = (sm >= 570) & (sm + 15 * k <= 930)
        day = b.day.values
        A['flat'] = (sm + 15 * k == 960) | np.r_[day[1:] != day[:-1], True]
        A['year'] = pd.to_datetime(A['t'], unit='s').year.values
        A['dir'] = {m: trail_dir(h, l, c, atr10, m) for m in LINES}
        A['n'] = n
        self.tf[tf] = A
        return A


def trade(A, d, i, side, stopm, intraday, cost):
    o, h, l, c, brk, flat = A['o'], A['h'], A['l'], A['c'], A['brk'], A['flat']
    n = A['n']; j = i + 1
    if j >= n or brk[j]: return None
    risk = stopm * A['atr14'][i]
    if not risk > 0: return None
    ent = o[j]; stop = ent - side * risk
    while j < n:
        if brk[j] and j > i + 1: return None
        if side == 1 and l[j] <= stop: px = min(o[j], stop); break
        if side == -1 and h[j] >= stop: px = max(o[j], stop); break
        if intraday and flat[j]: px = c[j]; break
        if d[j] == -side:
            if j + 1 >= n or brk[j + 1]: return None
            px = o[j + 1]; j += 1; break
        j += 1
    else:
        return None
    return (side * (px - ent) - cost) / risk, j


def masks(A, d, sess, side, gate, vol):
    gl = {'full': A['eup'] & A['dup'], 'ema': A['eup'], 'daily': A['dup'], 'none': np.ones(A['n'], bool)}[gate]
    gs = {'full': A['edn'] & A['ddn'], 'ema': A['edn'], 'daily': A['ddn'], 'none': np.ones(A['n'], bool)}[gate]
    base = A['ok'] & (A['rth'] if sess == 'day' else True)
    if side == 'long': gs = np.zeros(A['n'], bool)
    return gl & base, gs & base


def walk(A, cell, cost):
    tf, sess, side, gate, vol, line, stopm = cell
    d = A['dir'][line]; gl, gs = masks(A, d, sess, side, gate, vol)
    fu = np.r_[False, (d[1:] == 1) & (d[:-1] == -1)]; fd = np.r_[False, (d[1:] == -1) & (d[:-1] == 1)]
    v = A['volok'] if vol else True
    sig = np.where(fu & gl & v, 1, 0) + np.where(fd & gs & v, -1, 0)
    idx = np.flatnonzero(sig); res = []; nxt = -1
    for i in idx:
        if i < nxt: continue
        r = trade(A, d, i, int(sig[i]), stopm, sess == 'day', cost)
        if r: res.append((A['year'][i], int(sig[i]), r[0])); nxt = r[1]
    return np.array(res, dtype=float).reshape(-1, 3)


def twin95(A, cell, cost, tr):
    tf, sess, side, gate, vol, line, stopm = cell
    d = A['dir'][line]; gl, gs = masks(A, d, sess, side, gate, vol)
    oos = A['year'] >= SPLIT; pool = {}
    for s, m in ((1, gl & (d == 1) & oos), (-1, gs & (d == -1) & oos)):
        idx = np.flatnonzero(m)
        if len(idx) > POOL // 2: idx = rng.choice(idx, POOL // 2, replace=False)
        for i in idx:
            r = trade(A, d, i, s, stopm, sess == 'day', cost)
            if r: pool.setdefault((A['year'][i], s), []).append(r[0])
    keys, cnt = np.unique(tr[:, :2], axis=0, return_counts=True)
    means = []
    for _ in range(NDRAW):
        tot = 0.0; c = 0
        for (y, s), m in zip(keys, cnt):
            p = pool.get((int(y), int(s)))
            if p: tot += rng.choice(p, m).sum(); c += m
        means.append(tot / c if c else np.nan)
    return np.nanpercentile(means, 95), np.nanmean(means)


def st(r):
    n = len(r)
    if n < 3: return n, np.nan, np.nan
    m = r.mean(); return n, m, m / (r.std(ddof=1) / np.sqrt(n))


def name(c):
    return f'{c[0]:>3s} {c[1]:>3s} {c[2]:>4s} gate {c[3]:>5s} vol {"on " if c[4] else "off"} line x{c[5]:.0f} stop {c[6]:.0f}'


def main():
    nq, es = Mkt('NQ', 0.25), Mkt('ES', 0.10)
    cells = list(itertools.product(TFS, SESS, SIDES, GATES, VOLS, LINES, STOPS))
    rows = []
    for k, cell in enumerate(cells):
        tr = walk(nq.get(cell[0]), cell, nq.cost)
        i_s = tr[tr[:, 0] < SPLIT, 2]; oo = tr[tr[:, 0] >= SPLIT, 2]
        rows.append((cell, st(i_s), st(oo), tr))
        if k % 200 == 0: print(k, name(cell), flush=True)
    cand = [r for r in rows if r[1][0] >= 100 and r[1][1] > 0 and r[1][2] >= 3]
    L = ['# TradeIQ trend system, 1,440 variations on NQ — research/preregistered/2026-12-06_tradeiq_matrix.md', '',
         f'Chosen on 2010-07 → 2021-12, judged on 2022-01 → 2026-12. Net of 0.25 pt; R against each cell\'s own stop.', '',
         f'Cells with ≥ 100 in-sample trades: {sum(r[1][0] >= 100 for r in rows)}. In-sample mean R > 0: {sum(r[1][0] >= 100 and r[1][1] > 0 for r in rows)}.',
         f'Candidates (in-sample t ≥ 3): {len(cand)}  (about 2 expected from luck alone)', '']
    npass = 0
    L += ['## Candidates judged on 2022-01 → 2026-12 (checks: ≥ 40 trades, mean R > 0 with t ≥ 2, beats twin p95, ES mean R > 0)', '']
    for cell, a, b, tr in sorted(cand, key=lambda r: -r[1][2]):
        oos = tr[tr[:, 0] >= SPLIT]
        p95, pm = twin95(nq.get(cell[0]), cell, nq.cost, oos) if len(oos) else (np.nan, np.nan)
        e = st(walk(es.get(cell[0]), cell, es.cost)[:, 2])
        ch = [b[0] >= 40, b[1] > 0 and b[2] >= 2, b[1] > p95, e[1] > 0]
        ok = all(bool(x) for x in ch); npass += ok
        L.append(f'{name(cell)} | in n {a[0]:4d} R {a[1]:+.3f} t {a[2]:+.2f} | out n {b[0]:4d} R {b[1]:+.3f} t {b[2]:+.2f} | twin {pm:+.3f} p95 {p95:+.3f} | '
                 f'ES n {e[0]} R {e[1]:+.3f} | {"PASS" if ok else "FAIL"} [{"".join("Y" if x else "n" for x in ch)}]')
    if not cand: L.append('(none)')
    L += ['', '## Printed, not judged: average in-sample mean R per axis value (cells with ≥ 100 trades), and the same cells\' 2022-26 mean', '']
    for ax, nm in enumerate(('chart', 'session', 'side', 'gate', 'volume', 'line', 'stop')):
        vals = {}
        for cell, a, b, _ in rows:
            if a[0] >= 100: vals.setdefault(cell[ax], []).append((a[1], b[1] if b[0] >= 20 else np.nan))
        L.append(f'{nm:8s}: ' + ' | '.join(f'{v}: in {np.mean([x[0] for x in xs]):+.3f} out {np.nanmean([x[1] for x in xs]):+.3f} ({len(xs)})' for v, xs in vals.items()))
    L += ['', '## The 15 best in-sample cells by t, with their 2022-26 result', '']
    for cell, a, b, _ in sorted([r for r in rows if r[1][0] >= 100], key=lambda r: -r[1][2])[:15]:
        L.append(f'{name(cell)} | in n {a[0]:4d} R {a[1]:+.3f} t {a[2]:+.2f} | out n {b[0]:4d} R {b[1]:+.3f} t {b[2]:+.2f}')
    ins = np.array([r[1][2] for r in rows if r[1][0] >= 100]); outs = np.array([r[2][2] for r in rows if r[1][0] >= 100 and r[2][0] >= 20])
    both = np.array([(r[1][1], r[2][1]) for r in rows if r[1][0] >= 100 and r[2][0] >= 20])
    L += ['', f'Correlation between a cell\'s in-sample mean R and its 2022-26 mean R: {np.corrcoef(both.T)[0, 1]:+.2f} over {len(both)} cells. '
              f'Cells positive in both periods: {int(((both[:, 0] > 0) & (both[:, 1] > 0)).sum())}.']
    L += ['', f'VERDICT: {"PASS" if npass else "FAIL"} {npass} of {len(cells)} — TradeIQ trend rule variations on NQ (chart, session, side, gate, volume, line, stop)']
    open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
