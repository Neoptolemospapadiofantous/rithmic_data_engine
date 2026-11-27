#!/usr/bin/env python3
"""book_payout_25k.py — 2026-11-01 (founder: "all together"). Time to the FIRST payout on ONE Tradeify Select Daily 25K running the
whole prop-legal book at once: the 10:00 pair at 1R (2 MNQ), the gap retest (retests by 11:30 + take/skip model, 1 MNQ), eu_close_cont
with the VIX-rise skip (1 MNQ), the 5m flag + VWAP slope (1 MNQ, ≤ 2/day), the weakness × VIX day long (1 MNQ). Same rules and method as
daily_plan_payout.py; a day's drawdown test adds every open trade's worst point (conservative). Read-only.
usage: book_payout_25k.py SCRATCH_FULL_REPORTS_DIR"""
import csv, sys, os, bisect, collections, statistics as st, numpy as np, datetime as dt
ROOT = '/home/theone/Desktop/rithmic_engine'; R = sys.argv[1]
a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0,)); t = a.astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
cnt = collections.Counter(int(d) for d, m in zip(day, mod) if 570 <= m < 960)
SES = sorted(ymd(d) for d, n in cnt.items() if n >= 350 and ymd(d) >= 20110101)
P = dict(start=25000, target=1500, dd=1000, dll=500, cons=0.40, min_days=3, buffer=1100, pay_mult=2, cap=600, min_pay=250); PV = 2.0
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    try: VIX[int(dt.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y%m%d'))] = float(r['CLOSE'])
    except Exception: pass
vd = sorted(VIX)
def vix_chg1(d):
    i = bisect.bisect_left(vd, d) - 1
    return VIX[vd[i]] / VIX[vd[i - 1]] - 1 if i >= 1 else 0.0
def wf(path, one_r=False, take=None, last_hm=None):
    T = collections.defaultdict(list)
    for r in csv.DictReader(open(path)):
        d = int(r['date']); sp = float(r['stop_pts']); mfe = float(r['mfe']); net = float(r['net_pts']); mae = min(0.0, float(r['mae']))
        if take is not None and d not in take: continue
        if last_hm is not None and ((int(float(r['entry_epoch'])) % 86400) // 60) > last_hm: continue
        if one_r: net = sp - 1.0 if mfe >= sp else net; mae = max(mae, -sp)
        T[d].append((net, mae))
    return T
take = {int(r['date']) for r in csv.DictReader(open(f'{R}/gap_or_retest__full__meta_live.trades.csv')) if r['take'] == '1'}
mom, gap = wf(f'{R}/pdm_mom__full.wf_trades.csv', True), wf(f'{R}/pdm_gap__full.wf_trades.csv', True)
pair = collections.defaultdict(list)
for d in set(mom) | set(gap): pair[d] = gap[d] if d in gap else mom[d]          # one entry a day
gor = wf(f'{ROOT}/data/readiness/reports/gap_or_retest__full.wf_trades.csv', take=take, last_hm=11 * 60 + 35)
eu = wf(f'{R}/eu_close_cont__full.wf_trades.csv'); eu = collections.defaultdict(list, {d: v for d, v in eu.items() if vix_chg1(d) < 0.03})
flag = wf(f'{R}/fr_vwd__full.wf_trades.csv'); weak = wf(f'{ROOT}/data/readiness/reports/weak_day_long__full.wf_trades.csv')
LEGS = {'pair 1R': pair, 'gap retest 11:30+model': gor, 'eu_close_cont (VIX skip)': eu, 'flag 5m+slope': flag, 'weak×VIX day': weak}
for n, L in LEGS.items(): print(f'  {n:26} {sum(len(v) for v in L.values()):5} trades, {len(L):5} days, {st.mean(x[0] for v in L.values() for x in v):+6.2f} pts/trade')
def day_pnl(d, book):
    pnl = dip = 0.0
    for L, q in book:
        for net, mae in L.get(d, []): pnl += net * PV * q; dip += mae * PV * q
    return pnl, dip
def account(i0, book, H):
    bal = peak = P['start']; best = 0.0; days = 0; i = i0
    while i < len(SES) and i - i0 < H:
        pnl, dip = day_pnl(SES[i], book)
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('fail', i - i0)
        bal += pnl; best = max(best, pnl); peak = max(peak, bal); days += pnl != 0; i += 1
        if bal - P['start'] >= P['target'] and best <= P['cons'] * (bal - P['start']) and days >= P['min_days']: break
    else: return ('open', i - i0)
    if bal - P['start'] < P['target']: return ('open', i - i0)
    bal = peak = P['start']; cyc = 0.0; j = i
    while j < len(SES) and j - i0 < H:
        pnl, dip = day_pnl(SES[j], book)
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('blown', j - i0)
        bal += pnl; cyc += pnl; peak = max(peak, bal); j += 1
        if bal >= P['start'] + P['buffer'] and cyc > 0 and min(P['cap'], P['pay_mult'] * cyc, bal - P['start'] - P['buffer']) >= P['min_pay']: return ('paid', j - i0)
    return ('open', j - i0)
def chain(i0, book, H, k):
    used = off = 0
    while used < k and off < H:
        r = account(i0 + off, book, H - off); used += 1
        if r[0] == 'paid': return ('paid', off + r[1], used)
        if r[0] == 'open': return ('open', H, used)
        off += max(1, r[1])
    return ('none', H, used)
def report(title, book, k=1, H=252):
    print(f'\n{title}')
    days_any = sum(1 for d in SES if day_pnl(d, book)[0] != 0); n_tr = sum(len(L.get(d, [])) for L, q in book for d in SES)
    pnl_day = st.mean(day_pnl(d, book)[0] for d in SES if d >= 20190101)
    print(f'  {n_tr / len(SES) * 21:.1f} trades a month, a trade on {100 * days_any / len(SES):.0f} % of sessions, mean ${pnl_day:+.0f} per session 2019-26 (the account needs $2,600 to pay the first time)')
    print(f"  {'starts':10} {'n':>5} {'1 mo':>5} {'2 mo':>5} {'3 mo':>5} {'4 mo':>5} {'6 mo':>5} {'9 mo':>5} {'12 mo':>5} | {'eval fail':>9} {'blown':>6} {'open':>5} | {'median (paid)':>13} {'accts':>5}")
    for label, lo in (('2011-26', 20110101), ('2019-26', 20190101), ('2025-26', 20250101)):
        starts = [i for i in range(20, len(SES) - 1, 5) if SES[i] >= lo]
        Rs = [chain(i, book, H, k) if k > 1 else account(i, book, H) + (1,) for i in starts]; n = len(Rs)
        paid = [r[1] for r in Rs if r[0] == 'paid']; w = lambda D: 100 * sum(1 for p in paid if p <= D) / n
        print(f"  {label:10} {n:5} {w(21):5.0f} {w(42):5.0f} {w(63):5.0f} {w(84):5.0f} {w(126):5.0f} {w(189):5.0f} {w(252):5.0f} | {100*sum(r[0]=='fail' for r in Rs)/n:9.0f} {100*sum(r[0] in ('blown','none') for r in Rs)/n:6.0f} {100*sum(r[0]=='open' for r in Rs)/n:5.0f} | {st.median(paid) if paid else float('nan'):10.0f} ses {st.mean(r[2] for r in Rs):5.1f}")
ALL = [(pair, 2), (gor, 1), (eu, 1), (flag, 1), (weak, 1)]
report('G. ALL TOGETHER on one 25K: pair 2 MNQ + gap retest 1 + eu_close_cont 1 + flag 1 + weak day 1', ALL)
report('H. All together, everything 1 MNQ (pair 1)', [(pair, 1), (gor, 1), (eu, 1), (flag, 1), (weak, 1)])
report('I. All together without the flag (fewest stacked positions)', [(pair, 2), (gor, 1), (eu, 1), (weak, 1)])
report('J. All together (G), re-buying after a failure — chain of up to 4 accounts', ALL, 4)
report('K. All together, everything 2 MNQ (full use of the $500 DLL)', [(pair, 2), (gor, 2), (eu, 2), (flag, 2), (weak, 2)])
