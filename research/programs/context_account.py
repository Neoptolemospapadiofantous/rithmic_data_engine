#!/usr/bin/env python3
"""context_account.py — part B of research/preregistered/2026-11-03_context_takeskip.md. Read-only.
Book M on Lucid Flex 50K (eval 3 / funded 2, DLL fix) with take/skip filters on the legs."""
import csv, statistics as st
src = open('/home/theone/Desktop/rithmic_engine/research/programs/payout_levers_flex.py').read()
exec(src[:src.index("PER = (('2019-24'")])          # account(), LEG, ORIG, shrink(), SES, F
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
NEW = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/ctx/reports'
def takes(path): return {int(r['date']) for r in csv.DictReader(open(path)) if r['take'] == '1'}
TK = {'pair': takes(f'{FULL}/pdm_mom__full__meta_live.trades.csv') | takes(f'{FULL}/pdm_gap__full__meta_live.trades.csv'),
      'weak': takes(f'{FULL}/weak_day_long__full__meta_live.trades.csv'),
      'cascade': takes(f'{NEW}/so_cascade__full__meta_live.trades.csv'),
      'gor075': takes(f'{NEW}/hw_gap_or_retest_rr075_s1__full__meta_live.trades.csv'),
      'gor075_by_gor': take}                     # the PASSING gap_or_retest model's days, applied to the funded leg
# model predictions exist only from its first walk-forward year; before that every leg trades unfiltered
FIRST = {k: min(v) for k, v in TK.items()}
BASE = {k: dict(v) for k, v in ORIG.items()}
def apply(filters, keep):
    shrink(keep)
    for leg, key in filters.items():
        LEG[leg] = {d: v for d, v in LEG[leg].items() if d < FIRST[key] or d in TK[key]}
VERS = {'book M, no filter': {}, 'eval legs filtered (pair, cascade, weak)': {'pair': 'pair', 'cascade': 'cascade', 'weak': 'weak'},
        'funded filtered by its own model': {'gor075': 'gor075'}, 'funded filtered by the PASSING gap-retest model': {'gor075': 'gor075_by_gor'},
        'everything filtered (funded by the passing model)': {'pair': 'pair', 'cascade': 'cascade', 'weak': 'weak', 'gor075': 'gor075_by_gor'}}
print('first walk-forward prediction year per filter:', {k: v // 10000 for k, v in FIRST.items()})
print('Lucid Flex 50K × book M, eval 3 / funded 2, start every 5th session, 12 months: ≤3mo % / never % / EV $')
for keep in (1.0, 0.5, 0.0):
    print(f'\n== edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
    for vn, fl in VERS.items():
        apply(fl, keep); row = []
        for g, lo, hi in (('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20251031)):
            R = [account(i) for i in range(0, len(SES), 5) if lo <= SES[i] <= hi]
            paid = [sum(a for _, a in e if a > 0) for e in R]; fees = [-sum(a for _, a in e if a < 0) for e in R]
            first = [min([t for t, a in e if a > 0], default=None) for e in R]; n = len(R)
            row.append(f"{g}: {100*sum(x is not None and x <= 63 for x in first)/n:3.0f} / {100*sum(p == 0 for p in paid)/n:3.0f} / {st.mean(p - f for p, f in zip(paid, fees)):+6.0f}")
        print(f'  {vn:52} ' + ' | '.join(row), flush=True)
