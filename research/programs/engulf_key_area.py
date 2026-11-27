#!/usr/bin/env python3
"""engulf_key_area.py — research/preregistered/2026-11-08_engulf_at_key_area.md. Read-only.
Engulfing 5m candle after price tags a prior-day key area (G1 PD POC/VAH/VAL, G2 PD high/low + overnight high/low in NY), traded as
the reversal off the level. Sessions NY / LONDON / ASIA (env SESS). Fake-level control. NQ decides, ES confirms."""
import math, os, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
TICK = 0.25; NOW = 479.0; rng = np.random.default_rng(20261108)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
COSTS = {'NQ': (1.36, 0.5), 'ES': (0.5, 0.25)}
SESS = os.environ.get('SESS', 'RTH')
KEY = {'RTH': 'RTH', 'LONDON': 'LONDON', 'ASIA': 'ASIA'}[SESS]
LEN = {'RTH': 390, 'ASIA': 480, 'LONDON': 450}[SESS]
FIRST, LAST_SIG, FLAT = {'RTH': (5, 300, 385), 'LONDON': (0, 390, 449), 'ASIA': (0, 420, 479)}[SESS]
MODE = os.environ.get('LEVELS', 'KEY')
GROUPS = ('G1', 'G2') if MODE == 'KEY' else ('B0', 'B1', 'B2')
CELLS = [(g, rr) for g in GROUPS for rr in (1.5, 2.0)]
PCRIT = 0.0125 if MODE == 'KEY' else 0.0083

def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')

def profile(h, l, v):
    ok = ~np.isnan(h) & (v > 0)
    if ok.sum() < 5: return None
    h, l, v = h[ok], l[ok], v[ok]; t0 = int(round(l.min() / TICK)); n = int(round(h.max() / TICK)) - t0 + 1
    vol = np.zeros(n)
    for hh, ll, vv in zip(h, l, v):
        a, b = int(round(ll / TICK)) - t0, int(round(hh / TICK)) - t0; vol[a:b + 1] += vv / (b - a + 1)
    poc = int(np.argmax(vol)); lo = hi = poc; tot = vol.sum(); acc = vol[poc]
    while acc < 0.7 * tot and (lo > 0 or hi < n - 1):
        up = vol[hi + 1] if hi < n - 1 else -1; dn = vol[lo - 1] if lo > 0 else -1
        if up >= dn: hi += 1; acc += up
        else: lo -= 1; acc += dn
    return (t0 + poc) * TICK, (t0 + lo) * TICK, (t0 + hi) * TICK

def bars5(a):
    n5 = LEN // 5; B = []
    for b in range(n5):
        s0, s1 = 5 * b, 5 * b + 5
        if np.all(np.isnan(a['c'][s0:s1])): B.append(None); continue
        B.append((a['o'][s0], np.nanmax(a['h'][s0:s1]), np.nanmin(a['l'][s0:s1]), a['c'][s1 - 1]))
    return B

def signals(B, levels, atr, sess_open):
    """→ list of (entry_minute, dir, stop). levels: list of floats. Engulfing within 2 bars of a tag, reversal off the level."""
    out = []
    for LA in levels:
        if np.isscalar(LA): LA = np.full(len(B), LA)
        tag = {1: None, -1: None}
        for j in range(1, len(B)):
            if B[j] is None or B[j - 1] is None: continue
            L = LA[j]
            if np.isnan(L): continue
            o, h, l, c = B[j]
            for d in (1, -1):
                prev_c = (B[j - 6][3] if j >= 6 and B[j - 6] is not None else sess_open)
                came = prev_c > L + 0.10 * atr if d == 1 else prev_c < L - 0.10 * atr
                touch = l <= L + 0.03 * atr if d == 1 else h >= L - 0.03 * atr
                if touch and came: tag[d] = j
                if tag[d] is None or j - tag[d] > 2: continue
                po, ph, pl, pc = B[j - 1]
                if d == 1: eng = pc < po and c > o and o <= pc and c >= po
                else: eng = pc > po and c < o and o >= pc and c <= po
                if not eng: continue
                ext = min(l, pl) if d == 1 else max(h, ph)
                if abs(ext - L) > 0.15 * atr: continue
                if (c - L) * d <= 0: continue
                m = 5 * j + 5
                if m < FIRST + 1 or m > LAST_SIG: continue
                out.append((m, d, ext - d * TICK)); tag[d] = None
    return sorted(out)

