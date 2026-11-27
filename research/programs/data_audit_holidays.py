#!/usr/bin/env python3
"""data_audit_holidays.py (2026-11-06): arm D trades on short RTH sessions (out/data_audit/part2.txt) split into US exchange holidays
(thin CME session, early close) vs other early closes vs short-data days; headline with and without them."""
import csv, datetime as dt, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
def nth(y, m, wd, n):
    x = dt.date(y, m, 1); x += dt.timedelta(days=(wd - x.weekday()) % 7); return x + dt.timedelta(weeks=n - 1)
def last(y, m, wd):
    x = dt.date(y, m + 1, 1) - dt.timedelta(days=1) if m < 12 else dt.date(y, 12, 31); return x - dt.timedelta(days=(x.weekday() - wd) % 7)
def easter(y):
    a = y % 19; b, c = divmod(y, 100); d, e = divmod(b, 4); f = (b + 8) // 25; g = (b - f + 1) // 3; h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4); l = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451; mo, dd = divmod(h + l - 7 * m + 114, 31); return dt.date(y, mo, dd + 1)
def obs(x): return x - dt.timedelta(days=1) if x.weekday() == 5 else x + dt.timedelta(days=1) if x.weekday() == 6 else x
HOL = set()
for y in range(2010, 2027):
    for x in (obs(dt.date(y, 1, 1)), nth(y, 1, 0, 3), nth(y, 2, 0, 3), easter(y) - dt.timedelta(days=2), last(y, 5, 0),
              obs(dt.date(y, 7, 4)), nth(y, 9, 0, 1), nth(y, 11, 3, 4), obs(dt.date(y, 12, 25))) + ((obs(dt.date(y, 6, 19)),) if y >= 2022 else ()):
        HOL.add(int(x.strftime('%Y%m%d')))
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
SESS = [d for d in sorted(AN) if d >= 20100701 and (d, 'RTH') in NQ]
rthn = {d: int((~np.isnan(NQ[(d, 'RTH')]['c'])).sum()) for d in SESS}
T = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_pullback/nq_break.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if d in AN and R > 0: T.append((d, float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d])))
hol = [(d, r) for d, r in T if d in HOL]; short = [(d, r) for d, r in T if d not in HOL and rthn.get(d, 390) < 385]
print(f'trades on US exchange holidays: {len(hol)} (R/trade {st.mean(r for _, r in hol) if hol else float("nan"):+.3f}) on {len({d for d, _ in hol})} days: {sorted({d for d, _ in hol})}')
print(f'trades on other short sessions (early closes, short-data days): {len(short)} (R/trade {st.mean(r for _, r in short) if short else float("nan"):+.3f})')
print(f'holidays in the cache WITH RTH bars: {sum(1 for d in SESS if d in HOL)}; without: {sum(1 for d in HOL if 20100701 <= d <= 20261105 and d not in set(SESS))}')
for nm, keep in (('all', lambda d: True), ('without holidays', lambda d: d not in HOL), ('without holidays + short + post-roll', None)):
    if keep is None:
        def tf(y, m): x = dt.date(y, m, 15); return x + dt.timedelta(days=(4 - x.weekday()) % 7)
        POST = {next(d for d in SESS if dt.date(d // 10000, d // 100 % 100, d % 100) > tf(y, m)) for y in range(2010, 2027) for m in (3, 6, 9, 12) if tf(y, m) < dt.date(2026, 11, 1)}
        keep = lambda d: d not in HOL and rthn.get(d, 390) >= 385 and d not in POST
    line = f'{nm:38}'
    for g, lo, hi in ERAS:
        v = [r for d, r in T if lo <= d <= hi and keep(d)]; ns = sum(1 for d in SESS if lo <= d <= hi and keep(d))
        line += f' | {g} {st.mean(v):+.3f} R/trade (n {len(v)}) {sum(v) / ns:+.4f}/session'
    print(line)
