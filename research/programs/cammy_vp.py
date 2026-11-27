#!/usr/bin/env python3
"""cammy_vp.py — research/preregistered/2026-11-08_cammy_vp.md. Read-only.
Cammy Capital's volume-profile method: stacked levels from the previous week / previous day / overnight / developing profiles (grade B = 2,
A = 3+ profiles), first-touch limit entry, stop behind the zone, shelf rule, context K1 (price vs DEV POC) / K2 (DEV POC vs PD POC),
target T1 1:1 / T2 half at 1R + runner to the next level. Env SESS=ASIA|LONDON|NY. ES decides, NQ confirms."""
import csv, datetime as dt, math, os, statistics as st, sys
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
TICK = 0.25; rng = np.random.default_rng(20261108)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
COSTS = {'ES': (0.5, 0.25), 'NQ': (1.36, 0.5)}
NOW_ATR = {'ES': None, 'NQ': 479.0}
SESS = os.environ.get('SESS', 'NY')
if SESS == 'NY': LEN, W0, W1, FLAT, START = 390, 30, 300, 385, 570
else: LEN, START = 930, 1080; W0, W1, FLAT = {'ASIA': (60, 419, 479), 'LONDON': (480, 869, 929)}[SESS]
SRC = ['PW', 'PD', 'ON', 'DEV']
CELLS = [(g, k, t) for g in ('B', 'A') for k in ('K1', 'K2') for t in ('T1', 'T2')]
TOL, SB, MINR = 0.03, 0.05, 0.05

def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')
def hhmm(m): t = (START + m) % 1440; return f'{t // 60:02d}:{t % 60:02d}'

def profile(h, l, v):   # standard expansion (as the other 2026-11-08 programs)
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

def cat(arrs):
    return {k: np.concatenate([a[k] for a in arrs]) for k in 'ohlcv'}

def session_array(D, d):
    if SESS == 'NY':
        a = D.get((d, 'RTH'))
        return None if a is None or a['n_real'] < 0.6 * 390 else a
    A, L = D.get((d, 'ASIA')), D.get((d, 'LONDON'))
    need = A if SESS == 'ASIA' else L
    if need is None or need['n_real'] < 0.6 * (480 if SESS == 'ASIA' else 450): return None
    blank = lambda n: {k: np.full(n, np.nan) for k in 'ohlcv'}
    return cat([A if A is not None else blank(480), L if L is not None else blank(450)])

def dev_updates(a, atr):
    """Developing profile from minute 0, recomputed every 5 min inside the window from completed bars.
    → dict u -> (poc, val, vah, t0, node bool array)."""
    h, l, v = a['h'], a['l'], np.nan_to_num(a['v'])
    lo_all, hi_all = np.nanmin(l[:W1 + 1]), np.nanmax(h[:W1 + 1])
    t0 = int(round(lo_all / TICK)); n = int(round(hi_all / TICK)) - t0 + 1
    vol = np.zeros(n); w = max(3, int(round(0.05 * atr / TICK)) | 1); out = {}; k = 0
    for u in range(W0, W1 + 1, 5):
        while k < u:
            if not np.isnan(h[k]) and v[k] > 0:
                ia, ib = int(round(l[k] / TICK)) - t0, int(round(h[k] / TICK)) - t0; vol[ia:ib + 1] += v[k] / (ib - ia + 1)
            k += 1
        tot = vol.sum()
        if tot <= 0: continue
        order = np.argsort(-vol, kind='stable'); cs = np.cumsum(vol[order]); sel = order[:int(np.searchsorted(cs, 0.7 * tot)) + 1]
        sm = np.convolve(vol, np.ones(w), mode='same')
        out[u] = ((t0 + int(np.argmax(vol))) * TICK, (t0 + sel.min()) * TICK, (t0 + sel.max()) * TICK, t0, sm >= 0.5 * sm.max())
    return out

def zones(vals, srcs, tol):
    """→ list of (lo, hi, grade, member indices) for grade ≥ 2 (distinct profiles)."""
    vals = np.asarray(vals); M = np.abs(vals[:, None] - vals[None, :]) <= tol; seen = set(); out = []
    for i in range(len(vals)):
        mem = np.nonzero(M[i])[0]; g = len({srcs[j] for j in mem})
        if g < 2: continue
        key = tuple(mem)
        if key in seen: continue
        seen.add(key); out.append((vals[mem].min(), vals[mem].max(), g, mem))
    return out

