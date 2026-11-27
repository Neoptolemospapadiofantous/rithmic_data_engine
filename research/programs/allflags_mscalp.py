#!/usr/bin/env python3
"""allflags_mscalp.py — research/preregistered/2026-11-11_allflags_momentum_scalp.md. Read-only research.
Founder: "momentum scalp on … all flags from /flags/research" + "until 11 max and daily win stops and loses".
The /flags "all flags" tier (allflags_after10.detect_all = flags.ts detectAll) on the 1m chart, traded 10:00-11:00 on the 10:00
momentum-scalp side, with pole / scalp ATR exits and daily win / loss stops, vs random same-side entries. → out/allflags_mscalp.txt"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import allflags_after10 as A

FILLED = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/allflags_mscalp.txt'
PV, COST = 20.0, 0.25
W0, W1 = 30, 90                                   # 10:00 ≤ break < 11:00 (minutes since 09:30)
EXITS = {'POLE': None, 'SC': (0.10, 0.07), 'S11': (0.10, 0.10), 'WIDE': (0.30, 0.10)}
RULES = [(w, l) for w in (1, 2, 0) for l in (1, 2, 0)]   # 0 = no limit
PERIODS = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231), '2010-26': (0, 99999999)}
SEEDS = 50


def load_filled(sym):
    df = pd.read_csv(f'{FILLED}/{sym}.csv', header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'])
    t = df.t.values.astype(np.int64); mod = (t % 86400) // 60
    day = pd.to_datetime(t // 86400, unit='D')
    dkey = (day.year * 10000 + day.month * 100 + day.day).values
    return t, mod, dkey, df.o.values.astype(float), df.h.values.astype(float), df.l.values.astype(float), df.c.values.astype(float), df.v.values.astype(float)


A.load = load_filled


def side_of(S, ii):
    o, h, l, c, v = S['o'], S['h'], S['l'], S['c'], S['v']
    first = ii[:30]
    if len(first) < 30 or S['mod'][first[-1]] != 599:
        return 0
    g = first[-1]
    if g < 45:
        return 0
    seg = c[g - 45:g + 1]
    er = abs(seg[-1] - seg[0]) / max(np.abs(np.diff(seg)).sum(), 1e-9)
    ms = int(np.sign(seg[-1] - seg[0]))
    tp = (h[first] + l[first] + c[first]) / 3; vv = v[first]
    vw = (tp * vv).sum() / vv.sum() if vv.sum() > 0 else c[g]
    px = c[g]; op = o[ii[0]]
    if er >= 0.3 and ms and np.sign(px - vw) == ms and np.sign(px - op) == ms:
        return ms
    return 0


def run_day(entries, arr, exitk, atr, rule, same_bar):
    """entries: sorted list of (j, fill, flagstop, pole). Returns list of net pts in order taken (one at a time, daily rule)."""
    o, h, l, c, mm = arr
    wmax, lmax = rule
    res = []; busy = -1; w = ls = 0
    for j, fill, fstop, pole in entries:
        if mm[j] < busy:
            continue
        if wmax and w >= wmax: break
        if lmax and ls >= lmax: break
        if exitk == 'POLE':
            stop, tgt = fstop, fill + 2.0 * pole
        else:
            ks, kt = EXITS[exitk]; stop, tgt = fill - ks * atr, fill + kt * atr
        xj, xp = A.sim_exit(o, h, l, c, mm, j, fill, stop, tgt, same_bar)
        net = xp - fill - COST
        res.append(net); busy = mm[xj] + 1
        if net > 0: w += 1
        else: ls += 1
    return res


def main():
    S = A.sessions('NQ')
    days = []; rng_hist = []
    for ii in S['days']:
        o, h, l, c = S['o'][ii], S['h'][ii], S['l'][ii], S['c'][ii]
        mm = (S['mod'][ii] - 570).astype(np.int64)
        if len(rng_hist) >= 14:
            atr = float(np.mean(rng_hist[-14:])); sd = side_of(S, ii)
            if sd:
                mo, mh, ml, mc = (o, h, l, c) if sd > 0 else (-o, -l, -h, -c)
                rb, re, rs, rM, rH = A.detect_all(mo, mh, ml, mc, mm, 1, 0.05 * atr, 360)
                ent = []
                for k in range(len(rb)):
                    j = int(rb[k])
                    if not (W0 <= mm[j] < W1): continue
                    fill = max(re[k], mo[j])
                    if fill - rs[k] <= 0: continue
                    ent.append((j, fill, rs[k], rM[k]))
                ent.sort()
                j10 = int(np.flatnonzero(mm == 30)[0]) if (mm == 30).any() else -1
                days.append(dict(day=int(S['dkey'][ii[0]]), atr=atr, arr=(mo, mh, ml, mc, mm), ent=ent, j10=j10,
                                 pole_med=float(np.median([e[3] for e in ent])) if ent else 0.0,
                                 risk_med=float(np.median([e[1] - e[2] for e in ent])) if ent else 0.0))
        rng_hist.append(h.max() - l.min())
    L = [f'all flags (1m) on the 10:00 momentum-scalp side, entries 10:00-11:00 — NQ, {len(days)} side days, $5 = 0.25 pt, $ per 1 NQ']

    def st(rows):
        if len(rows) < 2: return (len(rows), 0, 0, 0, 0)
        a = np.array([x[1] for x in rows]) * PV
        return (len(a), 100 * (a > 0).mean(), a.mean(), a.mean() / (a.std(ddof=1) / np.sqrt(len(a))), a.sum())

    def per(rows, p):
        lo, hi = PERIODS[p]; return [x for x in rows if lo <= x[0] <= hi]

    hdr = 'cell                   ' + ' | '.join(f'{p}: n win% $/tr t' for p in PERIODS) + ' | ctl p90 $/tr | verdict'
    L.append(hdr)
    rng = np.random.default_rng(7)
    for ek in EXITS:
        for rule in RULES:
            rows = []; ndays = {}
            for d in days:
                r = run_day(d['ent'], d['arr'], ek, d['atr'], rule, True)
                ndays[d['day']] = len(r); rows += [(d['day'], x) for x in r]
            # random control: same count per day, random 1m bars 10:00-11:00, market entry at the bar close
            ctl = []
            for s in range(SEEDS):
                cr = []
                for d in days:
                    n = ndays[d['day']]
                    if not n: continue
                    o, h, l, c, mm = d['arr']
                    cand = np.flatnonzero((mm >= W0) & (mm < W1))
                    if len(cand) == 0: continue
                    picks = np.sort(rng.choice(cand, size=min(n * 3, len(cand)), replace=False))
                    ent = [(int(j), c[j], c[j] - d['risk_med'], d['pole_med']) for j in picks]
                    cr += run_day(ent, d['arr'], ek, d['atr'], rule, False)
                ctl.append(np.mean(cr) * PV if cr else 0)
            p90 = float(np.percentile(ctl, 90))
            ss = {p: st(per(rows, p)) for p in PERIODS}
            ok = (ss['2010-19'][2] > 0 and ss['2010-19'][3] >= 2 and ss['2020-26'][2] > 0 and ss['2020-26'][3] >= 2
                  and ss['2025-26'][2] > 0 and ss['2010-26'][2] > p90)
            name = f"{ek:4s} stop@{'W'+str(rule[0]) if rule[0] else 'W-'}{'L'+str(rule[1]) if rule[1] else 'L-'}"
            L.append(f'{name:22s} ' + ' | '.join(f'{ss[p][0]:4d} {ss[p][1]:4.1f} {ss[p][2]:+7.1f} {ss[p][3]:+5.2f}' for p in PERIODS)
                     + f' | {p90:+7.1f} | {"PASS" if ok else "fail"}')
    # reference: the scalp itself (one entry at the 10:00 bar open on the side)
    L.append('reference — the scalp itself: one market entry at the 10:00 open on the same side')
    for ek in ('SC', 'S11', 'WIDE'):
        rows = []
        for d in days:
            if d['j10'] < 0: continue
            o = d['arr'][0]; j = d['j10']
            rows += [(d['day'], x) for x in run_day([(j, o[j], 0, 0)], d['arr'], ek, d['atr'], (0, 0), True)]
        ss = {p: st(per(rows, p)) for p in PERIODS}
        L.append(f'scalp {ek:4s}             ' + ' | '.join(f'{ss[p][0]:4d} {ss[p][1]:4.1f} {ss[p][2]:+7.1f} {ss[p][3]:+5.2f}' for p in PERIODS))
    open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
