#!/usr/bin/env python3
"""cammy_grid.py — research/preregistered/2026-11-08_cammy_grid.md. Read-only.
576-cell grid over the Cammy volume-profile method (tolerance, grade, context, shelf rule, stop, target) with a 5-year rolling
walk-forward choice per year from 2016 and a random-direction control. Env SESS=NY|LONDON|ASIA, SYM=ES|NQ."""
import csv, datetime as dt, itertools, math, os, statistics as st, sys
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
import cammy_vp as C
TICK = 0.25; rng = np.random.default_rng(20261108)
SESS, SYM = C.SESS, os.environ.get('SYM', 'ES')
LEN, W0, W1, FLAT = C.LEN, C.W0, C.W1, C.FLAT
COST = C.COSTS[SYM]
TOLS, GRADES, CTXS, SHELF, SBS, TGTS = (0.02, 0.03, 0.05), (2, 3), ('none', 'K1', 'K2'), (True, False), (0.03, 0.05, 0.10, 0.20), ('1R', '1.5R', '2R', 'T2')
INF = 10 ** 9

def first(mask):
    return int(np.argmax(mask)) if mask.any() else INF

def outcome(h, l, c, m, side, px, stop, tk, lv):
    """→ (net pts, R multiple, exit minute)."""
    R = abs(px - stop)
    with np.errstate(invalid='ignore'):
        if (l[m] <= stop) if side == 1 else (h[m] >= stop): return (-R - COST[0] - COST[1], (-R - COST[0] - COST[1]) / R, m)
        hs, ls = h[m + 1:FLAT + 1], l[m + 1:FLAT + 1]
        stp = (ls <= stop) if side == 1 else (hs >= stop); i_s = first(stp)
        def end():
            k = FLAT
            while k > m and np.isnan(c[k]): k -= 1
            return c[k], k
        if tk != 'T2':
            t = px + side * float(tk[:-1]) * R; i_t = first((hs >= t) if side == 1 else (ls <= t))
            if i_s <= i_t and i_s < INF: net = -R - COST[0] - COST[1]; return (net, net / R, m + 1 + i_s)
            if i_t < INF: net = float(tk[:-1]) * R - COST[0]; return (net, net / R, m + 1 + i_t)
            ex, k = end(); net = (ex - px) * side - COST[0]; return (net, net / R, k)
        t1 = px + side * R; i1 = first((hs >= t1) if side == 1 else (ls <= t1))
        if i_s <= i1:
            if i_s < INF: net = -R - COST[0] - COST[1]; return (net, net / R, m + 1 + i_s)
            ex, k = end(); net = (ex - px) * side - COST[0]; return (net, net / R, k)
        far = [x for x in lv if (x - px) * side >= 1.5 * R]; rt = (min(far) if side == 1 else max(far)) if far else None
        be = (ls <= px) if side == 1 else (hs >= px); be[:i1 + 1] = False; i_be = first(be)
        i_r = first(((hs >= rt) if side == 1 else (ls <= rt))[i1:]) + i1 if rt is not None else INF
        if i_r < i_be and i_r < INF: net = 0.5 * R + 0.5 * (rt - px) * side - COST[0]; return (net, net / R, m + 1 + i_r)
        if i_be < INF: net = 0.5 * R - COST[0] - 0.5 * COST[1]; return (net, net / R, m + 1 + i_be)
        ex, k = end(); net = 0.5 * R + 0.5 * (ex - px) * side - COST[0]; return (net, net / R, k)

