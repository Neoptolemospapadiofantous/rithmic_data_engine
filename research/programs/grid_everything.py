#!/usr/bin/env python3
"""grid_everything.py — research/preregistered/2026-11-06_grid_everything.md. Read-only. Grid entries (limits k × R better) on the
cascade, weak-day long, 10:00 pair and gap-or-retest, from their walk-forward trade files (MAE decides the fill)."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
rng = np.random.default_rng(20261106); ALPHA = 0.0042
A_, R_ = FA.A, FA.R
FILES = {'cascade': ([f'{R_}/so_cascade__full.wf_trades.csv'], False), 'weak-day long': ([f'{R_}/weak_day_long__full.wf_trades.csv'], False),
         '10:00 pair': ([f'{A_}/pdm_mom__full.wf_trades.csv', f'{A_}/pdm_gap__full.wf_trades.csv'], True),
         'gap-or-retest': ([f'{A_}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv'], False)}
GRIDS = {'single entry': [(1.0, 0.0)], 'H1 ½ + ½ at 0.25R': [(0.5, 0.0), (0.5, 0.25)], 'H2 ½ + ½ at 0.5R': [(0.5, 0.0), (0.5, 0.5)],
         'H3 ⅓ + ⅓ 0.25R + ⅓ 0.5R': [(1 / 3, 0.0), (1 / 3, 0.25), (1 / 3, 0.5)]}
def load(paths, one_r):
    out = {}
    for p in paths:
        for r in csv.DictReader(open(p)):
            d, e = int(r['date']), int(float(r['entry_epoch']))
            sp, g, mae, mfe, atr = float(r['stop_pts']), float(r['gross_pts']), float(r['mae']), float(r['mfe']), float(r['atr'])
            if one_r and sp > 0 and mfe >= sp: g = sp
            if d not in out or e < out[d]['e']: out[d] = dict(e=e, sp=sp, g=g, mae=mae, k=FA.ATR_NOW / atr * FA.USD, stopped=sp > 0 and g <= -0.98 * sp)
    return out
def net(t, grid):
    tot = 0.0
    for w, kk in grid:
        if kk > 0 and not (t['sp'] > 0 and -t['mae'] >= kk * t['sp']): continue       # limit never reached
        tot += w * ((t['g'] + kk * t['sp']) - FA.COST - (FA.SLIP if t['stopped'] else 0.0)) * t['k']
    return tot
ERAS = (('2010-18', 20100101, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
for nm, (paths, one_r) in FILES.items():
    T = load(paths, one_r); days = sorted(T)
    print(f'\n== {nm}: {len(T)} trade days {days[0]} → {days[-1]}')
    base = {d: net(T[d], GRIDS['single entry']) for d in days}
    for g, grid in GRIDS.items():
        X = {d: net(T[d], grid) for d in days}
        fill = [st.mean(1.0 if (T[d]['sp'] > 0 and -T[d]['mae'] >= kk * T[d]['sp']) else 0.0 for d in days if d >= 20190101) for _, kk in grid if kk > 0]
        line = f'  {g:26}' + ''.join(f' | {e} ${st.mean([X[d] for d in days if lo <= d <= hi]):+7.1f}/trade-day' for e, lo, hi in ERAS)
        if g != 'single entry':
            per = [st.mean([X[d] - base[d] for d in days if lo <= d <= hi]) for _, lo, hi in ERAS[1:]]
            dd = np.array([X[d] - base[d] for d in days if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
            p = float((boot <= 0).mean())
            line += (f'\n  {"":26} limit fill rate 2019-26 ' + ', '.join(f'{100 * f:.0f} %' for f in fill) +
                     f' | vs single ${per[0]:+.1f} / ${per[1]:+.1f}  p {p:.4f} → {"PASS" if per[0] > 0 and per[1] > 0 and p <= ALPHA else "FAIL"}')
        print(line)
