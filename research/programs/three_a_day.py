#!/usr/bin/env python3
"""three_a_day.py — research/preregistered/2026-11-03_three_a_day.md. Read-only.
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
        'late': wft(f'{A}/late_hv_pool__full.wf_trades.csv'), 'gor075': wft(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')}
YM = {k: {y: st.mean(v[1] for d, v in L.items() if d // 10000 == y) for y in {d // 10000 for d in L}} for k, L in ORIG.items()}
LEG = {}
def shrink(keep):
    for k, L in ORIG.items(): LEG[k] = {d: [v[0], v[1] - (1 - keep) * YM[k][d // 10000], v[2], v[3]] for d, v in L.items()}
shrink(1.0)
SES = sorted(set().union(*[set(L) for L in ORIG.values()]))
def first_of(legs, d):
    c = [LEG[k][d] for k in legs if d in LEG[k]]
    return min(c, key=lambda v: v[0]) if c else None
def day_trades(book, d):
    if book == 'M_eval': x = first_of(['pair', 'cascade', 'weak'], d); return [x] if x else []
    if book == 'M_fund': return [LEG['gor075'][d]] if d in LEG['gor075'] else []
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
BOOKS = {'M (the plan): eval 3 first-of, funded 2 gap retest': ('M_eval', 3, 'M_fund', 2), '3-a-day 2/2': ('3A', 2, '3A', 2),
         '3-a-day 3/2': ('3A', 3, '3A', 2), '3-a-day eval 3, M funded 2': ('3A', 3, 'M_fund', 2)}
# descriptive
shrink(1.0)
cnt = collections.Counter(len(day_trades('3A', d)) for d in SES if 20110101 <= d <= 20241231)
tot = sum(cnt.values()); print('3-a-day book, 2011-24 sessions with 0/1/2/3 trades:', {k: f'{100*v/tot:.0f}%' for k, v in sorted(cnt.items())})
per_trade = [v[1] for d in SES if 20110101 <= d <= 20241231 for v in day_trades('3A', d)]
per_day = [sum(v[1] for v in day_trades('3A', d)) for d in SES if 20110101 <= d <= 20241231 and day_trades('3A', d)]
pf = lambda x: (lambda a: a[a > 0].sum() / -a[a < 0].sum())(np.asarray(x))
print(f'per trade: n {len(per_trade)} win {100*np.mean(np.array(per_trade) > 0):.1f}% PF {pf(per_trade):.2f} mean {np.mean(per_trade):+.2f} pts (1 MNQ, today size)')
print(f'per day:   n {len(per_day)} win {100*np.mean(np.array(per_day) > 0):.1f}% PF {pf(per_day):.2f} mean {np.mean(per_day):+.2f}')
for x, y in (('pair', 'eu'), ('cascade', 'eu'), ('pair', 'late'), ('eu', 'late')):
    ds = [d for d in SES if d in LEG[x] and d in LEG[y] and d <= 20241231]
    if len(ds) > 30:
        same = np.mean([np.sign(LEG[x][d][1]) == np.sign(LEG[y][d][1]) for d in ds])
        print(f'  {x} vs {y}: {len(ds)} shared days, P&L corr {np.corrcoef([LEG[x][d][1] for d in ds], [LEG[y][d][1] for d in ds])[0,1]:+.2f}, same-sign outcome {100*same:.0f}%')
print('\nLucid Flex 50K, start every 5th session, 12 months: ≤3mo % / never % / EV $')
for keep in (1.0, 0.5, 0.0):
    shrink(keep); print(f'== edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
    for bn, (eb, eq, fb, fq) in BOOKS.items():
        row = []
        for g, lo, hi in (('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20251031)):
            R = [account(i, eb, eq, fb, fq) for i in range(0, len(SES), 5) if lo <= SES[i] <= hi]
            paid = [sum(a for _, a in e if a > 0) for e in R]; fees = [-sum(a for _, a in e if a < 0) for e in R]
            first = [min([t for t, a in e if a > 0], default=None) for e in R]; n = len(R)
            row.append(f"{g}: {100*sum(x is not None and x <= 63 for x in first)/n:3.0f} / {100*sum(p == 0 for p in paid)/n:3.0f} / {st.mean(p - f for p, f in zip(paid, fees)):+6.0f}")
        print(f'  {bn:52} ' + ' | '.join(row), flush=True)
