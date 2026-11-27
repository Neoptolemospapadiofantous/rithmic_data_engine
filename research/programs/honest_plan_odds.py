#!/usr/bin/env python3
"""honest_plan_odds.py — research/preregistered/2026-11-03_honest_plan_odds.md. Read-only."""
import io, contextlib, statistics as st, copy
src = open('/home/theone/Desktop/rithmic_engine/research/programs/plan_tests_20261103.py').read().split("L50 = PRODUCTS['LFlex50']")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
L50 = PRODUCTS['LFlex50']; ORIG = {k: {d: list(v) for d, v in L.items()} for k, L in LEGS.items()}
MEAN = {k: st.mean(x[0] for d, v in L.items() if d <= 20241231 for x in v) for k, L in ORIG.items()}
print('leg mean net pts/trade 2010-24:', {k: round(v, 2) for k, v in MEAN.items()})
def set_legs(extra_cost=0.0, keep=1.0):
    for k, L in ORIG.items():
        LEGS[k] = {d: [(n - extra_cost - (1 - keep) * MEAN[k], m, f) for n, m, f in v] for d, v in L.items()}
for lab, ec, kp in (('as simulated', 0, 1), ('17: +0.5 pt cost', 0.5, 1), ('17: +1.5 pt cost (stress)', 1.5, 1),
                    ('18: edge kept 50 %', 0, 0.5), ('18: edge kept 34 %', 0, 0.34), ('17+18: +0.5 pt, kept 50 %', 0.5, 0.5),
                    ('17+18: +0.5 pt, kept 34 %', 0.5, 0.34)):
    set_legs(ec, kp); report(lab, P=L50, qe=4, qf=1)
