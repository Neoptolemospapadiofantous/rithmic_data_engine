#!/usr/bin/env python3
"""scalp_direction_battery.py — research/preregistered/2026-11-05_scalp_direction_battery.md. Read-only, NQ 1m cache."""
import csv, math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
df = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['ep', 'o', 'h', 'l', 'c'])
df['mod'] = (df.ep % 86400) // 60; df = df[(df['mod'] >= 570) & (df['mod'] < 960)]
df['day'] = df.ep // 86400
D = {}
for d, g in df.groupby('day'):
    if len(g) < 380 or g['mod'].iloc[0] != 570: continue
    idx = (g['mod'].values - 570)
    O = np.full(390, np.nan); H = O.copy(); L = O.copy(); C = O.copy()
    O[idx], H[idx], L[idx], C[idx] = g.o.values, g.h.values, g.l.values, g.c.values
    for A in (O, H, L, C): pd.Series(A).ffill(inplace=True)
    C = pd.Series(C).ffill().values; O = np.where(np.isnan(O), C, O); H = np.where(np.isnan(H), C, H); L = np.where(np.isnan(L), C, L)
    D[d] = (O, H, L, C)
days = sorted(D); YR = {d: int(pd.Timestamp(d * 86400, unit='s').year) for d in days}
ATR, PC = {}, {}
rng_hist = []
for k, d in enumerate(days):
    O, H, L, C = D[d]
    if len(rng_hist) >= 14: ATR[d] = float(np.mean(rng_hist[-14:]))
    if k: PC[d] = D[days[k - 1]][3][-1]
    rng_hist.append(H.max() - L.min())
use = [d for d in days if d in ATR and d in PC]
def era(y): return '2010-18' if y <= 2018 else ('2019-24' if y <= 2024 else '2025-26')
ERAS = ('2010-18', '2019-24', '2025-26')
# day type at the 10:00 candle close (bar index 30 = 10:00 bar; its close = C[30])
INFO = {}
for d in use:
    O, H, L, C = D[d]; o = O[0]; gap = o - PC[d]; hi, lo = H[:31].max(), L[:31].min(); c = C[30]
    straight = abs(c - o) / max(hi - lo, 1e-9) >= 0.55; gd = 1 if gap > 0 else (-1 if gap < 0 else 0)
    aday = straight and gd != 0 and gd * (c - o) > 0
    INFO[d] = dict(gap=gap, gd=gd, aday=aday, straight_gap=aday)
COSTB, COSTS = 1.36, 0.5
import os
MODE = os.environ.get("COSTMODE", "era")   # era = points of the time; today = stop scaled to ATR 400 (today's NQ); gross = no cost
def cpts(d, s, stopped):
    if MODE == "gross": return 0.0
    c = COSTB + (COSTS if stopped else 0.0)
    return c * (ATR[d] / 400.0) if MODE == "today" else c
def bracket(d, i, e, dr, s, k=2.0, start_same_bar=False):
    """fill at price e in bar i, direction dr, stop s pts, target k*s. returns (R net, ambiguous)"""
    O, H, L, C = D[d]; j0 = i if start_same_bar else i + 1
    hh, ll = H[j0:386], L[j0:386]
    if dr > 0: adv, fav = (e - ll), (hh - e)
    else: adv, fav = (hh - e), (e - ll)
    hs = np.nonzero(adv >= s)[0]; ht = np.nonzero(fav >= k * s)[0]
    a = hs[0] if len(hs) else 10 ** 9; b = ht[0] if len(ht) else 10 ** 9
    if a == 10 ** 9 and b == 10 ** 9:
        pts = dr * (C[385] - e); return (pts - cpts(d, s, False)) / s, False
    if a <= b: return (-s - cpts(d, s, True)) / s, a == b
    return (k * s - cpts(d, s, False)) / s, False
def dday(d, i):   # the day's direction at bar i (close of bar i vs open); A-day → gap direction
    O, H, L, C = D[d]
    if INFO[d]['aday'] and i >= 30: return INFO[d]['gd']
    x = C[i] - O[0]; return 1 if x > 0 else (-1 if x < 0 else 0)
