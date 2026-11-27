#!/usr/bin/env python3
"""allflags_0950_trail.py — research/preregistered/2026-11-10_allflags_0950_trail.md. Read-only research.
Founder: "so we wait for first 20 minutes then trade the direction All flags" → "with trail".
The parent test's all-flags port (allflags_after10.py) with the direction set at 09:50 (and 10:00), five exits incl. 0.5 / 1 R trails,
three caps + a 3-loser day stop, vs a random same-side control and arm F. → out/allflags_0950_trail.txt"""
import os, sys, numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allflags_after10 as A

OUT = A.OUT
PERIODS = A.PERIODS
TIMES = {'09:50': 20, '10:00': 30}            # minutes since 09:30 (direction at the close of bar T-1)
WINDOWS = {'W1': 120, 'W2': 360}             # entries before 11:30 / 15:30
EXITS = ['a_tgt2', 'b_tr0.5', 'c_tr1', 'd_tr0.5@1R', 'e_tgt2+tr']
EX_PARAM = [(2.0, 0.0, 0.0), (0.0, 0.5, 0.0), (0.0, 1.0, 0.0), (0.0, 0.5, 1.0), (2.0, 0.5, 1.0)]   # (tgt × pole, trail R, start R)
CAPS = ['NONE', 'C2T', 'C2W']
SEEDS = 200
PRIMARY = ('D1', '09:50', 1, 'W1', 1, 'C2W')   # gate, time, tf, window, exit index (b), cap


@njit(cache=True)
def sim_trail(o, h, l, c, mm, j0, fill, stop, tgt_k, pole, trail, start_r, same_bar):
    """Long-side (mirrored) exit. Stop checked first, then target; at each bar close best = max(best, high) and, once active,
    stop = max(stop, best − trail·R), applied from the next bar. Flat at the minute-384 close. Returns (exit index, exit price)."""
    n = len(o); R = fill - stop
    tgt = fill + tgt_k * pole if tgt_k > 0 else 1e18
    best = fill; start = j0 if same_bar else j0 + 1
    for k in range(start, n):
        if k == j0:
            if l[k] <= stop:
                return k, stop
            if h[k] >= tgt:
                return k, tgt
        else:
            if l[k] <= stop:
                return k, min(stop, o[k])
            if h[k] >= tgt:
                return k, tgt
        if mm[k] >= 384:
            return k, c[k]
        if h[k] > best:
            best = h[k]
        if trail > 0 and best - fill >= start_r * R:
            ns = best - trail * R
            if ns > stop:
                stop = ns
    return n - 1, c[n - 1]


def direction_at(S, ii, prev_close, atr, nb):
    """allflags_after10.direction, evaluated at the close of bar nb-1 (nb = 20 → 09:49, 30 → 09:59)."""
    o, h, l, c, v = S['o'], S['h'], S['l'], S['c'], S['v']
    op = o[ii[0]]; gap = op - prev_close
    G = int(np.sign(gap)) if abs(gap) >= 0.1 * atr else 0
    first = ii[:nb]
    if len(first) < nb or S['mod'][first[-1]] != 570 + nb - 1:
        return 0, 0, 0
    px = c[first[-1]]; hod = h[first].max(); lod = l[first].min()
    eff = abs(px - op) / max(hod - lod, 1.0)
    D0 = G
    D1 = G if (G and eff >= 0.55 and np.sign(px - op) == G) else 0
    D2 = 0
    if D1:
        g = first[-1]
        if g >= 45:
            seg = c[g - 45:g + 1]
            er = abs(seg[-1] - seg[0]) / max(np.abs(np.diff(seg)).sum(), 1e-9)
            tp = (h[first] + l[first] + c[first]) / 3; vv = v[first]
            vw = (tp * vv).sum() / vv.sum() if vv.sum() > 0 else px
            if er >= 0.3 and np.sign(seg[-1] - seg[0]) == G and np.sign(px - vw) == G and np.sign(px - op) == G:
                D2 = G
    return D0, D1, D2


