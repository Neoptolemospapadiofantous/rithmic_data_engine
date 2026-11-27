#!/usr/bin/env python3
"""daily25_sim.py — 2026-11-01 (founder: "we have the daily 25k"): the gap retest / ORB15 gap through Tradeify SELECT DAILY 25K rules
(src/paper/payout_sim.hpp plans(): eval target $1,500, EOD trail $1,000, DLL $500 soft, 40 % best-day consistency, ≥ 3 days; funded: EOD
trail $1,000, DLL $500, payout ANY day the balance ≥ start + $1,100 buffer, amount 2 × cycle profit capped $600, min $250; 90/10 ignored
here = gross), with the adopted sizing: conviction score (skip ≤ 1, ×2 at 4) and VIX change (fell ≥ 3 % ×2, rose ≥ 3 % skip), on top of a
base risk per trade. usage: daily25_sim.py SCRATCH SESSIONS.txt"""
FIXQ = int(__import__('os').environ.get('FIXQTY', '0')); FIXQE = int(__import__('os').environ.get('FIXQTY_EVAL', '0')) or FIXQ; FIXQF = int(__import__('os').environ.get('FIXQTY_FUNDED', '0')) or FIXQ
import csv, sys, numpy as np, collections, statistics as st, datetime as dt
S, sesf = sys.argv[1], sys.argv[2]
SES = [int(x) for x in open(sesf) if 20110101 <= int(x) <= 20260305]
# conviction features from NQ 1m
a = np.loadtxt('data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4)); t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
F = collections.defaultdict(dict)
for d, m, o, h, l, c in zip(day, mod, a[:, 1], a[:, 2], a[:, 3], a[:, 4]):
    if m == 1080: F[ymd(d)]['on_next'] = o
    if m == 570: F[ymd(d)]['open'] = o
    if m == 589: F[ymd(d)]['c950'] = c
    if 570 <= m < 590: f = F[ymd(d)]; f['hi'] = max(f.get('hi', -1e9), h); f['lo'] = min(f.get('lo', 1e9), l)
ds = sorted(F)
for i in range(1, len(ds)):
    if 'on_next' in F[ds[i - 1]]: F[ds[i]]['on_open'] = F[ds[i - 1]]['on_next']
def score(d, side):
    f = F.get(d, {})
    if not all(k in f for k in ('open', 'c950', 'hi', 'lo', 'on_open')): return 2
    rng = max(f['hi'] - f['lo'], 1e-9); mv = f['c950'] - f['open']
    return 1 + (side * (f['open'] - f['on_open']) > 0) + ((f['c950'] - f['lo']) / rng >= 0.75 if side > 0 else (f['hi'] - f['c950']) / rng >= 0.75) + (side * mv >= 0.35 * rng)
VIX = {}
for r in csv.DictReader(open('data/regime/VIX_History.csv')):
    try: VIX[int(dt.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y%m%d'))] = float(r['CLOSE'])
    except Exception: pass
vd = sorted(VIX)
def vix_chg(d):
    import bisect; i = bisect.bisect_left(vd, d) - 1
    return VIX[vd[i]] / VIX[vd[i - 1]] - 1 if i >= 1 else 0.0
def load(path):
    T = collections.defaultdict(list)
    for r in csv.DictReader(open(path)):
        d = int(r['date']); s = int(r['dir']); sc = score(d, s); vc = vix_chg(d)
        mult = (0 if sc <= 1 else 2 if sc == 4 else 1) * (0 if vc >= 0.03 else 2 if vc <= -0.03 else 1)
        T[d].append((float(r['net_pts']), min(0.0, float(r['mae'])), float(r['stop_pts']), mult))
    return T
P = dict(start=25000, target=1500, dd=1000, dll=500, cons=0.40, min_days=3, buffer=1100, pay_mult=2, cap=600, min_pay=250)
def run(T, i0, risk, sizing):
    bal = peak = P['start']; i = i0; best = 0.0; days = 0
    while i < len(SES) and i - i0 < 250:
        pnl = dip = 0.0
        for net, mae, sp, m in T.get(SES[i], []):
            mm = m if sizing == 'full' else (0 if m == 0 else 1) if sizing == 'skip' else 1
            if mm == 0: continue
            q = (FIXQE or max(1, int(risk / (sp * 2)))) * mm; pnl += net * 2 * q; dip += mae * 2 * q
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('fail', i - i0, None, 0, 0)
        bal += pnl; best = max(best, pnl); peak = max(peak, bal); days += 1 if pnl != 0 else 0; i += 1
        if bal - P['start'] >= P['target'] and best <= P['cons'] * (bal - P['start']) and days >= P['min_days']: break
    else: return ('open', i - i0, None, 0, 0)
    if bal - P['start'] < P['target']: return ('open', i - i0, None, 0, 0)
    pday = i - i0; bal = peak = P['start']; cyc = 0.0; paid = 0.0; first = None; j = i; npay = 0
    while j < len(SES) and j - i < 250:
        pnl = dip = 0.0
        for net, mae, sp, m in T.get(SES[j], []):
            mm = m if sizing == 'full' else (0 if m == 0 else 1) if sizing == 'skip' else 1
            if mm == 0: continue
            q = (FIXQF or max(1, int(risk / (sp * 2)))) * mm; pnl += net * 2 * q; dip += mae * 2 * q
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('blown', pday, first, paid, npay)
        bal += pnl; cyc += pnl; peak = max(peak, bal); j += 1
        if bal >= P['start'] + P['buffer'] and cyc > 0:
            amt = min(P['cap'], P['pay_mult'] * cyc)
            if amt >= P['min_pay'] and bal - amt >= P['start'] + P['buffer'] - 1e-9 or amt >= P['min_pay']:
                amt = min(amt, bal - (P['start'] + P['buffer']))   # never below the buffer
                if amt >= P['min_pay']:
                    paid += amt; npay += 1; bal -= amt; cyc = 0.0
                    if first is None: first = j - i0
    return ('funded_open', pday, first, paid, npay)
import os
SRC = os.environ.get('TRADES_LIST')
for name, path in ([(os.path.basename(SRC).split('.')[0], SRC)] if SRC else (('gap_retest', f'{S}/rank/out/reports/gap_retest.wf_trades.csv'), ('orb15_gap', f'{S}/rank/out/reports/orbx15_gap.wf_trades.csv'))):
    T = load(path)
    print(f"== Select DAILY 25K — {name}  (starts every 5 sessions; 'paid by' = from purchase)")
    print(f"{'risk/trade':>10} {'sizing':>7} {'pass%':>6} {'med pass':>8} {'paid%':>6} {'median 1st payout':>17} {'paid ≤42d':>9} {'paid ≤63d':>9} {'$ per account':>13} {'blown%':>6}")
    for risk in (150,):
        for sizing in ('flat',):
            for lab, lo, hi in (('all', 20110101, 20261231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20261231)):
                R = [run(T, k, risk, sizing) for k in range(20, len(SES) - 60, 5) if lo <= SES[k] <= hi]
                R = [r for r in R if r[0] != 'open']
                if not R: continue
                ps = [r for r in R if r[0] in ('blown', 'funded_open')]; pd = sorted(r[2] for r in R if r[2] is not None)
                q = lambda f: pd[int(f * (len(pd) - 1))] if pd else float('nan')
                print(f"{'$'+str(risk):>10} {sizing:>7} {100*len(ps)/len(R):6.0f} {st.median([r[1] for r in ps]) if ps else float('nan'):8.0f} {100*len(pd)/len(R):6.0f} {q(.5):17.0f} "
                      f"{100*sum(1 for x in pd if x<=42)/len(R):8.0f}% {100*sum(1 for x in pd if x<=63)/len(R):8.0f}% {sum(r[3] for r in R)/len(R):13.0f} {100*sum(r[0]=='blown' for r in R)/len(R):6.0f}  {lab}")
