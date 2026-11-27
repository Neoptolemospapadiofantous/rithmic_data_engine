#!/usr/bin/env python3
"""flag_pullback_score.py — research/preregistered/2026-11-06_flag_pullback_entry.md. Read-only.
Scores out/flag_pullback/{nq,es}_{break,wickmid,flagmid}.csv (wick_flag_replay of arm D with wf_entry): net R per trade and per session
(missed = 0) at today's cost and at real cost, eras, paired session bootstrap vs the break."""
import csv, math, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/flag_pullback'
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
rng = np.random.default_rng(20261106)
def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')
for sym in ('NQ', 'ES'):
    D = G.load(sym); ATR = G.atr_series(D); now = ATR[max(ATR)]
    sess = [d for d in sorted(ATR) if d >= 20100701]
    T = {}
    for m in ('break', 'wickmid', 'flagmid'):
        rows = []
        for a in csv.reader(open(f'{OUT}/{sym.lower()}_{m}.csv')):
            d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
            if d not in ATR or R <= 0: continue
            c = 1.36 + (0.5 if a[11] == 'stop' else 0.0)
            rows.append(dict(d=d, today=float(a[9]) / R - c / (R * now / ATR[d]), real=float(a[9]) / R - c / R, why=a[11]))
        T[m] = rows
    print(f'##### {sym} (today ATR {now:.0f})')
    for m, rows in T.items():
        print(f'  {m:8} {len(rows)} trades, target {100 * sum(r["why"] == "target" for r in rows) / len(rows):.0f} %  per trade (today cost): ' +
              '  '.join(f'{g} {st.mean([r["today"] for r in rows if lo <= r["d"] <= hi]):+.3f}' for g, lo, hi in ERAS) +
              '   real cost 2019-26 ' + f'{st.mean([r["real"] for r in rows if r["d"] >= 20190101]):+.3f}')
    def per_sess(rows, key):
        s = dict.fromkeys(sess, 0.0)
        for r in rows: s[r['d']] = s.get(r['d'], 0.0) + r[key]
        return s
    for key in ('today', 'real'):
        B = per_sess(T['break'], key)
        for m in ('wickmid', 'flagmid'):
            V = per_sess(T[m], key); line = f'  {m:8} − break per SESSION ({key} cost): '
            for g, lo, hi in ERAS:
                dd = [V[d] - B[d] for d in sess if lo <= d <= hi]; line += f'{g} {st.mean(dd):+.4f}  '
            dd = np.array([V[d] - B[d] for d in sess if d >= 20190101])
            boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)]); p = float((boot <= 0).mean())
            print(line + f'| 2019-26 {dd.mean():+.4f}, bootstrap p(≤ 0) {p:.4f}')
