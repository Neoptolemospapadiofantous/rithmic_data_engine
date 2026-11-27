#!/usr/bin/env python3
"""smb_vwap_wf.py — Amendment 1 of research/preregistered/2026-11-03_smb_vwap_pullback.md. Read-only.
Grid of the VWAP-pullback rule + walk-forward selection (best of the previous 5 years trades the next year)."""
import sys, math, itertools, numpy as np
from multiprocessing import Pool
sys.argv = [sys.argv[0]]
import smb_vwap_pullback as S   # reuses data load (prints its own fixed-rule table first)
days, O, FLAT, A_COST = S.days, S.O, S.FLAT, S.COST

def signals(D, anchor, k_open, k_vw, grad):
    h, l, c, o, V, A = D['h'], D['l'], D['c'], D['o'], D['vw'][anchor], D['atr']
    op = o[O] if not np.isnan(o[O]) else c[O]
    for i in range(O + 30, O + 240):
        if np.isnan(c[i]) or np.isnan(V[i]): continue
        for side in (1, -1):
            if side * (c[i] - op) >= k_open * A and side * (c[i] - V[i]) >= k_vw * A:
                ext = np.nanmax(h[O:i + 1]) if side > 0 else np.nanmin(l[O:i + 1])
                for j in range(i + 1, FLAT - 5):
                    if np.isnan(c[j]): continue
                    ext = max(ext, h[j]) if side > 0 else min(ext, l[j])
                    if side * (c[j] - V[j]) < -0.25 * A: return None
                    touch = (l[j] <= V[j] + 0.10 * A) if side > 0 else (h[j] >= V[j] - 0.10 * A)
                    if touch and j - i >= grad:
                        pl = l[j] if side > 0 else h[j]
                        for k in range(j + 1, min(j + 16, FLAT - 2)):
                            if np.isnan(c[k]) or np.isnan(c[k - 1]): continue
                            pl = min(pl, l[k]) if side > 0 else max(pl, h[k])
                            if side * (c[k] - V[k]) < -0.25 * A: return None
                            if side * (c[k] - (h[k - 1] if side > 0 else l[k - 1])) > 0 and side * (c[k] - V[k]) <= 0.25 * A:
                                e = k + 1
                                while e < FLAT and np.isnan(o[e]): e += 1
                                return side, e, o[e], pl - side * 0.05 * A, ext
                        return None
                    if touch: return None
                return None
    return None

def cell(args):
    anchor, ko, kv, g = args
    out = {ex: [] for ex in ('1R', '2R', 'HOD')}
    for D in days:
        s = signals(D, anchor, ko, kv, g)
        if not s: continue
        side, e, en, stop, ext = s; r = abs(en - stop)
        if r <= 0 or side * (en - stop) <= 0: continue
        for ex in out:
            tgt = en + side * r if ex == '1R' else en + side * 2 * r if ex == '2R' else (ext if side * (ext - en) > 0 else None)
            g_, st = S.sim(D, e, side, en, stop, tgt)
            tgo = None if tgt is None else en - side * abs(tgt - en)
            go, sto = S.sim(D, e, -side, en, en + side * r, tgo)
            out[ex].append((D['d'], g_ - A_COST - (S.STOPX if st else 0), go - A_COST - (S.STOPX if sto else 0)))
    return [((anchor, ko, kv, g, ex), v) for ex, v in out.items()]

if __name__ == '__main__':
    grid = list(itertools.product(('rth', 'pre'), (0.5, 0.75, 1.0), (0.25, 0.5, 0.75), (0, 10)))
    with Pool(6) as p: res = dict(x for r in p.map(cell, grid) for x in r)
    yr = lambda d: d // 10000
    # in-sample best over 2011-24
    def stats(rows):
        x = np.array([r[1] for r in rows]); return x.mean(), x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 else 0
    ins = sorted(((sum(r[1] for r in v if 2011 <= yr(r[0]) <= 2024), k, v) for k, v in res.items() if len([r for r in v if 2011 <= yr(r[0]) <= 2024]) >= 30), reverse=True)
    print('\nIN-SAMPLE best 5 cells 2011-24 (what a back-fit would quote): cell / n / pts per trade / t')
    for tot, k, v in ins[:5]:
        f = [r for r in v if 2011 <= yr(r[0]) <= 2024]; m, t = stats(f); print(f'  {k} n {len(f)} {m:+.2f} t {t:+.2f}')
    wf = []
    for Y in range(2016, 2027):
        best = None
        for k, v in res.items():
            past = [r[1] for r in v if Y - 5 <= yr(r[0]) <= Y - 1]
            if len(past) >= 15 and sum(past) > 0 and (best is None or sum(past) > best[0]): best = (sum(past), k)
        if best is None: print(f'  {Y}: stand aside'); continue
        tr = [r for r in res[best[1]] if yr(r[0]) == Y]; wf += tr
        print(f'  {Y}: trades {best[1]} (past 5y {best[0]:+.0f} pts) → {len(tr)} trades {sum(r[1] for r in tr):+.0f} pts', flush=True)
    x = np.array([r[1] for r in wf]); opp = np.array([r[2] for r in wf]); m = x.mean()
    rng = np.random.default_rng(1); ct = 100 * np.mean([np.where(rng.random(len(x)) < .5, x, opp).mean() < m for _ in range(400)])
    pf = x[x > 0].sum() / -x[x < 0].sum(); t = m / (x.std(ddof=1) / math.sqrt(len(x)))
    era = lambda lo, hi: np.mean([r[1] for r in wf if lo <= yr(r[0]) <= hi] or [float('nan')])
    ok = t >= 3 and pf >= 1.2 and era(2016, 2020) > 0 and era(2021, 2024) > 0 and era(2025, 2026) > 0 and ct >= 95 and len(x) / 10.8 >= 10
    print(f'\nWALK-FORWARD 2016-26: {len(x)} trades ({len(x)/10.8:.1f}/yr) win {100*np.mean(x > 0):.1f}% {m:+.2f} pts/trade t {t:+.2f} PF {pf:.2f} '
          f'2016-20 {era(2016,2020):+.2f} 2021-24 {era(2021,2024):+.2f} 2025-26 {era(2025,2026):+.2f} ctrl {ct:.0f}%  → {"CANDIDATE" if ok else "FAIL"}')
