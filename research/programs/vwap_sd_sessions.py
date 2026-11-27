#!/usr/bin/env python3
"""vwap_sd_sessions.py — 2026-11-19, research/preregistered/2026-11-19_vwap_sd_sessions.md. Read-only. Output out/vwap_sd_sessions.txt."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
P = {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}
# window: (anchor group, first event minute, last event minute, flat minute) in minutes since the group's start
WIN = {'Asia 18:30-02:00': ('on', 30, 480, 480), 'London 02:00-09:00': ('on', 480, 900, 925), 'NY open 09:45-11:00': ('ny', 15, 90, 385), 'NY rest 11:00-15:00': ('ny', 90, 330, 385)}

def load(sym):
    B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    dt = pd.to_datetime(B.t, unit='s'); B['m'] = dt.dt.hour * 60 + dt.dt.minute
    on = (B.m >= 1080) | (B.m < 570)                                    # overnight group: 18:00 → 09:29, keyed by the day it ends on
    B['on_key'] = np.where(on, (dt + pd.Timedelta(hours=6)).dt.strftime('%Y%m%d').astype(int), 0)
    B['on_min'] = np.where(B.m >= 1080, B.m - 1080, B.m + 360)
    B['ny_key'] = np.where((B.m >= 570) & (B.m < 960), dt.dt.strftime('%Y%m%d').astype(int), 0)
    B['ny_min'] = B.m - 570
    return B

def trades(B, cost, rmin):
    rows = []
    for grp in ('on', 'ny'):
        for key, g in B[B[f'{grp}_key'] > 0].groupby(f'{grp}_key'):
            if len(g) < (600 if grp == 'on' else 350): continue
            mm = g[f'{grp}_min'].values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv')
            tp = (h + l + c) / 3; cv = np.maximum(np.cumsum(v), 1); vw = np.cumsum(tp * v) / cv; sd = np.sqrt(np.maximum(0, np.cumsum(tp * tp * v) / cv - vw * vw))
            z = np.where(sd > 0, (c - vw) / np.where(sd > 0, sd, 1), 0.0); n = len(g)
            def run(i, d, stop, tgt, flat):
                if i + 1 >= n: return None
                e = o[i + 1]; R = d * (e - stop)
                if R < rmin: return None
                for j in range(i + 1, n):
                    if mm[j] >= flat: return (d * (o[j] - e) - cost) / R
                    if (l[j] <= stop) if d > 0 else (h[j] >= stop): return (-R - cost) / R
                    if tgt is not None and ((h[j] >= tgt) if d > 0 else (l[j] <= tgt)): return (d * (tgt - e) - cost) / R
                return (d * (c[n - 1] - e) - cost) / R
            for wname, (wg, a, b, flat) in WIN.items():
                if wg != grp: continue
                idx = np.where((mm >= a) & (mm < b))[0]
                if len(idx) < 10: continue
                done = set(); beyond = 0; run3 = 0; side3 = 0
                for i in idx:
                    if i == 0 or sd[i] <= 0: continue
                    zi, zp = z[i], z[i - 1]; d = 1 if zi > 0 else -1
                    if 'T1' not in done and abs(zi) > 1 and not (zp * d > 1):
                        r = run(i, d, vw[i], vw[i] + 2 * d * sd[i], flat); done.add('T1')
                        if r is not None: rows.append((key, wname, 'T1 break of 1 SD', r))
                    if 'T2' not in done and abs(zi) > 2 and not (zp * d > 2):
                        r = run(i, d, vw[i] + d * sd[i], vw[i] + 3 * d * sd[i], flat); done.add('T2')
                        if r is not None: rows.append((key, wname, 'T2 break of 2 SD', r))
                    if abs(zi) > 1 and d == side3: run3 += 1
                    elif abs(zi) > 1: run3, side3 = 1, d
                    else: run3, side3 = 0, 0
                    if 'T3' not in done and run3 == 3:
                        r = run(i, side3, vw[i], None, flat); done.add('T3')
                        if r is not None: rows.append((key, wname, 'T3 band walk', r))
                    if abs(zi) > 1: beyond = d
                    elif 'T4' not in done and beyond != 0 and zi * beyond < 0:
                        dd = -beyond; r = run(i, dd, vw[i] + beyond * sd[i], vw[i] + dd * sd[i], flat); done.add('T4')
                        if r is not None: rows.append((key, wname, 'T4 VWAP reclaim', r))
                    if len(done) == 4: break
    return pd.DataFrame(rows, columns=['d', 'win', 'test', 'R'])

def stat(x):
    return (len(x), x.mean() if len(x) else np.nan, x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else 0.0)

L = [__doc__.strip().splitlines()[0], '']
NQ = load('NQ'); X = trades(NQ, 0.25, 2.0); ES = load('ES'); Y = trades(ES, 0.10, 0.5)
L.append('SESSION TESTS — net R per trade (n) by period; t on NQ 2020-26; ES 2010-19 / 2020-26')
for test in sorted(X.test.unique()):
    for w in WIN:
        a = X[(X.test == test) & (X.win == w)]; e = Y[(Y.test == test) & (Y.win == w)]
        per = [stat(a[(a.d >= lo) & (a.d <= hi)].R) for lo, hi in P.values()]; late = stat(a[a.d >= 20200101].R)
        es = [stat(e[(e.d >= 20100101) & (e.d <= 20191231)].R), stat(e[e.d >= 20200101].R)]
        ok = all(p[1] > 0 for p in per) and late[2] >= 3 and all(s[1] > 0 for s in es)
        lead = (not ok) and per[1][1] > 0 and per[2][1] > 0 and late[2] >= 2
        L.append(f'{test:20s} {w:20s} ' + '  '.join(f'{p[1]:+.3f} ({p[0]})' for p in per) + f'   t {late[2]:+5.2f}   ES {es[0][1]:+.3f} / {es[1][1]:+.3f}   win {100 * (a[a.d >= 20200101].R > 0).mean():.0f} %   '
                 + ('PASS' if ok else 'FAIL' + (' (lead: NQ since 2020)' if lead else '')))
    L.append('')

# ── filters on the two hand trades: z at the minute before entry, NY 09:30 anchor ──
ny = NQ[NQ.ny_key > 0].copy()
tp = (ny.h + ny.l + ny.c) / 3; ny['pv'] = tp * ny.v; ny['p2v'] = tp * tp * ny.v
gk = ny.groupby('ny_key'); cv = gk.v.cumsum().clip(lower=1); ny['vw'] = gk.pv.cumsum() / cv; ny['sd'] = np.sqrt((gk.p2v.cumsum() / cv - ny.vw ** 2).clip(lower=0))
ny['z'] = np.where(ny.sd > 0, (ny.c - ny.vw) / ny.sd.replace(0, np.nan), np.nan)
zmap = dict(zip(zip(ny.ny_key.values, ny.ny_min.values), ny.z.values))
F = pd.read_csv(f'{OUT}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
fr = []
for r in F.itertuples():
    em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]) - 570; zz = zmap.get((r.date, em - 1)); R = abs(r.entry - r.stop)
    if zz is None or np.isnan(zz) or R <= 0: continue
    fr.append((r.date, (r.pts - 0.25) / R, zz * (1 if r.side == 'LONG' else -1)))
FL = pd.DataFrame(fr, columns=['d', 'R', 'z'])
# 10:00 momentum: the card's signal, the ATR scale-out, net R per signal day
Call = NQ.c.values; days = [(k, g) for k, g in ny.groupby('ny_key') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]; mr = []
def unit(i0, p, d, R, m, h, l, c):
    ps = d * p; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 384: break
        last = i; a = min(d * h[i], d * l[i]); f = max(d * h[i], d * l[i])
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
        if f >= ps + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = d * c[last] - ps
    return ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2
for n in range(14, len(days)):
    day, g = days[n]; m = g.ny_min.values; o, h, l, c = (g[x].values for x in 'ohlc')
    if m[0] != 0 or 29 not in m or 30 not in m: continue
    i59 = int(np.where(m == 29)[0][0]); i10 = int(np.where(m == 30)[0][0]); G = g.index[0] + i59
    if G < 45: continue
    seg = Call[G - 45:G + 1]; mv = seg[-1] - seg[0]; path = np.abs(np.diff(seg)).sum(); d = int(np.sign(mv)); vw = g.vw.values; zz = g.z.values[i59]
    if d == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw[i59]) * d <= 0 or (c[i59] - o[0]) * d <= 0 or np.isnan(zz): continue
    R = 0.15 * float(np.mean(rng[n - 14:n])); mr.append((day, (unit(i10, o[i10], d, R, m, h, l, c) - 0.25) / R, zz * d))
M = pd.DataFrame(mr, columns=['d', 'R', 'z'])
L.append('FILTERS ON THE HAND TRADES (skip = the trades the rule would not take; net R)')
for name, T, skip in (('F1 flags, wrong side of VWAP (z < 0)', FL, FL.z < 0), ('F2 flags, beyond 2 SD (z > 2)', FL, FL.z > 2), ('M1 10:00 momentum, z < 1', M, M.z < 1), ('M2 10:00 momentum, z > 2', M, M.z > 2)):
    ok = True; parts = []
    for p, (lo, hi) in P.items() if T is M else {'2010-19': P['2010-19'], '2020-26': (20200101, 20261231), '2025-26': P['2025-26']}.items():
        s = (T.d >= lo) & (T.d <= hi); a = T[s]; sk = a[skip[s]]; kp = a[~skip[s]]
        parts.append(f'{p}: all {len(a)} {a.R.mean():+.3f} (tot {a.R.sum():+.0f}) | skipped {len(sk)} {sk.R.mean():+.3f} | kept {len(kp)} {kp.R.mean():+.3f} (tot {kp.R.sum():+.0f})')
        if p in ('2010-19', '2020-26', '2020-24'): ok &= bool(len(sk) and len(kp) and sk.R.mean() < 0 and kp.R.mean() > a.R.mean())
        if p == '2025-26': ok &= bool(len(kp) and kp.R.mean() >= a.R.mean())
        if p in ('2020-26', '2020-24'): ok &= bool(kp.R.sum() >= 0.9 * a.R.sum())
    L.append(f'{name}: {"PASS" if ok else "FAIL"}'); L += ['    ' + x for x in parts]
L += ['', 'description — net R by z (SDs from VWAP on the trade\'s side), 2010-19 / 2020-26:']
for name, T in (('flags', FL), ('10:00 momentum', M)):
    for lo_, hi_ in ((-np.inf, 0), (0, 1), (1, 2), (2, np.inf)):
        b = (T.z > lo_) & (T.z <= hi_)
        L.append(f'  {name:15s} z {lo_:>5} … {hi_:<4}: ' + ' / '.join(f'{T[b & (T.d >= lo) & (T.d <= hi)].R.mean():+.3f} (n {int((b & (T.d >= lo) & (T.d <= hi)).sum())})' for lo, hi in ((20100101, 20191231), (20200101, 20261231))))
open(f'{OUT}/vwap_sd_sessions.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