def vwap_bars(a):
    """→ (vwap, sd) arrays per 5m bar j = value at the close of bar j-1 (NaN in the first 15 min)."""
    tp = (a['h'] + a['l'] + a['c']) / 3; v = np.nan_to_num(a['v']); tp = np.nan_to_num(tp)
    cv = np.cumsum(v); cpv = np.cumsum(tp * v); cp2 = np.cumsum(tp * tp * v)
    n5 = LEN // 5; vw = np.full(n5, np.nan); sd = np.full(n5, np.nan)
    for j in range(3, n5):
        k = 5 * j - 1
        if cv[k] <= 0: continue
        m = cpv[k] / cv[k]; vw[j] = m; sd[j] = math.sqrt(max(0.0, cp2[k] / cv[k] - m * m))
    return vw, sd

def engulf_all(B):
    out = []
    for j in range(1, len(B)):
        if B[j] is None or B[j - 1] is None: continue
        o, h, l, c = B[j]; po, ph, pl, pc = B[j - 1]; m = 5 * j + 5
        if m < FIRST + 1 or m > LAST_SIG: continue
        if pc < po and c > o and o <= pc and c >= po: out.append((m, 1, min(l, pl) - TICK))
        elif pc > po and c < o and o >= pc and c <= po: out.append((m, -1, max(h, ph) + TICK))
    return out

def simulate(a, sigs, atr, rr, cost):
    o, h, l, c = a['o'], a['h'], a['l'], a['c']; res = []; busy = -1
    for m, d, stop in sigs:
        if len(res) >= 2: break
        if m <= busy or m >= FLAT: continue
        px = o[m]
        if np.isnan(px): continue
        if (px - stop) * d < 0.05 * atr: stop = px - d * 0.05 * atr
        sd = abs(px - stop); tgt = px + d * rr * sd; ex = None; stopped = False; k = m
        for k in range(m, FLAT + 1):
            if np.isnan(h[k]): continue
            if (l[k] <= stop) if d == 1 else (h[k] >= stop): ex = stop; stopped = True; break
            if (h[k] >= tgt) if d == 1 else (l[k] <= tgt): ex = tgt; break
        if ex is None:
            k = FLAT
            while k > m and np.isnan(c[k]): k -= 1
            ex = c[k]
        busy = k; net = (ex - px) * d - cost[0] - (cost[1] if stopped else 0); res.append((net, net / sd))
    return res

def run(sym):
    D = G.load(sym); ATR = G.atr_series(D)
    full = sorted(d for (d, s) in D if s == 'RTH' and D[(d, 'RTH')]['n_real'] >= 350 and not np.isnan(D[(d, 'RTH')]['o'][0]))
    PROF = {}
    res = {}
    for d in sorted(ATR):
        if d < 20100701: continue
        i = np.searchsorted(full, d)
        if i < 1: continue
        p = full[i - 1]
        if p not in PROF: PROF[p] = profile(D[(p, 'RTH')]['h'], D[(p, 'RTH')]['l'], D[(p, 'RTH')]['v'])
        P = PROF[p]; a = D.get((d, KEY))
        if P is None or a is None or a['n_real'] < 0.6 * LEN: continue
        poc, val, vah = P; w = vah - val; atr = ATR[d]
        if w <= 0: continue
        pdh, pdl = np.nanmax(D[(p, 'RTH')]['h']), np.nanmin(D[(p, 'RTH')]['l'])
        g2 = [pdh, pdl]
        if SESS == 'RTH':
            for s in ('ASIA', 'LONDON'):
                x = D.get((d, s))
                if x is not None and x['n_real'] > 0: g2 += [np.nanmax(x['h']), np.nanmin(x['l'])]
        B = bars5(a); so = a['o'][~np.isnan(a['o'])][0]
        if MODE == 'KEY':
            base = {'G1': [poc, val, vah], 'G2': g2}; shift = {'G1': 0.5 * w, 'G2': 0.25 * atr}
        else:
            vw, sd = vwap_bars(a)
            base = {'B0': [vw], 'B1': [vw + sd, vw - sd], 'B2': [vw + 2 * sd, vw - 2 * sd]}; shift = {g: 0.5 * sd for g in GROUPS}
        for g in GROUPS:
            for var, sh in (('real', 0.0), ('up', shift[g]), ('dn', -shift[g])):
                sg = signals(B, [x + sh for x in base[g]], atr, so)
                for rr in (1.5, 2.0):
                    res.setdefault(((g, rr), var), []).append((d, atr, simulate(a, sg, atr, rr, COSTS[sym])))
        ea = engulf_all(B)
        for rr in (1.5, 2.0):
            res.setdefault((('ALL', rr), 'real'), []).append((d, atr, simulate(a, ea, atr, rr, COSTS[sym])))
    return res

