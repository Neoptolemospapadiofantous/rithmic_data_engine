#!/usr/bin/env python3
"""flag_highwr.py — research/preregistered/2026-11-06_flag_high_winrate.md. Read-only, descriptive: win rate and net R of the flags with
small targets (0.25 / 0.5 × R) vs the measured move, every chart, 09:45-15:00, gap side / both sides, first two a day."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
import numpy as np
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out'
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
days = sorted(d for (d, s) in NQ if s == 'RTH'); SESS = [d for d in sorted(AN) if (d, 'RTH') in NQ]
def lastc(d):
    c = NQ[(d, 'RTH')]['c']; c = c[~np.isnan(c)]; return c[-1] if len(c) else np.nan
GAP = {}
for i, d in enumerate(days):
    if i and d in AN: GAP[d] = NQ[(d, 'RTH')]['o'][0] - lastc(days[i - 1])
def load(pattern):
    T = []
    for tf in range(1, 6):
        for a in csv.reader(open(pattern.format(tf=tf))):
            d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
            if d not in AN or d not in GAP or sp <= 0: continue
            h, m = map(int, a[3].split(':')); di = 1 if a[2] == 'LONG' else -1
            T.append(dict(d=d, k=h * 60 + m, tf=tf, gap=di * GAP[d] > 0, win=a[11] == 'target', pts=float(a[9]), sp=sp,
                          r=float(a[9]) / sp - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (sp * NOW / AN[d])))
    T.sort(key=lambda t: (t['d'], t['k'], t['tf'])); return T
def first2(T):
    out, n = [], {}
    for t in T:
        if n.get(t['d'], 0) < 2: out.append(t); n[t['d']] = n.get(t['d'], 0) + 1
    return out
for nm, pat in (('target 0.25 R', f'{P}/flag_highwr/tgt25_tf{{tf}}.csv'), ('target 0.5 R', f'{P}/flag_highwr/tgt50_tf{{tf}}.csv'),
                ('measured move (bot)', f'{P}/flag_daily2/all_tf{{tf}}.csv')):
    T = load(pat)
    for side, sel in (('both sides', lambda t: True), ('gap side', lambda t: t['gap'])):
        X = first2([t for t in T if sel(t)])
        line = f'{nm:20} {side:10} first two a day'
        for g, lo, hi in (('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231)):
            v = [t for t in X if lo <= t['d'] <= hi]; ns = len([d for d in SESS if lo <= d <= hi])
            wins = [t for t in v if t['win']]
            line += (f' | {g} {len(v) / ns:.2f}/day win {100 * len(wins) / len(v):4.1f}% R/trade {st.mean(t["r"] for t in v):+.3f}'
                     f' avg win {st.mean(t["r"] for t in wins) if wins else float("nan"):+.2f} R')
        print(line)
print('\n$ per trade at today\'s cost: a win of 0.25 R is $100 only at $400 risk per trade (e.g. 10 MNQ on a 20-pt stop); a loss then costs ≈ $400-430.')
