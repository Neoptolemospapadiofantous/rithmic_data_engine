#!/usr/bin/env python3
"""flag_battery12.py — research/preregistered/2026-11-07_flag_battery12.md. Read-only. Stop buffer, break speed, constant-risk pyramid,
10-minute chart; target-fill realism (descriptive)."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; O = f'{ROOT}/research/programs/out'; rng = np.random.default_rng(20261107); ALPHA = 0.01
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
SESS = [d for d in sorted(AN) if (d, 'RTH') in NQ]
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
def load(path):
    T = []
    for a in csv.reader(open(path)):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d not in AN or sp <= 0: continue
        u = 2 if len(a) > 12 and a[12] == '1' and 'D3' in path else 1
        h, m = map(int, a[3].split(':'))
        T.append(dict(d=d, k=h * 60 + m - 570, tf=int(a[1].split('_')[-1].rstrip('m')), mm=int(a[13]) if len(a) > 13 and 'feat' in path else None,
                      win=a[11] == 'target', r=float(a[9]) / sp - u * (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (sp * NOW / AN[d])))
    return T
def sess(T):
    s = dict.fromkeys(SESS, 0.0)
    for t in T:
        if t['d'] in s: s[t['d']] += t['r']
    return s
B = load(f'{O}/flag_pullback/nq_break.csv'); SB = sess(B)
for nm, f in (('D1a stop buffer 2 ticks', 'D1a'), ('D1b stop buffer 4 ticks', 'D1b'), ('D3 pyramid at constant risk', 'D3'), ('D4 + a 10-minute chart', 'D4')):
    X = load(f'{O}/flag_battery12/{f}.csv'); SX = sess(X)
    per = [st.mean([SX[d] - SB[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    dd = np.array([SX[d] - SB[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean()); ok = per[1] > 0 and per[2] > 0 and p <= ALPHA
    print(f'{nm:30} n {len(X):4} R/trade ' + ' '.join(f'{st.mean([t["r"] for t in X if lo <= t["d"] <= hi]):+.3f}' for _, lo, hi in ERAS) +
          f' | per session vs base ' + ' / '.join(f'{v:+.4f}' for v in per) + f'  p {p:.4f} → {"PASS" if ok else "FAIL"}')
print('base                           n {:4} R/trade '.format(len(B)) + ' '.join(f'{st.mean([t["r"] for t in B if lo <= t["d"] <= hi]):+.3f}' for _, lo, hi in ERAS))
# D2 break speed (filter) on the FEAT base
F = []
for a in csv.reader(open(f'{O}/flag_battery2/base_feat.csv')):
    d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
    if d not in AN or sp <= 0: continue
    h, m = map(int, a[3].split(':')); tf, mm = int(a[12]), int(a[13])
    F.append(dict(d=d, y=d // 10000, fast=(h * 60 + m - 570) - mm <= tf,
                  r=float(a[9]) / sp - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (sp * NOW / AN[d])))
res = {}; line = 'D2 break in the first chart bar   '
for g, lo, hi in ERAS:
    a_ = [t['r'] for t in F if lo <= t['d'] <= hi and t['fast']]; b_ = [t['r'] for t in F if lo <= t['d'] <= hi and not t['fast']]
    res[g] = st.mean(a_) - st.mean(b_); line += f' | {g} kept {st.mean(a_):+.3f} (n {len(a_)}) dropped {st.mean(b_):+.3f} (n {len(b_)})'
te = [t for t in F if t['d'] >= 20190101]; lv = np.array([t['fast'] for t in te]); rr = np.array([t['r'] for t in te]); yr = np.array([t['y'] for t in te])
obs = rr[lv].mean() - rr[~lv].mean(); null = []
for _ in range(5000):
    l2 = lv.copy()
    for y in np.unique(yr): i = np.nonzero(yr == y)[0]; l2[i] = rng.permutation(lv[i])
    null.append(rr[l2].mean() - rr[~l2].mean())
p = float((np.array(null) >= obs).mean()); dt_ = float(rr[~lv].sum())
ok = res['2019-22'] >= 0.15 and res['2023-26'] >= 0.15 and res['2010-18'] > 0 and p <= ALPHA and dt_ <= 0
print(line + f'\n{"":34} 2019-26 kept − dropped {obs:+.3f}, p {p:.4f}, dropped total {dt_:+.1f} R → {"PASS" if ok else "FAIL"}')
X = load(f'{O}/flag_battery12/thru.csv')
print(f'descriptive: target must trade 1 tick through — target hit {100 * st.mean(t["win"] for t in X):.1f} % vs {100 * st.mean(t["win"] for t in B):.1f} %, '
      'R/trade ' + ' '.join(f'{st.mean([t["r"] for t in X if lo <= t["d"] <= hi]):+.3f}' for _, lo, hi in ERAS))
