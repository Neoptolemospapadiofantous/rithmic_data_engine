#!/usr/bin/env python3
"""dip_buy_gap.py — research/preregistered/2026-11-30_dip_buy_gap.md. Read-only research.
Morning dip entry with the gap or against it: a 1-minute close k × ATR from the session extreme → enter the other way, stop 0.10 ATR,
target the extreme. NQ 2010-26, control = the same side at every 5th minute. → out/dip_buy_gap.txt"""
import math, os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); OUT = f'{PR}/out/dip_buy_gap.txt'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
COST, STOPSLIP, STOPX = 0.75, 0.25, 0.10
ROOM, LOCK, TARGET, PAD = 2000.0, 100.0, 3000.0, 1.5
L = []
def say(s=''): print(s, flush=True); L.append(s)
B = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
B['m'] = (B.t % 86400) // 60; B = B[(B.m >= 570) & (B.m <= 959)]
d0 = pd.to_datetime(B.t, unit='s'); B['d'] = (d0.dt.year * 10000 + d0.dt.month * 100 + d0.dt.day).astype(int); B = B[d0.dt.weekday < 5]
DAYS = {int(d): g[['m', 'o', 'h', 'l', 'c']].values for d, g in B.groupby('d')}; DAYS = {d: a for d, a in DAYS.items() if len(a) >= 300}
del B
ALLS = sorted(DAYS); AIDX = {d: i for i, d in enumerate(ALLS)}
RNG_ = {d: float(a[:, 2].max() - a[:, 3].min()) for d, a in DAYS.items()}; PCL = {d: float(a[-1, 4]) for d, a in DAYS.items()}
ATR = {}; GAP = {}
for i, d in enumerate(ALLS):
    if i >= 14: ATR[d] = float(np.mean([RNG_[x] for x in ALLS[i - 14:i]])); GAP[d] = float(DAYS[d][0, 1] - PCL[ALLS[i - 1]])
def path(a, j, s):
    """favourable points from the open of bar j to the 15:55 open, bar by bar (open, low/high, high/low, close)"""
    seg = a[j:]; e = seg[0, 1]; cut = np.searchsorted(seg[:, 0], 955); body = seg[:cut]
    up = body[:, 4] >= body[:, 1]
    p2 = np.where(up, body[:, 3], body[:, 2]); p3 = np.where(up, body[:, 2], body[:, 3])
    pts = np.column_stack([body[:, 1], p2, p3, body[:, 4]]).ravel()
    if cut < len(seg): pts = np.append(pts, seg[cut, 1])
    return s * (pts - e), e
def walk(P, stop, lim):
    a = P[1:]; hs = np.flatnonzero(a <= stop); ht = np.flatnonzero(a >= lim)
    i_s = hs[0] if hs.size else 1 << 30; i_t = ht[0] if ht.size else 1 << 30
    if i_s == i_t: return float(P[-1]), 'eod'
    return (stop, 'stop') if i_s < i_t else (lim, 'target')
KS = (0.10, 0.15, 0.20, 0.25); CELLS = [(w, k) for w in ('WITH', 'AGAINST') for k in KS]
TR = {c: [] for c in CELLS}; CT = {c: [] for c in CELLS}          # trades: (date, R, P, stop_pts, tgt_pts) · control: (date, R)
for d in ALLS:
    if d not in ATR or GAP[d] == 0: continue
    a = DAYS[d]; atr = ATR[d]; w = np.flatnonzero(a[:, 0] <= 689); n = len(w)
    if n < 30: continue
    rh = np.maximum.accumulate(a[w, 2]); rl = np.minimum.accumulate(a[w, 3]); cl = a[w, 4]; g = 1 if GAP[d] > 0 else -1
    for wname, s in (('WITH', g), ('AGAINST', -g)):
        pc = {}
        for k in KS:
            hit = np.flatnonzero((rh - cl) >= k * atr) if s > 0 else np.flatnonzero((cl - rl) >= k * atr)
            hit = hit[hit + 1 < len(a)]
            if hit.size and a[hit[0] + 1, 0] <= 690:
                j = int(hit[0]) + 1; P, e = path(a, j, s); st = STOPX * atr; tg = s * ((rh[j - 1] if s > 0 else rl[j - 1]) - e)
                if tg > 0 and len(P) > 1:
                    f, why = walk(P, -st, tg); TR[(wname, k)].append((d, (f - COST - (STOPSLIP if why == 'stop' else 0)) / st, P, st, tg))
            for j in range(1, n, 5):                                  # control: every 5th minute, same side, same distances
                if j not in pc: pc[j] = path(a, j, s)[0]
                P = pc[j]
                if len(P) > 1: f, why = walk(P, -STOPX * atr, k * atr); CT[(wname, k)].append((d, (f - COST - (STOPSLIP if why == 'stop' else 0)) / (STOPX * atr)))
