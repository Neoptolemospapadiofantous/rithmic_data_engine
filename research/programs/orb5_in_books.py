#!/usr/bin/env python3
"""orb5_in_books.py (Amendment 1) — research/preregistered/2026-11-03_orb_in_books.md (copied from)
pf_dd_books.py — research/preregistered/2026-11-03_pf_dd_books.md (data + account code copied from)
three_a_day.py — research/preregistered/2026-11-03_three_a_day.md. Read-only.
Time-slotted 0-3 trades a day (morning / 11:30 / afternoon) vs book M on Lucid Flex 50K (DLL flatten fix)."""
import csv, math, bisect, statistics as st, datetime as dt, collections, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    VIX[int(dt.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y%m%d'))] = float(r['CLOSE'])
vd = sorted(VIX)
def vfell(d):
    i = bisect.bisect_left(vd, d) - 1
    return i >= 1 and VIX[vd[i]] < VIX[vd[i - 1]]
take = {int(r['date']) for r in csv.DictReader(open(f'{FULL}/gap_or_retest__full__meta_live.trades.csv')) if r['take'] == '1'}
def wft(path, one_r=False, keep=None, cost=True):
    """{date: [entry_epoch, net, mae, mfe]} at today's size; first trade of the day. net = edge_lab net (1-pt era cost) unless cost
    re-charged: real 1.36 + 0.5 on stops at that day's price."""
    T = {}
    for r in csv.DictReader(open(path)):
        d = int(r['date'])
        if keep is not None and not keep(d): continue
        sp = float(r['stop_pts']); k = 307.0 / float(r['atr']); ent = int(float(r['entry_epoch']))
        g = float(r['gross_pts']); mae = min(0.0, float(r['mae'])); mfe = max(0.0, float(r['mfe']))
        if one_r: g = sp if mfe >= sp else g; mae = max(mae, -sp)
        stopped = g <= -0.98 * sp
        net = g - 1.36 - (0.5 if stopped else 0)
        if d not in T or ent < T[d][0]: T[d] = [ent, net * k, mae * k, mfe * k]
    return T
pair = {**wft(f'{A}/pdm_mom__full.wf_trades.csv', True), **wft(f'{A}/pdm_gap__full.wf_trades.csv', True)}
ORIG = {'pair': pair, 'cascade': wft(f'{RR}/so_cascade__full.wf_trades.csv'), 'gor': wft(f'{A}/gap_or_retest__full.wf_trades.csv', keep=lambda d: d in take),
        'weak': wft(f'{RR}/weak_day_long__full.wf_trades.csv'), 'eu': wft(f'{A}/eu_close_cont__full.wf_trades.csv', keep=vfell),
        'late': wft(f'{A}/late_hv_pool__full.wf_trades.csv'), 'orb': wft(f'{A}/orbx15_gap_pr__full.wf_trades.csv'), 'orbv': wft(f'{A}/vx_orbx15_gap_vixc5__full.wf_trades.csv'), 'casc5': wft(f'{A}/cascade_orb5_beyond__full.wf_trades.csv'), 'orb5': wft(f'{A}/orbx5_gap__full.wf_trades.csv'), 'gor075': wft(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')}
YM = {k: {y: st.mean(v[1] for d, v in L.items() if d // 10000 == y) for y in {d // 10000 for d in L}} for k, L in ORIG.items()}
LEG = {}
def shrink(keep):
    for k, L in ORIG.items(): LEG[k] = {d: [v[0], v[1] - (1 - keep) * YM[k][d // 10000], v[2], v[3]] for d, v in L.items()}
shrink(1.0)
import pandas as pd
_a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 4]).to_numpy(float)
_t = _a[:, 0].astype(np.int64); _day = _t // 86400; _mod = (_t % 86400) // 60
_op = {}; _cl = {}
for _i in np.nonzero(_mod == 570)[0]: _op[int(_day[_i])] = _a[_i, 1]
for _i in np.nonzero((_mod >= 950) & (_mod <= 959))[0]: _cl[int(_day[_i])] = _a[_i, 2]
_cd = sorted(_cl); GAP = {}
for _dd in sorted(_op):
    _j = bisect.bisect_left(_cd, _dd) - 1
    if _j >= 0: GAP[int((dt.date(1970, 1, 1) + dt.timedelta(days=_dd)).strftime('%Y%m%d'))] = np.sign(_op[_dd] - _cl[_cd[_j]])
DIRS = {}
for _f in (f'{A}/pdm_mom__full.wf_trades.csv', f'{A}/pdm_gap__full.wf_trades.csv'):
    for _r in csv.DictReader(open(_f)): DIRS.setdefault(int(_r['date']), int(_r['dir']))
ORIG['pairH'] = {d: v for d, v in ORIG['pair'].items() if vfell(d) or GAP.get(d, 0) == DIRS.get(d, 0)}
YM['pairH'] = {y: st.mean(v[1] for d, v in ORIG['pairH'].items() if d // 10000 == y) for y in {d // 10000 for d in ORIG['pairH']}}
shrink(1.0)
SES = sorted(set().union(*[set(L) for L in ORIG.values()]))
def first_of(legs, d):
    c = [LEG[k][d] for k in legs if d in LEG[k]]
    return min(c, key=lambda v: v[0]) if c else None
EVB = {'M': ['pair', 'cascade', 'weak'], 'PHG': ['pairH', 'gor'], 'M+O': ['pair', 'cascade', 'weak', 'orb'], 'PHGO': ['pairH', 'gor', 'orb'], 'PHGOv': ['pairH', 'gor', 'orbv'], 'OV': ['orbv'], 'M5c': ['pair', 'casc5', 'weak'], 'M+5': ['pair', 'cascade', 'weak', 'orb5'], 'PHG5': ['pairH', 'gor', 'orb5']}
def day_trades(book, d):
    if book in EVB: x = first_of(EVB[book], d); return [x] if x else []
    if book == 'M_fund': return [LEG['gor075'][d]] if d in LEG['gor075'] else []
    if book == 'PH_fund': return [LEG['pairH'][d]] if d in LEG['pairH'] else []
    if book == 'FO_fund': x = first_of(['gor075', 'orb'], d); return [x] if x else []
    out = []
    a = first_of(['pair', 'cascade', 'gor'], d)
    if a: out.append(a)
    if d in LEG['eu']: out.append(LEG['eu'][d])
    if d in LEG['late']: out.append(LEG['late'][d])
    return sorted(out, key=lambda v: v[0])
F = dict(start=50000, dd=2000, target=3000, econs=0.5, emin=2, dll=1200, lock_at=2100, wday=150, cap=2000, pmin=500, split=0.9, fee=90.30, budget=361.2)
def play_day(trs, q, bal, floor):
    """returns (day_pnl, breached)"""
    dp = 0.0
    for _, net, mae, _ in trs:
        p, dip = net * 2 * q, mae * 2 * q
        if dp + dip <= -F['dll']: dp = -F['dll']; return dp, bal + dp <= floor
        if bal + dp + dip <= floor: return dp + dip, True
        dp += p
    return dp, bal + dp <= floor
def account(i0, ebook, eq, fbook, fq, H=252):
    i = i0; end = min(i0 + H, len(SES)); spent = 0.0; ev = []
    while i < end and spent + F['fee'] <= F['budget'] + 1e-6:
        spent += F['fee']; ev.append((i - i0, -F['fee'])); bal = peak = F['start']; best = 0.0; days = 0; ok = False
        while i < end:
            trs = day_trades(ebook, SES[i]); i += 1
            if not trs: continue
            dp, br = play_day(trs, eq, bal, peak - F['dd'])
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - F['start']
            if prof >= F['target'] and days >= F['emin'] and best <= F['econs'] * prof: ok = True; break
        if not ok: continue
        bal = peak = F['start']; locked = False; wins = 0; cyc0 = bal
        while i < end:
            trs = day_trades(fbook, SES[i]); i += 1
            if not trs: continue
            floor = F['start'] + 100 if locked else peak - F['dd']
            dp, br = play_day(trs, fq, bal, floor)
            if br: break
            bal += dp; peak = max(peak, bal); locked = locked or bal - F['start'] > F['lock_at']
            wins += dp >= F['wday']
            if wins >= 5 and bal - cyc0 > 0:
                amt = min(F['cap'], 0.5 * (bal - F['start']))
                if amt >= F['pmin']: bal -= amt; ev.append((i - i0, amt * F['split'])); wins = 0; cyc0 = bal; locked = True
    return ev

BOOKS = {'M (the plan)': ('M', 3, 'M_fund'), 'PHG': ('PHG', 3, 'M_fund'), 'M5c (cascade only beyond ORB-5)': ('M5c', 3, 'M_fund'),
         'M+5 (add 5-min ORB gap)': ('M+5', 3, 'M_fund'), 'PHG5 (PHG + 5-min ORB gap)': ('PHG5', 3, 'M_fund')}
def pfn(x):
    x = np.asarray(x); l = -x[x < 0].sum(); return x[x > 0].sum() / l if l > 0 else float('inf')
def mdd(x):
    c = np.cumsum(np.asarray(x) * 2.0); return float((np.maximum.accumulate(np.concatenate([[0.0], c]))[1:] - c).max()) if len(c) else 0.0
print('eval book per trade at 1 MNQ (edge as measured, real cost): trades/yr, win %, PF, max DD $ — 2011-24 | 2025-26')
shrink(1.0)
for bn, (eb, eq, fb) in BOOKS.items():
    if 'Fo (' in bn: continue
    row = []
    for lo, hi, yrs in ((20110101, 20241231, 14), (20250101, 20261231, 1.75)):
        x = [v[1] for d in SES if lo <= d <= hi for v in day_trades(eb, d)]
        row.append(f'{len(x)/yrs:5.0f}/yr win {100*np.mean(np.array(x) > 0):4.1f}% PF {pfn(x):4.2f} DD ${mdd(x):6.0f}')
    print(f'  {bn:30} ' + ' | '.join(row))
def port(starts, eb, eq, fb, fq, N=5, gap=5, H=252):
    out = []
    for i0 in starts:
        if i0 + H > len(SES): continue
        ev = []
        for k in range(N): ev += [(t + gap * k, a) for t, a in account(i0 + gap * k, eb, eq, fb, fq, H=H - gap * k)]
        out.append(sum(a for _, a in ev))
    return out
print('\nLucid Flex 50K: single account ≤3mo % / never % / EV $  ||  5 accounts a week apart: mean / median / % losing')
for keep in (1.0, 0.5, 0.0):
    shrink(keep); print(f'== edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
    for bn, (eb, eq, fb) in BOOKS.items():
        row = []
        for g, lo, hi, H in (('2019-24', 20190101, 20241231, 252), ('2025-26', 20250101, 20251031, 126)):
            st_ = [i for i in range(0, len(SES), 5) if lo <= SES[i] <= hi]
            R = [account(i, eb, eq, fb, 2) for i in st_]
            paid = [sum(a for _, a in e if a > 0) for e in R]; fees = [-sum(a for _, a in e if a < 0) for e in R]
            first = [min([t for t, a in e if a > 0], default=None) for e in R]; n = len(R)
            P5 = port(st_, eb, eq, fb, 2, H=H)
            row.append(f"{g}: {100*sum(x is not None and x <= 63 for x in first)/n:3.0f}/{100*sum(p == 0 for p in paid)/n:3.0f}/{st.mean(p - f for p, f in zip(paid, fees)):+5.0f} || "
                       f"{st.mean(P5):+6.0f}/{st.median(P5):+6.0f}/{100*np.mean(np.array(P5) < 0):3.0f}%")
        print(f'  {bn:30} ' + ' | '.join(row), flush=True)
