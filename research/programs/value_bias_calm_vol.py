#!/usr/bin/env python3
"""value_bias_calm_vol.py — research/preregistered/2026-12-14_value_bias_calm_vol.md. Read-only research. → out/value_bias_calm_vol.txt
Overnight value against yesterday's value as a pre-open direction (index and flags); calm-then-volatile as a state on the flags."""
import datetime as dt, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/value_bias_calm_vol.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def ymd(days): t = dt.date(1970, 1, 1) + dt.timedelta(days=int(days)); return t.year * 10000 + t.month * 100 + t.day

A = np.loadtxt(f'{LIVE}/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
EP = A[:, 0].astype(np.int64); O, H, L, C, V = A[:, 1], A[:, 2], A[:, 3], A[:, 4], A[:, 5]
TOD = EP % 86400; DAY = EP // 86400

def profile(i0, i1):
    """(poc, val, vah) of bars [i0, i1) or None."""
    if i1 - i0 < 30: return None
    lo, hi, v = L[i0:i1], H[i0:i1], V[i0:i1]
    if v.sum() <= 0: return None
    b = max(0.25, 0.00005 * C[i1 - 1]); base = lo.min()
    a = np.floor((lo - base) / b).astype(np.int64); z = np.floor((hi - base) / b).astype(np.int64); n = int(z.max()) + 1
    d = np.zeros(n + 1); per = v / (z - a + 1); np.add.at(d, a, per); np.add.at(d, z + 1, -per); h = np.cumsum(d)[:n]
    p = int(h.argmax()); l = r = p; got = h[p]; need = 0.70 * h.sum()
    while got < need and (l > 0 or r < n - 1):
        left = h[l - 1] if l > 0 else -1.0; right = h[r + 1] if r < n - 1 else -1.0
        if right > left: r += 1; got += right
        else: l -= 1; got += left
    return base + (p + 0.5) * b, base + l * b, base + (r + 1) * b

# sessions
rth = (TOD >= 34200) & (TOD < 57600); idx = np.flatnonzero(rth)
starts = np.flatnonzero(np.diff(DAY[idx], prepend=-1) != 0); bounds = list(zip(idx[starts], np.append(idx[starts[1:] - 1], idx[-1]) + 1))
S = []                                      # ok sessions: dict per day
for i0, i1 in bounds:
    if i1 - i0 < 350 or TOD[i0] != 34200: continue
    r = np.diff(np.log(C[i0:i1])); k11 = i0 + int(np.searchsorted(TOD[i0:i1], 39600)) - 1       # the 10:59 bar
    S.append(dict(d=ymd(DAY[i0]), eday=int(DAY[i0]), i0=i0, i1=i1, open=O[i0], close=C[i1 - 1], c11=C[k11], rng=H[i0:i1].max() - L[i0:i1].min(),
                  rv=math.sqrt(float((r * r).sum()))))
for j, s in enumerate(S):
    if j == 0: continue
    p = S[j - 1]; s['pclose'] = p['close']
    if j >= 15 and all(S[k]['eday'] - S[k - 1]['eday'] <= 7 for k in range(j - 13, j + 1)): s['atr'] = sum(S[k]['rng'] for k in range(j - 14, j)) / 14
    y = profile(p['i0'], p['i1'])
    o0 = int(np.searchsorted(EP, EP[s['i0']] - 55800)); on = profile(o0, s['i0']) if EP[s['i0']] - EP[o0] <= 55800 + 60 else None
    if y and on:
        poc, val, vah = on; ypoc, yval, yvah = y
        s['b1'] = 1 if poc > yvah else (-1 if poc < yval else 0)
        m, ym = (val + vah) / 2, (yval + yvah) / 2; s['b2'] = 1 if m > ym else (-1 if m < ym else 0)
    rv = [S[k]['rv'] for k in range(max(0, j - 250), j)]
    if len(rv) == 250:
        srt = sorted(rv); s['v1'] = p['rv'] >= srt[166]
        med20 = [float(np.median([S[q]['rv'] for q in range(k - 20, k)])) for k in range(j - 229, j + 1)]   # rolling 20-session medians, prior only
        s['v2'] = (med20[-1] <= sorted(med20)[len(med20) // 3]) and p['rv'] >= 1.5 * med20[-1]
BY = {s['d']: s for s in S}
rng = np.random.default_rng(20261214)
def psign(x, draws=20000):
    x = np.asarray(x); n = len(x)
    if n == 0: return 1.0
    obs = abs(x.mean()); gross = x + 0.25; hits = 0
    for _ in range(draws // 200):
        sg = rng.choice((-1.0, 1.0), size=(200, n)); hits += int((np.abs((sg * gross - 0.25).mean(axis=1)) >= obs).sum())
    return hits / (draws // 200 * 200)
def pdrop(R, k, draws=20000):
    n = int(k.sum()); N = len(R)
    if n == 0 or n == N: return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); hits = 0
    for _ in range(draws):
        s_ = R[rng.choice(N, n, replace=False)].sum(); hits += abs(s_ / n - (tot - s_) / (N - n)) >= obs
    return hits / draws

say(__doc__.strip().splitlines()[0]); say(f'sessions {len(S)} · {S[0]["d"]} → {S[-1]["d"]} · with both profiles {sum(1 for s in S if "b1" in s)}'); say()
npass = 0
say('=== INDEX: 09:30 open → exit, net of 0.25 pt, by the bias (P1 2010-18 · P2 2019-24 · P3 2025-26)')
say('cell                    | P1 n  mean   p (x8)        | P2 n  mean   p      | P3 n  mean  | vs gap side, P1+P2: bias  gap  agree | verdict')
PER = lambda d: 0 if d <= 20181231 else (1 if d <= 20241231 else 2)
for key, nm in (('b1', 'B1 strict (POC outside yesterday\'s value)'), ('b2', 'B2 loose (value midpoint)')):
    for ex, exn in (('c11', '11:00'), ('close', '16:00')):
        rows = [s for s in S if s.get(key, 0) != 0 and 'pclose' in s]
        x = [[], [], []]; g = [[], [], []]; agree = 0; ng = 0
        for s in rows:
            mv = s[ex] - s['open']; x[PER(s['d'])].append(s[key] * mv - 0.25)
            gs = 1 if s['open'] > s['pclose'] else (-1 if s['open'] < s['pclose'] else 0)
            g[PER(s['d'])].append(gs * mv - 0.25 if gs else 0.0)
            if gs: ng += 1; agree += gs == s[key]
        m = [float(np.mean(v)) if v else float('nan') for v in x]; p1, p2 = psign(x[0]), psign(x[1])
        bias12 = float(np.mean(x[0] + x[1])); gap12 = float(np.mean(g[0] + g[1]))
        ok = all(len(v) >= 30 for v in x[:2]) and len(x[2]) > 0 and min(m) > 0 and min(1, p1 * 8) <= 0.05 and p2 <= 0.10 and bias12 > gap12
        npass += ok
        say(f'{nm[:2]} {exn}  {nm[3:]:30.30s} | {len(x[0]):4d} {m[0]:+6.2f} {p1:.4f} ({min(1, p1*8):.2f}) | {len(x[1]):4d} {m[1]:+6.2f} {p2:.4f} | {len(x[2]):3d} {m[2]:+6.2f} | {bias12:+.2f}  {gap12:+.2f}  {100*agree/max(ng,1):.0f} % | {"PASS" if ok else "FAIL"}')
say()
T = []
for ln in open(f'{LIVE}/flags_abkcfg_trades.csv'):
    c = ln.strip().split(',')
    if len(c) < 12 or not c[0].isdigit(): continue
    d = int(c[0]); m = int(c[3][:2]) * 60 + int(c[3][3:]); sd = abs(float(c[4]) - float(c[5])); s = BY.get(d)
    if d < 20110701 or m >= 660 or sd > 40 or sd <= 0 or s is None: continue
    sg = 1 if c[2] == 'LONG' else -1
    T.append(dict(d=d, R=(float(c[9]) - 0.25) / sd,
                  F1=None if s.get('b1', 0) == 0 else s['b1'] == sg, F2=None if s.get('b2', 0) == 0 else s['b2'] == sg,
                  V1=s.get('v1'), V2=s.get('v2')))
say(f'=== FLAGS the live rule can take: {len(T)} (P1 → 2019 · P2 2020-26 · L2 2024-11-06 →)')
say('cell                                   | P1 kept n   R    rest n   R     p (x8)        | P2 kept n   R    rest n   R     p      | L2 kept n   R   rest R | kept share | verdict')
for g, nm, want in (('F1', 'flag side = B1', 1), ('F2', 'flag side = B2', 1), ('V1', 'after a high-volatility day', 1), ('V2', 'calm, then volatile (claim: worse)', -1)):
    X = [t for t in T if t[g] is not None]; d = np.array([t['d'] for t in X]); R = np.array([t['R'] for t in X]); k = np.array([bool(t[g]) for t in X])
    P1 = d <= 20191231; P2 = d >= 20200101; L2 = d >= 20241106
    def cell(P): return int((k & P).sum()), (R[k & P].mean() if (k & P).any() else float('nan')), int((~k & P).sum()), (R[~k & P].mean() if (~k & P).any() else float('nan'))
    a, b, c = cell(P1), cell(P2), cell(L2); p1, p2 = pdrop(R[P1], k[P1]), pdrop(R[P2], k[P2])
    ok = bool(min(a[0], a[2], b[0], b[2]) >= 30 and c[0] > 0 and c[2] > 0 and all(want * (q[1] - q[3]) > 0 for q in (a, b, c)) and min(1, p1 * 8) <= 0.05 and p2 <= 0.10)
    npass += ok
    say(f'{g} {nm:35s} | {a[0]:5d} {a[1]:+.3f} {a[2]:5d} {a[3]:+.3f}  {p1:.4f} ({min(1, p1*8):.2f}) | {b[0]:5d} {b[1]:+.3f} {b[2]:5d} {b[3]:+.3f}  {p2:.4f} | {c[0]:4d} {c[1]:+.3f} {c[3]:+.3f} | {100*k.mean():4.0f} %    | {"PASS" if ok else "FAIL"}')
say()
say('A pass is a candidate for a forward record and an account-level test; no rule changes from this run.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 8 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
