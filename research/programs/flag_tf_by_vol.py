#!/usr/bin/env python3
"""flag_tf_by_vol.py — research/preregistered/2026-11-05_flag_tf_by_volatility.md. Read-only.
Pick the flag chart group (1-2 m vs 3-5 m) per day from the 09:30-09:44 range / volume vs the prior 20 sessions; judged on 2019-26."""
import csv, math, statistics as st
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}

def day_r(name):
    out = {}
    for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_tf_series/{name}.csv')):
        d = int(a[0]); s = abs(float(a[4]) - float(a[5]))
        if d not in ATR or s <= 0: continue
        net = float(a[9]) / s - (1.36 + (0.5 if a[11] in ('stop', 'trail') else 0.0)) / (s * 307.0 / ATR[d])
        out[d] = out.get(d, 0.0) + net
    return out
ALL, G12, G345 = day_r('tf_12345'), day_r('tf_12'), day_r('tf_345')

# 09:30-09:44 range and volume per session (ET wall-clock epochs)
orr, orv = {}, {}
for line in open(f'{ROOT}/data/edge_lab/cache/NQ.csv'):
    p = line.split(',')
    ep = int(p[0]); m = (ep % 86400) // 60
    if 570 <= m < 585:
        import time
        g = time.gmtime(ep); d = g.tm_year * 10000 + g.tm_mon * 100 + g.tm_mday
        h, l, v = float(p[2]), float(p[3]), float(p[5])
        r = orr.setdefault(d, [h, l]); r[0] = max(r[0], h); r[1] = min(r[1], l); orv[d] = orv.get(d, 0.0) + v
days = sorted(orr)
FEAT = {'VOLA': {}, 'VOLU': {}}
for i, d in enumerate(days):
    if i < 20: continue
    pr = [orr[x][0] - orr[x][1] for x in days[i - 20:i]]; pv = [orv[x] for x in days[i - 20:i]]
    if st.mean(pr) > 0: FEAT['VOLA'][d] = (orr[d][0] - orr[d][1]) / st.mean(pr)
    if st.mean(pv) > 0: FEAT['VOLU'][d] = orv[d] / st.mean(pv)

SESS = [d for d in days if d >= 20100701 and d in ATR]   # every session the rule could trade (0 R on a day with no flag)
def res(src, d): return src.get(d, 0.0)
def mean_day(choice, lo, hi):
    v = [choice(d) for d in SESS if lo <= d <= hi]
    return st.mean(v), len(v)
PER = (('2010-18', 20100701, 20181231), ('2019-26', 20190101, 20261231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
rng = np.random.default_rng(20261105)
print(f'sessions {len(SESS)}; flag-days: all {sum(1 for d in SESS if d in ALL)}, 1-2 m {sum(1 for d in SESS if d in G12)}, '
      f'3-5 m {sum(1 for d in SESS if d in G345)}\n')
for fname, F in FEAT.items():
    tr = [F[d] for d in SESS if d <= 20181231 and d in F]; thr = st.median(tr)
    hi_big = lambda d: res(G345 if F.get(d, thr) >= thr else G12, d)    # high → 3-5 m
    hi_small = lambda d: res(G12 if F.get(d, thr) >= thr else G345, d)  # high → 1-2 m
    a, _ = mean_day(hi_big, 20100701, 20181231); b, _ = mean_day(hi_small, 20100701, 20181231)
    rule, mapping = (hi_big, 'high → 3-5 m, low → 1-2 m') if a >= b else (hi_small, 'high → 1-2 m, low → 3-5 m')
    print(f'=== {fname}: threshold (2010-18 median) {thr:.3f}; mapping chosen on 2010-18: {mapping} ({max(a, b):+.4f} vs {min(a, b):+.4f} R/day)')
    for g, lo, hi in PER:
        r_, n = mean_day(rule, lo, hi); al, _ = mean_day(lambda d: res(ALL, d), lo, hi)
        s12, _ = mean_day(lambda d: res(G12, d), lo, hi); s345, _ = mean_day(lambda d: res(G345, d), lo, hi)
        print(f'  {g}: RULE {r_:+.4f}  ALL {al:+.4f}  ALWAYS 1-2 {s12:+.4f}  ALWAYS 3-5 {s345:+.4f}  R/session  (n {n})')
    test = [d for d in SESS if d >= 20190101]
    a12 = np.array([res(G12, d) for d in test]); a345 = np.array([res(G345, d) for d in test])
    obs = st.mean(rule(d) for d in test)
    null = [np.where(rng.random(len(test)) < 0.5, a12, a345).mean() for _ in range(5000)]
    p = float((np.array(null) >= obs).mean())
    def ok(lo, hi):
        r_, _ = mean_day(rule, lo, hi); al, _ = mean_day(lambda d: res(ALL, d), lo, hi)
        best = max(mean_day(lambda d: res(G12, d), lo, hi)[0], mean_day(lambda d: res(G345, d), lo, hi)[0])
        return r_ > al and r_ > best
    verdict = ok(20190101, 20221231) and ok(20230101, 20261231) and p <= 0.025
    print(f'  RANDOM chart group per day (5,000): rule beats it with p = {p:.4f}  →  {"PASS" if verdict else "FAIL"}')
    print('  descriptive, by tercile of the feature (2010-26 R/session): ' + ' | '.join(
        f'{nm}: 1-2 m {st.mean(res(G12, d) for d in D):+.3f} · 3-5 m {st.mean(res(G345, d) for d in D):+.3f} · all {st.mean(res(ALL, d) for d in D):+.3f}'
        for nm, D in zip(('low', 'mid', 'high'), np.array_split(sorted((d for d in SESS if d in F), key=lambda d: F[d]), 3))))
    print()