def build(sym):
    S = A.sessions(sym); pv, cost = A.SPEC[sym]
    out = []; rng_hist = []; prev_close = None
    for ii in S['days']:
        o, h, l, c = S['o'][ii], S['h'][ii], S['l'][ii], S['c'][ii]
        mm = (S['mod'][ii] - 570).astype(np.int64)
        if prev_close is not None and len(rng_hist) >= 14:
            atr = float(np.mean(rng_hist[-14:]))
            rec = dict(day=int(S['dkey'][ii[0]]), atr=atr, dirs={}, flags={})
            for tn, nb in TIMES.items():
                rec['dirs'][tn] = dict(zip(('D0', 'D1', 'D2'), direction_at(S, ii, prev_close, atr, nb)))
            G = rec['dirs']['09:50']['D0']
            if G:
                rec['arr'] = (o, h, l, c, mm); rec['G'] = G
                for side in (G, -G):
                    mo, mh, ml, mc = (o, h, l, c) if side > 0 else (-o, -l, -h, -c)
                    for tf in (1, 3):
                        rb, re, rs, rM, rH = A.detect_all(mo, mh, ml, mc, mm, tf, 0.05 * atr, 360)
                        tr = []
                        for k in range(len(rb)):
                            j = int(rb[k]); et = int(mm[j])
                            if et < 20 or et >= 360:
                                continue
                            fill = max(re[k], mo[j]); stop = rs[k]
                            if fill - stop <= 0:
                                continue
                            xs = []
                            for (tk, trl, st) in EX_PARAM:
                                xj, xp = sim_trail(mo, mh, ml, mc, mm, j, fill, stop, tk, rM[k], trl, st, True)
                                xs.append((int(mm[xj]), xp - fill))
                            tr.append((et, fill - stop, float(rM[k]), xs))
                        tr.sort(key=lambda x: x[0])
                        rec['flags'][(side, tf)] = tr
            out.append(rec)
        rng_hist.append(h.max() - l.min()); prev_close = c[-1]
    return out, pv, cost


def take(trs, T, wend, cap, ex, pv, cost):
    res = []; busy = -1; wins = 0; losses = 0
    for et, risk, pole, xs in trs:
        if et < T or et >= wend or et < busy:
            continue
        if (cap == 'C2W' and wins >= 2) or (cap == 'C2T' and len(res) >= 2) or losses >= 3:
            break
        xt, pts = xs[ex]; net = pts - cost; usd = net * pv
        res.append((usd, net / risk, risk, pole)); busy = xt + 1
        if usd > 0: wins += 1
        else: losses += 1
    return res


def cell(recs, gate, tn, tf, wn, ex, cap, pv, cost, shuffle_seed=None):
    T = TIMES[tn]; wend = WINDOWS[wn]; rows = []; per_day = {}
    rng = np.random.default_rng(shuffle_seed) if shuffle_seed is not None else None
    for rec in recs:
        D = rec['dirs'][tn][gate]
        if not D:
            continue
        side = D if rng is None else D * (1 if rng.random() < 0.5 else -1)
        res = take(rec['flags'].get((side, tf), []), T, wend, cap, ex, pv, cost)
        if res:
            per_day[rec['day']] = (side, res)
            rows += [(rec['day'], u, r) for (u, r, _, _) in res]
    return rows, per_day


def random_ctrl(recs_by_day, per_day, tn, wn, ex, cap, pv, cost, seed):
    rng = np.random.default_rng(seed); T = TIMES[tn]; wend = WINDOWS[wn]; tk, trl, st = EX_PARAM[ex]; rows = []
    for day, (side, res) in per_day.items():
        o, h, l, c, mm = recs_by_day[day]['arr']
        if side < 0:
            o, h, l, c = -o, -l, -h, -c
        cand = np.flatnonzero((mm >= T) & (mm < wend) & (mm < 384))
        if len(cand) == 0:
            continue
        picks = np.sort(rng.choice(cand, size=min(len(res), len(cand)), replace=False))
        busy = -1; wins = 0; losses = 0; nt = 0
        for k, j in enumerate(picks):
            if mm[j] < busy:
                continue
            if (cap == 'C2W' and wins >= 2) or (cap == 'C2T' and nt >= 2) or losses >= 3:
                break
            _, _, risk, pole = res[min(k, len(res) - 1)]
            fill = c[j]
            xj, xp = sim_trail(o, h, l, c, mm, int(j), fill, fill - risk, tk, pole, trl, st, False)
            net = xp - fill - cost; usd = net * pv
            rows.append((day, usd, net / risk)); nt += 1; busy = mm[xj] + 1
            if usd > 0: wins += 1
            else: losses += 1
    return rows


