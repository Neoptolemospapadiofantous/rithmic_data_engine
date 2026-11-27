#!/usr/bin/env python3
"""flag_level_opt.py — research/preregistered/2026-11-05_flag_level_opt.md. Read-only."""
import os, io, csv, math, runpy, contextlib, itertools, numpy as np, pandas as pd
os.environ['COSTMODE'] = 'today'
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scalp_direction_battery.py'))
D, INFO, ATR, leg, cpts, YR, era, days = G['D'], G['INFO'], G['ATR'], G['leg'], G['cpts'], G['YR'], G['era'], G['days']
ROOT = '/home/theone/Desktop/rithmic_engine'
# earnings sessions
rel = []
for ln in open(f'{ROOT}/research/programs/inputs_earnings/megacap_earnings_edgar.txt'):
    ln = ln.strip()
    if not ln or ln.startswith('#'): continue
    t = ln.split(',')[0]; ts = pd.Timestamp(t); rel.append(ts.value // 10 ** 9)   # ET wall clock as epoch
rel = np.array(sorted(rel)); dset = sorted(D); prev = {d: dset[k - 1] for k, d in enumerate(dset) if k}
EARN = {d for d in dset if d in prev and ((rel > prev[d] * 86400 + 960 * 60) & (rel <= d * 86400 + 570 * 60)).any()}
T = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/wick_flag_replay_A_feat.csv')):
    d = pd.Timestamp(a[0]).value // 10 ** 9 // 86400
    if d not in INFO or d not in ATR: continue
    dr = 1 if a[2] == 'LONG' else -1
    if INFO[d]['gd'] != dr: continue
    hh, mm = map(int, a[3].split(':')); i = hh * 60 + mm - 570
    if i < 0 or i >= 385: continue
    e, st, tg = float(a[4]), float(a[5]), float(a[6])
    T.append(dict(d=d, i=i, dr=dr, e=e, s=abs(e - st), M=abs(tg - e), y=YR[d], era=era(YR[d]), atr=ATR[d],
                  aday=INFO[d]['aday'], gap=abs(INFO[d]['gap']) / ATR[d], earn=d in EARN, hm=hh * 100 + mm))
T.sort(key=lambda t: (t['d'], t['i']))
def sim(t, s=None, k=1.0, split=None):
    s = s or t['s']
    def one(kk):
        tp = kk * t['M'] if kk else 1e9
        p, stp = leg(t['d'], t['i'], t['dr'], t['e'], s, tp); hit = (not stp) and abs(p - tp) < 1e-6
        return p / s - cpts(t['d'], s, stp) / s, hit
    if split:
        a, b = one(split[0]), one(split[1]); return 0.5 * (a[0] + b[0]), a[1] or b[1]
    return one(k)
def streak(r):
    L = c = 0
    for x in r:
        c = c + 1 if x <= 0 else 0; L = max(L, c)
    return L
def evaluate(rows):   # rows: list of (t, netR, hit)
    out = {}
    for E in ('2010-18', '2019-24', '2025-26'):
        v = [(r, h) for (t, r, h) in rows if t['era'] == E]; x = np.array([r for r, _ in v])
        out[E] = (len(x), x.mean() if len(x) else np.nan, (x > 0).mean() * 100 if len(x) else np.nan,
                  np.mean([h for _, h in v]) * 100 if v else np.nan, streak(x) if len(x) else 0)
    return out
def pbo(cands):   # cands: name -> rows ; CSCV over 8 year-blocks
    yrs = sorted({t['y'] for t in T}); blocks = np.array_split(yrs, 8)
    M = {n: [np.array([r for (t, r, h) in rows if t['y'] in set(b)]) for b in blocks] for n, rows in cands.items()}
    names = list(cands); bad = tot = 0
    for IS in itertools.combinations(range(8), 4):
        OS = [k for k in range(8) if k not in IS]
        mi = {n: np.concatenate([M[n][k] for k in IS]).mean() for n in names if sum(len(M[n][k]) for k in IS) > 20}
        mo = {n: np.concatenate([M[n][k] for k in OS]).mean() for n in names if sum(len(M[n][k]) for k in OS) > 20}
        common = [n for n in mi if n in mo]
        if len(common) < 3: continue
        best = max(common, key=lambda n: mi[n]); rank = sorted(common, key=lambda n: mo[n]).index(best) / (len(common) - 1)
        bad += rank < 0.5; tot += 1
    return bad / tot if tot else float('nan')
out = []
def P(s=''): print(s); out.append(s)
def level(name, cands, base):
    P(f'\n=== {name}')
    P(f'  {"candidate":34} | ' + ' | '.join(f'{E}: n    netR  win% tgt% streak' for E in ('2010-18', '2019-24', '2025-26')))
    ev = {n: evaluate(r) for n, r in cands.items()}
    for n in cands:
        P(f'  {n:34} | ' + ' | '.join(f'{E}: {ev[n][E][0]:4d} {ev[n][E][1]:+.3f} {ev[n][E][2]:4.0f} {ev[n][E][3]:4.1f} {ev[n][E][4]:3d}' for E in ('2010-18', '2019-24', '2025-26')))
    ok = [n for n in cands if ev[n]['2010-18'][0] >= 100]
    pick = max(ok, key=lambda n: ev[n]['2010-18'][1]); pb = pbo(cands)
    imp = pick != base and ev[pick]['2019-24'][1] - ev[base]['2019-24'][1] >= 0.05 and pb <= 0.5
    P(f'  → pick on 2010-18: {pick} | 2019-24 {ev[pick]["2019-24"][1]:+.3f} vs base {ev[base]["2019-24"][1]:+.3f} | 2025-26 {ev[pick]["2025-26"][1]:+.3f} vs {ev[base]["2025-26"][1]:+.3f} | PBO {pb:.2f} → {"IMPROVED" if imp else "stays at base"}')
    return pick if imp else base
B = [(t, *sim(t)) for t in T]
base_rows = B
res = {}
# L1 context
res['L1'] = level('L1 CONTEXT', {
    'all (base)': B,
    'drop non-A-day after 10:00': [x for x in B if not (x[0]['i'] >= 30 and not x[0]['aday'])],
    'A-day ≥ 10:00 only': [x for x in B if x[0]['i'] >= 30 and x[0]['aday']],
    'before 10:00 only': [x for x in B if x[0]['i'] < 30],
    'skip earnings sessions': [x for x in B if not x[0]['earn']],
    '|gap| ≥ 0.25 ATR': [x for x in B if x[0]['gap'] >= 0.25],
    '|gap| ≥ 0.5 ATR': [x for x in B if x[0]['gap'] >= 0.5],
    '|gap| < 0.5 ATR': [x for x in B if x[0]['gap'] < 0.5]}, 'all (base)')
res['L2'] = level('L2 WINDOW (entry)', {
    '09:45-10:00': [x for x in B if 945 <= x[0]['hm'] < 1000], '09:45-10:30': [x for x in B if 945 <= x[0]['hm'] < 1030],
    '09:45-11:00 (base)': [x for x in B if 945 <= x[0]['hm'] < 1100], '10:00-11:00': [x for x in B if 1000 <= x[0]['hm'] < 1100],
    '10:30-11:00': [x for x in B if 1030 <= x[0]['hm'] < 1100]}, '09:45-11:00 (base)')
res['L3'] = level('L3 STOP', {
    'wick (base)': B,
    'max(wick, 0.05 ATR)': [(t, *sim(t, s=max(t['s'], 0.05 * t['atr']))) for t in T],
    'max(wick, 0.10 ATR)': [(t, *sim(t, s=max(t['s'], 0.10 * t['atr']))) for t in T],
    'skip wick < 0.03 ATR': [x for x in B if x[0]['s'] >= 0.03 * x[0]['atr']],
    'skip wick > 0.20 ATR': [x for x in B if x[0]['s'] <= 0.20 * x[0]['atr']]}, 'wick (base)')
res['L4'] = level('L4 EXIT', {
    **{f'target {k}× pole' + (' (base)' if k == 1.0 else ''): ([(t, *sim(t, k=k)) for t in T] if k != 1.0 else B) for k in (0.75, 1.0, 1.25, 1.5, 2.0)},
    'split 1 / 1.5': [(t, *sim(t, split=(1.0, 1.5))) for t in T], 'split 1 / 2': [(t, *sim(t, split=(1.0, 2.0))) for t in T],
    'split 0.75 / 1.5': [(t, *sim(t, split=(0.75, 1.5))) for t in T], 'no target (15:55)': [(t, *sim(t, k=0)) for t in T]}, 'target 1.0× pole (base)')
by_day = {}
for x in B: by_day.setdefault(x[0]['d'], []).append(x)
def green(xs):
    o = []
    for x in xs:
        o.append(x)
        if x[1] > 0: break
    return o
res['L5'] = level('L5 DAY RULES', {
    'all flags (base)': B, 'first flag only': [v[0] for v in by_day.values()],
    'first two': [x for v in by_day.values() for x in v[:2]], 'green stop (stop after 1st winner)': [x for v in by_day.values() for x in green(v)]}, 'all flags (base)')
P('\nLEVEL WINNERS: ' + ' · '.join(f'{k}: {v}' for k, v in res.items()))
open(f'{ROOT}/research/programs/out/flag_level_opt.txt', 'w').write('\n'.join(out) + '\n')
