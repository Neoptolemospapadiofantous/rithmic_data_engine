#!/usr/bin/env python3
"""session_study.py — research/preregistered/2026-11-06_session_study.md. Read-only.
Part A: the NQ session atlas (ASIA / LONDON / NY OPEN / MIDDAY / CLOSE) by era. Part B: does a trending London session in the trade's
direction lift PAIR / CASCADE / WEAK / GOR / FLAGS per trade?"""
import csv, datetime as dt, statistics as st, time
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; SEED = 20261106; NPERM = 5000; PCRIT = 0.01
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
SES = (('ASIA', 1080, 120), ('LONDON', 120, 570), ('NY OPEN', 570, 660), ('MIDDAY', 660, 840), ('CLOSE', 840, 960))
def ses_of(m):
    if m >= 1080 or m < 120: return 'ASIA'
    if m < 570: return 'LONDON'
    if m < 660: return 'NY OPEN'
    if m < 840: return 'MIDDAY'
    if m < 960: return 'CLOSE'
    return None
def trade_day(ep, m):   # bars from 18:00 belong to the next calendar day's trading day
    g = time.gmtime(ep); d = dt.date(g.tm_year, g.tm_mon, g.tm_mday)
    if m >= 1080: d += dt.timedelta(days=1)
    while d.weekday() >= 5: d += dt.timedelta(days=1)   # Sunday evening → Monday
    return d.year * 10000 + d.month * 100 + d.day

# per (day, session): open, high, low, close, volume, first-30-min close, 15-min closes
S = {}
for line in open(f'{ROOT}/data/edge_lab/cache/NQ.csv'):
    p = line.split(','); ep = int(p[0]); m = (ep % 86400) // 60; s = ses_of(m)
    if s is None: continue
    d = trade_day(ep, m); o, h, l, c, v = float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])
    k = (d, s); x = S.get(k)
    if x is None:
        x = S[k] = {'o': o, 'h': h, 'l': l, 'c': c, 'v': 0.0, 't0': ep, 'c30': None, 'q': []}
    x['h'] = max(x['h'], h); x['l'] = min(x['l'], l); x['c'] = c; x['v'] += v
    el = (ep - x['t0']) // 60
    if el < 30: x['c30'] = c
    if el % 15 == 14: x['q'].append(c)
DAYS = sorted({d for d, _ in S if d in ATR and d >= 20100701})
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
eff = lambda x: abs(x['c'] - x['o']) / (x['h'] - x['l']) if x['h'] > x['l'] else 0.0
sgn = lambda v: (v > 0) - (v < 0)

print('PART A — session atlas (NQ, 2010-07 → 2026-10-16)\n')
hdr = f'{"session":8} {"era":8} {"range/ATR":>9} {"effic.":>7} {"trend%":>7} {"vol%":>6} {"1st30=dir":>9} {"15m ac":>7} {"n":>5}'
print(hdr)
for s, _, _ in SES:
    for g, lo, hi in ERAS:
        ds = [d for d in DAYS if lo <= d <= hi and (d, s) in S]
        xs = [S[(d, s)] for d in ds]
        tot = {d: sum(S[(d, q)]['v'] for q, _, _ in SES if (d, q) in S) for d in ds}
        rng = st.mean((x['h'] - x['l']) / ATR[d] for d, x in zip(ds, xs))
        ef = st.mean(eff(x) for x in xs); tr = 100 * st.mean(eff(x) >= 0.55 for x in xs)
        vol = 100 * st.mean(x['v'] / tot[d] for d, x in zip(ds, xs) if tot[d] > 0)
        f30 = [sgn(x['c30'] - x['o']) == sgn(x['c'] - x['o']) for x in xs if x['c30'] is not None and x['c'] != x['o'] and x['c30'] != x['o']]
        a, b = [], []
        for x in xs:
            q = [x['o']] + x['q']; r = np.diff(q)
            if len(r) >= 3: a += list(r[:-1]); b += list(r[1:])
        ac = float(np.corrcoef(a, b)[0, 1]) if len(a) > 10 else float('nan')
        print(f'{s:8} {g:8} {rng:9.2f} {ef:7.2f} {tr:6.0f}% {vol:5.0f}% {100 * st.mean(f30):8.0f}% {ac:+7.3f} {len(xs):5d}')
    print()
print('hand-over: P(next session moves the same way as this one)')
for (a_, _, _), (b_, _, _) in zip(SES[:-1], SES[1:]):
    row = []
    for g, lo, hi in ERAS:
        pairs = [(sgn(S[(d, a_)]['c'] - S[(d, a_)]['o']), sgn(S[(d, b_)]['c'] - S[(d, b_)]['o'])) for d in DAYS
                 if lo <= d <= hi and (d, a_) in S and (d, b_) in S]
        pairs = [(x, y) for x, y in pairs if x and y]
        row.append(f'{g} {100 * st.mean(x == y for x, y in pairs):3.0f}% (n {len(pairs)})')
    print(f'  {a_:8} → {b_:8}  ' + '   '.join(row))
