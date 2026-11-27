#!/usr/bin/env python3
"""pd_poc.py — research/preregistered/2026-11-08_pd_poc.md. Read-only.
P1 magnet to the prior-day POC from inside value; P2 first-touch bounce off the PD POC. NY / LONDON / ASIA. Fake-POC control.
Writes every NQ trade to out/pd_poc_trades.csv."""
import csv, math, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
from engulf_key_area import profile
TICK = 0.25; NOW = 479.0; rng = np.random.default_rng(20261108)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
COSTS = {'NQ': (1.36, 0.5), 'ES': (0.5, 0.25)}
SES = {'NY': ('RTH', 390, 5, 300, 385, 570), 'LONDON': ('LONDON', 450, 5, 390, 449, 120), 'ASIA': ('ASIA', 480, 5, 420, 479, 1080)}
CELLS = [('P1', 1.0), ('P1', 0.5), ('P2', 1.0), ('P2', 2.0)]

def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')
def hhmm(start, m): t = (start + m) % 1440; return f'{t // 60:02d}:{t % 60:02d}'

def sim(a, m, d, stop, tgt, flat, cost):
    o, h, l, c = a['o'], a['h'], a['l'], a['c']; px = o[m]
    for k in range(m, flat + 1):
        if np.isnan(h[k]): continue
        if (l[k] <= stop) if d == 1 else (h[k] >= stop): return px, k, stop, 'stop', (stop - px) * d - cost[0] - cost[1]
        if (h[k] >= tgt) if d == 1 else (l[k] <= tgt): return px, k, tgt, 'target', (tgt - px) * d - cost[0]
    k = flat
    while k > m and np.isnan(c[k]): k -= 1
    return px, k, c[k], 'session end', (c[k] - px) * d - cost[0]

def day_trades(a, ses, cell, poc, val, vah, atr, cost):
    key, LEN, FIRST, LAST, FLAT, START = SES[ses]; o, h, l, c = a['o'], a['h'], a['l'], a['c']; out = []
    if cell[0] == 'P1':
        m = int(np.argmax(~np.isnan(o)))
        if m > 5 or np.isnan(o[m]): return out
        px = o[m]; dist = abs(poc - px)
        if not (val <= px <= vah) or dist < 0.10 * atr: return out
        d = 1 if poc > px else -1; stop = px - d * cell[1] * dist
        r = sim(a, m, d, stop, poc, FLAT, cost); out.append((m, d, stop, poc) + r + (abs(px - stop),))
    else:
        for m in range(max(FIRST, 15), LAST):
            if np.isnan(h[m]) or not (l[m] <= poc <= h[m]): continue
            prev = c[m - 15]
            if np.isnan(prev) or abs(prev - poc) < 0.10 * atr: continue
            if m + 1 >= FLAT or np.isnan(o[m + 1]): break
            d = 1 if prev > poc else -1; px = o[m + 1]; sd = 0.10 * atr
            stop = px - d * sd; tgt = px + d * cell[1] * sd
            r = sim(a, m + 1, d, stop, tgt, FLAT, cost); out.append((m + 1, d, stop, tgt) + r + (sd,)); break
    return out

def run(sym, ses, writer):
    D = G.load(sym); ATR = G.atr_series(D); key = SES[ses][0]
    full = sorted(d for (d, s) in D if s == 'RTH' and D[(d, 'RTH')]['n_real'] >= 350 and not np.isnan(D[(d, 'RTH')]['o'][0]))
    PROF = {}; res = {}
    for d in sorted(ATR):
        if d < 20100701: continue
        i = np.searchsorted(full, d)
        if i < 1: continue
        p = full[i - 1]
        if p not in PROF: PROF[p] = profile(D[(p, 'RTH')]['h'], D[(p, 'RTH')]['l'], D[(p, 'RTH')]['v'])
        P = PROF[p]; a = D.get((d, key))
        if P is None or a is None or a['n_real'] < 0.6 * SES[ses][1]: continue
        poc, val, vah = P; w = vah - val; atr = ATR[d]
        if w <= 0: continue
        for cell in CELLS:
            for var, sh in (('real', 0.0), ('up', 0.25 * w), ('dn', -0.25 * w)):
                tr = day_trades(a, ses, cell, poc + sh, val, vah, atr, COSTS[sym])
                res.setdefault((cell, var), []).append((d, atr, tr))
                if writer and var == 'real':
                    for m, dd, stop, tgt, px, k, ex, why, net, sd in tr:
                        writer.writerow([d, ses, f'{cell[0]}_{cell[1]}', 'LONG' if dd == 1 else 'SHORT', hhmm(SES[ses][5], m), f'{px:.2f}',
                                         f'{stop:.2f}', f'{tgt:.2f}', f'{poc:.2f}', hhmm(SES[ses][5], k), f'{ex:.2f}', why, f'{net:.2f}',
                                         f'{net / sd:.3f}', f'{atr:.1f}'])
    return res

