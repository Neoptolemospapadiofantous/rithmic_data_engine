#!/usr/bin/env python3
"""flag_eval_r_grid.py — research/preregistered/2026-12-08_flag_eval_r_grid.md. Read-only research.
Lucid Pro 50K evaluation pass rate by flag target (R) × size, pass exit on everywhere. → out/flag_eval_r_grid.txt"""
import os, math, statistics as S, numpy as np
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/straight_size_eval.py').read()
exec(src[:src.index("say('# Sizing the evaluation")])          # F, B, the live day filter, SESS / IDX / STARTS / E1 / E2
OUT = f'{ROOT}/research/programs/out/flag_eval_r_grid.txt'; LN.clear()
TGT, ROOM_, LOCK_, DSTOP, HZ, TICK, PV, COMM = 3000.0, 2000.0, 100.0, 1200.0, 120, 0.25, 20.0, 5.76
ROWS = [('1 R', 1.0), ('1.5 R', 1.5), ('2 R', 2.0), ('2.5 R', 2.5), ('3 R', 3.0), ('4 R', 4.0), ('6 R', 6.0), ('RULE', 'rule'), ('NONE', None)]; SIZES = (1, 2, 3)

T = F[(F.risk <= 40) & F.date.isin(small) & ~F.date.map(opex) & ~F.date.isin(fomc) & (F.hhmm <= '11:00') & (F.date >= 20200102)].reset_index(drop=True)
EP = B.ep.values; HI = B.h.values; LO = B.l.values; CL = B.c.values; PATH = []
for t in T.itertuples():
    j = int(np.searchsorted(EP, epoch(t.date, t.hhmm))); e = int(np.searchsorted(EP, epoch(t.date, '15:55')))
    if e <= j: PATH.append(None); continue
    h, l = HI[j:e], LO[j:e]; sg = t.sg
    adv = (l <= t.stop) if sg > 0 else (h >= t.stop); ks = int(np.argmax(adv)) if adv.any() else 10 ** 9
    fav = (h - t.entry) if sg > 0 else (t.entry - l); fav[0] = -1e9                      # the entry minute never counts for a target
    own = sg * (t.tgt - t.entry) if np.isfinite(t.tgt) and sg * (t.tgt - t.entry) > 0 else None
    PATH.append((ks, np.maximum.accumulate(fav), float(sg * (CL[e - 1] - t.entry)), float(abs(t.entry - t.stop)), own))
BYDAY = {}
for i, d in enumerate(T.date.values):
    if PATH[i] is not None and len(BYDAY.setdefault(int(d), [])) < 2: BYDAY[int(d)].append(i)

def trade(i, row, pass_pts):
    """(kind, points): the nearer of the row's target and the pass price, else the stop, else the 15:55 close."""
    ks, run, close_pts, risk, own = PATH[i]
    tg = own if row == 'rule' else (row * risk if row is not None else None)
    n_pts = pass_pts if tg is None else min(tg, pass_pts)
    kt = int(np.searchsorted(run, n_pts - 1e-9))
    if kt < len(run) and kt < ks: return 'win', n_pts
    if ks < 10 ** 9: return 'stop', -risk
    return 'time', close_pts

def attempt(k0, row, q, slip):
    bal = 0.0; floor = -ROOM_
    for k in range(k0, min(k0 + HZ, len(SESS))):
        day = 0.0
        for i in BYDAY.get(SESS[k], ()):
            rem = TGT - bal - day
            pass_pts = math.ceil(((rem + COMM * q) / (PV * q) + slip * TICK) / TICK) * TICK
            kind, pts = trade(i, row, pass_pts)
            day += (pts - slip * TICK - (slip * TICK if kind == 'stop' else 0.0)) * PV * q - COMM * q
            if bal + day >= TGT - 1e-6: return 1, k - k0 + 1
            if day <= -DSTOP: break
        bal += day
        if bal <= floor: return 0, k - k0 + 1
        floor = max(floor, min(bal - ROOM_, LOCK_))
    return None, None

def cell(starts, row, q, slip):
    r = [attempt(IDX[s], row, q, slip) for s in starts]; n = len(r); ps = [x[1] for x in r if x[0] == 1]
    return dict(p=len(ps) / n, f=sum(1 for x in r if x[0] == 0) / n, u=sum(1 for x in r if x[0] is None) / n, med=S.median(ps) if ps else float('nan'))

say('# Evaluation pass rate by flag target (R) × size, pass exit on everywhere — research/preregistered/2026-12-08_flag_eval_r_grid.md')
risk = np.array([p[3] for p in PATH if p is not None])
say(f'live-filtered flags since 2020: {len(T)} on {len(BYDAY)} days · starts {len(STARTS)} (2020-22 {len(E1)}, 2023-26 {len(E2)}) · stop of a flag: median {np.median(risk):.1f} pts, mean {risk.mean():.1f}')
say('how far flags run before their stop (share reaching at least …): ' + ' · '.join(f'{k} R {100*np.mean([ (int(np.searchsorted(p[1], k*p[3]-1e-9)) < min(len(p[1]), p[0])) for p in PATH if p is not None]):.0f}%' for k in (1, 1.5, 2, 2.5, 3, 4, 6)))
G = {}
for slip in (1, 2):
    say(f'\n## {slip} tick{"s" if slip > 1 else ""} of slippage — pass % / fail % / median sessions to pass / evaluations per pass   [2020-22 pass, 2023-26 pass]')
    say('  target   ' + ''.join(f'{str(q) + " NQ":<52}' for q in SIZES))
    for lab, row in ROWS:
        line = f'  {lab:<8} '
        for q in SIZES:
            a = cell(STARTS, row, q, slip); e1 = cell(E1, row, q, slip)['p']; e2 = cell(E2, row, q, slip)['p']; G[(lab, q, slip)] = (a, e1, e2)
            line += f'{100*a["p"]:5.1f} / {100*a["f"]:4.1f} / {a["med"]:3.0f} / {1/max(a["p"],1e-9):4.2f}  [{100*e1:4.1f}, {100*e2:4.1f}]{"  unf " + format(100*a["u"], ".0f") + "%" if a["u"] > 0.005 else "":<10}'
        say(line)
live, l1, l2 = G[('RULE', 2, 1)]; live2 = G[('RULE', 2, 2)][0]; labs = [r[0] for r in ROWS]; better = []
for lab, row in ROWS:
    for q in SIZES:
        if (lab, q) == ('RULE', 2): continue
        a, e1, e2 = G[(lab, q, 1)]; a2 = G[(lab, q, 2)][0]; i = labs.index(lab)
        nb = [G[(labs[j], q, 1)][0]['p'] for j in (i - 1, i + 1) if 0 <= j < len(labs)]
        if a['p'] >= live['p'] + 0.05 and e1 >= l1 + 0.05 and e2 >= l2 + 0.05 and a2['p'] >= live2['p'] and any(x >= live['p'] + 0.03 for x in nb): better.append(f'{lab} at {q} NQ ({100*a["p"]:.1f}%)')
say(f'\nlive (RULE at 2 NQ): pass {100*live["p"]:.1f}% (2020-22 {100*l1:.1f}%, 2023-26 {100*l2:.1f}%), 2 ticks {100*live2["p"]:.1f}%')
say('cells called BETTER by the registered rule: ' + (', '.join(better) if better else 'none'))
say(f'\nVERDICT: {"PASS " + str(len(better)) + " cells" if better else "FAIL"} — evaluation pass rate by flag target (R) × size against the live rule at 2 NQ')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
