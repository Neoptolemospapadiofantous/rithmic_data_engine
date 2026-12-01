#!/usr/bin/env python3
"""eval_last_entry.py — research/preregistered/2026-11-30_eval_last_entry.md. Read-only research.
The live evaluation with flag entries ending before 11:15 / 11:00 / 10:45 / 10:30 instead of 11:30. Runs the shared code of
eval_abc.py unchanged. → out/eval_last_entry.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_abc.py').read()
src = src[:src.index("say(); say('A — ACCOUNT LEVEL')")]
for a, b in (("out/eval_abc.txt'", "out/eval_last_entry.txt'"), ("out/eval_abc'", "out/eval_last_entry'"),
             ("EVALUATION PASS RATE — GROUPS A, B, C", "EVALUATION — ENDING FLAG ENTRIES EARLIER THAN 11:30")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(src)                                                     # stops with VERDICT: INVALID (written to this program's output) when LIVE is not reproduced

M0 = np.array([r.m0 for r in LV.rows]); DT = np.array([r.date for r in LV.rows])
CUT = [(675, '11:15'), (660, '11:00'), (645, '10:45'), (630, '10:30')]
say(); say('share of flags each cut-off removes, MAIN / RECENT:')
for c, lab in CUT:
    out = []
    for nm, (lo, hi) in PER.items():
        m = (DT >= lo) & (DT <= (20261127 if nm == 'RECENT' else hi)); out.append(f'{100*(M0[m] >= c).mean():.0f} %')
    say(f'  last entry before {lab}: ' + ' / '.join(out))
say(); say(HDR)
for c, lab in CUT: judge(f'last entry before {lab}', LV, {'keep': M0 < c}, twin=('flags', M0 < c))
say()
say(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of ' + str(NJ) + ' — ' + '; '.join(WIN) if WIN else 'FAIL 0 of ' + str(NJ)} "
    f"(bar: +5 points on MAIN and RECENT, median sessions ≤ LIVE + 5, ≥ LIVE in 4 of 5 start years, ≥ 95th pct of random)")
open(OUT, 'w').write('\n'.join(L) + '\n')
