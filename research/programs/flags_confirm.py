#!/usr/bin/env python3
"""flags_confirm.py — amendment of research/preregistered/2026-11-04_flags_green_stop.md. Read-only.
First-hour 1-5m flags with confirmations C1 gap, C2 VIX fell, C3 VWAP 30-min slope, C4 VWAP side, C5 any 2, C6 gap + slope."""
import csv, bisect, numpy as np, pandas as pd, statistics as st
import lottery_accounts as LA
IN = f'{LA.ROOT}/research/programs/inputs_20261019'
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{IN}/nq_atr_edge_lab.csv'))}
a = pd.read_csv(f'{LA.ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 2, 3, 4, 5]).to_numpy(float)
t = a[:, 0].astype(np.int64); dd = t // 86400; mod = (t % 86400) // 60
sel = (mod >= 570) & (mod < 690); VW = {}; PX = {}
for dday in np.unique(dd[sel]):
    idx = np.nonzero((dd == dday) & sel)[0]
    tp = (a[idx, 1] + a[idx, 2] + a[idx, 3]) / 3; v = np.maximum(a[idx, 4], 1e-9)
    vw = np.cumsum(tp * v) / np.cumsum(v); key = int(pd.Timestamp(int(dday), unit='D').strftime('%Y%m%d'))
    VW[key] = dict(zip(mod[idx].tolist(), vw.tolist())); PX[key] = dict(zip(mod[idx].tolist(), a[idx, 3].tolist()))
from top_stocks_direction import O930, C1559, NQD
def gap(d):
    j = bisect.bisect_left(NQD, d); return int(np.sign(O930[d] - C1559[NQD[j - 1]])) if j >= 1 and d in O930 else 0
T = {}
for r in csv.DictReader(open(f'{IN}/flag_wickentry_full.csv')):
    if r['session'] != 'NY' or r['chart'] not in '12345': continue
    d = int(r['trade_day']); hm = int(r['entry_time'][:2]) * 60 + int(r['entry_time'][3:])
    if not (570 <= hm < 630) or d not in ATR or d not in VW: continue
    s = 1 if r['side'] == 'bull' else -1; vw = VW[d]; m0 = hm - 1          # last COMPLETED minute before entry
    if m0 not in vw: continue
    c = {'C1 gap': gap(d) == s, 'C2 VIX fell': LA.vfell(d), 'C3 VWAP slope': s * (vw[m0] - vw.get(max(570, m0 - 30), vw[m0])) > 0,
         'C4 VWAP side': s * (PX[d][m0] - vw[m0]) > 0}
    c['C5 any2'] = sum(c.values()) >= 2; c['C6 gap+slope'] = c['C1 gap'] and c['C3 VWAP slope']; c['none'] = True
    k = 307.0 / ATR[d]; net = float(r['pts']) * k - 1.36 - (0.5 if r['exit_reason'] == 'stop' else 0)
    T.setdefault((r['exit_mode'], d), []).append((r['entry_date'] + ' ' + r['entry_time'], r['exit_date'] + ' ' + r['exit_time'], net * 2, -float(r['risk_pts']) * k * 2, c))
CONF = ['none', 'C1 gap', 'C2 VIX fell', 'C3 VWAP slope', 'C4 VWAP side', 'C5 any2', 'C6 gap+slope']
def day(trs, conf, rule):
    last = ''; pnl = low = 0.0; n = 0
    for en, ex, net, risk, c in sorted(trs, key=lambda x: x[0]):
        if en < last or not c[conf]: continue
        low = min(low, pnl + risk); pnl += net; n += 1; last = ex
        if rule == 'FIRST': break
    return (pnl, low, n) if n else None
D = {}
for (mode, d), trs in T.items():
    for conf in CONF:
        for rule in ('FIRST', 'ALL'):
            x = day(trs, conf, rule)
            if x: D.setdefault((mode, conf, rule), {})[d] = x
PERS = (('2011-18', 20110101, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20261231))
print('first-hour flags with a confirmation, 3 MNQ, $ net per flag-day: mean / % green / days a year')
cand = []
for mode in ('trail', 'measured move'):
    for conf in CONF:
        for rule in ('FIRST', 'ALL'):
            X = D.get((mode, conf, rule), {}); cells = []; ok = True
            for g, lo, hi in PERS:
                v = [p for d, (p, _, _) in X.items() if lo <= d <= hi]; yrs = len({d // 10000 for d in X if lo <= d <= hi}) or 1
                m = 3 * np.mean(v) if v else float('nan'); ok &= bool(v) and m > 0
                cells.append(f'{g} ${m:+6.1f} {100*np.mean([p > 0 for p in v]) if v else 0:3.0f}% {len(v)/yrs:3.0f}/yr')
            print(f'  {mode:13} {conf:14} {rule:5} | ' + ' | '.join(cells) + ('  ← all periods +' if ok else ''), flush=True)
            if ok and conf != 'none': cand.append(((mode, conf, rule), 3 * np.mean([p for d, (p, _, _) in X.items() if 20190101 <= d <= 20241231])))
cand = [k for k, _ in sorted(cand, key=lambda x: -x[1])[:3]]
YMD = {key: {y: st.mean(p for d, (p, _, _) in X.items() if d // 10000 == y) for y in {d // 10000 for d in X}} for key, X in D.items()}
def fbook(key, s):
    X = D[key]
    def b(d, acct):
        if d not in X: return None
        p, low, _ = X[d]; return (p * s - (1 - LA.KEEP[0]) * YMD[key][d // 10000] * s, low * s)
    return b
print('\naccount test on:', cand)
mk = LA.make; G2 = mk(['gor075'], 2); PAIRS = {'2 × M (plan)': [(mk(LA.M, 3), G2)] * 2}
for key in cand:
    nm = ' '.join(key); PAIRS[f'2 × {nm}, funded gap retest'] = [(fbook(key, 3), G2)] * 2
    PAIRS[f'2 × {nm}, funded same 2 MNQ'] = [(fbook(key, 3), fbook(key, 2))] * 2
    PAIRS[f'M + {nm}'] = [(mk(LA.M, 3), G2), (fbook(key, 3), G2)]
for keep in (0.5, 0.0):
    LA.KEEP[0] = keep; print(f'\n######## edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
    for g, lo, hi, H, step in LA.PER:
        S = LA.starts(lo, hi, H, step); print(f'== {g} ({len(S)} starts)')
        for nm, b in PAIRS.items(): print(f'  {nm:58} {LA.fmt(LA.summ([LA.port(i, H, b) for i in S]))}', flush=True)
