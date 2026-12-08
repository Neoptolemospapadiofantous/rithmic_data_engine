#!/usr/bin/env python3
"""flag_eval_r_grid_stress.py — addendum to research/preregistered/2026-12-08_flag_eval_r_grid.md (descriptive, run after the grid was seen).
The grid's 2 NQ column at the slippage the live bot measured (3-4 ticks on entries), and by start year with the stop size of each year.
→ out/flag_eval_r_grid_stress.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/flag_eval_r_grid.py').read()
exec(src[:src.index("say('# Evaluation pass rate by flag target")])
OUT = f'{ROOT}/research/programs/out/flag_eval_r_grid_stress.txt'; LN.clear()
say('# Addendum: the evaluation grid at measured slippage and by year — descriptive')
say('\n## Pass % at 2 NQ by slippage per side (the live bot measured 3-4 ticks on all 6 of its entries)')
for slip in (1, 2, 4, 6):
    say(f'  {slip} tick(s): ' + ' · '.join(f'{lab} {100*cell(STARTS, row, 2, slip)["p"]:.1f}%' for lab, row in (('RULE', 'rule'), ('NONE', None), ('6 R', 6.0), ('4 R', 4.0), ('3 R', 3.0), ('2 R', 2.0))))
say('\n## By start year: stop size of the year\'s flags, and the RULE pass % at 1 / 2 NQ (4 ticks)')
yr = T.date.values // 10000
for y in sorted(set(yr)):
    st = [s for s in STARTS if s // 10000 == y]; rk = np.array([PATH[i][3] for i in range(len(T)) if yr[i] == y and PATH[i] is not None])
    if not st or not len(rk): continue
    a1 = cell(st, 'rule', 1, 4); a2 = cell(st, 'rule', 2, 4); b2 = cell(st, 'rule', 2, 1)
    say(f'  {y}: flags {len(rk):3d} · stop median {np.median(rk):5.1f} pts (= ${np.median(rk)*40:,.0f} at 2 NQ) · pass 2 NQ {100*a2["p"]:5.1f}% (1 tick {100*b2["p"]:5.1f}%), fail {100*a2["f"]:5.1f}%, median {a2["med"]:.0f} sessions · pass 1 NQ {100*a1["p"]:5.1f}%, fail {100*a1["f"]:5.1f}%')
open(OUT, 'w').write('\n'.join(LN) + '\n')
