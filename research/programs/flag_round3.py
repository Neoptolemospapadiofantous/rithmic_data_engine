#!/usr/bin/env python3
"""flag_round3.py — research/preregistered/2026-11-05_flag_round3.md. Read-only."""
import os, io, csv, math, runpy, contextlib, datetime as dt, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = '/home/theone/Desktop/rithmic_engine'
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(HERE, 'flag_step_ideas.py'))
T, D, INFO, ATR, cpts, sim, filt, P, out = G['T'], G['D'], G['INFO'], G['ATR'], G['cpts'], G['sim'], G['filt'], G['P'], G['out']
path, trade, keep, SES = G['path'], G['trade'], G['keep'], G['SES']
out.clear()
# volume per RTH minute
v = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 5], names=['ep', 'v'])
v['mod'] = (v.ep % 86400) // 60; v = v[(v['mod'] >= 570) & (v['mod'] < 960)]; v['day'] = v.ep // 86400
VOL = {}
for d, g in v.groupby('day'):
    a = np.zeros(390); a[g['mod'].values - 570] = g.v.values; VOL[d] = a
POLE = {}
for a in csv.reader(open(f'{HERE}/out/wick_flag_replay_A_feat.csv')):
    d = pd.Timestamp(a[0]).value // 10 ** 9 // 86400; hh, mm = map(int, a[3].split(':'))
    POLE[(d, hh * 60 + mm - 570, float(a[4]))] = (int(a[12]), int(a[14]), int(a[15]), float(a[16]))
dl = sorted(D); date = {d: dt.date(1970, 1, 1) + dt.timedelta(days=int(d)) for d in dl}
mon = {}
for d in dl: mon.setdefault((date[d].year, date[d].month), []).append(d)
MEND = {d for v_ in mon.values() for d in v_[-2:]}; MFIRST = {v_[0] for v_ in mon.values()}
QEND = {d for (y, m), v_ in mon.items() if m in (3, 6, 9, 12) for d in v_[-2:]}
def third_friday(y, m):
    x = dt.date(y, m, 15); return x + dt.timedelta(days=(4 - x.weekday()) % 7)
OPEX = {d for d in dl if date[d] == third_friday(date[d].year, date[d].month)}
nth = {}
for t in T:
    O, H, L, C = D[t['d']]; i = t['i']; tf, pb, fb, pxb = POLE.get((t['d'], i, t['e']), (1, 5, 3, 5.0))
    V = VOL.get(t['d'], np.ones(390)); f0 = max(i - fb * tf, 0); p0 = max(f0 - pb * tf, 0)
    t['vratio'] = (V[f0:i].mean() / V[p0:f0].mean()) if f0 > p0 and V[p0:f0].mean() > 0 and i > f0 else np.nan
    t['newext'] = (t['e'] > H[:i].max()) if t['dr'] > 0 else (t['e'] < L[:i].min())
    nth[t['d']] = nth.get(t['d'], 0) + 1; t['nth'] = nth[t['d']]
    t['speed'] = t['M'] / max(pb * tf, 1) / t['atr']
    e, s = t['e'], t['s']
    if t['dr'] > 0: nxt = math.ceil(e / 100) * 100; brk = e - math.floor(e / 100) * 100
    else: nxt = math.floor(e / 100) * 100; brk = math.ceil(e / 100) * 100 - e
    t['obst'] = 0 < abs(nxt - e) <= s; t['broke'] = brk <= 0.25 * s
    t['wd'] = date[t['d']].weekday()
disc = [t for t in T if t['era'] == '2010-18']
vmed = np.nanmedian([t['vratio'] for t in disc]); smed = np.median([t['speed'] for t in disc])
P(f'ROUND 3 — base (all gap-side flags, wick stop, measured move): see flag_step_ideas.txt (+0.259 / +0.433 / +0.179)')
P(f'-- F1 volume (flag ÷ pole per minute; 2010-18 median {vmed:.2f})')
filt('F1a volume ratio < 0.5', [t['vratio'] < 0.5 for t in T]); filt(f'F1b volume ratio < median {vmed:.2f}', [t['vratio'] < vmed for t in T])
filt('F1c volume ratio ≥ median (the opposite)', [t['vratio'] >= vmed for t in T])
P('-- F2 new extreme of the day at entry'); filt('F2a keep entries beyond the day\'s extreme', [t['newext'] for t in T]); filt('F2b keep entries inside the range', [not t['newext'] for t in T])
P('-- F3 nth flag of the day'); filt('F3 2nd+ flags only (after a stop-out)', [t['nth'] >= 2 for t in T]); filt('F3b 1st flag only', [t['nth'] == 1 for t in T])
P('-- F4 target size'); filt('F4a target ≥ 8 R', [t['M'] / t['s'] >= 8 for t in T]); filt('F4b target ≥ 6 R', [t['M'] / t['s'] >= 6 for t in T])
P(f'-- F5 pole speed (2010-18 median {smed:.4f} ATR/min)'); filt('F5 fast poles (≥ median)', [t['speed'] >= smed for t in T])
P('-- F6 round numbers'); filt('F6a drop: a 100-level within +1R ahead', [not t['obst'] for t in T]); filt('F6b only: just broke a 100-level', [t['broke'] for t in T])
P('-- F7 calendar')
for nm, S in (('month-end (last 2 days)', MEND), ('quarter-end (last 2 days)', QEND), ('options expiry (3rd Friday)', OPEX), ('first day of the month', MFIRST)):
    filt(f'F7 skip {nm}', [t['d'] not in S for t in T]); filt(f'F7 only {nm}', [t['d'] in S for t in T])
