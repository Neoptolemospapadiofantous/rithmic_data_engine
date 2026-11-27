#!/usr/bin/env python3
"""hold_stop_exit.py — research/preregistered/2026-11-06_hold_stop_exit_dsr.md. Read-only.
The Globex weakness hold (weakness_hold.trades, frozen spec) with stops at k × ATR (0.5 / 1.0 / 1.5), a 09:30 exit (with and without
stops), the Lucid fit of every variant, and a deflated-Sharpe check of the base."""
import math, statistics as st, sys
import numpy as np
from statistics import NormalDist
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
import weakness_hold as W
RT = 4.82; SLIP = 0.5; X = 384
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
D = G.load('NQ'); ATR = G.atr_series(D)
BASE, _ = W.trades(D, ATR)

def path(t, until_0930):
    A1, L1, R1 = D[(t, 'ASIA')], D[(t, 'LONDON')], D[(t, 'RTH')]
    lows = np.concatenate([A1['l'], L1['l']] + ([] if until_0930 else [R1['l'][:X + 1]]))
    return A1['o'][0], lows, (R1['o'][0] if until_0930 else R1['c'][X])

VARS = {}
for ex in ('1555', '0930'):
    for k in (None, 0.5, 1.0, 1.5):
        rows = []
        for b in BASE:
            t = b['d']; e, lows, xp = path(t, ex == '0930'); lows = lows[~np.isnan(lows)]
            mae = lows.min() - e
            if k is not None:
                stop = e - k * b['atr']
                if (lows <= stop).any(): xp = stop - SLIP; mae = max(mae, stop - SLIP - e)
            rows.append(dict(d=t, pts=xp - e, usd=(xp - e) * 2 - RT, mae=mae, mae_usd=mae * 2 - RT, atr=b['atr']))
        VARS[(ex, k)] = rows
name = lambda ex, k: f'exit {ex[:2]}:{ex[2:]}, ' + ('no stop' if k is None else f'stop {k}×ATR')
print('T2 / T3 — $ per MNQ after $4.82 RT')
base = VARS[('1555', None)]
for key, rows in VARS.items():
    v = [r['usd'] for r in rows]; m = [r['mae_usd'] for r in rows]
    eras = '  '.join(f'{g} {st.mean([r["usd"] for r in rows if lo <= r["d"] <= hi]):+7.1f}' for g, lo, hi in ERAS)
    print(f'  {name(*key):28} avg {st.mean(v):+6.1f}  PF {W.pf(v):.2f}  t {W.tstat(v):+.1f} | {eras} | MAE median {st.median(m):+.0f}  p90 {np.percentile(m, 10):+.0f}  p99 {np.percentile(m, 1):+.0f}')

# ── Lucid fit ──
print('\nLUCID FLEX 50K (50 % add-on, DLL on, fee $90.20) — booked on the exit day, worst = MAE, ATR-scaled like the plan legs')
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
def fn(rows, n):
    H, by = {}, {}
    for r in rows:
        kk = FA.ATR_NOW / r['atr'] * FA.USD
        net = (r['pts'] - FA.COST) * kk; worst = min(r['mae'] * kk - FA.COST * kk, net)
        H[r['d']] = (net, worst); by.setdefault(r['d'] // 10000, []).append(net)
    YM = {y: st.mean(v) for y, v in by.items()}
    def f(d, keep):
        x = H.get(d)
        if x is None: return None
        sh = (1 - keep) * YM[d // 10000]; return ((x[0] - sh) * n, (x[1] - sh) * n)
    return f
Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
def run(L, keep, lo, hi, H_, step):
    starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H_ <= len(A.CAL)]
    res = []
    for i0 in starts:
        out = [A.account(i0 + 5 * k, i0 + H_, keep, ev, fu) for k, (ev, fu) in enumerate(L)]
        res.append(([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)], sum(a for ev, _ in out for _, a in ev)))
    le = lambda mo: 100 * st.mean(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res)
    return le(3), le(6), 100 * st.mean(all(f is None for f in fs) for fs, _ in res), st.median(v for _, v in res)