if __name__ == '__main__':
    f = open('/home/theone/Desktop/rithmic_engine/research/programs/out/pd_poc_trades.csv', 'w', newline=''); W = csv.writer(f)
    W.writerow(['date', 'session', 'cell', 'side', 'entry_time', 'entry', 'stop', 'target', 'pd_poc', 'exit_time', 'exit', 'reason',
                'net_pts', 'R', 'atr'])
    for ses in ('NY', 'LONDON', 'ASIA'):
        out = {}
        for sym in ('NQ', 'ES'):
            res = run(sym, ses, W if sym == 'NQ' else None)
            for cell in CELLS:
                rows = res[(cell, 'real')]; R = [x[8] / x[9] for _, _, tr in rows for x in tr]
                yrs = len({d // 10000 for d, _, _ in rows}); pf = sum(r for r in R if r > 0) / max(1e-9, -sum(r for r in R if r < 0))
                pts = [x[8] * NOW / atr for _, atr, tr in rows for x in tr]
                era = [st.mean([x[8] / x[9] for d, _, tr in rows if lo <= d <= hi for x in tr] or [float('nan')]) for _, lo, hi in ERAS]
                n26 = [x[8] / x[9] for d, _, tr in rows if d >= 20190101 for x in tr]
                line = (f'  {sym} {ses} {cell[0]} {cell[1]}: n {len(R)} ({len(R) / yrs:.0f}/yr) net R {st.mean(R):+.3f} t {tstat(R):+.2f} PF {pf:.2f} '
                        f'win {np.mean([r > 0 for r in R]):.0%} | {st.mean(pts):+.1f} pts/trade today | eras ' + ' / '.join(f'{e:+.3f}' for e in era))
                p = None
                if sym == 'NQ':
                    per = lambda v: {d: sum(x[8] / x[9] for x in tr) for d, _, tr in res[(cell, v)]}
                    pr, pu, pdn = per('real'), per('up'), per('dn'); ds = sorted(pr)
                    diff = np.array([pr[d] - 0.5 * (pu[d] + pdn[d]) for d in ds]); obs = diff.mean()
                    nulls = np.array([(diff * rng.choice((-1, 1), len(diff))).mean() for _ in range(4000)]); p = float((nulls >= obs).mean())
                    fR = [x[8] / x[9] for v in ('up', 'dn') for _, _, tr in res[(cell, v)] for x in tr]
                    line += f'\n      fake POC net R {st.mean(fR):+.3f} (n {len(fR)}); real − fake per session {obs:+.4f} R, p {p:.4f}'
                out[(sym, cell)] = (st.mean(R), tstat(R), pf, len(R) / yrs, era, p, st.mean(n26) if n26 else float('nan'))
                print(line, flush=True)
        print(f'  VERDICT {ses}:')
        for cell in CELLS:
            m, t, pf, ny, era, p, _ = out[('NQ', cell)]; es = out[('ES', cell)][6]
            ok = all(e > 0 for e in era) and t >= 3 and pf >= 1.2 and ny >= 20 and p <= 0.0125 and es > 0
            print(f'    {cell[0]} {cell[1]}: {"PASS" if ok else "FAIL"} (t {t:.2f}, PF {pf:.2f}, {ny:.0f}/yr, control p {p:.4f}, ES 2019-26 {es:+.3f})', flush=True)
    f.close()
