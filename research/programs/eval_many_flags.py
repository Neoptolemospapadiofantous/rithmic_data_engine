#!/usr/bin/env python3
"""eval_many_flags.py — research/preregistered/2026-11-30_eval_many_flags.md. Read-only research.
The live evaluation (Tradeify Growth 50K rules) taking every flag of the rule in the window instead of at most 2 a day.
Runs the shared code of eval_abc.py (bars, paths, the evaluation, the judge) unchanged. → out/eval_many_flags.txt, out/eval_many_flags/"""
import os
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_abc.py').read()
src = src[:src.index("say(); say('A — ACCOUNT LEVEL')")]
for a, b in (("out/eval_abc.txt'", "out/eval_many_flags.txt'"), ("out/eval_abc'", "out/eval_many_flags'"),
             ("EVALUATION PASS RATE — GROUPS A, B, C", "EVALUATION PASS RATE — EVERY FLAG IN THE WINDOW INSTEAD OF AT MOST 2 A DAY")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(src)                                                     # stops with VERDICT: INVALID (written to this program's output) when LIVE is not reproduced

ALL = FlagList(replay('all99', {'max_daily_trades': 99, 'daily_loss_limit': -1e9, 'daily_loss_flatten': -1e9}))
say(f'every flag of the rule (replay, no daily cap): {ALL.parity()}')
if not ALL.valid:
    say(); say('VERDICT: INVALID — the replay list fails the parity check; nothing is judged')
    open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
r2 = run(ALL, {}); say(f"  first two a day taken: MAIN {100*r2['MAIN'][0]:.0f} % · RECENT {100*r2['RECENT'][0]:.0f} % — should match LIVE")
r3 = run(ALL, {'maxn': 3}); say(f"  first three a day taken (control, eval_abc A5 = 53 % / 46 %): MAIN {100*r3['MAIN'][0]:.0f} % · RECENT {100*r3['RECENT'][0]:.0f} %")

F = ALL.F.copy(); F['k'] = F.groupby('date').cumcount() + 1
cnt = F.groupby('date').size().value_counts().sort_index()
say(); say('flags a day in the list: ' + ' · '.join(f'{int(k)} flags: {int(v)} days' for k, v in cnt.items()))
F['net'] = F.pts - COST - STOPSLIP * (F.reason == 'stop'); T = F[F.risk <= 30]
say('net points per flag by its order in the day (stop ≤ 30 pts, exits of the replay):')
for nm, (lo, hi) in PER.items():
    X = T[(T.date >= lo) & (T.date <= 20261127 if nm == 'RECENT' else T.date <= hi)]; parts = []
    for lab, m in (('1st', X.k == 1), ('2nd', X.k == 2), ('3rd', X.k == 3), ('4th and later', X.k >= 4)):
        g = X[m]; parts.append(f"{lab} {g.net.mean():+.1f} pts ({len(g)} flags, {100*(g.net > 0).mean():.0f} % positive)" if len(g) else f'{lab} none')
    say(f'  {nm}: ' + ' · '.join(parts))

CAPS = [(1, '1 a day'), (2, '2 a day'), (3, '3 a day'), (4, '4 a day'), (99, 'no cap')]
n = len(ALL.rows); CELLS = 0
def cell(name, pol):
    """→ text for the table; the decision rule of the pre-registration decides a star"""
    global CELLS
    CELLS += 1; r = run(ALL, pol); x, y = r['MAIN'], r['RECENT']
    yrs = sum(r['yr'][k] >= BASE['yr'][k] - 1e-9 for k in range(2022, 2027))
    ok = 100 * (x[0] - a0[0]) >= 5 and 100 * (y[0] - b0[0]) >= 5 and x[1] <= a0[1] + 5 and y[1] <= b0[1] + 5 and yrs >= 4
    if ok: WIN.append(name)
    return f"{100*x[0]:3.0f} / {100*y[0]:3.0f}{'*' if ok else ' '}"
say(); say('GRID 1 — flags a day × size, day flatten −$1,100. Cell = pass rate MAIN / RECENT in %; * = meets the decision rule. Live cell: 2 a day, 20 MNQ')
SZ = [5, 10, 15, 20, 30]
say(f"{'':<10}" + ''.join(f'{str(q) + " MNQ":>14}' for q in SZ))
for c, lab in CAPS: say(f'{lab:<10}' + ''.join(f"{cell(f'{lab}, {q} MNQ', {'maxn': c, 'qv': np.full(n, q)}):>14}" for q in SZ))
say(); say('GRID 2 — flags a day × day flatten, 20 MNQ. Live cell: 2 a day, −$1,100')
DL = [800.0, 1100.0, 1400.0, 1900.0]
say(f"{'':<10}" + ''.join(f'{"−$" + format(int(d), ","):>14}' for d in DL))
for c, lab in CAPS: say(f'{lab:<10}' + ''.join(f"{cell(f'{lab}, flatten −${int(d)}', {'maxn': c, 'dll': d}):>14}" for d in DL))
say(); say('no cap, 20 MNQ, −$1,100, no more flags that day after a winning flag: ' + cell('no cap, stop after a winner', {'maxn': 99, 'stopwin': True}))
NJ = CELLS
say()
say(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of ' + str(NJ) + ' — ' + '; '.join(WIN) if WIN else 'FAIL 0 of ' + str(NJ)} "
    f"(bar: +5 points on MAIN and RECENT, median sessions ≤ LIVE + 5, ≥ LIVE in 4 of 5 start years)")
open(OUT, 'w').write('\n'.join(L) + '\n')
