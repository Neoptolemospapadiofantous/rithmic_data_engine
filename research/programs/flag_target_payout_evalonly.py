#!/usr/bin/env python3
"""flag_target_payout_evalonly.py — addendum to research/preregistered/2026-12-08_flag_target_payout.md (run after its results were seen).
The 2 R / 2.5 R target in the EVALUATION only (2 NQ), funded book unchanged. → out/flag_target_payout_evalonly.txt"""
import os, statistics as S
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/flag_target_payout.py').read()
exec(src[:src.index("say('# Flags with a 2 R / 2.5 R target through")])
OUT = f'{PP.PO}/flag_target_payout_evalonly.txt'; LN.clear()
P = PP.LUCID_PRO_50K
def first_eval(start, ev):
    """the first evaluation alone: (passed?, sessions) or (None, None) when the data ends first"""
    bal = 0.0; floor = -P['room']; i = idx[start]; n = 0
    while i < len(sess):
        d = sess[i]; i += 1; n += 1; day = 0.0
        for p in ev.get(d, ()):
            day += p * 40.0
            if day <= -P['dll']: day = -P['dll']; break
            if bal + day >= P['target']: return 1, n
        bal += day
        if bal <= floor: return 0, n
        floor = max(floor, min(bal - P['room'], P['lock']))
    return None, None
say('# Addendum: the 2 R / 2.5 R target in the EVALUATION only (2 NQ), funded book unchanged — descriptive, run after the registered reads')
for slip in (1, 2):
    say(f'\n## {slip} tick{"s" if slip > 1 else ""} of slippage')
    for k in ('BASE', 'T20', 'T25'):
        ev = PP.flag_days(dict(L0, flags=FL[k]), slip); r = [first_eval(s, ev) for s in starts]; fin = [x for x in r if x[0] is not None]; ps = [x[1] for x in fin if x[0] == 1]
        fl = [x[1] for x in fin if x[0] == 0]
        s = run(k, 'BASE', slip, starts)
        say(f'  eval {k:<4} · first evaluation passed {100*len(ps)/max(1,len(fin)):4.1f}% · median sessions to pass {S.median(ps) if ps else float("nan"):.0f}, to fail {S.median(fl) if fl else float("nan"):.0f} · '
            f'whole plan (funded BASE): first cash ≤3 mo {100*s["p3"]:4.1f}% · ≤6 mo {100*s["p6"]:4.1f}% · median {s["med"]:.1f} mo · never {100*s["never"]:4.1f}% · evaluations {s["evals"]:.1f} · 12-month net ${s["net"]:+,.0f}')
say('\nNote: this account model books a pass when a trade CLOSES above the target; the live bot\'s pass exit (target pulled in to the pass price) is not in it.')
open(OUT, 'w').write('\n'.join(LN) + '\n')
