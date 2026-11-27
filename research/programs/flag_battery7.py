#!/usr/bin/env python3
"""flag_battery7.py — research/preregistered/2026-11-06_flag_battery7.md. Read-only.
V1 long vs short, V2 each chart, V3 minimum stop, V4 trigger 3 ticks, V5 close confirmation, V6 hard exit 12:00 — arm D, NQ 2010-07 → 2026-11-05."""
import csv, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; P = f'{ROOT}/research/programs/out'; rng = np.random.default_rng(20261106); ALPHA = 0.0083
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
SESS = [d for d in sorted(AN) if d >= 20100701 and (d, 'RTH') in NQ]
def rows(path):
    out = []
    for a in csv.reader(open(path)):
        d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
        if d not in AN or R <= 0: continue
        out.append(dict(d=d, y=d // 10000, side=a[2], tf=int(a[1].split('_')[-1].rstrip('m')), s=R * NOW / AN[d],
                        r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d])))
    return out
def sess(T):
    s = dict.fromkeys(SESS, 0.0)
    for t in T:
        if t['d'] in s: s[t['d']] += t['r']
    return s
era = lambda T, lo, hi: [t['r'] for t in T if lo <= t['d'] <= hi]
def perm_drop(T, mask):   # within-year label permutation: mean(dropped) − mean(kept), one-sided "dropped worse"
    r = np.array([t['r'] for t in T]); m = np.array(mask); y = np.array([t['y'] for t in T])
    obs = r[~m].mean() - r[m].mean(); null = []
    for _ in range(5000):
        m2 = m.copy()
        for yy in np.unique(y): i = np.nonzero(y == yy)[0]; m2[i] = rng.permutation(m[i])
        null.append(r[~m2].mean() - r[m2].mean())
    return obs, float((np.array(null) >= obs).mean())
B = rows(f'{P}/flag_pullback/nq_break.csv'); SB = sess(B)
print(f'base {len(B)} trades, R/trade ' + '  '.join(f'{g} {st.mean(era(B, lo, hi)):+.3f}' for g, lo, hi in ERAS))
print('\nV1 LONG vs SHORT')
for side in ('LONG', 'SHORT'):
    sub = [t for t in B if t['side'] == side]; oth = [t for t in B if t['side'] != side]
    per = [st.mean(era(sub, lo, hi)) for _, lo, hi in ERAS]; per_o = [st.mean(era(oth, lo, hi)) for _, lo, hi in ERAS]
    obs, p = perm_drop(B, [t['side'] == side for t in B])
    drop = all(v <= 0 for v in per) and all(a < b for a, b in zip(per, per_o)) and p <= ALPHA
    print(f'  {side:5} n {len(sub):4}  ' + '  '.join(f'{g} {v:+.3f}' for (g, _, _), v in zip(ERAS, per)) + f'  | rest − it {obs:+.3f} p {p:.4f} → {"DROP" if drop else "keep"}')
print('\nV2 EACH CHART')
for tf in range(1, 6):
    sub = [t for t in B if t['tf'] == tf]; oth = [t for t in B if t['tf'] != tf]
    per = [st.mean(era(sub, lo, hi) or [float('nan')]) for _, lo, hi in ERAS]; per_o = [st.mean(era(oth, lo, hi)) for _, lo, hi in ERAS]
    obs, p = perm_drop(B, [t['tf'] == tf for t in B])
    drop = all(v <= 0 for v in per) and all(a < b for a, b in zip(per, per_o)) and p <= ALPHA
    print(f'  {tf}m n {len(sub):4}  ' + '  '.join(f'{g} {v:+.3f}' for (g, _, _), v in zip(ERAS, per)) + f'  | rest − it {obs:+.3f} p {p:.4f} → {"DROP" if drop else "keep"}')
print('\nV3 MINIMUM STOP (stop at today\'s ATR ≥ the 2010-18 lower-tercile cut)')
cut = float(np.percentile([t['s'] for t in B if t['d'] <= 20181231], 100 / 3))
keep = [t['s'] >= cut for t in B]
diffs = []
for g, lo, hi in ERAS:
    k = [t['r'] for t, m in zip(B, keep) if m and lo <= t['d'] <= hi]; x = [t['r'] for t, m in zip(B, keep) if not m and lo <= t['d'] <= hi]
    diffs.append(st.mean(k) - st.mean(x)); print(f'  {g}: kept {st.mean(k):+.3f} (n {len(k)})  dropped {st.mean(x):+.3f} (n {len(x)})  kept − dropped {diffs[-1]:+.3f}')
obs, p = perm_drop(B, [not m for m in keep])   # obs = kept − dropped
tot = sum(t['r'] for t, m in zip(B, keep) if not m)
ok = diffs[1] >= 0.15 and diffs[2] >= 0.15 and diffs[0] > 0 and p <= ALPHA and tot <= 0
print(f'  cut {cut:.1f} pts at today\'s ATR; pooled kept − dropped {obs:+.3f} p {p:.4f}; dropped total {tot:+.1f} R → {"PASS" if ok else "FAIL"}')
print('\nV4-V6 per session vs base (missed trades = 0)')
for nm, f in (('V4 trigger 3 ticks', 'trig3'), ('V5 close confirmation', 'confirm'), ('V6 hard exit 12:00', 'exit1200')):
    X = rows(f'{P}/flag_battery7/{f}.csv'); SX = sess(X)
    per = [st.mean([SX[d] - SB[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    dd = np.array([SX[d] - SB[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean()); ok = per[1] > 0 and per[2] > 0 and p <= ALPHA
    print(f'  {nm:22} n {len(X):4}  R/trade ' + ' '.join(f'{st.mean(era(X, lo, hi)):+.3f}' for _, lo, hi in ERAS) +
          '  | per session vs base ' + '  '.join(f'{g} {v:+.4f}' for (g, _, _), v in zip(ERAS, per)) + f'  p {p:.4f} → {"PASS" if ok else "FAIL"}')
