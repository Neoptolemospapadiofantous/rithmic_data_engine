#!/usr/bin/env python3
"""flag_profit_lock.py — research/preregistered/2026-12-08_flag_profit_lock.md. Read-only research.
After a flag has run several R, move the stop once to lock part of it. → out/flag_profit_lock.txt"""
import os, math, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/straight_size_eval.py').read()
exec(src[:src.index("say('# Sizing the evaluation")])          # F, the live day filter, days / rate, SESS / STARTS / E1 / E2
OUT = f'{ROOT}/research/programs/out/flag_profit_lock.txt'; LN.clear()
A = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['ep', 'o', 'h', 'l', 'c']).sort_values('ep')
EP, OP, HI, LO, CL = A.ep.values, A.o.values, A.h.values, A.l.values, A.c.values
VARS = {'BASE': None, 'L31': (3.0, 1.0), 'L42': (4.0, 2.0), 'L21': (2.0, 0.5)}

def walk(t, lock):
    """(points, reason, best run in R) for one flag under one variant."""
    j = int(np.searchsorted(EP, epoch(t.date, t.hhmm))); e = int(np.searchsorted(EP, epoch(t.date, '15:55')))
    if e <= j: return None
    sg = t.sg; R = abs(t.entry - t.stop); stop = t.stop; nxt = stop; best = 0.0
    tgt = t.tgt if (np.isfinite(t.tgt) and sg * (t.tgt - t.entry) > 0) else None
    for k in range(j, e):
        o, h, l = OP[k], HI[k], LO[k]; stop = nxt
        if k > j and sg * (o - stop) <= 0: return sg * (o - t.entry), 'stop', best / R        # gap through the stop → the open
        if (l <= stop) if sg > 0 else (h >= stop): return sg * (stop - t.entry), 'stop', best / R
        if k == j: continue                                                                    # the entry minute: stop only
        if tgt is not None and ((h >= tgt) if sg > 0 else (l <= tgt)): return sg * (tgt - t.entry), 'target', max(best, sg * (tgt - t.entry)) / R
        best = max(best, (h - t.entry) if sg > 0 else (t.entry - l))
        if lock and best >= lock[0] * R:
            lv = t.entry + sg * lock[1] * R
            if sg * (lv - nxt) > 0: nxt = lv
    return sg * (CL[e - 1] - t.entry), 'time', best / R

rows = []
for t in F.itertuples():
    r = {k: walk(t, v) for k, v in VARS.items()}
    if r['BASE'] is None: continue
    rows.append(dict(date=t.date, hhmm=t.hhmm, risk=abs(t.entry - t.stop), list_pts=t.pts, live=bool(t.live) and t.date >= 20200102,
                     run=r['BASE'][2], **{f'{k}_pts': r[k][0] for k in VARS}, **{f'{k}_why': r[k][1] for k in VARS}))
D = pd.DataFrame(rows)
for k in VARS: D[f'{k}_net'] = D[f'{k}_pts'] - 0.5 - 0.25 * (D[f'{k}_why'] == 'stop')
say('# Flags: lock in profit after a large run — research/preregistered/2026-12-08_flag_profit_lock.md')
say(f'flags walked {len(D)} of {len(F)} · baseline re-walk vs the list: mean {D.BASE_pts.mean():+.2f} vs {D.list_pts.mean():+.2f} pts, same sign {100*(np.sign(D.BASE_pts)==np.sign(D.list_pts)).mean():.0f}%, '
    f'median abs difference {np.median(np.abs(D.BASE_pts-D.list_pts)):.2f} pts')
big = D[D.run >= 3]; say(f'baseline: flags that ran ≥ 3 R: {len(big)} ({100*len(big)/len(D):.1f}%) · of those closed ≤ 0: {int((big.BASE_net <= 0).sum())} · '
                         f'mean close of those that ran ≥ 3 R: {big.BASE_net.mean():+.1f} pts')
e1 = D.date <= 20191231; e2 = ~e1; L = D[D.live].reset_index(drop=True)
def evalrate(col):
    T = pd.DataFrame({'date': L.date, 'pts': L[f'{col}_pts'], 'reason': L[f'{col}_why']})
    return rate(STARTS, days(T, 1, None, 2, 2, labels=np.ones(len(T), int)))[0]
base_eval = evalrate('BASE'); npass = 0
say(f'\n  BASE  mean net {D.BASE_net.mean():+.2f} pts ({(D.BASE_net/D.risk).mean():+.3f} R) · 2010-19 {D.BASE_net[e1].mean():+.2f} · 2020-26 {D.BASE_net[e2].mean():+.2f} · win {100*(D.BASE_net>0).mean():.0f}% · '
    f'evaluation pass {100*base_eval:.1f}% on {len(L)} live-filtered flags')
for k in ('L31', 'L42', 'L21'):
    d = D[f'{k}_net'] - D.BASE_net; ch = d != 0; t = d.mean() / (d.std(ddof=1) / math.sqrt(len(d))) if d.std(ddof=1) > 0 else 0.0
    ev = evalrate(k); a, b = D[f'{k}_net'][e1].mean() - D.BASE_net[e1].mean(), D[f'{k}_net'][e2].mean() - D.BASE_net[e2].mean()
    ok = a > 0 and b > 0 and t >= 2.5 and ev >= base_eval; npass += ok
    say(f'  {k}   mean net {D[f"{k}_net"].mean():+.2f} pts · vs BASE {d.mean():+.2f} (2010-19 {a:+.2f}, 2020-26 {b:+.2f}) · paired t {t:+.2f} · flags changed {100*ch.mean():.1f}% '
        f'(better {int((d>0).sum())}, worse {int((d<0).sum())}) · win {100*(D[f"{k}_net"]>0).mean():.0f}% · evaluation pass {100*ev:.1f}% → {"PASS" if ok else "FAIL"}')
say(f'\nVERDICT: {"PASS" if npass else "FAIL"} {npass} of 3 — a one-time profit lock after a 2-4 R run on the 1-minute flags')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
