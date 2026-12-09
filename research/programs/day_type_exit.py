#!/usr/bin/env python3
"""day_type_exit.py — research/preregistered/2026-12-09_day_type_exit.md. Read-only research.
The type of the day so far at each flag's entry (hold / mixed / interval), and whether the exit should follow it. → out/day_type_exit.txt"""
import os, sys, math, calendar, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, PR)
src = open(f'{PR}/flag_target_payout.py').read(); a = src.index("F = pd.read_csv"); b = src.index("VARS = {")
import prop_pipeline as PP
exec(src[a:b])
OUT = f'{PP.PO}/day_type_exit.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)
COST = 2.25; rows = []
for t in F.itertuples():
    d = int(t.date); j = int(np.searchsorted(EP, epoch(d, t.hhmm))); o = int(np.searchsorted(EP, epoch(d, '09:30'))); e = int(np.searchsorted(EP, epoch(d, '15:55')))
    if not (o < j < e) or EP[o] != epoch(d, '09:30'): continue
    hi = HI[o:j].max(); lo = LO[o:j].min(); rng = hi - lo
    if rng <= 0: continue
    path = abs(OP[j] - OP[o]) / rng; fin = abs(CL[e - 1] - OP[o]) / max(HI[o:e].max() - LO[o:e].min(), 1e-9)
    r = [walk(t, k) for k in (None, 2.0, 1.0)]
    if r[0] is None: continue
    rows.append((d, int(t.hhmm[:2]) * 60 + int(t.hhmm[3:]), path, fin, r[0][0] - COST, r[1][0] - COST, r[2][0] - COST, abs(t.entry - t.stop)))
D = pd.DataFrame(rows, columns=['date', 'emin', 'path', 'fin', 'rule', 't2', 't1', 'risk']); D['late'] = D.date >= 20200101
cls = lambda x: np.where(x >= 0.6, 'HOLD', np.where(x >= 0.3, 'MIXED', 'INTERVAL')); D['cls'] = cls(D.path); D['fcls'] = cls(D.fin)
say('# Hold days and interval days: the exit by the day\'s type — research/preregistered/2026-12-09_day_type_exit.md')
say(f'flags re-walked {len(D):,} · net of {COST} pts a flag · type at entry = |entry − 09:30 open| ÷ range so far (HOLD ≥ 0.6, INTERVAL < 0.3)')
def table(G, title):
    say(f'\n## {title}: {len(G):,} flags')
    res = {}
    for late, lab in ((False, '2010-19'), (True, '2020-26')):
        P = G[G.late == late]
        for c in ('HOLD', 'MIXED', 'INTERVAL'):
            X = P[P.cls == c]
            if len(X) < 20: say(f'  {lab} {c:<8}: n {len(X)}'); continue
            say(f'  {lab} {c:<8}: n {len(X):4d} ({100*len(X)/len(P):.0f}%) · rule {X.rule.mean():+6.2f} pts (win {100*(X.rule>0).mean():.0f}%) · 2 R {X.t2.mean():+6.2f} (win {100*(X.t2>0).mean():.0f}%) · 1 R {X.t1.mean():+6.2f} (win {100*(X.t1>0).mean():.0f}%) · the day ended the same type {100*(X.fcls==c).mean():.0f}%')
            res[(late, c)] = (X.rule.mean(), X.t2.mean(), X.t1.mean(), X.rule.sum(), X.t2.sum(), X.t1.sum())
        tot = P.rule.sum(); I = P[P.cls == 'INTERVAL']; O = P[P.cls != 'INTERVAL']
        say(f'  {lab} totals: rule everywhere {tot:+.0f} pts · switch to 2 R on INTERVAL {O.rule.sum() + I.t2.sum():+.0f} · switch to 1 R on INTERVAL {O.rule.sum() + I.t1.sum():+.0f} · 2 R everywhere {P.t2.sum():+.0f} · 1 R everywhere {P.t1.sum():+.0f}')
        res[(late, 'tot')] = (tot, O.rule.sum() + I.t2.sum(), O.rule.sum() + I.t1.sum())
    return res
R = table(D[D.emin >= 585], 'Entries from 09:45 (the registered read)')
table(D[D.emin >= 600], 'Entries from 10:00'); table(D[D.emin >= 630], 'Entries from 10:30')
ok = False; why = []
for k, nm in ((1, '2 R'), (2, '1 R')):
    try:
        c1 = all(R[(l, 'INTERVAL')][k] - R[(l, 'INTERVAL')][0] >= 1.0 for l in (False, True)); c2 = all(R[(l, 'tot')][k] > R[(l, 'tot')][0] for l in (False, True))
    except KeyError: c1 = c2 = False
    why.append(f'{nm}: beats the rule on INTERVAL in both periods {"yes" if c1 else "no"}, switching book higher in both {"yes" if c2 else "no"}'); ok = ok or (c1 and c2)
say('\n' + ' · '.join(why))
say(f'\nVERDICT: {"PASS" if ok else "FAIL"} — choosing the flag exit by the type of the day so far (hold / interval)')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
