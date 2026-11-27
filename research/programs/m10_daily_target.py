#!/usr/bin/env python3
"""m10_daily_target.py — research/preregistered/2026-11-11_m10_daily_target.md. Read-only research.
Founder: "after momentum 10 am trade it with 1 NQ, get around 300-400 a day max and close it". One trade a day on the 10:00
momentum side (entry at 10:00 or the first all-flags break 10:00-11:00), fixed $ target, fixed-point stop; vs a coin-flip side.
→ out/m10_daily_target.txt"""
import sys, numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import allflags_mscalp as M          # patches allflags_after10.load to the hole-filled cache
A = M.A
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/m10_daily_target.txt'
PV, COST = 20.0, 0.25
TGTS = [15.25, 20.25]; STOPS = [15, 30, 45, 60]
PER = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
SEEDS = 50


def build():
    S = A.sessions('NQ'); out = []; rh = []
    for ii in S['days']:
        o, h, l, c = S['o'][ii], S['h'][ii], S['l'][ii], S['c'][ii]
        mm = (S['mod'][ii] - 570).astype(np.int64)
        if len(rh) >= 14 and (mm == 30).any():
            atr = float(np.mean(rh[-14:])); sd = M.side_of(S, ii)
            if sd:
                rec = dict(day=int(S['dkey'][ii[0]]), side=sd, j10=int(np.flatnonzero(mm == 30)[0]), raw=(o, h, l, c, mm), flag={})
                for s in (1, -1):
                    mo, mh, ml, mc = (o, h, l, c) if s > 0 else (-o, -l, -h, -c)
                    rb, re, rs, rM, rH = A.detect_all(mo, mh, ml, mc, mm, 1, 0.05 * atr, 360)
                    first = None
                    for k in np.argsort(rb):
                        j = int(rb[k])
                        if 30 <= mm[j] < 90 and max(re[k], mo[j]) - rs[k] > 0:
                            first = (j, max(re[k], mo[j])); break
                    rec['flag'][s] = first
                out.append(rec)
        rh.append(h.max() - l.min())
    return out


def trade(rec, side, entry, tgt, stop):
    o, h, l, c, mm = rec['raw']
    mo, mh, ml, mc = (o, h, l, c) if side > 0 else (-o, -l, -h, -c)
    if entry == 'E10':
        j = rec['j10']; fill = mo[j]; same = True
    else:
        f = rec['flag'][side]
        if f is None: return None
        j, fill = f; same = True
    xj, xp = A.sim_exit(mo, mh, ml, mc, mm, j, fill, fill - stop, fill + tgt, same)
    return (xp - fill - COST) * PV


def stats(v):
    v = np.array(v)
    if len(v) < 2: return None
    eq = np.cumsum(v); dd = float((np.maximum.accumulate(eq) - eq).max())
    streak = mx = 0
    for x in v:
        streak = streak + 1 if x < 0 else 0; mx = max(mx, streak)
    return dict(n=len(v), win=100 * (v > 0).mean(), lose=100 * (v < 0).mean(), m=v.mean(), t=v.mean() / (v.std(ddof=1) / np.sqrt(len(v))),
                worst=v.min(), dd=dd, streak=mx)


def main():
    recs = build(); rng = np.random.default_rng(11)
    yrs = {p: len(set(r['day'] // 10000 for r in recs if lo <= r['day'] <= hi)) for p, (lo, hi) in PER.items()}
    L = [f'10:00 momentum, 1 NQ, one trade/day, target then done — {len(recs)} side days 2010-26 ($ per day, $5 cost)']
    for entry in ('E10', 'FLAG'):
        for tg in TGTS:
            for sp in STOPS:
                res = []
                for r in recs:
                    x = trade(r, r['side'], entry, tg, sp)
                    if x is not None: res.append((r['day'], x))
                ctl = []
                for s in range(SEEDS):
                    cc = [(r['day'], trade(r, int(rng.choice([1, -1])), entry, tg, sp)) for r in recs]
                    cc = [x for d, x in cc if x is not None and 20200101 <= d <= 20261231]
                    ctl.append(np.mean(cc) if cc else 0)
                p90 = float(np.percentile(ctl, 90))
                name = f'{entry:4s} target ${round((tg - COST) * PV)} stop {sp:2d} pts (${sp * PV + 5:.0f})'
                L.append(name + f'   control 2020-26 p90 {p90:+.0f} $/day')
                ok = True
                for p, (lo, hi) in PER.items():
                    s = stats([x for d, x in res if lo <= d <= hi])
                    if s is None: L.append(f'   {p}: —'); ok = False; continue
                    L.append(f"   {p}: {s['n']:4d} days ({s['n'] / max(yrs[p], 1):.0f}/yr)  win {s['win']:4.1f}% lose {s['lose']:4.1f}%  "
                             f"{s['m']:+7.1f} $/day = {s['m'] * s['n'] / max(yrs[p], 1):+8,.0f} $/yr  t {s['t']:+5.2f}  worst {s['worst']:+6.0f}  "
                             f"maxDD {s['dd']:6,.0f}  longest losing run {s['streak']}")
                    if p == '2020-26': ok = ok and s['win'] > s['lose'] and s['m'] > 0 and s['t'] >= 2 and s['m'] > p90
                    if p == '2025-26': ok = ok and s['m'] > 0
                L.append(f'   verdict: {"PASS" if ok else "fail"}')
    open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