P('-- F8 weekday')
for k, nm in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri')):
    filt(f'F8 only {nm}', [t['wd'] == k for t in T]); filt(f'F8 skip {nm}', [t['wd'] != k for t in T])
# ---------------- PIPELINE
P('\nPIPELINE — Lucid Pro 50K: a $50 evaluation every Monday while < 5 accounts are open; eval = one-bullet first gap-side flag; funded = P3 with risk = room / 12')
FIRST = {}
for t in T:
    if not t['earn'] and t['d'] not in FIRST: FIRST[t['d']] = t
FUND = {}
for t in T:
    if keep(t, True, True): x = trade(t, 0.10, 1.0); FUND.setdefault(t['d'], []).append(x)
ALLS = [d for d in sorted(D) if d in ATR]; IDX = {d: k for k, d in enumerate(ALLS)}
S0 = [k for k, d in enumerate(ALLS) if G['YR'][d] >= 2019]
START, LOCK, DD, BUF, MINP = 50000.0, 50100.0, 2000.0, 2100.0, 500.0
def eval_day(a, d):
    t = FIRST.get(d)
    if t is None: return
    fl = min(a['peak'] - DD, LOCK); room = a['bal'] - fl; risk = min(1800.0, room - 100)
    if risk < 200: a['state'] = 'fail'; return
    s = max(t['s'], 0.10 * t['atr']); need = 3000 - (a['bal'] - START)
    cR = cpts(d, s, False) / s; k = need / risk + cR
    p, st, m, x = path(d, t['i'], t['dr'], t['e'], s, k * s)
    R = (p - cpts(d, s, st)) / s
    if a['bal'] - m / s * risk <= fl: a['bal'] = fl; a['state'] = 'fail'; return
    a['bal'] += R * risk; a['peak'] = max(a['peak'], a['bal'])
    if a['bal'] - START >= 3000: a.update(state='funded', bal=START, peak=START, cyc0=START, cbest=0.0, npay=0)
    elif a['bal'] <= min(a['peak'] - DD, LOCK): a['state'] = 'fail'
def funded_day(a, d, pays, k):
    fl = min(a['peak'] - DD, LOCK); pnl = 0.0; dip = 0.0
    for x in FUND.get(d, []):
        risk = min(400.0, max(60.0, (a['bal'] - fl) / 12))
        dip = min(dip, pnl - x['mae'] * risk); pnl += x['r'] * risk
    if a['bal'] + min(dip, pnl) <= fl: a['state'] = 'blown'; return
    a['bal'] += pnl; a['peak'] = max(a['peak'], a['bal']); a['cbest'] = max(a['cbest'], pnl)
    wd = a['bal'] - (START + BUF); cyc = a['bal'] - a['cyc0']
    if wd >= MINP and a['cbest'] <= 0.40 * max(cyc, 1e-9):
        amt = min(2000.0 if a['npay'] == 0 else 2500.0, wd); pays.append((k, amt * 0.9)); a['bal'] -= amt; a['npay'] += 1
        a['cyc0'] = a['bal']; a['cbest'] = 0.0
res = []
for s0 in S0[::20]:
    if s0 + 126 >= len(ALLS): break
    accts = []; pays = []; fees = 0.0; bought = passed = blown = 0
    for k in range(s0, s0 + 126):
        d = ALLS[k]
        if date[d].weekday() == 0 and sum(a['state'] in ('eval', 'funded') for a in accts) < 5:
            accts.append(dict(state='eval', bal=START, peak=START)); fees += 50; bought += 1
        for a in accts:
            if a['state'] == 'eval':
                eval_day(a, d)
                if a['state'] == 'funded': passed += 1
            elif a['state'] == 'funded':
                funded_day(a, d, pays, k)
                if a['state'] == 'blown': blown += 1
    p3 = sum(x for kk, x in pays if kk < s0 + 63); p6 = sum(x for kk, x in pays); first = min((kk - s0 for kk, _ in pays), default=None)
    fees3 = 50 * sum(1 for kk in range(s0, s0 + 63) if date[ALLS[kk]].weekday() == 0) if False else None
    res.append(dict(bought=bought, passed=passed, blown=blown, first=first, p3=p3, p6=p6, fees=fees, n=len(pays)))
R = pd.DataFrame(res)
P(f'  pipelines simulated: {len(R)} (one every 20 sessions 2019 → 2026-04), each 126 sessions')
P(f'  evaluations bought: median {R.bought.median():.0f} · passed {R.passed.median():.0f} · funded blown {R.blown.median():.0f}')
P(f'  first payout: within 63 sessions {np.mean([f is not None and f < 63 for f in R["first"]]) * 100:.0f}% · within 126 {R["first"].notna().mean() * 100:.0f}% · median session {R["first"].dropna().median():.0f}')
P(f'  payouts to you after 3 months: median ${R.p3.median():,.0f} (p25 ${R.p3.quantile(.25):,.0f}, p75 ${R.p3.quantile(.75):,.0f})')
P(f'  payouts to you after 6 months: median ${R.p6.median():,.0f} (p25 ${R.p6.quantile(.25):,.0f}, p75 ${R.p6.quantile(.75):,.0f}) · fees median ${R.fees.median():,.0f}')
P(f'  NET after 6 months (payouts − fees): median ${(R.p6 - R.fees).median():,.0f} (p25 ${(R.p6 - R.fees).quantile(.25):,.0f}, p75 ${(R.p6 - R.fees).quantile(.75):,.0f}); losing pipelines {((R.p6 - R.fees) < 0).mean() * 100:.0f}%')
open(f'{HERE}/out/flag_round3.txt', 'w').write('\n'.join(out) + '\n')