def tstat(x): x = np.asarray(x); return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
def fm(x): x = np.asarray(x); return f'{x.mean():+.3f}R w{(x > 0).mean() * 100:3.0f}% n{len(x):5d}' if len(x) > 2 else f'n{len(x)}'
rng = np.random.default_rng(20261105)
out = []
print(f'COST MODE: {MODE}')
def P(*a): s = ' '.join(str(x) for x in a); print(s); out.append(s)
# ---------- 1 / 2 / 7 baseline random entries
P('1-2 BASELINE — random entries with the day (A-day: gap side), 1:2 bracket, net R, by stop (ATR) and day group')
STOPS = (0.01, 0.022, 0.05, 0.10, 0.20)
BASE = {}   # (stop, era, group, window) -> list
for d in use:
    y = era(YR[d]); grp = 'A-day' if INFO[d]['aday'] else 'other'
    for win, (a, b) in (('10-11', (30, 90)), ('0945-11', (15, 90)), ('0945-1015', (15, 45)), ('1015-11', (45, 90)), ('11-12', (90, 150))):
        for i in rng.integers(a, b, 5):
            dr = dday(d, i)
            if dr == 0: continue
            e = D[d][3][i]
            for s in STOPS:
                if win not in ('10-11', '0945-11') and s != 0.022: continue
                r, amb = bracket(d, i, e, dr, s * ATR[d]); BASE.setdefault((s, y, grp, win), []).append((r, amb))
for grp in ('A-day', 'other'):
    for s in STOPS:
        row = [f'  {grp:6} stop {s:5.3f} ATR']
        for y in ERAS:
            v = BASE.get((s, y, grp, '10-11'), []); r = [x[0] for x in v]; amb = np.mean([x[1] for x in v]) if v else 0
            row.append(f'{y}: {fm(r)} amb{amb * 100:3.0f}%')
        P(' | '.join(row))
P('\n7 TIME OF DAY — random entries, stop 0.022 ATR')
for grp in ('A-day', 'other'):
    for win in ('0945-1015', '1015-11', '11-12'):
        P(f'  {grp:6} {win:10} ' + ' | '.join(f'{y}: {fm([x[0] for x in BASE.get((0.022, y, grp, win), [])])}' for y in ERAS))
# ---------- 3-6 candle ideas
def run_idea(name, signal_fn, entry_fn, stops=(0.05, 0.022)):
    res = {s: {} for s in stops}
    for d in use:
        O, H, L, C = D[d]; y = era(YR[d]); busy = {s: -1 for s in stops}
        rs = np.cumsum(H - L) / np.arange(1, 391)
        for i in range(15, 90):
            dr = dday(d, i)
            if dr == 0: continue
            if not signal_fn(d, i, dr, rs): continue
            fill = entry_fn(d, i, dr)
            if fill is None: continue
            fi, e, same = fill
            for s in stops:
                if fi <= busy[s]: continue
                S = s * ATR[d]; r, amb = bracket(d, fi, e, dr, S, start_same_bar=same)
                # occupancy: rough — skip signals for the next bars until exit; approximate exit bar by first touch
                busy[s] = fi + 10
                res[s].setdefault(y, []).append(r)
    return res
def ign_sig(d, i, dr, rs):
    O, H, L, C = D[d]; rg = H[i] - L[i]
    if i < 1 or rg < 2 * rs[i - 1] or rg <= 0: return False
    pos = (C[i] - L[i]) / rg; return pos >= 0.75 if dr > 0 else pos <= 0.25
def next_open(d, i, dr): return (i + 1, D[d][0][i + 1], True) if i + 1 < 386 else None
def pause_sig(d, i, dr, rs):
    O, H, L, C = D[d]
    if i < 3: return False
    m = i - 3; ins = all(H[k] <= H[m] and L[k] >= L[m] for k in (i - 2, i - 1))
    return ins and ((dr > 0 and H[i] > H[m]) or (dr < 0 and L[i] < L[m]))
def pause_fill(d, i, dr):
    O, H, L, C = D[d]; m = i - 3; e = H[m] + 0.25 if dr > 0 else L[m] - 0.25
    if (dr > 0 and C[i] < e - 0) and False: return None
    return (i, e, False)