def build():
    D = G.load(SYM); ATR = G.atr_series(D)
    full = sorted(d for (d, s) in D if s == 'RTH' and D[(d, 'RTH')]['n_real'] >= 350 and not np.isnan(D[(d, 'RTH')]['o'][0]))
    weeks = {}
    for d in sorted({d for d, s in D}): weeks.setdefault(dt.date(d // 10000, d // 100 % 100, d % 100).isocalendar()[:2], []).append(d)
    PWC, PDC = {}, {}; days = []; ev = {t: [] for t in TOLS}
    for d in sorted(ATR):
        if d < int(os.environ.get('FROM', '20100701')): continue
        i = np.searchsorted(full, d)
        if i < 1: continue
        a = C.session_array(D, d)
        if a is None: continue
        atr = ATR[d]; p = full[i - 1]
        if p not in PDC: PDC[p] = C.profile(D[(p, 'RTH')]['h'], D[(p, 'RTH')]['l'], D[(p, 'RTH')]['v'])
        pk = (dt.date(d // 10000, d // 100 % 100, d % 100) - dt.timedelta(days=7)).isocalendar()[:2]
        if pk not in PWC:
            parts = [D[(x, s)] for x in weeks.get(pk, []) for s in ('ASIA', 'LONDON', 'RTH') if (x, s) in D]
            PWC[pk] = C.profile(*(np.concatenate([q[k] for q in parts]) for k in 'hlv')) if parts else None
        PD, PW = PDC[p], PWC[pk]
        if PD is None or PW is None: continue
        stat = [('PW', PW[0]), ('PW', PW[1]), ('PW', PW[2]), ('PD', PD[0]), ('PD', PD[1]), ('PD', PD[2])]
        if SESS == 'NY':
            parts = [D[(d, s)] for s in ('ASIA', 'LONDON') if (d, s) in D]
            ON = C.profile(*(np.concatenate([q[k] for q in parts]) for k in 'hlv')) if parts else None
            if ON is None: continue
            stat += [('ON', ON[0]), ('ON', ON[1]), ('ON', ON[2])]
        DEV = C.dev_updates(a, atr)
        h, l, c = a['h'][:FLAT + 1].copy(), a['l'][:FLAT + 1].copy(), a['c'][:FLAT + 1].copy()
        hp = np.concatenate([np.full(15, np.nan), a['h']]); lp = np.concatenate([np.full(15, np.nan), a['l']])
        with np.errstate(invalid='ignore'):
            hmax = np.nanmax(swv(hp, 15)[:LEN], axis=1); lmin = np.nanmin(swv(lp, 15)[:LEN], axis=1)
        pc = np.concatenate([[np.nan], a['c'][:-1]])
        di = len(days); days.append((d, atr, h, l, c))
        for u, (dpoc, dval, dvah, t0, node) in DEV.items():
            vals = [x[1] for x in stat] + [dpoc, dval, dvah]; srcs = [x[0] for x in stat] + ['DEV'] * 3; lv = sorted(vals)
            c15 = None
            for tol in TOLS:
                best = {}
                for lo, hi, g, mem in C.zones(vals, srcs, tol * atr):
                    for m in range(u, min(u + 5, W1 + 1)):
                        if np.isnan(l[m]): continue
                        with np.errstate(invalid='ignore'):
                            if hmax[m] >= hi + 0.10 * atr and pc[m] > hi and l[m] <= hi - TICK: side = 1
                            elif lmin[m] <= lo - 0.10 * atr and pc[m] < lo and h[m] >= lo + TICK: side = -1
                            else: continue
                        if m in best and best[m][3] >= g: continue
                        shelf = C.node_near(node, t0, lo - 0.15 * atr, lo - 0.03 * atr) if side == -1 else C.node_near(node, t0, hi + 0.03 * atr, hi + 0.15 * atr)
                        c15 = c[m - 15] if m >= 15 else np.nan
                        k1 = (not np.isnan(c15)) and (c15 - dpoc) * side > 0; k2 = (dpoc - PD[0]) * side > 0
                        best[m] = (di, m, side, g, lo, hi, shelf, k1, k2, lv)
                ev[tol] += [best[m] for m in sorted(best)]
    return days, ev

def main():
    days, ev = build()
    years = [d // 10000 for d, *_ in days]; print(f'{SYM} {SESS}: {len(days)} sessions, events ' + ', '.join(f'tol {t}: {len(ev[t])}' for t in TOLS), flush=True)
    cells = {}   # cell -> list of (year, R, net, event, sb, tk)
    for tol in TOLS:
        E = ev[tol]
        OUT = {}
        for sb in SBS:
            for tk in TGTS:
                arr = []
                for (di, m, side, g, lo, hi, shelf, k1, k2, lv) in E:
                    d, atr, h, l, c = days[di]; px = hi if side == 1 else lo
                    stop = (lo - sb * atr) if side == 1 else (hi + sb * atr)
                    if (px - stop) * side < 0.03 * atr: stop = px - side * 0.03 * atr
                    arr.append(outcome(h, l, c, m, side, px, stop, tk, lv))
                OUT[(sb, tk)] = arr
        for g_, ctx, sh in itertools.product(GRADES, CTXS, SHELF):
            keep = [j for j, e in enumerate(E) if e[3] >= g_ and (ctx == 'none' or (ctx == 'K1' and e[7]) or (ctx == 'K2' and e[8])) and (not sh or not e[6])]
            for sb, tk in itertools.product(SBS, TGTS):
                o = OUT[(sb, tk)]; tr = []; cur = None; busy = -1; cnt = 0
                for j in keep:
                    di, m = E[j][0], E[j][1]
                    if di != cur: cur, busy, cnt = di, -1, 0
                    if cnt >= 3 or m <= busy: continue
                    net, R, ex = o[j]; busy = ex; cnt += 1
                    tr.append((years[di], R, net, j, tol, sb, tk))
                cells[(tol, g_, ctx, sh, sb, tk)] = tr
    # in-sample map
    def mean_in(tr, y0, y1):
        v = [t[1] for t in tr if y0 <= t[0] <= y1]; return (st.mean(v) if v else float('nan'), len(v))
    ins = {k: mean_in(tr, 2010, 2018) for k, tr in cells.items()}
    pos = [k for k, (m_, n) in ins.items() if n >= 40 and m_ > 0]
    print(f'  in-sample 2010-18: {len(pos)} of {len(cells)} cells > 0 (n ≥ 40)')
    top = sorted([k for k in ins if ins[k][1] >= 40], key=lambda k: -ins[k][0])[:10]
    for k in top:
        o_ = mean_in(cells[k], 2019, 2026)
        print(f'    {k}: 2010-18 {ins[k][0]:+.3f} R (n {ins[k][1]}) → 2019-26 {o_[0]:+.3f} R (n {o_[1]})')
    names = ('tol', 'grade', 'context', 'shelf', 'stop', 'target')
    for pi, vals in enumerate((TOLS, GRADES, CTXS, SHELF, SBS, TGTS)):
        line = f'  by {names[pi]}: '
        for v in vals:
            ms = [st.mean([t[1] for t in tr]) for k, tr in cells.items() if k[pi] == v and len(tr) >= 40]
            line += f'{v} {st.mean(ms):+.3f}  '
        print(line + '(mean net R over cells, 2010-26)')
    # walk-forward
    wf = []; picks = []
    for Y in range(2016, 2027):
        best, bk = None, None
        for k, tr in cells.items():
            v = [t[1] for t in tr if Y - 5 <= t[0] <= Y - 1]
            if len(v) >= 40 and (best is None or st.mean(v) > best): best, bk = st.mean(v), k
        if bk is None or best <= 0: picks.append((Y, None, best)); continue
        picks.append((Y, bk, best)); wf += [t + (bk,) for t in cells[bk] if t[0] == Y]
    for Y, k, b in picks: print(f'    {Y}: ' + ('stand aside' if k is None else f'{k} (prior 5y {b:+.3f} R)'))
    if len(wf) < 3: print('  walk-forward: too few trades'); return
    R = [t[1] for t in wf]; pf = sum(r for r in R if r > 0) / max(1e-9, -sum(r for r in R if r < 0))
    t_ = st.mean(R) / (st.stdev(R) / math.sqrt(len(R)))
    per = [st.mean([t[1] for t in wf if a <= t[0] <= b] or [float('nan')]) for a, b in ((2016, 2020), (2021, 2024), (2025, 2026))]
    # random-direction control: same entries, direction flipped at random, stop/target mirrored
    flip = []
    for (y, Rr, net, j, tol, sb, tk, bk) in wf:
        di, m, side, g, lo, hi, shelf, k1, k2, lv = ev[tol][j]; d, atr, h, l, c = days[di]
        px = hi if side == 1 else lo; stop = (lo - sb * atr) if side == 1 else (hi + sb * atr)
        if (px - stop) * side < 0.03 * atr: stop = px - side * 0.03 * atr
        Rd = abs(px - stop); flip.append(outcome(h, l, c, m, -side, px, px + side * Rd, tk, lv)[1])
    R = np.array(R); flip = np.array(flip); obs = R.mean()
    draws = [np.where(rng.random(len(R)) < 0.5, R, flip).mean() for _ in range(200)]
    ctl = float((np.array(draws) < obs).mean())
    win = float((R > 0).mean()); nyr = len(R) / 11
    print(f'  WALK-FORWARD 2016-26: n {len(R)} ({nyr:.0f}/yr) win {win:.0%} net R {obs:+.3f} t {t_:+.2f} PF {pf:.2f} | periods 2016-20 {per[0]:+.3f} '
          f'/ 2021-24 {per[1]:+.3f} / 2025-26 {per[2]:+.3f} | random-direction control {ctl:.0%} | {st.mean([t[2] for t in wf]):+.2f} pts/trade')
    ok = t_ >= 3 and pf >= 1.2 and all(x > 0 for x in per) and nyr >= 20 and ctl >= 0.95
    print(f'  VERDICT {SYM} {SESS}: {"PASS" if ok else "FAIL"}')
    with open(f'/home/theone/Desktop/rithmic_engine/research/programs/out/cammy_grid_wf_{SESS.lower()}_{SYM.lower()}.csv', 'w', newline='') as f:
        W = csv.writer(f); W.writerow(['date', 'session', 'cell', 'side', 'grade', 'zone_lo', 'zone_hi', 'entry_minute', 'net_pts', 'R'])
        for (y, Rr, net, j, tol, sb, tk, bk) in wf:
            di, m, side, g, lo, hi, *_ = ev[tol][j]
            W.writerow([days[di][0], SESS, '/'.join(map(str, bk)), 'LONG' if side == 1 else 'SHORT', g, f'{lo:.2f}', f'{hi:.2f}', C.hhmm(m), f'{net:.2f}', f'{Rr:.3f}'])

if __name__ == '__main__':
    main()
