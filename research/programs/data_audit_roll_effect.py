#!/usr/bin/env python3
"""data_audit_roll_effect.py (2026-11-06): arm D's headline with and without the 62 post-roll sessions (their gap carries the contract
spread + the missing expiry Friday — out/data_audit/roll.txt). Net R at today's cost, per trade and per session, by era."""
import csv, datetime as dt, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
days = sorted(d for (d, s) in NQ if s == 'RTH')
def tf(y, m): x = dt.date(y, m, 15); return x + dt.timedelta(days=(4 - x.weekday()) % 7)
POST = {next(d for d in days if dt.date(d // 10000, d // 100 % 100, d % 100) > tf(y, m)) for y in range(2010, 2027) for m in (3, 6, 9, 12)
        if tf(y, m) < dt.date(2026, 11, 1)}
SESS = [d for d in sorted(AN) if d >= 20100701 and (d, 'RTH') in NQ]
T = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_pullback/nq_break.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if d in AN and R > 0: T.append((d, a[2], float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d])))
for nm, keep in (('all sessions', lambda d: True), ('without post-roll sessions', lambda d: d not in POST)):
    line = f'{nm:28}'
    for g, lo, hi in ERAS:
        v = [r for d, _, r in T if lo <= d <= hi and keep(d)]; ns = sum(1 for d in SESS if lo <= d <= hi and keep(d))
        line += f' | {g} {st.mean(v):+.3f} R/trade (n {len(v)}), {sum(v) / ns:+.4f} R/session'
    print(line)
pr = [(d, s, r) for d, s, r in T if d in POST]
print(f'post-roll trades: {len(pr)}, R/trade {st.mean(r for *_, r in pr):+.3f}; long {sum(s == "LONG" for _, s, _ in pr)} / short {sum(s == "SHORT" for _, s, _ in pr)}; '
      f'2023-26: ' + ', '.join(f'{d} {s} {r:+.2f}' for d, s, r in pr if d >= 20230101))
