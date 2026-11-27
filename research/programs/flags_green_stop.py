#!/usr/bin/env python3
"""flags_green_stop.py — research/preregistered/2026-11-04_flags_green_stop.md. Read-only."""
import csv, statistics as st, numpy as np, datetime as dt
import lottery_accounts as LA
IN = f'{LA.ROOT}/research/programs/inputs_20261019'
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{IN}/nq_atr_edge_lab.csv'))}
T = {}
for r in csv.DictReader(open(f'{IN}/flag_wickentry_full.csv')):
    if r['session'] != 'NY' or r['chart'] not in '12345': continue
    d = int(r['trade_day']); a = ATR.get(d)
    if not a: continue
    k = 307.0 / a; hm = int(r['entry_time'][:2]) * 60 + int(r['entry_time'][3:])
    w = 'H1' if 570 <= hm < 630 else ('H2' if 630 <= hm < 690 else None)
    if not w: continue
    ex = r['exit_date'] + ' ' + r['exit_time']; en = r['entry_date'] + ' ' + r['entry_time']
    net = float(r['pts']) * k - 1.36 - (0.5 if r['exit_reason'] == 'stop' else 0)
    T.setdefault((r['exit_mode'], w, d), []).append((en, ex, net * 2.0, -float(r['risk_pts']) * k * 2.0))   # $ per MNQ
def day(trs, rule):
    trs = sorted(trs); last = ''; pnl = 0.0; low = 0.0; n = 0
    for en, ex, net, risk in trs:
        if en < last: continue
        low = min(low, pnl + risk); pnl += net; n += 1; last = ex
        if rule == 'FIRST': break
        if rule.startswith('GREEN') and (pnl > 0 or n >= int(rule[-1])): break
    return pnl, low, n
RULES = ['ALL', 'FIRST', 'GREEN2', 'GREEN3']
D = {}
for (mode, w, d), trs in T.items():
    for rule in RULES: D.setdefault((mode, w, rule), {})[d] = day(trs, rule)
PERS = (('2011-18', 20110101, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20261231))
print('per trading day with a flag, 3 MNQ, $ net: mean / % green days / flags a day / days a year')
best = {}
for mode in ('trail', 'measured move'):
    for w in ('H1', 'H2'):
        for rule in RULES:
            X = D[(mode, w, rule)]; cells = []; ok = True
            for g, lo, hi in PERS:
                v = [x for d, x in X.items() if lo <= d <= hi]; yrs = len({d // 10000 for d in X if lo <= d <= hi}) or 1
                m = 3 * np.mean([p for p, _, _ in v]); ok &= m > 0
                cells.append(f'{g} ${m:+6.1f} {100*np.mean([p > 0 for p, _, _ in v]):3.0f}% {np.mean([n for *_, n in v]):.2f} {len(v)/yrs:4.0f}/yr')
            print(f'  {mode:13} {w} {rule:6} | ' + ' | '.join(cells) + ('  ← positive all periods' if ok else ''))
            if ok: best.setdefault(w, []).append((mode, rule, 3 * np.mean([p for d, (p, _, _) in X.items() if 20190101 <= d <= 20241231])))
# accounts
YMD = {key: {y: st.mean(p for d, (p, _, _) in X.items() if d // 10000 == y) for y in {d // 10000 for d in X}} for key, X in D.items()}
def fbook(key, s):
    X = D[key]
    def b(d, acct):
        if d not in X: return None
        p, low, _ = X[d]; return (p * s - (1 - LA.KEEP[0]) * YMD[key][d // 10000] * s, low * s)
    return b
cands = [(w, m, r) for w, L in best.items() for m, r, _ in sorted(L, key=lambda x: -x[2])[:2]]
print('\ncells taken to the account test (positive in all periods, top 2 per window by 2019-24):', cands)
mk = LA.make; G2 = mk(['gor075'], 2)
PAIRS = {'2 × M (plan)': [(mk(LA.M, 3), G2)] * 2}
for w, m, r in cands:
    PAIRS[f'2 × {w} {m} {r}, funded same'] = [(fbook((m, w, r), 3), fbook((m, w, r), 2))] * 2
    PAIRS[f'2 × {w} {m} {r}, funded gap retest'] = [(fbook((m, w, r), 3), G2)] * 2
    PAIRS[f'M + {w} {m} {r}'] = [(mk(LA.M, 3), G2), (fbook((m, w, r), 3), G2)]
for keep in (0.5, 0.0):
    LA.KEEP[0] = keep; print(f'\n######## edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
    for g, lo, hi, H, step in LA.PER:
        S = LA.starts(lo, hi, H, step); print(f'== {g} ({len(S)} starts)')
        for nm, b in PAIRS.items(): print(f'  {nm:52} {LA.fmt(LA.summ([LA.port(i, H, b) for i in S]))}', flush=True)
