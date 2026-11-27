#!/usr/bin/env python3
"""flags_green_until.py — amendment 2 of research/preregistered/2026-11-04_flags_green_stop.md. Read-only."""
import csv, math, statistics as st, numpy as np
import lottery_accounts as LA
IN = f'{LA.ROOT}/research/programs/inputs_20261019'
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{IN}/nq_atr_edge_lab.csv'))}
T = {}
for r in csv.DictReader(open(f'{IN}/flag_wickentry_full.csv')):
    if r['session'] != 'NY' or r['chart'] not in '12345': continue
    d = int(r['trade_day']); hm = int(r['entry_time'][:2]) * 60 + int(r['entry_time'][3:])
    if not (570 <= hm < 660) or d not in ATR: continue
    k = 307.0 / ATR[d]; net = float(r['pts']) * k - 1.36 - (0.5 if r['exit_reason'] == 'stop' else 0)
    T.setdefault((r['exit_mode'], d), []).append((r['entry_date'] + ' ' + r['entry_time'], r['exit_date'] + ' ' + r['exit_time'], net * 2, -float(r['risk_pts']) * k * 2))
def day(trs, rule, s=3):
    last = ''; pnl = low = 0.0; n = 0
    for en, ex, net, risk in sorted(trs):
        if en < last: continue
        low = min(low, pnl + risk * s); pnl += net * s; n += 1; last = ex
        if rule == 'FIRST': break
        if rule.startswith('GREEN') and pnl > 0: break
        if rule.endswith('$300') and pnl <= -300: break
        if rule.endswith('$600') and pnl <= -600: break
    return pnl, low, n
RULES = ['ALL', 'FIRST', 'GREEN-UNTIL', 'GREEN-UNTIL stop $300', 'GREEN-UNTIL stop $600']
D = {(m, r): {d: day(trs, r) for (mm, d), trs in T.items() if mm == m} for m in ('trail', 'measured move') for r in RULES}
print('09:30-11:00 NY 1-5m flags, 3 MNQ, $ net per flag-day')
for (m, r), X in D.items():
    v = np.array([p for p, _, _ in X.values()]); t = v.mean() / (v.std(ddof=1) / math.sqrt(len(v)))
    yr = {}
    for d, (p, _, _) in X.items(): yr[d // 10000] = yr.get(d // 10000, 0) + p
    per = lambda a, b: np.mean([p for d, (p, _, _) in X.items() if a <= d <= b])
    print(f'  {m:13} {r:22} ${v.mean():+6.1f} green {100*np.mean(v > 0):3.0f}% flags/day {np.mean([n for *_, n in X.values()]):.2f} t {t:+.2f} '
          f'yrs+ {sum(x > 0 for x in yr.values())}/{len(yr)} worst ${v.min():+.0f} | 11-18 {per(20110101,20181231):+6.1f} 19-24 {per(20190101,20241231):+6.1f} 25-26 {per(20250101,20261231):+6.1f}')
YMD = {key: {y: st.mean(p for d, (p, _, _) in X.items() if d // 10000 == y) for y in {d // 10000 for d in X}} for key, X in D.items()}
def fbook(key, s):   # D is at 3 MNQ → scale
    X = D[key]
    def b(d, acct):
        if d not in X: return None
        p, low, _ = X[d]; f = s / 3; return ((p - (1 - LA.KEEP[0]) * YMD[key][d // 10000]) * f, low * f)
    return b
mk = LA.make; G2 = mk(['gor075'], 2); P = {'2 × M (plan)': [(mk(LA.M, 3), G2)] * 2}
for m in ('trail', 'measured move'):
    for r in ('GREEN-UNTIL', 'GREEN-UNTIL stop $300'):
        P[f'2 × {m} {r}, funded same'] = [(fbook((m, r), 3), fbook((m, r), 2))] * 2
        P[f'2 × {m} {r}, funded gap retest'] = [(fbook((m, r), 3), G2)] * 2
        P[f'M + {m} {r}'] = [(mk(LA.M, 3), G2), (fbook((m, r), 3), G2)]
for keep in (0.5, 0.0):
    LA.KEEP[0] = keep; print(f'\n######## edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
    for g, lo, hi, H, step in LA.PER:
        S = LA.starts(lo, hi, H, step); print(f'== {g} ({len(S)} starts)')
        for nm, b in P.items(): print(f'  {nm:56} {LA.fmt(LA.summ([LA.port(i, H, b) for i in S]))}', flush=True)