def fail_sig(d, i, dr, rs):
    O, H, L, C = D[d]
    if i < 1: return False
    return (H[i] > H[i - 1] and C[i] < L[i - 1]) if dr < 0 else (L[i] < L[i - 1] and C[i] > H[i - 1])
def runs(n):
    def f(d, i, dr, rs):
        C = D[d][3]
        if i < n: return False
        return all(dr * (C[k] - C[k - 1]) > 0 for k in range(i - n + 1, i + 1))
    return f
IDEAS = [('3 ignition candle', ign_sig, next_open), ('4 pause → break', pause_sig, pause_fill), ('5 failed push', fail_sig, next_open),
         ('6 run of 3 closes', runs(3), next_open), ('6 run of 4 closes', runs(4), next_open), ('6 run of 5 closes', runs(5), next_open)]
P('\n3-6 CANDLE IDEAS vs random baseline (same window 09:45-11:00, same direction rule, same stop)')
for name, sf, ef in IDEAS:
    res = run_idea(name, sf, ef)
    for s in (0.05, 0.022):
        row = [f'  {name:20} stop {s:5.3f}']; ok = True; diffs = {}
        for y in ERAS:
            r = np.array(res[s].get(y, [])); b = np.array([x[0] for v in [BASE.get((s, y, g, '0945-11'), []) for g in ('A-day', 'other')] for x in v])
            df_ = r.mean() - b.mean() if len(r) and len(b) else float('nan'); diffs[y] = (df_, r, b)
            row.append(f'{y}: {fm(r)} (base {b.mean():+.3f}, Δ{df_:+.3f})')
        dt = (diffs['2019-24'][1].mean() - diffs['2019-24'][2].mean()) / math.sqrt(diffs['2019-24'][1].var(ddof=1) / len(diffs['2019-24'][1]) + diffs['2019-24'][2].var(ddof=1) / len(diffs['2019-24'][2]))
        ok = s == 0.05 and diffs['2010-18'][0] >= 0.10 and diffs['2019-24'][0] >= 0.10 and dt >= 2 and diffs['2019-24'][1].mean() > 0 and diffs['2025-26'][1].mean() > 0
        P(' | '.join(row) + f' | t(Δ 19-24) {dt:+.1f} {"PASS" if ok else ("fail" if s == 0.05 else "(reported)")}')
# ---------- 8 classifier
P('\n8 A-DAY CLASSIFIER at 10:00 — move 10:00 → 15:59 in the gap direction (ATR), share ≥ 0.5 ATR further')
for y in ERAS + ('all',):
    for gb, (lo, hi) in (('|gap|<0.25', (0, 0.25)), ('0.25-0.5', (0.25, 0.5)), ('≥0.5', (0.5, 99))):
        for st in (True, False):
            v = []
            for d in use:
                if y != 'all' and era(YR[d]) != y: continue
                g = abs(INFO[d]['gap']) / ATR[d]
                if not (lo <= g < hi) or INFO[d]['gd'] == 0 or INFO[d]['aday'] != st: continue
                C = D[d][3]; v.append(INFO[d]['gd'] * (C[-1] - C[30]) / ATR[d])
            v = np.array(v)
            if len(v) > 5: P(f'  {y:7} gap {gb:10} straight-on-gap {"YES" if st else "no ":3}: n{len(v):4d}  mean {v.mean():+.3f} ATR (t {tstat(v):+.1f})  ≥0.5 further {(v >= 0.5).mean() * 100:4.1f}%  ≤−0.5 {(v <= -0.5).mean() * 100:4.1f}%')
# ---------- 9 / 10 flags
def et_bar(hhmm): hh, mm = map(int, hhmm.split(':')); return hh * 60 + mm - 570
F = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/wick_flag_replay_A_feat.csv')):
    dd = pd.Timestamp(a[0]).value // 10 ** 9 // 86400
    if dd not in INFO: continue
    dr = 1 if a[2] == 'LONG' else -1
    if INFO[dd]['gd'] != dr: continue
    i = et_bar(a[3]); e, st, tg = float(a[4]), float(a[5]), float(a[6])
    if i < 0 or i >= 385: continue
    F.append((dd, i, dr, e, abs(e - st), abs(tg - e)))