def summarize(res, sym, out):
    for cell in CELLS + [('ALL', 1.5), ('ALL', 2.0)]:
        rows = res[(cell, 'real')]; R = [x[1] for _, _, tr in rows for x in tr]
        if len(R) < 3: print(f'  {sym} {cell}: n {len(R)}'); continue
        pts = [x[0] * NOW / atr for _, atr, tr in rows for x in tr]
        yrs = len({d // 10000 for d, _, _ in rows}); pf = sum(r for r in R if r > 0) / max(1e-9, -sum(r for r in R if r < 0))
        era = []
        for g, lo, hi in ERAS:
            v = [x[1] for d, _, tr in rows if lo <= d <= hi for x in tr]; era.append((g, st.mean(v) if v else float('nan'), len(v)))
        line = (f'  {sym} {SESS} {cell[0]} {cell[1]}R: n {len(R)} ({len(R) / yrs:.0f}/yr) net R/trade {st.mean(R):+.3f} t {tstat(R):+.2f} '
                f'PF {pf:.2f} win {np.mean([r > 0 for r in R]):.0%} | {st.mean(pts):+.1f} pts/trade at today\'s size | '
                + ' '.join(f'{g} {m:+.3f} (n {n})' for g, m, n in era))
        p = None
        if sym == 'NQ' and cell[0] != 'ALL':
            per = lambda var: {d: sum(x[1] for x in tr) for d, _, tr in res[(cell, var)]}
            pr, pu, pdn = per('real'), per('up'), per('dn'); ds = sorted(pr)
            diff = np.array([pr[d] - 0.5 * (pu[d] + pdn[d]) for d in ds]); obs = diff.mean()
            nulls = np.array([(diff * rng.choice((-1, 1), len(diff))).mean() for _ in range(4000)]); p = float((nulls >= obs).mean())
            fR = [x[1] for var in ('up', 'dn') for _, _, tr in res[(cell, var)] for x in tr]
            line += f'\n      fake-level net R/trade {st.mean(fR) if fR else float("nan"):+.3f} (n {len(fR)}); real − fake per session {obs:+.4f} R, p {p:.4f}'
        out.append((sym, cell, st.mean(R), tstat(R), pf, len(R) / yrs, era, p)); print(line, flush=True)

if __name__ == '__main__':
    out = []
    for sym in ('NQ', 'ES'):
        print(f'##### {sym} {SESS} {MODE}', flush=True); summarize(run(sym), sym, out)
    esm = {c: o for s, c, *o in out if s == 'ES'}
    print(f'\nVERDICT {SESS} {MODE} (NQ cells; ES confirmation = ES 2019-26 net R > 0)')
    for s, c, m, t, pf, ny, era, p in out:
        if s != 'NQ' or c[0] == 'ALL': continue
        e2, e3 = esm[c][4][1], esm[c][4][2]; es26 = (e2[1] * e2[2] + e3[1] * e3[2]) / max(1, e2[2] + e3[2])
        ok = all(x[1] > 0 for x in era) and t >= 3 and pf >= 1.2 and ny >= 20 and p <= PCRIT and es26 > 0
        print(f'  {c[0]} {c[1]}R: {"PASS" if ok else "FAIL"} (eras {[round(float(x[1]), 3) for x in era]}, t {t:.2f}, PF {pf:.2f}, {ny:.0f}/yr, '
              f'control p {p:.4f}, ES 2019-26 {es26:+.3f})')
