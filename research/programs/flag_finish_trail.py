#!/usr/bin/env python3
"""flag_finish_size.py — research/preregistered/2026-12-08_flag_finish_size.md. Read-only research.
The evaluation is $320 short of its target: which size finishes it most often? → out/flag_finish_trail.txt"""
import os, math, statistics as S, numpy as np
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/straight_size_eval.py').read()
exec(src[:src.index("say('# Sizing the evaluation")])          # F (flags), B (1m bars), the live day filter, SESS / STARTS / E1 / E2
OUT = f'{ROOT}/research/programs/out/flag_finish_trail.txt'; LN.clear()
NEED, ROOM2, DSTOP, HZ, TICK = 320.0, 2580.0, 1200.0, 60, 0.25
SIZES = {'2 NQ': (20.0, 2, 5.76), '1 NQ': (20.0, 1, 5.76), '5 MNQ': (2.0, 5, 1.82), '2 MNQ': (2.0, 2, 1.82)}   # $ per point, contracts, commission

T = F[(F.risk <= 40) & F.date.isin(small) & ~F.date.map(opex) & ~F.date.isin(fomc) & (F.hhmm <= '11:00') & (F.date >= 20200102)].reset_index(drop=True)
EP = B.ep.values; HI = B.h.values; LO = B.l.values; CL = B.c.values
PATH = []                                                    # per flag: (stop bar index or big, running best excursion strict, same incl. the entry minute, points at 15:55, risk)
for t in T.itertuples():
    j = int(np.searchsorted(EP, epoch(t.date, t.hhmm))); e = int(np.searchsorted(EP, epoch(t.date, '15:55')))
    if e <= j: PATH.append(None); continue
    h, l = HI[j:e], LO[j:e]; sg = t.sg
    adv = (l <= t.stop) if sg > 0 else (h >= t.stop); ks = int(np.argmax(adv)) if adv.any() else 10 ** 9
    fav = (h - t.entry) if sg > 0 else (t.entry - l)
    strict = fav.copy(); strict[0] = -1e9                      # the entry minute never counts for the target (conservative)
    adv_ = (t.entry - l) if sg > 0 else (h - t.entry)
    PATH.append((fav.copy(), adv_, float(sg * (CL[e - 1] - t.entry)), float(abs(t.entry - t.stop))))
BYDAY = {}
for i, d in enumerate(T.date.values):
    if PATH[i] is not None and len(BYDAY.setdefault(int(d), [])) < 2: BYDAY[int(d)].append(i)


MODES = ('P', 'BE', 'TRT', 'TRH', 'HALF')
def trade(i, n_pts, mode):
    """(kind, points). Minute by minute: stop first (level from the minutes before), then the target (never in the entry minute), then move the stop."""
    fav, adv, close_pts, risk = PATH[i]; stop = -(risk / 2 if mode == 'HALF' else risk); best = 0.0     # stop as points from the entry (negative = loss)
    for k in range(len(fav)):
        if -adv[k] <= stop: return 'stop', stop
        if k > 0 and fav[k] >= n_pts - 1e-9: return 'win', n_pts
        best = max(best, fav[k])
        if mode == 'BE' and best >= n_pts / 2: stop = max(stop, 0.0)
        elif mode == 'TRT': stop = max(stop, best - n_pts)
        elif mode == 'TRH': stop = max(stop, best - risk / 2)
    return 'time', close_pts

def attempt(k0, size, slip, mode):
    pv, q, comm = SIZES[size]; bal = 0.0; first = None
    for k in range(k0, min(k0 + HZ, len(SESS))):
        day = 0.0
        for i in BYDAY.get(SESS[k], ()):
            rem = NEED - bal - day
            n_pts = math.ceil(((rem + comm * q) / (pv * q) + slip * TICK) / TICK) * TICK
            kind, pts = trade(i, n_pts, mode)
            usd = (pts - slip * TICK - (slip * TICK if kind == 'stop' else 0.0)) * pv * q - comm * q
            if first is None: first = kind
            day += usd
            if bal + day >= NEED - 1e-6: return 1, k - k0 + 1, first
            if bal + day <= -ROOM2: return 0, k - k0 + 1, first
            if day <= -DSTOP: break
        bal += day
    return None, None, first

def rate(starts, size, slip, mode):
    r = [attempt(IDX[s], size, slip, mode) for s in starts]; fin = [x for x in r if x[0] is not None]
    ps = [x[1] for x in fin if x[0] == 1]; f1 = [x[2] for x in r if x[2] is not None]
    return dict(p=len(ps) / max(1, len(r)), fail=sum(1 for x in fin if x[0] == 0) / max(1, len(r)), unf=1 - len(fin) / max(1, len(r)),
                med=S.median(ps) if ps else float('nan'), hit1=sum(1 for x in f1 if x == 'win') / max(1, len(f1)), stop1=sum(1 for x in f1 if x == 'stop') / max(1, len(f1)))
NAMES = {'P': 'plain stop (the bot)', 'BE': 'break-even at half-way', 'TRT': 'trail by the target distance', 'TRH': 'trail by half the risk', 'HALF': 'half-size stop'}
say('# The last $320 on a flag: plain stop, break-even or a trail — research/preregistered/2026-12-09_flag_finish_trail.md')
say(f'live-filtered flags since 2020: {len(T)} on {len(BYDAY)} days · starts {len(STARTS)} · needs ${NEED:.0f} · room ${ROOM2:.0f} · day stop ${DSTOP:.0f} · {HZ} sessions · median flag risk {np.median([p[3] for p in PATH if p]):.1f} pts')
R = {}
for sz in ('2 NQ', '1 NQ'):
    for slip in (1, 2):
        say(f'\n## {sz}, {slip} tick{"s" if slip > 1 else ""} of slippage')
        for m in MODES:
            a, e1, e2 = rate(STARTS, sz, slip, m), rate(E1, sz, slip, m), rate(E2, sz, slip, m); R[(sz, slip, m)] = (a, e1, e2)
            say(f'  {NAMES[m]:<29} passed {100*a["p"]:5.1f}% (2020-22 {100*e1["p"]:5.1f}%, 2023-26 {100*e2["p"]:5.1f}%) · failed {100*a["fail"]:4.1f}% · unfinished {100*a["unf"]:4.1f}% · '
                f'median sessions {a["med"]:.0f} · first flag: target {100*a["hit1"]:4.1f}%, stopped {100*a["stop1"]:4.1f}%')
say('\n## Verdict against the plain stop at the same size'); npass = 0
for sz in ('2 NQ', '1 NQ'):
    b, b1, b2 = R[(sz, 1, 'P')]; bs = R[(sz, 2, 'P')][0]
    for m in MODES[1:]:
        a, e1, e2 = R[(sz, 1, m)]; a2 = R[(sz, 2, m)][0]
        ok = a['p'] >= b['p'] + 0.03 and e1['p'] >= b1['p'] + 0.03 and e2['p'] >= b2['p'] + 0.03 and a2['p'] >= bs['p']; npass += ok
        say(f'  {sz} {NAMES[m]:<29} {100*(a["p"]-b["p"]):+5.1f} pts overall, {100*(e1["p"]-b1["p"]):+5.1f} in 2020-22, {100*(e2["p"]-b2["p"]):+5.1f} in 2023-26, {100*(a2["p"]-bs["p"]):+5.1f} at 2 ticks → {"PASS" if ok else "FAIL"}')
say(f'\nVERDICT: {"PASS" if npass else "FAIL"} {npass} of 8 — a break-even, trail or half stop on the way to the pass price, against the flag\'s own stop')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
