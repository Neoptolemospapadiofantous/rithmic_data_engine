#!/usr/bin/env python3
"""clean_impulse_follow.py — research/preregistered/2026-12-08_clean_impulse_follow.md. Read-only research.
Enter inside a clean impulse leg (EMA 9 over EMA 20 out of a base, no close under EMA 9), trail on an average. → out/clean_impulse_follow.txt"""
import os, math, numpy as np, pandas as pd
from scipy import stats
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/clean_impulse_follow.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)
N, TICK, COMM = 8, 0.25, 0.25

A = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['ep', 'o', 'h', 'l', 'c']).sort_values('ep').reset_index(drop=True)
def frame(tf):
    """bars of tf minutes on the continuous series + EMAs; day index and minute-of-day (ET)"""
    if tf == 1: X = A.copy()
    else:
        k = A.ep // (60 * tf); g = A.groupby(k)
        X = pd.DataFrame({'ep': g.ep.first().values // (60 * tf) * 60 * tf, 'o': g.o.first().values, 'h': g.h.max().values, 'l': g.l.min().values, 'c': g.c.last().values})
    X['e9'] = X.c.ewm(span=9, adjust=False).mean(); X['e20'] = X.c.ewm(span=20, adjust=False).mean()
    X['day'] = X.ep // 86400; X['m'] = (X.ep % 86400) // 60
    return X[(X.m >= 570) & (X.m < 960)].reset_index(drop=True)

R1 = frame(1); g = R1.groupby('day'); DAYS = pd.DataFrame({'hi': g.h.max(), 'lo': g.l.min(), 'n': g.c.size()}); DAYS = DAYS[DAYS.n >= 200]
DAYS['atr'] = (DAYS.hi - DAYS.lo).rolling(14).mean().shift(1); DAYS = DAYS.dropna(); ATR = DAYS.atr.to_dict(); DLIST = list(DAYS.index); PREV = {d: DLIST[i - 1] for i, d in enumerate(DLIST) if i > 0}

def signals(X, tf):
    """per day: arrays + list of (bar index in the day, side) where the perfect move first holds"""
    out = {}
    first_m = 570 + N * tf
    for d, D in X.groupby('day'):
        if d not in ATR or len(D) < 3 * N: continue
        o, h, l, c, e9, e20, m = (D[k].values for k in ('o', 'h', 'l', 'c', 'e9', 'e20', 'm')); atr = ATR[d]; n = len(c); sig = []; q = np.zeros(n, int)
        for i in range(N, n):
            for s in (1, -1):
                if not (s * (e9[i] - e20[i]) > 0 and s * (e9[i] - e9[i - 5]) > 0 and s * (e20[i] - e20[i - 5]) > 0): continue
                w = slice(i - N + 1, i + 1)
                if not np.all(s * (c[w] - e9[w]) > 0): continue
                if np.sum(s * (c[w] - o[w]) > 0) < 6: continue
                path = np.abs(np.diff(c[i - N:i + 1])).sum(); mv = s * (c[i] - c[i - N])
                if path <= 0 or mv / path < 0.6 or mv < 0.10 * atr: continue
                if abs(e9[i - N] - e20[i - N]) > 0.02 * atr: continue
                q[i] = s
        for i in range(N, n):
            if q[i] and not np.any(q[max(0, i - N):i] == q[i]) and m[i] >= first_m and m[i] <= 900 - tf: sig.append((i, int(q[i])))
        out[d] = (o, h, l, c, e9, e20, m, sig)
    return out

def run_trade(day, i, s, stop_dist, exit_avg, tf):
    """enter at bar i+1's open; → (points gross, bars held, exit bar index) or None"""
    o, h, l, c, e9, e20, m, _ = day; n = len(c)
    if i + 1 >= n: return None
    entry = o[i + 1]; stop = entry - s * stop_dist; av = e9 if exit_avg == 9 else e20
    for k in range(i + 1, n):
        if (l[k] <= stop) if s > 0 else (h[k] >= stop):
            px = stop if s * (o[k] - stop) > 0 else o[k]                     # a gap through the stop fills at the open
            return s * (px - entry), k - i, k
        if m[k] >= 955 - tf: return s * (c[k] - entry), k - i, k
        if s * (c[k] - av[k]) < 0:
            return (s * (o[k + 1] - entry), k + 1 - i, k + 1) if k + 1 < n else (s * (c[k] - entry), k - i, k)
    return s * (c[n - 1] - entry), n - 1 - i, n - 1

def study(tf, exit_avg):
    S = SIG[tf]; rows = []; tw = []; fwd = {5: [], 15: [], 30: []}
    for d in sorted(S):
        o, h, l, c, e9, e20, m, sig = S[d]; busy = -1; nday = 0
        for i, s in sig:
            if i <= busy or nday >= 3 or i + 1 >= len(c): continue
            sd = s * (o[i + 1] - e20[i])
            if sd < 2.0: continue
            r = run_trade(S[d], i, s, sd, exit_avg, tf)
            if r is None: continue
            rows.append((d, s, r[0], sd, int(m[i]))); busy = r[2]; nday += 1
            for kf in fwd:
                if i + kf < len(c): fwd[kf].append(s * (c[i + kf] - c[i]))
            p = PREV.get(d)
            if p in S:
                P = S[p]; j = int(np.searchsorted(P[6], m[i]))
                if j < len(P[3]) - 1 and P[6][j] == m[i]:
                    t = run_trade(P, j, s, sd, exit_avg, tf)
                    if t is not None: tw.append(t[0])
    return pd.DataFrame(rows, columns=['day', 'side', 'pts', 'r', 'm']), np.array(tw), fwd

say('# Follow price only inside a "perfect" impulse — research/preregistered/2026-12-08_clean_impulse_follow.md')
SIG = {tf: signals(R1 if tf == 1 else frame(tf), tf) for tf in (1, 5)}
for tf in (1, 5): say(f'{tf}-minute chart: sessions {len(SIG[tf])} · perfect-move signals {sum(len(v[7]) for v in SIG[tf].values())} ({sum(len(v[7]) for v in SIG[tf].values())/max(1,len(SIG[tf])):.2f} a session)')
npass = 0
for tf in (1, 5):
    for ex in (9, 20):
        T, tw, fwd = study(tf, ex); lab = f'{tf}m · exit under EMA {ex}'
        if len(T) < 10: say(f'\n## {lab}: {len(T)} trades — too few'); continue
        c1 = COMM + 2 * TICK; c4 = COMM + 8 * TICK; net = T.pts - c1; day0 = pd.Timestamp('1970-01-01'); yr = (day0 + pd.to_timedelta(T.day, unit='D')).dt.year
        a = net[yr <= 2019]; b = net[yr >= 2020]; t = net.mean() / (net.std(ddof=1) / math.sqrt(len(net))); p = float(stats.t.sf(t, len(net) - 1))
        twn = tw - c1; pw = float(stats.ttest_ind(net, twn, equal_var=False, alternative='greater').pvalue) if len(twn) > 2 else float('nan')
        ok = len(a) >= 200 and len(b) >= 200 and a.mean() > 0 and b.mean() > 0 and t >= 2.5 and p <= 0.05 / 4 and pw < 0.05; npass += ok
        say(f'\n## {lab}')
        say(f'  trades {len(T)} ({len(T)/max(1,yr.nunique()):.0f} a year) · 2010-19 n {len(a)} mean {a.mean():+.2f} pts · 2020-26 n {len(b)} mean {b.mean():+.2f} pts · all {net.mean():+.2f} pts ({(net/T.r).mean():+.3f} R) · win {100*(net>0).mean():.0f}% · mean stop {T.r.mean():.1f} pts')
        say(f'  t {t:+.2f} p {p:.4f} · twin n {len(twn)} mean {twn.mean() if len(twn) else float("nan"):+.2f}, better-than-twin p {pw:.4f} · at 4 ticks a side: {(T.pts - c4).mean():+.2f} pts · long {net[T.side>0].mean():+.2f} (n {int((T.side>0).sum())}) / short {net[T.side<0].mean():+.2f} (n {int((T.side<0).sum())})')
        say(f'  after the signal bar, gross: +5 bars {np.mean(fwd[5]):+.2f} · +15 bars {np.mean(fwd[15]):+.2f} · +30 bars {np.mean(fwd[30]):+.2f} pts → {"PASS" if ok else "FAIL"}')
say(f'\nVERDICT: {"PASS" if npass else "FAIL"} {npass} of 4 — entering inside a clean impulse leg (EMA 9 over EMA 20 out of a base) with an average as the exit')
open(OUT, 'w').write('\n'.join(LN) + '\n'); print(LN[-1])
