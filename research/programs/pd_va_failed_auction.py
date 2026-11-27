#!/usr/bin/env python3
"""pd_va_failed_auction.py — research/preregistered/2026-11-08_pd_va_failed_auction.md. Read-only.
Intraday excursion outside the prior RTH value area that fails (a 5m close back inside) → trade back toward PD POC / far edge.
Fake-value-area control (levels shifted ± 0.5 × VA width). NQ decides, ES confirms."""
import math, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
from vp_behaviour_scan import profile
TICK = 0.25; NOW = 479.0; rng = np.random.default_rng(20261108)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
COSTS = {'NQ': (1.36, 0.5), 'ES': (0.5, 0.25)}
CELLS = [(e, t) for e in (0.05, 0.15) for t in ('poc', 'far')]
import os
SESS = os.environ.get('SESS', 'RTH')
LEN = {'RTH': 390, 'ASIA': 480, 'LONDON': 450}[SESS]
LAST_SIG = 300 if SESS == 'RTH' else LEN - 60
FLAT = 385 if SESS == 'RTH' else LEN - 1

def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')

def day_trades(a, atr, val, poc, vah, e, tgt_kind, cost):
    """→ list of (net_pts_real, R, stop_dist)."""
    o, h, l, c = a['o'], a['h'], a['l'], a['c']
    out = []; busy_until = -1
    sigs = []
    for side in ('S', 'L'):
        edge = vah if side == 'S' else val
        ext = None; armed = False
        for b in range(0, LEN // 5):                      # 5m bars 09:30-15:55
            s0, s1 = 5 * b, 5 * b + 5
            if s1 - 1 > LAST_SIG: break
            hh = np.nanmax(h[s0:s1]); ll = np.nanmin(l[s0:s1]); cc = c[s1 - 1]
            if np.isnan(cc): continue
            if side == 'S':
                if not armed:
                    if hh >= edge + e * atr: armed = True; ext = hh
                    continue
                ext = max(ext, hh)
                if cc <= edge: sigs.append((s1, side, ext)); break
            else:
                if not armed:
                    if ll <= edge - e * atr: armed = True; ext = ll
                    continue
                ext = min(ext, ll)
                if cc >= edge: sigs.append((s1, side, ext)); break
    for m, side, ext in sorted(sigs):
        if m <= busy_until or m >= FLAT: continue
        px = o[m]
        if np.isnan(px): continue
        d = -1 if side == 'S' else 1
        stop = ext + TICK if side == 'S' else ext - TICK
        if abs(px - stop) < 0.05 * atr: stop = px - d * 0.05 * atr
        if tgt_kind == 'poc': tgt = poc
        elif tgt_kind == 'far': tgt = val if side == 'S' else vah
        else: tgt = px + d * abs(px - stop)
        if (tgt - px) * d <= 0: continue
        sd = abs(px - stop); exit_px = None; stopped = False
        for k in range(m, FLAT + 1):
            hk, lk = h[k], l[k]
            if np.isnan(hk): continue
            hit_s = (hk >= stop) if d < 0 else (lk <= stop)
            hit_t = (lk <= tgt) if d < 0 else (hk >= tgt)
            if hit_s: exit_px = stop; stopped = True; break
            if hit_t: exit_px = tgt; break
        if exit_px is None:
            k = FLAT
            while k > m and np.isnan(c[k]): k -= 1
            exit_px = c[k]
        busy_until = k
        net = (exit_px - px) * d - cost[0] - (cost[1] if stopped else 0)
        out.append((net, net / sd, sd))
    return out

def run(sym):
    D = G.load(sym); ATR = G.atr_series(D)
    full = sorted(d for (d, s) in D if s == 'RTH' and D[(d, 'RTH')]['n_real'] >= 350 and not np.isnan(D[(d, 'RTH')]['o'][0]))
    PROF = {d: profile(D[(d, 'RTH')]['h'], D[(d, 'RTH')]['l'], D[(d, 'RTH')]['v']) for d in full}
    res = {}   # (cell, variant) -> list of (day, [trades])
    for d in full:
        if d < 20100701 or d not in ATR: continue
        i = full.index(d) if False else np.searchsorted(full, d)
        if i < 1: continue
        P = PROF.get(full[i - 1])
        if P is None: continue
        poc, val, vah = P; w = vah - val; atr = ATR[d]; a = D.get((d, SESS))
        if w <= 0 or a is None or a['n_real'] < 0.6 * LEN: continue
        for e, t in CELLS + [(0.05, 'r1'), (0.15, 'r1')]:
            for var, sh in (('real', 0.0), ('up', 0.5 * w), ('dn', -0.5 * w)):
                tr = day_trades(a, atr, val + sh, poc + sh, vah + sh, e, t, COSTS[sym])
                res.setdefault(((e, t), var), []).append((d, atr, tr))
    return res

def summarize(res, sym, out):
    for cell in CELLS + [(0.05, 'r1'), (0.15, 'r1')]:
        rows = res[(cell, 'real')]
        R = [x[1] for _, _, tr in rows for x in tr]
        pts = [x[0] * NOW / atr for _, atr, tr in rows for x in tr]
        if not R: continue
        yrs = len({d // 10000 for d, _, _ in rows}); pf = sum(r for r in R if r > 0) / max(1e-9, -sum(r for r in R if r < 0))
        era = []
        for g, lo, hi in ERAS:
            v = [x[1] for d, _, tr in rows if lo <= d <= hi for x in tr]
            era.append((g, st.mean(v) if v else float('nan'), len(v)))
        win = np.mean([r > 0 for r in R])
        line = (f'  {sym} e={cell[0]:.2f} tgt={cell[1]:<3}: n {len(R)} ({len(R) / yrs:.0f}/yr) net R/trade {st.mean(R):+.3f} t {tstat(R):+.2f} '
                f'PF {pf:.2f} win {win:.0%} | {st.mean(pts):+.1f} pts/trade at today\'s size | ' +
                ' '.join(f'{g} {m:+.3f} (n {n})' for g, m, n in era))
        ctl = None
        if sym == 'NQ' and cell[1] != 'r1':
            # per-session paired: real − mean(fake up, fake dn); sign permutation within year
            def per(var): return {d: sum(x[1] for x in tr) for d, _, tr in res[(cell, var)]}
            pr, pu, pdn = per('real'), per('up'), per('dn')
            ds = sorted(pr); diff = np.array([pr[d] - 0.5 * (pu[d] + pdn[d]) for d in ds])
            obs = diff.mean(); nulls = []
            for _ in range(4000): nulls.append((diff * rng.choice((-1, 1), len(diff))).mean())
            p = float((np.array(nulls) >= obs).mean())
            fR = [x[1] for var in ('up', 'dn') for _, _, tr in res[(cell, var)] for x in tr]
            line += f'\n      fake-level control net R/trade {st.mean(fR):+.3f} (n {len(fR)}); real − fake per session {obs:+.4f} R, p {p:.4f}'
            ctl = p
        out.append((sym, cell, st.mean(R), tstat(R), pf, len(R) / yrs, era, ctl))
        print(line, flush=True)

if __name__ == '__main__':
    out = []
    for sym in ('NQ', 'ES'):
        print(f'##### {sym} {SESS}', flush=True); summarize(run(sym), sym, out)
    print('\nVERDICT (NQ cells; ES confirmation = ES 2019-26 net R > 0)')
    esm = {c: o for s, c, *o in out if s == 'ES'}
    for s, c, m, t, pf, ny, era, p in out:
        if s != 'NQ' or c[1] == 'r1': continue
        e2, e3 = esm[c][4][1], esm[c][4][2]; es26 = (e2[1] * e2[2] + e3[1] * e3[2]) / max(1, e2[2] + e3[2]); es_ok = es26 > 0
        ok = all(x[1] > 0 for x in era) and t >= 3 and pf >= 1.2 and ny >= 20 and p is not None and p <= 0.0125 and es_ok
        print(f'  e={c[0]:.2f} tgt={c[1]}: {"PASS" if ok else "FAIL"} (eras {[round(x[1], 3) for x in era]}, t {t:.2f}, PF {pf:.2f}, {ny:.0f}/yr, '
              f'control p {p:.4f}, ES 2019-26 {es26:+.3f})')
