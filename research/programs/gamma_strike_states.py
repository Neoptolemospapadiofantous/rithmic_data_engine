#!/usr/bin/env python3
"""gamma_strike_states.py — research/preregistered/2026-12-14_gamma_strike_states.md. Read-only research. → out/gamma_strike_states.txt
King-node touches by the kind of gamma: long / short gamma days, call-heavy / put-heavy node, big node; fade or trade through."""
import calendar, datetime as dtm, glob, io, math, os, subprocess
import numpy as np, pandas as pd
from scipy.special import ndtr
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; LIVE = f'{DB}/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/gamma_strike_states.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def ymd(days): t = dtm.date(1970, 1, 1) + dtm.timedelta(days=int(days)); return t.year * 10000 + t.month * 100 + t.day

A = np.loadtxt(f'{LIVE}/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
EP = A[:, 0].astype(np.int64); O, H, L, C, V = A[:, 1], A[:, 2], A[:, 3], A[:, 4], A[:, 5]
TOD = EP % 86400; DAY = EP // 86400
def profile(i0, i1):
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
    return base + l * b, base + (r + 1) * b
rth = (TOD >= 34200) & (TOD < 57600); idx = np.flatnonzero(rth)
st = np.flatnonzero(np.diff(DAY[idx], prepend=-1) != 0); bounds = list(zip(idx[st], np.append(idx[st[1:] - 1], idx[-1]) + 1))
S = []
for i0, i1 in bounds:
    if i1 - i0 < 350 or TOD[i0] != 34200: continue
    S.append(dict(d=ymd(DAY[i0]), eday=int(DAY[i0]), i0=i0, i1=i1, close=C[i1 - 1], rng=H[i0:i1].max() - L[i0:i1].min()))
for j, s in enumerate(S):
    if j < 15: continue
    if any(S[k]['eday'] - S[k - 1]['eday'] > 7 for k in range(j - 13, j + 1)): continue
    p = S[j - 1]; s['atr'] = sum(S[k]['rng'] for k in range(j - 14, j)) / 14; s['pc'] = p['close']
    y = profile(p['i0'], p['i1']); o0 = int(np.searchsorted(EP, EP[s['i0']] - 55800)); on = profile(o0, s['i0'])
    if y and on:
        m, ym = (on[0] + on[1]) / 2, (y[0] + y[1]) / 2; s['bias'] = 1 if m > ym else (-1 if m < ym else 0)
BY = {s['d']: s for s in S}

# ── gamma per strike (the option set and the gamma of dealer_gamma_trades.py)
def third_friday(y, m):
    c = calendar.monthcalendar(y, m); f = [w[4] for w in c if w[4]]; return dtm.date(y, m, f[2])
def front_code(day):
    y, m = day.year, day.month
    while True:
        if m in (3, 6, 9, 12) and third_friday(y, m) >= day: return 'NQ' + {3: 'H', 6: 'M', 9: 'U', 12: 'Z'}[m] + str(y % 10)
        m += 1
        if m > 12: m = 1; y += 1
def b76(F, K, T, s, call):
    v = s * np.sqrt(T); d1 = np.log(F / K) / v + v / 2; d2 = d1 - v
    return np.where(call, F * ndtr(d1) - K * ndtr(d2), K * ndtr(-d2) - F * ndtr(-d1))
def implied(F, K, T, price, call):
    lo = np.full(len(K), 0.01); hi = np.full(len(K), 3.0)
    ok = (price >= np.where(call, np.maximum(F - K, 0), np.maximum(K - F, 0)) + 0.25) & (b76(F, K, T, lo, call) <= price) & (b76(F, K, T, hi, call) >= price)
    for _ in range(50):
        mid = (lo + hi) / 2; up = b76(F, K, T, mid, call) < price; lo = np.where(up, mid, lo); hi = np.where(up, hi, mid)
    return np.where(ok, (lo + hi) / 2, np.nan)
rows = []
for f in sorted(glob.glob(f'{DB}/opt_daily/*.csv.zst')):
    raw = subprocess.run(['zstd', '-dc', f], capture_output=True, check=True).stdout
    x = pd.read_csv(io.BytesIO(raw), dtype={'und': str}); x = x[(x.oi > 0) & (x.settle > 0) & (x.strike > 0)]
    rows.append(x[['K', 'cls', 'strike', 'exp', 'und', 'oi', 'settle']])
OP = pd.concat(rows, ignore_index=True); OP['Kd'] = pd.to_datetime(OP.K); OP['exp'] = pd.to_datetime(OP.exp.str.slice(0, 19))
OP = OP.sort_values('Kd').drop_duplicates(['K', 'cls', 'strike', 'exp', 'und'], keep='last')
LV = {}                                    # ymd → dict(king, callw, putw, placebo)
for Kd, x in OP.groupby('Kd'):
    d = int(Kd.strftime('%Y%m%d')); s = BY.get(d)
    if s is None or 'atr' not in s: continue
    F = s['pc']; x = x[(x.und == front_code(Kd.date())) & (x.exp > Kd + pd.Timedelta(hours=9.5))]
    if len(x) < 20: continue
    call = (x.cls.values == 'C'); K_ = x.strike.values.astype(float); oi = x.oi.values.astype(float)
    T = np.maximum((x.exp - (Kd + pd.Timedelta(hours=9))).dt.total_seconds().values / 86400, 0.5) / 365
    iv = implied(F, K_, T, x.settle.values.astype(float), call); gd = ~np.isnan(iv)
    if gd.sum() < 20: continue
    v = iv[gd] * np.sqrt(T[gd]); d1 = np.log(F / K_[gd]) / v + v / 2; gam = np.exp(-d1 ** 2 / 2) / np.sqrt(2 * np.pi) / (F * v) * oi[gd]
    net_all = (gam[call[gd]].sum() - gam[~call[gd]].sum()) / gam.sum()
    g = pd.DataFrame({'k': K_[gd], 'c': np.where(call[gd], gam, 0.0), 'p': np.where(call[gd], 0.0, gam)}).groupby('k').sum()
    g = g[(g.index >= F - 2.5 * s['atr']) & (g.index <= F + 2.5 * s['atr'])]
    if len(g) < 6: continue
    tot = g.c + g.p; king = float(tot.idxmax())
    up, dn = g[g.index >= F], g[g.index <= F]
    callw = float(up.c.idxmax()) if len(up) and up.c.max() > 0 else None
    putw = float(dn.p.idxmax()) if len(dn) and dn.p.max() > 0 else None
    low = tot[tot <= tot.median()].index.difference([k for k in (king, callw, putw) if k is not None])
    plc = float(min(low, key=lambda k: abs(k - F))) if len(low) else None
    LV[d] = dict(king=king, callw=callw, putw=putw, plc=plc, nstr=len(g), net=float(net_all), share=float(tot.max() / tot.sum()), callheavy=bool(g.c[king] > g.p[king]))

def touch(s, level, only=None, through=False):
    """First touch 09:30-15:00 from the far side → (side, R) or None. only = +1 / -1 keeps that side only."""
    i0, i1 = s['i0'], s['i1']; atr = s['atr']; stop = 0.20 * atr; tgt = 0.40 * atr; last = i0 + int(np.searchsorted(TOD[i0:i1], 54000))
    for i in range(i0 + 1, last):
        pcl = C[i - 1]
        if pcl >= level + 0.05 * atr and L[i] <= level - 0.25: side = 1
        elif pcl <= level - 0.05 * atr and H[i] >= level + 0.25: side = -1
        else: continue
        if only is not None and side != only: return None
        if through: side = -side          # trade with the approach; stop / target below are by the trade's side
        end = i0 + int(np.searchsorted(TOD[i0:i1], 57300))                # 15:55
        for j in range(i, min(end, i1)):
            if side == 1:
                if L[j] <= level - stop: return side, (-stop - 0.25) / stop
                if j > i and H[j] >= level + tgt: return side, (tgt - 0.25) / stop
                if j == i and C[j] >= level + tgt and H[j] >= level + tgt and O[j] > level: pass     # target before the fill cannot count
            else:
                if H[j] >= level + stop: return side, (-stop - 0.25) / stop
                if j > i and L[j] <= level - tgt: return side, (tgt - 0.25) / stop
        ex = C[min(end, i1) - 1]; return side, (side * (ex - level) - 0.25) / stop
    return None
days = sorted(LV)
net = pd.Series({d: LV[d]['net'] for d in days}); shr = pd.Series({d: LV[d]['share'] for d in days})
hi = net.rolling(250, min_periods=120).quantile(2 / 3).shift(1); lo = net.rolling(250, min_periods=120).quantile(1 / 3).shift(1)
big = shr.rolling(250, min_periods=120).quantile(2 / 3).shift(1)
SPEC = [('S1 FADE king, long-gamma day', False, lambda d: net[d] >= hi[d]),
        ('S2 THROUGH king, short-gamma day', True, lambda d: net[d] <= lo[d]),
        ('S3 FADE call-heavy king', False, lambda d: LV[d]['callheavy']),
        ('S4 THROUGH put-heavy king', True, lambda d: not LV[d]['callheavy']),
        ('S5 FADE big king node', False, lambda d: shr[d] >= big[d])]
def per(rows, a, b): return np.array([r for d, r in rows if a <= d <= b])
PP = ((20110101, 20181231), (20190101, 20241231), (20250101, 20261231))
say(__doc__.strip().splitlines()[0]); say(f'sessions with gamma strikes: {len(days)} · {days[0]} → {days[-1]}')
say(f'call-heavy king on {100*np.mean([LV[d]["callheavy"] for d in days]):.0f} % of days · median king share of the band {100*shr.median():.0f} % · median NET {net.median():+.2f}'); say()
say('cell                              | P1 2011-18 n  meanR  win | P2 2019-24 n  meanR  win | P3 2025-26 n  meanR  win | P1+P2 t | placebo P1    P2    P3  | verdict')
npass = 0
for i, (name, through, cond) in enumerate(SPEC):
    rows, prow = [], []
    for d in days:
        c = cond(d)
        if not (c == c) or not c: 
            if i >= 2 and LV[d]['plc'] is not None:                      # S3-S5: placebo = every placebo touch
                r = touch(BY[d], LV[d]['plc'], None, through)
                if r: prow.append((d, r[1]))
            continue
        r = touch(BY[d], LV[d]['king'], None, through)
        if r: rows.append((d, r[1]))
        if LV[d]['plc'] is not None:
            r = touch(BY[d], LV[d]['plc'], None, through)
            if r: prow.append((d, r[1]))
    x = [per(rows, *p) for p in PP]; q = [per(prow, *p) for p in PP]
    m = [float(v.mean()) if len(v) else float('nan') for v in x]; w = [100 * float((v > 0).mean()) if len(v) else float('nan') for v in x]
    pm = [float(v.mean()) if len(v) else float('nan') for v in q]
    pool = np.concatenate(x[:2]); t = float(pool.mean() / (pool.std(ddof=1) / math.sqrt(len(pool)))) if len(pool) > 2 else float('nan')
    ok = len(x[0]) >= 40 and len(x[1]) >= 40 and len(x[2]) >= 10 and min(m) > 0 and t >= 2.8 and m[0] > pm[0] and m[1] > pm[1]
    npass += bool(ok)
    say(f'{name:33s} | {len(x[0]):5d} {m[0]:+.3f} {w[0]:3.0f} % | {len(x[1]):5d} {m[1]:+.3f} {w[1]:3.0f} % | {len(x[2]):5d} {m[2]:+.3f} {w[2]:3.0f} % | {t:+5.2f} | {pm[0]:+.3f} {pm[1]:+.3f} {pm[2]:+.3f} | {"PASS" if ok else "FAIL"}')
def rank250(ser):
    v = ser.values; out = np.full(len(v), np.nan)
    for i in range(120, len(v)):
        w = v[max(0, i - 250):i]; out[i] = float((w < v[i]).mean())
    return pd.Series(out, index=ser.index)
RK = {'NET (low = short gamma)': rank250(net), 'king share of the band': rank250(shr)}
TCH = {thr: {d: touch(BY[d], LV[d]['king'], None, thr) for d in days} for thr in (False, True)}
say(); say('=== RANGES: king-node touches by the rank of the day\'s value among the prior 250 sessions')
say('measure · range · trade              | P1 n  meanR | P2 n  meanR | P3 n  meanR | P1+P2 t | verdict')
for mname, rk in RK.items():
    for b in range(5):
        for thr in (False, True):
            rows = [(d, TCH[thr][d][1]) for d in days if rk[d] == rk[d] and min(int(rk[d] * 5), 4) == b and TCH[thr][d]]
            x = [per(rows, *p) for p in PP]; m = [float(v.mean()) if len(v) else float('nan') for v in x]
            pool = np.concatenate(x[:2]); t = float(pool.mean() / (pool.std(ddof=1) / math.sqrt(len(pool)))) if len(pool) > 2 else float('nan')
            ok = len(x[0]) >= 30 and len(x[1]) >= 30 and len(x[2]) >= 8 and min(m) > 0 and t >= 3.3
            npass += bool(ok)
            say(f'{mname:24s} {20*b:3d}-{20*b+20:3d} % {"THROUGH" if thr else "FADE   "} | {len(x[0]):4d} {m[0]:+.3f} | {len(x[1]):4d} {m[1]:+.3f} | {len(x[2]):4d} {m[2]:+.3f} | {t:+5.2f} | {"PASS" if ok else "FAIL"}')
say()
say('Quarterly NQ options only. Cells chosen after the first test\'s result: a pass is a candidate for a forward record.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 25 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