PERS = {'P1 2010-19': (20100701, 20191231), 'P2 2020-26': (20200101, 20261231), 'RECENT 2025-11→': (20251103, 20261231)}
def st_(x):
    x = np.array(x)
    if len(x) < 5: return len(x), float('nan'), float('nan')
    return len(x), float(x.mean()), float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))
def pval(t): return 0.5 * math.erfc(t / math.sqrt(2)) if t == t else 1.0
def evaluation(start, T):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0
        if d in T:
            P, st, tg = T[d]; q = int(min(40, max(1, 600 // (st * 2.0)))); usd = 2.0 * q
            f, why = walk(P, -st, min(tg, (TARGET - bal) / usd + PAD)); day = (f - COST - (STOPSLIP if why == 'stop' else 0)) * usd
            if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1
        bal += day
        if bal <= floor: return 0, k - i0 + 1
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
def passrate(T, lo, hi):
    x = [evaluation(s, T) for s in ALLS if lo <= s <= hi]; x = [a for a in x if a[0] is not None]; ps = [a[1] for a in x if a[0] == 1]
    return (100 * len(ps) / max(1, len(x)), S.median(ps) if ps else float('nan'))
say('BUY THE DIP IN THE MORNING, WITH THE GAP OR AGAINST IT (NQ 1-minute, 2010-07 → 2026-11; stop 0.10 ATR, target the session extreme, cost 0.75 pt)')
say('cell            | P1 2010-19: trades, net R, t | control R | P2 2020-26: trades, net R, t | control R | RECENT: trades, net R | winners | pooled p (Holm) | rule')
rows = []
for c in CELLS:
    o = {}
    for nm, (lo, hi) in PERS.items(): o[nm] = (st_([r[1] for r in TR[c] if lo <= r[0] <= hi]), st_([r[1] for r in CT[c] if lo <= r[0] <= hi]))
    allr = [r[1] for r in TR[c]]; n, mu, t = st_(allr); rows.append((c, o, pval(t), 100 * np.mean(np.array(allr) > 0) if allr else 0))
order = sorted(range(len(rows)), key=lambda i: rows[i][2]); holm = {}; run_max = 0.0
for rank, i in enumerate(order): run_max = max(run_max, min(1.0, rows[i][2] * (len(rows) - rank))); holm[i] = run_max
WIN = []
for i, (c, o, p, wr) in enumerate(rows):
    (n1, m1, t1), (_, c1, _) = o['P1 2010-19']; (n2, m2, t2), (_, c2, _) = o['P2 2020-26']; (n3, m3, _), _ = o['RECENT 2025-11→']
    ok = m1 > 0 and t1 >= 2 and m2 > 0 and t2 >= 2 and m1 > c1 and m2 > c2 and holm[i] < 0.05
    if ok: WIN.append(f'{c[0]} k={c[1]:.2f}')
    say(f"{c[0]:<7} k={c[1]:.2f} | {n1:5d} {m1:+.3f} R t {t1:+.1f} | {c1:+.3f} | {n2:5d} {m2:+.3f} R t {t2:+.1f} | {c2:+.3f} | {n3:4d} {m3:+.3f} R | {wr:3.0f} % | {p:.3f} ({holm[i]:.2f}) | {'PASS' if ok else 'no'}")
say(); say('the evaluation with this one trade a day at $600 risk (Tradeify Growth 50K rules; not judged) — live flags: 52 % / 48 %')
for c in CELLS:
    T = {r[0]: (r[2], r[3], r[4]) for r in TR[c]}; a = passrate(T, 20211126, 20251031); b = passrate(T, 20251103, 20260930)
    say(f"{c[0]:<7} k={c[1]:.2f} | MAIN pass {a[0]:3.0f} % (median {a[1]:.0f} sessions) | RECENT pass {b[0]:3.0f} % (median {b[1]:.0f})")
say(); say(f"VERDICT: {'PASS (' + '; '.join(WIN) + ')' if WIN else 'FAIL'} — {len(WIN)} of {len(CELLS)} cells have a positive net result in both periods (t ≥ 2), beat entering the same side at any minute, and survive Holm")
open(OUT, 'w').write('\n'.join(L) + '\n')
