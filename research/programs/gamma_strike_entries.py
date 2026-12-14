#!/usr/bin/env python3
"""gamma_strike_entries.py — research/preregistered/2026-12-14_gamma_strike_entries.md. Read-only research. → out/gamma_strike_entries.txt
First-touch entries at the gamma strikes of the quarterly NQ options (king node, call wall, put wall) against a low-gamma placebo strike."""
import calendar, datetime as dtm, glob, io, math, os, subprocess
import numpy as np, pandas as pd
from scipy.special import ndtr
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = '/media/theone/381C48C51C48803C/databento_20261110'; LIVE = f'{DB}/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/gamma_strike_entries.txt'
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
    g = pd.DataFrame({'k': K_[gd], 'c': np.where(call[gd], gam, 0.0), 'p': np.where(call[gd], 0.0, gam)}).groupby('k').sum()
    g = g[(g.index >= F - 2.5 * s['atr']) & (g.index <= F + 2.5 * s['atr'])]
    if len(g) < 6: continue
    tot = g.c + g.p; king = float(tot.idxmax())
    up, dn = g[g.index >= F], g[g.index <= F]
    callw = float(up.c.idxmax()) if len(up) and up.c.max() > 0 else None
    putw = float(dn.p.idxmax()) if len(dn) and dn.p.max() > 0 else None
    low = tot[tot <= tot.median()].index.difference([k for k in (king, callw, putw) if k is not None])
    plc = float(min(low, key=lambda k: abs(k - F))) if len(low) else None
    LV[d] = dict(king=king, callw=callw, putw=putw, plc=plc, nstr=len(g))

def touch(s, level, only=None):
    """First touch 09:30-15:00 from the far side → (side, R) or None. only = +1 / -1 keeps that side only."""
    i0, i1 = s['i0'], s['i1']; atr = s['atr']; stop = 0.20 * atr; tgt = 0.40 * atr; last = i0 + int(np.searchsorted(TOD[i0:i1], 54000))
    for i in range(i0 + 1, last):
        pcl = C[i - 1]
        if pcl >= level + 0.05 * atr and L[i] <= level - 0.25: side = 1
        elif pcl <= level - 0.05 * atr and H[i] >= level + 0.25: side = -1
        else: continue
        if only is not None and side != only: return None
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
CELLS = {'E1 king node, every touch': [], 'E2 king node, side = bias': [], 'E3 call wall short / put wall long': [], 'P0 placebo strike': []}
for d, lv in sorted(LV.items()):
    s = BY[d]
    r = touch(s, lv['king'])
    if r:
        CELLS['E1 king node, every touch'].append((d, r[1]))
        if s.get('bias', 0) != 0 and r[0] == s['bias']: CELLS['E2 king node, side = bias'].append((d, r[1]))
    for key, only in (('callw', -1), ('putw', 1)):
        if lv[key] is not None:
            r = touch(s, lv[key], only)
            if r: CELLS['E3 call wall short / put wall long'].append((d, r[1]))
    if lv['plc'] is not None:
        r = touch(s, lv['plc'])
        if r: CELLS['P0 placebo strike'].append((d, r[1]))
def per(rows, a, b): return np.array([r for d, r in rows if a <= d <= b])
PP = ((20110101, 20181231), (20190101, 20241231), (20250101, 20261231))
say(__doc__.strip().splitlines()[0])
days = sorted(LV); say(f'sessions with gamma strikes: {len(days)} · {days[0]} → {days[-1]} · median strikes in the band {int(np.median([v["nstr"] for v in LV.values()]))}')
kd = [abs(LV[d]['king'] - BY[d]['pc']) / BY[d]['atr'] for d in days]; say(f'king node distance from the prior close: median {np.median(kd):.2f} ATR · touched in the session on {100*len(CELLS["E1 king node, every touch"])/len(days):.0f} % of days')
say()
plc = [per(CELLS['P0 placebo strike'], *p) for p in PP]
say('cell                                 | P1 2011-18 n  meanR  win | P2 2019-24 n  meanR  win | P3 2025-26 n  meanR  win | P1+P2 t | vs placebo P1  P2 | verdict')
npass = 0
for name, rows in CELLS.items():
    x = [per(rows, *p) for p in PP]; m = [float(v.mean()) if len(v) else float('nan') for v in x]; w = [100 * float((v > 0).mean()) if len(v) else float('nan') for v in x]
    pool = np.concatenate(x[:2]); t = float(pool.mean() / (pool.std(ddof=1) / math.sqrt(len(pool)))) if len(pool) > 2 else float('nan')
    judged = not name.startswith('P0')
    ok = judged and len(x[0]) >= 60 and len(x[1]) >= 60 and len(x[2]) >= 15 and min(m) > 0 and t >= 2.6 and m[0] > plc[0].mean() and m[1] > plc[1].mean()
    npass += bool(ok)
    say(f'{name:36s} | {len(x[0]):5d} {m[0]:+.3f} {w[0]:3.0f} % | {len(x[1]):5d} {m[1]:+.3f} {w[1]:3.0f} % | {len(x[2]):5d} {m[2]:+.3f} {w[2]:3.0f} % | {t:+5.2f} | '
        + (f'{m[0]-plc[0].mean():+.3f} {m[1]-plc[1].mean():+.3f}' if judged else '      —      ') + ' | ' + (('PASS' if ok else 'FAIL') if judged else 'reference'))
say()
say('Quarterly NQ options only: weekly, daily and index / ETF options are not in this data. A pass is a candidate for a forward record.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 3 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
