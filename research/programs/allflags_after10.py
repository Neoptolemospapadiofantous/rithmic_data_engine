#!/usr/bin/env python3
"""allflags_after10.py — research/preregistered/2026-11-10_allflags_after10.md. Read-only research.
Founder: "so the gap and direction is set after 10:00 — what about the All flags strategy, possibly 2 winners".
The /flags "all flags" recall tier (bot frontend/src/lib/flags.ts detectAll, ported line by line) traded on the 10:00 direction
side (gap / path / momentum gates from 2026-10-18_path_direction_map.md), 2× pole target, daily caps, vs a random-entry control
and vs arm F (out/flags_abkcfg_trades.csv). → out/allflags_after10.txt"""
import os, sys, numpy as np, pandas as pd
from numba import njit

ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out'
TICK = 0.25
SPEC = {'NQ': (20.0, 0.25), 'ES': (50.0, 0.10)}   # $/pt, cost pts ($5 per contract)
PERIODS = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
WINDOWS = {'W1 10:00-11:30': 120, 'W2 10:00-15:30': 360}   # window end in minutes since 09:30
CAPS = ['C2W', 'C1W', 'C2T', 'NONE']
SEEDS = 200


def load(sym):
    df = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'],
                     dtype={'t': np.int64, 'o': np.float64, 'h': np.float64, 'l': np.float64, 'c': np.float64, 'v': np.float64, 'bv': np.float64})
    t = df.t.values; mod = (t % 86400) // 60
    day = pd.to_datetime(t // 86400, unit='D')
    dkey = (day.year * 10000 + day.month * 100 + day.day).values
    return t, mod, dkey, df.o.values, df.h.values, df.l.values, df.c.values, df.v.values


def sessions(sym):
    t, mod, dkey, o, h, l, c, v = load(sym)
    rth = (mod >= 570) & (mod < 960)
    idx = np.flatnonzero(rth)
    dk = dkey[idx]
    bounds = np.flatnonzero(np.diff(dk)) + 1
    starts = np.r_[0, bounds]; ends = np.r_[bounds, len(idx)]
    days = []
    for s, e in zip(starts, ends):
        ii = idx[s:e]
        if len(ii) < 200 or mod[ii[0]] != 570:
            continue
        days.append(ii)
    return dict(t=t, mod=mod, dkey=dkey, o=o, h=h, l=l, c=c, v=v, days=days)


@njit(cache=True)
def detect_all(o, h, l, c, mm, tf, minpole, wend):
    """detectAll on the (already mirrored if short) RTH 1m bars of one session. mm = minute since 09:30 of each 1m bar.
    Returns per triggered flag: break 1m index, entry (top + 1 tick), stop (flagLow − 1 tick), pole M, H (original top)."""
    n1 = len(o)
    # chart bars aligned to 09:30
    nb_ = mm[n1 - 1] // tf + 1
    co = np.full(nb_, np.nan); ch = np.full(nb_, -1e18); cl = np.full(nb_, 1e18); cc = np.full(nb_, np.nan); cs = np.zeros(nb_, np.int64)
    have = np.zeros(nb_, np.bool_)
    for j in range(n1):
        k = mm[j] // tf
        if not have[k]:
            co[k] = o[j]; have[k] = True
        ch[k] = max(ch[k], h[j]); cl[k] = min(cl[k], l[j]); cc[k] = c[j]
    # compact (skip empty chart bars)
    m = 0
    for k in range(nb_):
        if have[k]:
            m += 1
    bo = np.empty(m); bh = np.empty(m); bl = np.empty(m); bc = np.empty(m); bs = np.empty(m, np.int64)
    m = 0
    for k in range(nb_):
        if have[k]:
            bo[m] = co[k]; bh[m] = ch[k]; bl[m] = cl[k]; bc[m] = cc[k]; bs[m] = k * tf; m += 1
    # flag store
    MAXF = 2000
    f_pole = np.empty(MAXF, np.int64); f_status = np.empty(MAXF, np.int64)   # 0 forming 1 triggered 2 failed 3 expired
    f_end = np.empty(MAXF, np.int64); f_entryT = np.empty(MAXF, np.int64)
    f_bj = np.empty(MAXF, np.int64); f_entry = np.empty(MAXF); f_stop = np.empty(MAXF); f_M = np.empty(MAXF); f_H = np.empty(MAXF)
    nf = 0
    seen = np.zeros(m, np.bool_)
    sr = 0.0
    for q in range(m):
        sr += bh[q] - bl[q]
        if q < 4:
            continue
        minute = bs[q] + tf
        if minute < 10 or minute >= wend:
            continue
        ar = sr / (q + 1)
        for F in range(1, 13):
            hh = q - F
            if hh < 2:
                break
            if seen[hh]:
                continue
            H = bh[hh]
            L = 1e18; li = -1
            for r in range(max(0, hh - 30), hh - 1):
                if bl[r] < L:
                    L = bl[r]; li = r
            if li < 0:
                continue
            ok = True
            for r in range(li, hh):
                if bh[r] > H:
                    ok = False
            if not ok:
                continue
            M = H - L
            if M < 1.5 * ar or M < minpole:
                continue
            tol = 0.1 * M; fl = 1e18; fh = -1e18; dead = False
            for r in range(hh + 1, q + 1):
                fl = min(fl, bl[r]); fh = max(fh, bh[r])
                if bh[r] > H + tol or bc[r] < H - 0.6 * M:
                    dead = True
            if dead:
                continue
            pull = (H - fl) / M
            if pull < 0.02 or pull > 0.70 or fh - fl > 0.8 * M:
                continue
            blk = False
            for g in range(nf):
                if f_pole[g] == li and f_end[g] >= bs[q] and f_status[g] == 0:
                    blk = True
                if f_pole[g] == li and f_entryT[g] >= 0 and f_entryT[g] > bs[q]:
                    blk = True
            if blk:
                continue
            seen[hh] = True
            top = max(H, fh); qEnd = bs[q] + tf; flagLow = fl
            st = 0; endT = bs[q]; entT = -1; bj = -1; ent = 0.0; stp = 0.0; nbars = 0
            for j in range(n1):
                if mm[j] < qEnd:
                    continue
                if h[j] > top:
                    st = 1; ent = top + 0.25; entT = mm[j]; bj = j; stp = flagLow - 0.25; endT = mm[j]
                    break
                flagLow = min(flagLow, l[j])
                if mm[j] % tf == tf - 1:
                    nbars += 1; endT = mm[j]
                    if c[j] < H - 0.5 * M:
                        st = 2
                        break
                    if nbars + F >= 12:
                        st = 3
                        break
            if nf < MAXF:
                f_pole[nf] = li; f_status[nf] = st; f_end[nf] = endT; f_entryT[nf] = entT; f_bj[nf] = bj
                f_entry[nf] = ent; f_stop[nf] = stp; f_M[nf] = M; f_H[nf] = H; nf += 1
            break
    k = 0
    for g in range(nf):
        if f_status[g] == 1:
            k += 1
    rb = np.empty(k, np.int64); re = np.empty(k); rs = np.empty(k); rM = np.empty(k); rH = np.empty(k)
    k = 0
    for g in range(nf):
        if f_status[g] == 1:
            rb[k] = f_bj[g]; re[k] = f_entry[g]; rs[k] = f_stop[g]; rM[k] = f_M[g]; rH[k] = f_H[g]; k += 1
    return rb, re, rs, rM, rH


@njit(cache=True)
def sim_exit(o, h, l, c, mm, j0, fill, stop, tgt, same_bar):
    """Long-side (mirrored) exit from bar j0. same_bar: entry inside bar j0 (stop order) → check bar j0 too (stop first).
    Returns (exit 1m index, exit price). Flat at the 15:54 bar close (minute 384) or the last bar."""
    n = len(o)
    start = j0 if same_bar else j0 + 1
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
    return n - 1, c[n - 1]


def direction(S, ii, gi_prev_close, atr):
    """D0 / D1 / D2 side (+1/−1/0) at the 09:59 close. ii = the session's RTH global indices."""
    o, h, l, c, v = S['o'], S['h'], S['l'], S['c'], S['v']
    op = o[ii[0]]; gap = op - gi_prev_close
    G = int(np.sign(gap)) if abs(gap) >= 0.1 * atr else 0
    first = ii[:30]
    if len(first) < 30 or S['mod'][first[-1]] != 599:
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
            ms = np.sign(seg[-1] - seg[0])
            if er >= 0.3 and ms == G and np.sign(px - vw) == G and np.sign(px - op) == G:
                D2 = G
    return D0, D1, D2


def build(sym):
    S = sessions(sym)
    pv, cost = SPEC[sym]
    days = S['days']
    rng_hist = []; out = []
    prev_close = None
    for ii in days:
        o, h, l, c = S['o'][ii], S['h'][ii], S['l'][ii], S['c'][ii]
        mm = (S['mod'][ii] - 570).astype(np.int64)
        dk = int(S['dkey'][ii[0]])
        rec = None
        if prev_close is not None and len(rng_hist) >= 14:
            atr = float(np.mean(rng_hist[-14:]))
            D0, D1, D2 = direction(S, ii, prev_close, atr)
            rec = dict(day=dk, atr=atr, D0=D0, D1=D1, D2=D2, flags={})
            if D0:
                for side in (D0, -D0):
                    if side > 0:
                        mo, mh, ml, mc = o, h, l, c
                    else:
                        mo, mh, ml, mc = -o, -l, -h, -c
                    for tf in (1, 3):
                        rb, re, rs, rM, rH = detect_all(mo, mh, ml, mc, mm, tf, 0.05 * atr, 360)
                        tr = []
                        for k in range(len(rb)):
                            j = int(rb[k]); et = int(mm[j])
                            if et < 30 or et >= 360:
                                continue
                            assert et >= 30
                            fill = max(re[k], mo[j]); stop = rs[k]
                            if fill - stop <= 0:
                                continue
                            tgt = fill + 2.0 * rM[k]
                            xj, xp = sim_exit(mo, mh, ml, mc, mm, j, fill, stop, tgt, True)
                            pts = xp - fill
                            tr.append((et, int(mm[xj]), fill, stop, tgt, pts, fill - stop, j))
                        rec['flags'][(side, tf)] = tr
                rec['arr'] = (o, h, l, c, mm)
        out.append(rec)
        rng_hist.append(h.max() - l.min()); prev_close = c[-1]
    return [r for r in out if r is not None], pv, cost


def take(trades, wend, cap, pv, cost):
    """One position at a time, window end, caps, daily −3R stop. trades = list of (et, xt, fill, stop, tgt, pts, risk, j)."""
    res = []; busy = -1; wins = 0; dayR = 0.0
    for tr in sorted(trades):
        et, xt, fill, stop, tgt, pts, risk, j = tr
        if et >= wend or et < busy:
            continue
        if cap == 'C2W' and wins >= 2: break
        if cap == 'C1W' and wins >= 1: break
        if cap == 'C2T' and len(res) >= 2: break
        if dayR <= -3: break
        net = pts - cost; usd = net * pv; r = net / risk
        res.append((usd, r, et, risk, tgt - fill))
        busy = xt + 1
        if usd > 0: wins += 1
        dayR += r
    return res


def stats(rows, ndays):
    """rows = list of (day, usd, r). ndays = sessions in the period."""
    if not rows:
        return dict(n=0, ny=0, win=0, r=0, usd=0, yr=0, pf=0, t=0, dd=0)
    u = np.array([x[1] for x in rows]); r = np.array([x[2] for x in rows]); yrs = ndays / 252
    daily = pd.Series(u, index=[x[0] for x in rows]).groupby(level=0).sum()
    eq = daily.cumsum(); dd = float((eq.cummax() - eq).max())
    g = u[u > 0].sum(); b = -u[u < 0].sum()
    t = u.mean() / (u.std(ddof=1) / np.sqrt(len(u))) if len(u) > 1 and u.std() > 0 else 0
    return dict(n=len(u), ny=len(u) / yrs, win=100 * (u > 0).mean(), r=r.mean(), usd=u.mean(), yr=u.sum() / yrs, pf=g / b if b else np.inf, t=t, dd=dd)


def run_variant(recs, dkey, tf, wend, cap, pv, cost, side_mult=1):
    rows = []; per_day = {}
    for rec in recs:
        D = rec[dkey]
        if not D:
            continue
        tr = rec['flags'].get((D * side_mult, tf), [])
        res = take(tr, wend, cap, pv, cost)
        per_day[rec['day']] = res
        rows += [(rec['day'], u, r) for (u, r, *_rest) in res]
    return rows, per_day


def random_control(recs, dkey, tf, wend, cap, pv, cost, per_day, seed):
    rng = np.random.default_rng(seed); rows = []
    for rec in recs:
        res = per_day.get(rec['day'])
        if not res:
            continue
        D = rec[dkey]; o, h, l, c, mm = rec['arr']
        if D < 0:
            o, h, l, c = -o, -l, -h, -c
        cand = np.flatnonzero((mm >= 30) & (mm < wend) & (mm < 384))
        if len(cand) == 0:
            continue
        picks = np.sort(rng.choice(cand, size=min(len(res), len(cand)), replace=False))
        busy = -1; wins = 0; dayR = 0.0; nt = 0
        for k, j in enumerate(picks):
            if mm[j] < busy:
                continue
            if cap == 'C2W' and wins >= 2: break
            if cap == 'C1W' and wins >= 1: break
            if cap == 'C2T' and nt >= 2: break
            if dayR <= -3: break
            _, _, _, risk, tdist = res[min(k, len(res) - 1)]
            fill = c[j]; stop = fill - risk; tgt = fill + tdist
            xj, xp = sim_exit(o, h, l, c, mm, int(j), fill, stop, tgt, False)
            net = xp - fill - cost; usd = net * pv; r = net / risk
            rows.append((rec['day'], usd, r)); nt += 1
            busy = mm[xj] + 1
            if usd > 0: wins += 1
            dayR += r
    return rows


def armf(sym, pv, cost):
    f = f'{OUT}/flags_abkcfg_trades.csv' if sym == 'NQ' else f'{OUT}/flags_abkcfg_trades_ES.csv'
    if not os.path.exists(f):
        return None
    a = pd.read_csv(f, header=None)
    rows = [(int(d), float(p) * pv - 5.0, np.nan) for d, p in zip(a[0], a[9])]
    return rows


def period(rows, lo, hi):
    return [x for x in rows if lo <= x[0] <= hi]


def fmt(s):
    return (f'{s["n"]:5d} {s["ny"]:5.0f}/yr win {s["win"]:4.1f}% {s["r"]:+6.3f}R {s["usd"]:+8.1f}$/tr {s["yr"]:+9.0f}$/yr '
            f'PF {s["pf"]:4.2f} t {s["t"]:+5.2f} DD {s["dd"]:7.0f}')


def main():
    L = [__doc__.strip().splitlines()[0], '']
    summary = {}
    for sym in ('NQ', 'ES'):
        print('building', sym, file=sys.stderr)
        recs, pv, cost = build(sym)
        ndays = {k: sum(1 for r in recs if lo <= r['day'] <= hi) for k, (lo, hi) in PERIODS.items()}
        ndays['2010-26'] = len(recs)
        for dk in ('D0', 'D1', 'D2'):
            nd = sum(1 for r in recs if r[dk])
            L.append(f'{sym} {dk}: {nd} direction days of {len(recs)}')
        L.append('')
        L.append(f'== {sym} — all-flags cells (D × chart × window × cap), per 1 contract, $5 cost; per period')
        for dk in ('D1', 'D2', 'D0'):
            for tf in (1, 3):
                for wn, we in WINDOWS.items():
                    for cap in CAPS:
                        rows, per_day = run_variant(recs, dk, tf, we, cap, pv, cost)
                        tag = f'{dk} {tf}m {wn[:2]} {cap}'
                        if sym == 'NQ':
                            ps = ' | '.join(f'{k} {fmt(stats(period(rows, lo, hi), ndays[k]))}' for k, (lo, hi) in PERIODS.items())
                        else:
                            ps = f'2010-26 {fmt(stats(rows, ndays["2010-26"]))}'
                        L.append(f'{tag:24s} {ps}')
                        summary[(sym, tag)] = (rows, per_day)
            L.append('')
        # primary
        prim = 'D1 1m W1 C2W'
        rows, per_day = summary[(sym, prim)]
        L.append(f'== {sym} PRIMARY {prim}')
        per = PERIODS if sym == 'NQ' else {'2010-26': (20100101, 20261231)}
        ctl = {k: [] for k in per}
        for s in range(SEEDS):
            cr = random_control(recs, 'D1', 1, 120, 'C2W', pv, cost, per_day, 1000 + s)
            for k, (lo, hi) in per.items():
                st = stats(period(cr, lo, hi), ndays[k]); ctl[k].append(st['usd'])
        for k, (lo, hi) in per.items():
            st = stats(period(rows, lo, hi), ndays[k]); arr = np.array(ctl[k])
            L.append(f'  {k}: flags {fmt(st)}')
            L.append(f'  {k}: random control $/trade median {np.median(arr):+.1f}, 90th pct {np.percentile(arr, 90):+.1f}; '
                     f'flags beat {100 * (arr < st["usd"]).mean():.0f}% of seeds')
        # opposite-direction check
        orows, _ = run_variant(recs, 'D1', 1, 120, 'C2W', pv, cost, side_mult=-1)
        for k, (lo, hi) in per.items():
            L.append(f'  {k}: AGAINST the direction (look-ahead check, should be worse) {fmt(stats(period(orows, lo, hi), ndays[k]))}')
        # arm F and combined
        af = armf(sym, pv, cost)
        if af:
            for k, (lo, hi) in per.items():
                a = period(af, lo, hi); p = period(rows, lo, hi)
                sa = stats(a, ndays[k]); sc = stats(a + p, ndays[k])
                ad = {x[0] for x in a}; pa = [x for x in p if x[0] in ad]
                L.append(f'  {k}: arm F alone {fmt(sa)}')
                L.append(f'  {k}: arm F + primary (independent positions) {sc["yr"]:+.0f}$/yr DD {sc["dd"]:.0f} '
                         f'(DD ×{sc["dd"] / sa["dd"] if sa["dd"] else 0:.2f}); primary on arm F days {sum(x[1] for x in pa) / (ndays[k] / 252):+.0f}$/yr')
        L.append('')
    L.append('48 cells per market reported; only the PRIMARY (D1 · 1m · W1 · C2W) is decided by the pre-registered PASS rules.')
    open(f'{OUT}/allflags_after10.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