def node_near(node, t0, a_px, b_px):
    ia, ib = int(round(min(a_px, b_px) / TICK)) - t0, int(round(max(a_px, b_px) / TICK)) - t0
    ia, ib = max(ia, 0), min(ib, len(node) - 1)
    return ib >= ia and bool(node[ia:ib + 1].any())

def run(sym, writer):
    D = G.load(sym); ATR = G.atr_series(D)
    full = sorted(d for (d, s) in D if s == 'RTH' and D[(d, 'RTH')]['n_real'] >= 350 and not np.isnan(D[(d, 'RTH')]['o'][0]))
    days_all = sorted({d for d, s in D})
    wk = lambda d: dt.date(d // 10000, d // 100 % 100, d % 100).isocalendar()[:2]
    weeks = {}
    for d in days_all: weeks.setdefault(wk(d), []).append(d)
    PWC, PDC = {}, {}
    res = {}; touched = filtered = 0
    for d in sorted(ATR):
        if d < int(os.environ.get('FROM', '20100701')): continue
        i = np.searchsorted(full, d)
        if i < 1: continue
        a = session_array(D, d)
        if a is None: continue
        atr = ATR[d]; p = full[i - 1]
        if p not in PDC: PDC[p] = profile(D[(p, 'RTH')]['h'], D[(p, 'RTH')]['l'], D[(p, 'RTH')]['v'])
        dd = dt.date(d // 10000, d // 100 % 100, d % 100); pk = (dd - dt.timedelta(days=7)).isocalendar()[:2]
        if pk not in PWC:
            parts = [D[(x, s)] for x in weeks.get(pk, []) for s in ('ASIA', 'LONDON', 'RTH') if (x, s) in D]
            PWC[pk] = profile(*(np.concatenate([q[k] for q in parts]) for k in 'hlv')) if parts else None
        PD, PW = PDC[p], PWC[pk]
        if PD is None or PW is None: continue
        stat = [('PW', 'POC', PW[0]), ('PW', 'VAL', PW[1]), ('PW', 'VAH', PW[2]), ('PD', 'POC', PD[0]), ('PD', 'VAL', PD[1]), ('PD', 'VAH', PD[2])]
        if SESS == 'NY':
            parts = [D[(d, s)] for s in ('ASIA', 'LONDON') if (d, s) in D]
            ON = profile(*(np.concatenate([q[k] for q in parts]) for k in 'hlv')) if parts else None
            if ON is None: continue
            stat += [('ON', 'POC', ON[0]), ('ON', 'VAL', ON[1]), ('ON', 'VAH', ON[2])]
        DEV = dev_updates(a, atr)
        h, l, c, o = a['h'], a['l'], a['c'], a['o']
        hp = np.concatenate([np.full(15, np.nan), h]); lp = np.concatenate([np.full(15, np.nan), l])
        with np.errstate(invalid='ignore'):
            hmax = np.nanmax(swv(hp, 15)[:LEN], axis=1); lmin = np.nanmin(swv(lp, 15)[:LEN], axis=1)
        pc = np.concatenate([[np.nan], c[:-1]])
        for var, sh in (('real', 0.0), ('up', 0.25 * atr), ('dn', -0.25 * atr)):
            ev = []
            for u, (dpoc, dval, dvah, t0, node) in DEV.items():
                lv = stat + [('DEV', 'POC', dpoc), ('DEV', 'VAL', dval), ('DEV', 'VAH', dvah)]
                vals = [x[2] + sh for x in lv]; srcs = [x[0] for x in lv]
                for lo, hi, g, mem in zones(vals, srcs, TOL * atr):
                    names = '+'.join(f'{lv[j][0]} {lv[j][1]}' for j in mem)
                    for m in range(u, min(u + 5, W1 + 1)):
                        if np.isnan(l[m]): continue
                        with np.errstate(invalid='ignore'):
                            if hmax[m] >= hi + 0.10 * atr and pc[m] > hi and l[m] <= hi - TICK: ev.append((m, 1, lo, hi, g, names, u))
                            elif lmin[m] <= lo - 0.10 * atr and pc[m] < lo and h[m] >= lo + TICK: ev.append((m, -1, lo, hi, g, names, u))
            best = {}
            for e in ev:
                if e[0] not in best or e[4] > best[e[0]][4]: best[e[0]] = e
            ev = [best[m] for m in sorted(best)]
            for cell in CELLS:
                trades = []; busy = -1
                for m, side, lo, hi, g, names, u in ev:
                    if len(trades) >= 3: break
                    if m <= busy or (cell[0] == 'A' and g < 3): continue
                    dpoc, dval, dvah, t0, node = DEV[u]; dpoc += sh
                    if cell[1] == 'K1':
                        if m < 15 or np.isnan(c[m - 15]) or (c[m - 15] - dpoc) * side <= 0: continue
                    else:
                        if (dpoc - (PD[0] + sh)) * side <= 0: continue
                    if side == -1 and node_near(node, t0, lo - 0.15 * atr, lo - 0.03 * atr):
                        if var == 'real' and cell == CELLS[0]: filtered += 1
                        continue
                    if side == 1 and node_near(node, t0, hi + 0.03 * atr, hi + 0.15 * atr):
                        if var == 'real' and cell == CELLS[0]: filtered += 1
                        continue
                    if var == 'real' and cell == CELLS[0]: touched += 1
                    px = hi if side == 1 else lo; stop = (lo - SB * atr) if side == 1 else (hi + SB * atr)
                    if (px - stop) * side < MINR * atr: stop = px - side * MINR * atr
                    R = abs(px - stop); t1 = px + side * R
                    if (l[m] <= stop) if side == 1 else (h[m] >= stop):
                        net = -R - COSTS[sym][0] - COSTS[sym][1]
                        trades.append((m, side, g, names, lo, hi, px, stop, t1, m, stop, 'stop', net, net / R)); busy = m; continue
                    run_t = None
                    if cell[2] == 'T2':
                        allv = sorted([x[2] + sh for x in stat] + [dpoc, dval + sh, dvah + sh])
                        far = [x for x in allv if (x - px) * side >= 1.5 * R]
                        run_t = (min(far) if side == 1 else max(far)) if far else None
                    got = False; st_ = stop; ex = why = None; k = m + 1
                    for k in range(m + 1, FLAT + 1):
                        if np.isnan(h[k]): continue
                        if (l[k] <= st_) if side == 1 else (h[k] >= st_): ex, why = st_, ('stop' if not got else 'be stop'); break
                        if cell[2] == 'T1':
                            if (h[k] >= t1) if side == 1 else (l[k] <= t1): ex, why = t1, 'target'; break
                        else:
                            if not got and ((h[k] >= t1) if side == 1 else (l[k] <= t1)): got = True; st_ = px
                            if got and run_t is not None and ((h[k] >= run_t) if side == 1 else (l[k] <= run_t)): ex, why = run_t, 'runner target'; break
                    if ex is None:
                        k = FLAT
                        while k > m and np.isnan(c[k]): k -= 1
                        ex, why = c[k], 'session end'
                    busy = k; cst = COSTS[sym]
                    if cell[2] == 'T2' and got:
                        net = 0.5 * R + 0.5 * (ex - px) * side - cst[0] - (0.5 * cst[1] if why == 'be stop' else 0)
                    else:
                        net = (ex - px) * side - cst[0] - (cst[1] if why in ('stop', 'be stop') else 0)
                    trades.append((m, side, g, names, lo, hi, px, stop, t1, k, ex, why, net, net / R))
                res.setdefault((cell, var), []).append((d, atr, trades))
                if writer and var == 'real':
                    for m, side, g, names, lo, hi, px, stop, t1, k, ex, why, net, Rr in trades:
                        writer.writerow([d, SESS, ''.join(cell), 'LONG' if side == 1 else 'SHORT', 'A' if g >= 3 else 'B', names, f'{lo:.2f}', f'{hi:.2f}',
                                         hhmm(m), f'{px:.2f}', f'{stop:.2f}', f'{t1:.2f}', hhmm(k), f'{ex:.2f}', why, f'{net:.2f}', f'{Rr:.3f}', f'{atr:.1f}'])
    print(f'  {sym} {SESS}: shelf rule skipped {filtered} touches, passed {touched} (cell B/K1/T1, before position limits)', flush=True)
    return res

if __name__ == '__main__':
    out = {}
    for sym in ('ES', 'NQ'):
        f = open(f'/home/theone/Desktop/rithmic_engine/research/programs/out/cammy_vp_trades_{SESS.lower()}_{sym.lower()}.csv', 'w', newline='')
        W = csv.writer(f); W.writerow(['date', 'session', 'cell', 'side', 'grade', 'zone_levels', 'zone_lo', 'zone_hi', 'entry_time', 'entry', 'stop',
                                       'target_1R', 'exit_time', 'exit', 'reason', 'net_pts', 'R', 'atr'])
        res = run(sym, W); f.close(); print(f'##### {sym} {SESS}', flush=True)
        for cell in CELLS:
            rows = res[(cell, 'real')]; T = [x for _, _, tr in rows for x in tr]; R = [x[13] for x in T]
            if len(R) < 3: print(f'  {cell}: n {len(R)}'); out[(sym, cell)] = None; continue
            yrs = len({d // 10000 for d, _, _ in rows}); pf = sum(r for r in R if r > 0) / max(1e-9, -sum(r for r in R if r < 0))
            era = [st.mean([x[13] for d, _, tr in rows if lo <= d <= hi for x in tr] or [float('nan')]) for _, lo, hi in ERAS]
            n26 = [x[13] for d, _, tr in rows if d >= 20190101 for x in tr]
            win = np.mean([r > 0 for r in R]); aw = st.mean([r for r in R if r > 0] or [0]); al = st.mean([r for r in R if r <= 0] or [0])
            line = (f'  {sym} {SESS} {"".join(cell)}: n {len(R)} ({len(R) / yrs:.0f}/yr) win {win:.0%} net R {st.mean(R):+.3f} t {tstat(R):+.2f} PF {pf:.2f} '
                    f'| avg win {aw:+.2f}R loss {al:+.2f}R | {st.mean([x[12] for x in T]):+.2f} pts/trade | eras ' + ' / '.join(f'{e:+.3f}' for e in era))
            p = None
            if sym == 'ES':
                per = lambda v: {d: sum(x[13] for x in tr) for d, _, tr in res[(cell, v)]}
                pr, pu, pdn = per('real'), per('up'), per('dn'); ds = sorted(pr)
                diff = np.array([pr[d] - 0.5 * (pu.get(d, 0) + pdn.get(d, 0)) for d in ds]); obs = diff.mean()
                nulls = np.array([(diff * rng.choice((-1, 1), len(diff))).mean() for _ in range(4000)]); p = float((nulls >= obs).mean())
                fR = [x[13] for v in ('up', 'dn') for _, _, tr in res[(cell, v)] for x in tr]
                line += f'\n      shifted levels net R {st.mean(fR) if fR else float("nan"):+.3f} (n {len(fR)}); real − shifted per session {obs:+.4f} R, p {p:.4f}'
            out[(sym, cell)] = (st.mean(R), tstat(R), pf, len(R) / yrs, era, p, st.mean(n26) if n26 else float('nan'))
            print(line, flush=True)
    print(f'\nVERDICT {SESS} (ES decides; NQ 2019-26 confirms)')
    for cell in CELLS:
        e, q = out.get(('ES', cell)), out.get(('NQ', cell))
        if e is None: print(f'  {"".join(cell)}: too few trades'); continue
        m, t, pf, ny, era, p, _ = e; nq = q[6] if q else float('nan')
        ok = all(x > 0 for x in era) and t >= 3 and pf >= 1.2 and ny >= 20 and p <= 0.00625 and nq > 0
        print(f'  {"".join(cell)}: {"PASS" if ok else "FAIL"} (eras {[round(x, 3) for x in era]}, t {t:.2f}, PF {pf:.2f}, {ny:.0f}/yr, control p {p:.4f}, NQ 2019-26 {nq:+.3f})')
