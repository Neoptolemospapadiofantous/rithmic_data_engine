#!/usr/bin/env python3
"""flag_first30_eval.py — research/preregistered/2026-12-08_flag_first30_eval.md. Read-only research.
Lucid Pro 50K evaluation pass rate when flag entries stop at 10:00 or 10:30 instead of 11:00. → out/flag_first30_eval.txt"""
import os, numpy as np
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/straight_size_eval.py').read()
exec(src[:src.index("say('# Sizing the evaluation")])          # the account model, the live day filter, the starts (unchanged)
OUT = f'{ROOT}/research/programs/out/flag_first30_eval.txt'; LN.clear()

DAYOK = (F.risk <= 40) & F.date.isin(small) & ~F.date.map(opex) & ~F.date.isin(fomc) & (F.date >= 20200102)
WINS = {'LIVE 09:30-11:00': '11:00', 'W30 09:30-10:00': '10:00', 'W60 09:30-10:30': '10:30'}
LISTS = {k: F[DAYOK & (F.hhmm <= v)].reset_index(drop=True) for k, v in WINS.items()}

def rates(T, slip):
    dd = days(T, slip, None, 2, 2, labels=np.ones(len(T), int))
    return rate(STARTS, dd), rate(E1, dd), rate(E2, dd)

say('# The evaluation with flag entries in the first 30 minutes only — research/preregistered/2026-12-08_flag_first30_eval.md')
say(f'starts {len(STARTS)} (2020-22 {len(E1)}, 2023-26 {len(E2)}) · 2 NQ a flag · target ${TARGET:.0f} · room ${ROOM:.0f} · day stop ${DLL:.0f}')
R = {}
for slip in (1, 2):
    say(f'\n## {slip} tick{"s" if slip > 1 else ""}')
    for k, T in LISTS.items():
        a, e1, e2 = rates(T, slip); R[(k, slip)] = (a, e1, e2)
        say(f'  {k:<18} flags {len(T):4d} · pass {100*a[0]:4.1f}% (2020-22 {100*e1[0]:4.1f}%, 2023-26 {100*e2[0]:4.1f}%) · median sessions to pass {a[1]:4.0f} · '
            f'unfinished {100*a[2]:3.0f}% · evaluations per pass {1/max(a[0],1e-9):.1f}')

say('\n## Control: 200 random cuts of the LIVE list keeping the same number of flags per year')
rng = np.random.default_rng(11); LV = LISTS['LIVE 09:30-11:00']; yr = LV.date.values // 10000; npass = 0; judged = 0
base, b1, b2 = R[('LIVE 09:30-11:00', 1)]; base2 = R[('LIVE 09:30-11:00', 2)][0]
for k in ('W30 09:30-10:00', 'W60 09:30-10:30'):
    T = LISTS[k]; ky = T.date.values // 10000; ctl = []
    for _ in range(200):
        keep = np.zeros(len(LV), bool)
        for y in np.unique(yr):
            idx = np.where(yr == y)[0]; n = int((ky == y).sum())
            if n: keep[rng.choice(idx, size=min(n, len(idx)), replace=False)] = True
        dd = days(LV[keep], 1, None, 2, 2, labels=np.ones(int(keep.sum()), int)); ctl.append(rate(STARTS, dd)[0])
    p95 = float(np.quantile(ctl, 0.95)); a, e1, e2 = R[(k, 1)]; a2 = R[(k, 2)][0]
    c1 = a[0] >= base[0] + 0.05 and e1[0] >= b1[0] + 0.05 and e2[0] >= b2[0] + 0.05
    c2 = a2[0] >= base2[0]; c3 = a[1] <= 1.5 * base[1]; c4 = a[0] >= p95
    ok = c1 and c2 and c3 and c4; npass += ok; judged += 1
    say(f'  {k:<18} pass {100*a[0]:4.1f}% vs LIVE {100*base[0]:4.1f}% · random cuts median {100*float(np.median(ctl)):4.1f}%, 95th pct {100*p95:4.1f}% · '
        f'+5 pts all and both eras: {"yes" if c1 else "no"} · not below LIVE at 2 ticks: {"yes" if c2 else "no"} · sessions ≤ 1.5× LIVE: {"yes" if c3 else "no"} · '
        f'≥ 95th pct of random cuts: {"yes" if c4 else "no"} → {"PASS" if ok else "FAIL"}')
say(f'\nVERDICT: {"PASS" if npass else "FAIL"} {npass} of {judged} — flag entries limited to the first 30 / 60 minutes on the Lucid Pro 50K evaluation')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