def pstats(rows, recs):
    out = {}
    for k, (lo, hi) in PERIODS.items():
        nd = sum(1 for r in recs if lo <= r['day'] <= hi)
        out[k] = A.stats(A.period(rows, lo, hi), nd)
    out['all'] = A.stats(rows, len(recs))
    return out


def daily(rows):
    return pd.Series([u for _, u, *_ in rows], index=[d for d, *_ in rows]).groupby(level=0).sum() if rows else pd.Series(dtype=float)


def dd_of(s):
    eq = s.sort_index().cumsum(); return float((eq.cummax() - eq).max()) if len(eq) else 0.0


def main():
    L = [__doc__.strip().splitlines()[0], 'per 1 contract, $5 cost; R = entry − initial stop; cells = gate × time × window × chart × exit × cap = 360 per market', '']
    data = {}
    for sym in ('NQ', 'ES'):
        recs, pv, cost = build(sym); data[sym] = (recs, pv, cost)
        print(sym, len(recs), 'sessions built', flush=True)
    recsN, pvN, costN = data['NQ']; recsE, pvE, costE = data['ES']
    byday = {r['day']: r for r in recsN if 'arr' in r}
    results = []
    for gate in ('D0', 'D1', 'D2'):
        for tn in TIMES:
            for wn in WINDOWS:
                for tf in (1, 3):
                    for ex in range(5):
                        for cap in CAPS:
                            rN, pdN = cell(recsN, gate, tn, tf, wn, ex, cap, pvN, costN)
                            rE, _ = cell(recsE, gate, tn, tf, wn, ex, cap, pvE, costE)
                            sN = pstats(rN, recsN); sE = pstats(rE, recsE)
                            p13 = (all(sN[k]['r'] > 0 and sN[k]['yr'] > 0 for k in PERIODS) and sN['2010-19']['t'] >= 3
                                   and sE['all']['yr'] >= 0)
                            results.append(dict(key=(gate, tn, tf, wn, ex, cap), sN=sN, sE=sE, rN=rN, pdN=pdN, p13=p13))
    print('cells done', flush=True)
    hdr = (f'{"gate time tf win exit cap":34s} | ' + ' | '.join(f'{k}: {"n/yr":>4s} {"win":>4s} {"R/tr":>6s} {"$/tr":>7s} {"$/yr":>7s} {"t":>5s}'
                                                                   for k in PERIODS) + f' | ES {"R/tr":>6s} {"$/yr":>7s}')
    def line(z):
        g, tn, tf, wn, ex, cap = z['key']
        s = f'{g} {tn} {tf}m {wn} {EXITS[ex]:10s} {cap:4s}'
        s = f'{s:34s} | ' + ' | '.join(f'{k}: {z["sN"][k]["ny"]:4.0f} {z["sN"][k]["win"]:3.0f}% {z["sN"][k]["r"]:+6.3f} {z["sN"][k]["usd"]:+7.1f} '
                                         f'{z["sN"][k]["yr"]:+7.0f} {z["sN"][k]["t"]:+5.2f}' for k in PERIODS)
        return s + f' | ES {z["sE"]["all"]["r"]:+6.3f} {z["sE"]["all"]["yr"]:+7.0f}' + ('  ← rules 1-3' if z['p13'] else '')
    # main table: the founder's ask (1m, W1, D1 / D0, both times, every exit, cap C2W) then everything clearing 1-3
    L.append('== Founder cells: 1m chart, entries to 11:30, cap "stop after 2 winners" (+3-loser stop), every gate × time × exit (NQ periods, ES all)')
    L.append(hdr)
    for z in results:
        g, tn, tf, wn, ex, cap = z['key']
        if tf == 1 and wn == 'W1' and cap == 'C2W':
            L.append(line(z))
    L.append('')
    L.append('== Exit summary — mean R/trade over all 72 cells per exit (gate × time × window × chart × cap), NQ periods')
    for ex in range(5):
        zz = [z for z in results if z['key'][4] == ex]
        L.append(f'  {EXITS[ex]:10s} ' + ' | '.join(f'{k}: {np.mean([z["sN"][k]["r"] for z in zz]):+6.3f}R {np.mean([z["sN"][k]["yr"] for z in zz]):+7.0f}$/yr' for k in PERIODS)
                 + f' | ES {np.mean([z["sE"]["all"]["r"] for z in zz]):+6.3f}R')
    L.append('== Time summary — mean R/trade over all 180 cells per direction time')
    for tn in TIMES:
        zz = [z for z in results if z['key'][1] == tn]
        L.append(f'  {tn}      ' + ' | '.join(f'{k}: {np.mean([z["sN"][k]["r"] for z in zz]):+6.3f}R {np.mean([z["sN"][k]["yr"] for z in zz]):+7.0f}$/yr' for k in PERIODS)
                 + f' | ES {np.mean([z["sE"]["all"]["r"] for z in zz]):+6.3f}R')
    L.append('')
    cand = [z for z in results if z['p13']]
    prim = [z for z in results if z['key'] == PRIMARY][0]
    L.append(f'== Cells clearing PASS rules 1-3 (NQ R and $/yr > 0 in all three periods, t ≥ 3 in 2010-19, ES ≥ 0): {len(cand)} of {len(results)}')
    L.append(hdr)
    for z in cand:
        L.append(line(z))
    L.append('')
    # random control for primary + candidates
    armN = A.armf('NQ', pvN, costN) or []
    dA = daily(armN)
    L.append(f'== Random same-side control ({SEEDS} runs: same days, count, exit, risk, pole, caps; entries at random 1m closes) + arm F combined book')
    for z in [prim] + [c for c in cand if c is not prim]:
        g, tn, tf, wn, ex, cap = z['key']
        ctrl = [random_ctrl(byday, z['pdN'], tn, wn, ex, cap, pvN, costN, 7000 + s) for s in range(SEEDS)]
        tag = f'{g} {tn} {tf}m {wn} {EXITS[ex]} {cap}' + ('  [PRIMARY]' if z is prim else '')
        L.append(f'  {tag}')
        beat_all = True
        for k, (lo, hi) in PERIODS.items():
            fl = z['sN'][k]['usd']
            arr = np.array([np.mean([u for d, u, _ in A.period(cr, lo, hi)]) if A.period(cr, lo, hi) else 0.0 for cr in ctrl])
            share = 100 * (fl > arr).mean(); beat_all &= share >= 90
            L.append(f'    {k}: flags {fl:+7.1f} $/tr vs random median {np.median(arr):+7.1f} (90th {np.percentile(arr, 90):+7.1f}) → flags beat {share:3.0f}% of runs')
        dC = daily(z['rN'])
        comb_ok = True
        for k, (lo, hi) in PERIODS.items():
            a = dA[(dA.index >= lo) & (dA.index <= hi)]; c_ = dC[(dC.index >= lo) & (dC.index <= hi)]
            nd = sum(1 for r in recsN if lo <= r['day'] <= hi) / 252
            both = a.add(c_, fill_value=0)
            add = c_.sum() / nd; ddA = dd_of(a); ddB = dd_of(both)
            ok = add > 0 and ddB <= 1.25 * ddA; comb_ok &= ok
            L.append(f'    {k}: arm F {a.sum() / nd:+8.0f}$/yr DD {ddA:7.0f} | + this {add:+7.0f}$/yr → DD {ddB:7.0f} ({ddB / ddA if ddA else 0:4.2f}×) {"ok" if ok else "FAIL"}')
        L.append(f'    rule 4 (beats random ≥ 90 % in every period): {"PASS" if beat_all else "FAIL"} · rule 5 (adds to arm F): {"PASS" if comb_ok else "FAIL"} · rules 1-3: {"PASS" if z["p13"] else "FAIL"}')
    L.append('')
    # look-ahead: shuffled direction on the primary
    g, tn, tf, wn, ex, cap = PRIMARY
    sh = [pstats(cell(recsN, g, tn, tf, wn, ex, cap, pvN, costN, shuffle_seed=s)[0], recsN) for s in range(20)]
    L.append('== Look-ahead control: primary cell with the side drawn at random per day (20 runs), mean R/trade: '
             + ' | '.join(f'{k} {np.mean([s[k]["r"] for s in sh]):+6.3f}' for k in PERIODS)
             + f'   (primary: ' + ' | '.join(f'{k} {prim["sN"][k]["r"]:+6.3f}' for k in PERIODS) + ')')
    opp = [z for z in results if z['key'][:4] == PRIMARY[:4]]
    L.append(f'Variants tried: {len(results)} per market ({len(results) * 2} cells incl. ES); by chance ~5 % would clear a t ≥ 2 bar.')
    open(f'{OUT}/allflags_0950_trail.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