print('  (and when the first session TRENDED, efficiency ≥ 0.55)')
for (a_, _, _), (b_, _, _) in zip(SES[:-1], SES[1:]):
    row = []
    for g, lo, hi in ERAS:
        pairs = [(sgn(S[(d, a_)]['c'] - S[(d, a_)]['o']), sgn(S[(d, b_)]['c'] - S[(d, b_)]['o'])) for d in DAYS
                 if lo <= d <= hi and (d, a_) in S and (d, b_) in S and eff(S[(d, a_)]) >= 0.55]
        pairs = [(x, y) for x, y in pairs if x and y]
        row.append(f'{g} {100 * st.mean(x == y for x, y in pairs):3.0f}% (n {len(pairs)})')
    print(f'  {a_:8} → {b_:8}  ' + '   '.join(row))

# ── Part B ──
print('\nPART B — LONDON AGREES (London trended, efficiency ≥ 0.55, in the trade\'s direction) vs the rest, R per trade')
A_, R_ = f'{ROOT}/data/readiness/all/reports', f'{ROOT}/data/readiness/reports'
def legs(paths, one_r=False, weak=False):
    out = []
    for p in paths:
        for r in csv.DictReader(open(p)):
            d = int(r['date']); sp, g, mfe, atr = float(r['stop_pts']), float(r['gross_pts']), float(r['mfe']), float(r['atr'])
            net = float(r['net_pts'])
            if one_r and sp > 0 and mfe >= sp: net = sp - (g - net)          # 1 R take, same cost
            unit = 0.2 * atr if weak else sp
            if unit > 0: out.append((d, int(float(r['dir'])), net / unit))
    return out
STRATS = {
    'PAIR': legs([f'{A_}/pdm_mom__full.wf_trades.csv', f'{A_}/pdm_gap__full.wf_trades.csv'], one_r=True),
    'CASCADE': legs([f'{R_}/so_cascade__full.wf_trades.csv']),
    'WEAK': legs([f'{R_}/weak_day_long__full.wf_trades.csv'], weak=True),
    'GOR': legs([f'{A_}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv']),
}
fl = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_tf_series/tf_12345.csv')):
    d = int(a[0]); s_ = abs(float(a[4]) - float(a[5]))
    if d in ATR and s_ > 0:
        fl.append((d, 1 if a[2] == 'LONG' else -1, float(a[9]) / s_ - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (s_ * 307.0 / ATR[d])))
STRATS['FLAGS'] = fl
def lab(d, di):   # +1 agrees & trended, −1 trended against, 0 otherwise
    x = S.get((d, 'LONDON'))
    if x is None or eff(x) < 0.55: return 0
    return 1 if sgn(x['c'] - x['o']) == di else -1
rng = np.random.default_rng(SEED)
for name, T in STRATS.items():
    T = [(d, di, r) for d, di, r in T if (d, 'LONDON') in S]
    L = [(d, lab(d, di), r) for d, di, r in T]
    print(f'== {name} ({len(L)} trades)')
    res = {}
    for g, lo, hi in ERAS + (('2019-26', 20190101, 20261231),):
        a = [r for d, l, r in L if lo <= d <= hi and l == 1]; b = [r for d, l, r in L if lo <= d <= hi and l != 1]
        c = [r for d, l, r in L if lo <= d <= hi and l == -1]
        res[g] = st.mean(a) - st.mean(b) if a and b else float('nan')
        print(f'  {g}: AGREES {st.mean(a) if a else float("nan"):+.3f} (n {len(a)})  rest {st.mean(b) if b else float("nan"):+.3f} (n {len(b)})  '
              f'diff {res[g]:+.3f}   | DISAGREES {st.mean(c) if c else float("nan"):+.3f} (n {len(c)})')
    # permutation 2019-26: shuffle the per-session London character (agree-capable trended sessions) within year
    test = [(d, di, r) for d, di, r in T if d >= 20190101]
    sess = sorted({d for d, _, _ in test}); by_y = {}
    for d in sess: by_y.setdefault(d // 10000, []).append(d)
    obs = res['2019-26']; null = []
    for _ in range(NPERM):
        mp = {}
        for y, ds in by_y.items():
            perm = rng.permutation(len(ds))
            for i, d in enumerate(ds): mp[d] = ds[perm[i]]
        lab2 = [(lab(mp[d], di), r) for d, di, r in test]
        a = [r for l, r in lab2 if l == 1]; b = [r for l, r in lab2 if l != 1]
        if a and b: null.append(st.mean(a) - st.mean(b))
    p = float((np.array(null) >= obs).mean())
    ok = res['2019-22'] >= 0.15 and res['2023-26'] >= 0.15 and p <= PCRIT
    print(f'  permutation 2019-26 (London character of a random same-year session, {NPERM}): one-sided p {p:.4f} → {"PASS" if ok else "FAIL"}')