PER = (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5))
LUC = {}
for keep in (0.5, 0.0):
    for g, lo, hi, H_, step in PER:
        print(f'  edge {int(keep * 100)} % {g}:')
        for key, rows in VARS.items():
            cells = []
            for n in (1, 2, 3, 5):
                r = run([(fn(rows, n), fn(rows, n))], keep, lo, hi, H_, step); LUC[(keep, g, key, 'alone', n)] = r
                cells.append(f'{n}: {r[1]:3.0f}%/{r[2]:3.0f}%')
            for n in (1, 2, 3):
                r = run([(Mx, GOR), (Mx, GOR), (C, GOR), (fn(rows, n), GOR)], keep, lo, hi, H_, step); LUC[(keep, g, key, '4th', n)] = r
                cells.append(f'4th@{n}: {r[0]:3.0f}/{r[1]:3.0f}/{r[2]:3.0f}% ${r[3]:+.0f}')
            print(f'    {name(*key):28} alone ≤6mo/never ' + '  '.join(cells[:4]) + ' | M·M·C·H ≤3/≤6/never net ' + '  '.join(cells[4:]))

# decision
print('\nDECISION (a variant improves the hold: $ ≥ 80 % of the base in 2019-22 AND 2023-26, and on Lucid a higher 4th-account ≤6 mo at the')
print('same size or the base\'s P(never) at a larger size; judged at 50 % edge in both periods)')
b_era = {g: st.mean([r['usd'] for r in base if lo <= r['d'] <= hi]) for g, lo, hi in ERAS}
for key, rows in VARS.items():
    if key == ('1555', None): continue
    era = {g: st.mean([r['usd'] for r in rows if lo <= r['d'] <= hi]) for g, lo, hi in ERAS}
    ok_usd = all(era[g] >= 0.8 * b_era[g] for g in ('2019-22', '2023-26'))
    better = False
    for g, *_ in PER:
        for n in (1, 2, 3):
            if LUC[(0.5, g, key, '4th', n)][1] > LUC[(0.5, g, ('1555', None), '4th', n)][1]: better = True
        for n in (2, 3):
            if LUC[(0.5, g, key, '4th', n)][2] <= LUC[(0.5, g, ('1555', None), '4th', 1)][2]: better = True
    print(f'  {name(*key):28} $ vs base 2019-22 {era["2019-22"] / b_era["2019-22"] * 100:4.0f}%  2023-26 {era["2023-26"] / b_era["2023-26"] * 100:4.0f}%  '
          f'Lucid better somewhere: {better} → {"IMPROVES" if ok_usd and better else "no"}')

# ── T4 DSR ──
print('\nT4 DEFLATED SHARPE — monthly $ per MNQ, base hold 2010-26')
N01 = NormalDist(); EG = 0.5772156649
def monthly(rows):
    ms = {}
    for r in rows: ms[r['d'] // 100] = ms.get(r['d'] // 100, 0.0) + r['usd']
    first, last = min(ms), max(ms); out = []; y, m = divmod(first, 100)
    while y * 100 + m <= last:
        out.append(ms.get(y * 100 + m, 0.0)); m += 1
        if m > 12: y, m = y + 1, 1
    return np.array(out)
def mom(x):
    mu, sd = x.mean(), x.std(ddof=1); z = (x - mu) / x.std(ddof=0); return mu / sd, float((z ** 3).mean()), float((z ** 4).mean())
def sr0(V, N): return math.sqrt(V) * ((1 - EG) * N01.inv_cdf(1 - 1 / N) + EG * N01.inv_cdf(1 - 1 / (N * math.e)))
def dsr(sr, g3, g4, T, V, N): return N01.cdf((sr - sr0(V, N)) * math.sqrt(T - 1) / math.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr * sr))
x = monthly(base); sr, g3, g4 = mom(x); T = len(x); Vn = 1 / (T - 1)
srs = np.array([mom(monthly(rows))[0] for rows in VARS.values()]); Ve = float(srs.var(ddof=1))
print(f'  T {T} months, SR {sr:+.3f}, skew {g3:+.2f}, kurt {g4:.2f}; PSR(SR>0) {N01.cdf(sr * math.sqrt(T - 1) / math.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr * sr)):.4f}')
for nm, V in (('V_null', Vn), ('V_emp (8 stop/exit variants — near-copies, a LOWER bound on the true spread)', Ve)):
    lo_n = next((n for n in range(2, 10 ** 6) if dsr(sr, g3, g4, T, V, n) < 0.95), None)
    print(f'  {nm}: V {V:.5f}  ' + '  '.join(f'N{n} {dsr(sr, g3, g4, T, V, n):.3f}' for n in (30, 100, 300, 1000, 3000)) + f'  → DSR < 0.95 from N = {lo_n}')
