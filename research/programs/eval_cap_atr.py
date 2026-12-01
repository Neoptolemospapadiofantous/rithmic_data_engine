#!/usr/bin/env python3
"""eval_cap_atr.py — research/preregistered/2026-11-30_eval_cap_atr.md. Read-only research.
The live evaluation with the 30-pt stop cap replaced by a cap in ATR units. Runs the shared code of eval_abc.py with that one line
changed. → out/eval_cap_atr.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_abc.py').read()
src = src[:src.index("say(); say('A — ACCOUNT LEVEL')")]
for a, b in (("out/eval_abc.txt'", "out/eval_cap_atr.txt'"), ("out/eval_abc'", "out/eval_cap_atr'"),
             ("EVALUATION PASS RATE — GROUPS A, B, C", "EVALUATION — THE STOP CAP IN ATR UNITS INSTEAD OF 30 POINTS"),
             ("if r.risk > 30: continue", "if r.risk > (pol['cap'][i] if pol.get('cap') is not None else 30): continue")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(src)                                                     # stops with VERDICT: INVALID (written to this program's output) when LIVE (30 pts) is not reproduced

N = len(LV.rows); ATR = np.array([SN.atr.get(r.date, np.nan) for r in LV.rows]); RISK = np.array([r.risk for r in LV.rows]); DT = np.array([r.date for r in LV.rows])
def cap(k): return np.where(ATR == ATR, k * ATR, 30.0)        # no ATR yet → the live 30 pts
def skipped(c):
    out = []
    for nm, (lo, hi) in PER.items():
        m = (DT >= lo) & (DT <= (20261127 if nm == 'RECENT' else hi)); out.append(f'{100*(RISK[m] > c[m]).mean():.0f} %')
    return ' / '.join(out)
say(); say('share of flags skipped by the cap, MAIN / RECENT:')
say(f"  30 pts (live): {skipped(np.full(N, 30.0))}")
for k in (0.06, 0.08, 0.10, 0.12, 0.15): say(f'  {k:.2f} ATR: {skipped(cap(k))}')
r0 = run(LV, {'cap': np.full(N, 1e9)}); say(); say(f"no cap at all, 20 MNQ (reported): MAIN {100*r0['MAIN'][0]:.0f} % · RECENT {100*r0['RECENT'][0]:.0f} %")
say(); say(HDR)
for k in (0.06, 0.08, 0.10, 0.12, 0.15): judge(f'cap {k:.2f} ATR, 20 MNQ', LV, {'cap': cap(k)})
QV = np.minimum(20, np.maximum(1, np.floor(1000.0 / (RISK * 2.0)))).astype(int)
for k in (0.10, 0.12, 0.15): judge(f'cap {k:.2f} ATR, stop risk ≤ $1,000', LV, {'cap': cap(k), 'qv': QV})
say()
say(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of ' + str(NJ) + ' — ' + '; '.join(WIN) if WIN else 'FAIL 0 of ' + str(NJ)} "
    f"(bar: +5 points on MAIN and RECENT, median sessions ≤ LIVE + 5, ≥ LIVE in 4 of 5 start years)")
open(OUT, 'w').write('\n'.join(L) + '\n')