def leg(d, i, dr, e, s, tpts):
    O, H, L, C = D[d]; hh, ll = H[i + 1:386], L[i + 1:386]
    adv = (e - ll) if dr > 0 else (hh - e); fav = (hh - e) if dr > 0 else (e - ll)
    hs = np.nonzero(adv >= s)[0]; ht = np.nonzero(fav >= tpts)[0]
    a = hs[0] if len(hs) else 10 ** 9; b = ht[0] if len(ht) else 10 ** 9
    if a == b == 10 ** 9: return dr * (C[385] - e), False
    if a <= b: return -s, True
    return tpts, False
P('\n9 SCALP vs HOLD vs SPLIT on gap-side flags (net R, re-simulated on bars)')
R9 = {}
for (d, i, dr, e, s, tp) in F:
    grp = 'A-day' if (INFO[d]['aday'] and i >= 30) else ('pre-10' if i < 30 else 'other'); y = era(YR[d])
    hp, hstop = leg(d, i, dr, e, s, tp); sp, sstop = leg(d, i, dr, e, s, 2 * s)
    cost = lambda stopped: cpts(d, s, stopped) / s
    R9.setdefault((grp, y), []).append(((hp / s) - cost(hstop), (sp / s) - cost(sstop), 0.5 * (hp + sp) / s - 0.5 * (cpts(d, s, hstop) + cpts(d, s, sstop)) / s))
for grp in ('A-day', 'other', 'pre-10'):
    for y in ERAS:
        v = np.array(R9.get((grp, y), []))
        if len(v) < 5: continue
        P(f'  {grp:6} {y}: n{len(v):4d}  hold {v[:, 0].mean():+.3f}  scalp 2R {v[:, 1].mean():+.3f}  split {v[:, 2].mean():+.3f}   (win% hold {(v[:, 0] > 0).mean() * 100:.0f} / 2R {(v[:, 1] > 0).mean() * 100:.0f})')
P('\n10 HOLD IF IT GOES STRAIGHT (10 bars after the fill: MFE ≥ 1R and MAE ≤ 0.3R → hold, else exit at that close)')
R10 = {}
for (d, i, dr, e, s, tp) in F:
    O, H, L, C = D[d]; y = era(YR[d]); j = i + 10
    if j >= 385: continue
    hold_r, hstop = leg(d, i, dr, e, s, tp); hold_net = hold_r / s - cpts(d, s, hstop) / s
    hh, ll = H[i + 1:j + 1], L[i + 1:j + 1]
    adv = ((e - ll) if dr > 0 else (hh - e)).max(); fav = ((hh - e) if dr > 0 else (e - ll)).max()
    exited_early = adv >= s or fav >= tp
    if exited_early: rule = hold_net; cand = None
    else:
        keep = fav >= s and adv <= 0.3 * s; exit_net = dr * (C[j] - e) / s - cpts(d, s, False) / s
        rule = hold_net if keep else exit_net; cand = (keep, hold_net, exit_net)
    R10.setdefault(y, []).append((hold_net, rule, cand))
for y in ERAS:
    v = R10.get(y, []); h = np.array([x[0] for x in v]); r = np.array([x[1] for x in v])
    cands = [x[2] for x in v if x[2] is not None]; frac = np.mean([c[0] for c in cands]) if cands else 0
    ctrl = []
    for _ in range(20):
        tot = [x[0] if x[2] is None else (x[2][1] if rng.random() < frac else x[2][2]) for x in v]; ctrl.append(np.mean(tot))
    P(f'  {y}: n{len(v):4d}  always hold {h.mean():+.3f}  rule {r.mean():+.3f}  random-hold control {np.mean(ctrl):+.3f} (held {frac * 100:.0f}% of the undecided)')
open(f'{ROOT}/research/programs/out/scalp_direction_battery_{MODE}.txt', 'w').write('\n'.join(out) + '\n')
