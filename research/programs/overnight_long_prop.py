#!/usr/bin/env python3
"""overnight_long_prop.py — 2026-11-03, research/preregistered/2026-11-03_overnight_long_prop.md. Read-only.
The 18:00 -> 07:30 ET Globex long (time_of_day_grid.py's one luck-bar survivor) through Tradeify Growth 25K, Lucid Flex 50K and
Lucid Flex 25K: eval -> funded -> payouts, re-buys within a $300 budget, 12-month window per start."""
import numpy as np, collections, math, statistics as st, datetime as dt, sys
ROOT = '/home/theone/Desktop/rithmic_engine'
a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4))
t = a[:, 0].astype(np.int64); O, H, L = a[:, 1], a[:, 2], a[:, 3]
day = t // 86400; mod = (t % 86400) // 60
ANOW, COSTP, SLIP = 307.0, 1.5, 0.75

# RTH ranges per calendar day -> ATR14 known at 18:00
rth = (mod >= 570) & (mod < 960)
rh = collections.defaultdict(lambda: -1e18); rl = collections.defaultdict(lambda: 1e18); rn = collections.Counter()
for d, h, l in zip(day[rth], H[rth], L[rth]):
    d = int(d); rn[d] += 1
    if h > rh[d]: rh[d] = h
    if l < rl[d]: rl[d] = l
rdays = sorted(d for d in rn if rn[d] >= 300)
atr_after = {}   # calendar day -> ATR14 over the 14 RTH sessions ending that day
for i in range(13, len(rdays)):
    atr_after[rdays[i]] = sum(rh[x] - rl[x] for x in rdays[i - 13:i + 1]) / 14
ak = sorted(atr_after)
import bisect
def atr_at(cal):   # latest ATR whose last session is <= cal
    j = bisect.bisect_right(ak, cal) - 1
    return atr_after[ak[j]] if j >= 0 and cal - ak[j] <= 5 else None

ent = np.nonzero((mod >= 1080) & (mod <= 1084))[0]
trades = []   # (tday, ymd, gross, mae, mfe in today-points per MNQ, scale)
seen = set()
for i in ent:
    cal = int(day[i])
    if cal in seen: continue
    seen.add(cal); td = cal + 1
    tx = td * 86400 + 450 * 60; j = int(np.searchsorted(t, tx))
    if j >= len(t) or day[j] != td or mod[j] > 454: continue
    A = atr_at(cal)
    if not A: continue
    s = ANOW / A; e = O[i]
    trades.append((td, int((dt.date(1970, 1, 1) + dt.timedelta(days=td)).strftime('%Y%m%d')),
                   (O[j] - e) * s, (L[i:j].min() - e) * s, (H[i:j].max() - e) * s, s))
trades = [x for x in trades if x[1] >= 20110101]
era = lambda y: '2011-18' if y <= 20181231 else '2019-24' if y <= 20241231 else '2025-26'
print(f'{len(trades)} nights {trades[0][1]}..{trades[-1][1]}  (today-points per MNQ, ATR ref {ANOW:.0f})')
for name, cf in (('cost A 1.5 pt today', lambda s: COSTP), ('cost B 1.5 pt that day', lambda s: COSTP * s)):
    out = []
    for e_ in ('2011-18', '2019-24', '2025-26'):
        v = [g - cf(s) for _, y, g, _, _, s in trades if era(y) == e_]
        out.append(f'{e_} {st.mean(v):+5.1f} (n {len(v)}, win {100*np.mean(np.array(v) > 0):.0f} %)')
    v = [g - cf(s) for _, y, g, _, _, s in trades]
    print(f'  {name:24}: ' + ' | '.join(out) + f' | all t {st.mean(v) / (st.pstdev(v) / math.sqrt(len(v))):.2f}')
maes = sorted(x[3] for x in trades)
print(f'  night MAE today-points: median {maes[len(maes)//2]:.0f}, 10 % {maes[len(maes)//10]:.0f}, 1 % {maes[len(maes)//100]:.0f}, worst {maes[0]:.0f}')

# ---------- accounts ----------
P = {
 'growth25': dict(start=25000, trail=1000, fee=59, target=1500, econs=0, emin=1, dll=600, lock_fund=None,
                  pay_min_bal=26500, wday=100, wn=5, cons=0.35, share=0.5, cap=1000, pmin=250, split=1.0),
 'lflex50':  dict(start=50000, trail=2000, fee=90.30, target=3000, econs=0.5, emin=2, dll=1200, lock_fund=2100,
                  pay_min_bal=None, wday=150, wn=5, cons=0, share=0.5, cap=2000, pmin=500, split=0.9),
 'lflex25':  dict(start=25000, trail=1000, fee=60, target=1250, econs=0.5, emin=2, dll=600, lock_fund=1100,
                  pay_min_bal=None, wday=100, wn=5, cons=0, share=0.5, cap=1000, pmin=500, split=0.9),
}

def day_pnl(tr, q, costB, stop_atr, dll, dll_fail):
    _, _, g, mae, mfe, s = tr
    c = (COSTP * s if costB else COSTP) * 2 * q; worst = mae * 2 * q
    cut = math.inf
    if stop_atr: cut = stop_atr * ANOW * 2 * q
    if dll and not dll_fail: cut = min(cut, dll)
    if -worst >= cut: return -cut - SLIP * 2 * q - c, -cut, mfe * 2 * q, False
    if dll and dll_fail and -worst >= dll: return None, worst, mfe * 2 * q, True   # account failed at the DLL
    return g * 2 * q - c, worst, mfe * 2 * q, False

def window(i0, acct, qe, qf, costB, stop_atr, intraday, dll_fail, horizon=252, budget=300):
    p = P[acct]; spent = 0.0; paid = 0.0; first = None; i = i0; end = min(i0 + horizon, len(trades)); evals = 0
    while i < end and spent + p['fee'] <= budget:
        spent += p['fee']; evals += 1
        # ---- eval ----
        bal = peak = p['start']; best = 0.0; days = 0; passed = False
        while i < end:
            pnl, worst, mfe, failed = day_pnl(trades[i], qe, costB, stop_atr, p['dll'], dll_fail and acct == 'growth25'); i += 1
            if intraday: peak = max(peak, bal + mfe)
            floor = peak - p['trail']
            if failed or bal + worst - (0 if pnl is None else 0) <= floor: break
            bal += pnl; days += 1; best = max(best, pnl); peak = max(peak, bal)
            prof = bal - p['start']
            if prof >= p['target'] and days >= p['emin'] and (not p['econs'] or best <= p['econs'] * prof): passed = True; break
        if not passed: continue
        # ---- funded ----
        bal = peak = p['start']; locked = False; cyc_best = 0.0; wins = 0; cyc0 = bal
        while i < end:
            pnl, worst, mfe, failed = day_pnl(trades[i], qf, costB, stop_atr, p['dll'], dll_fail and acct == 'growth25'); i += 1
            if intraday and not locked: peak = max(peak, bal + mfe)
            floor = p['start'] + 100 if locked else peak - p['trail']
            if not locked and acct == 'growth25': floor = min(floor, p['start'] + 100) if peak - p['trail'] >= p['start'] + 100 else floor
            if failed or bal + worst <= floor: break
            bal += pnl; peak = max(peak, bal)
            if acct == 'growth25' and peak - p['trail'] >= p['start'] + 100: locked = True
            if p['lock_fund'] and bal - p['start'] > p['lock_fund']: locked = True
            if pnl >= p['wday']: wins += 1
            cyc_best = max(cyc_best, pnl)
            prof = bal - p['start']; cyc = bal - cyc0
            ok = wins >= p['wn'] and cyc > 0
            if p['pay_min_bal']: ok = ok and bal >= p['pay_min_bal']
            if p['cons']: ok = ok and cyc_best <= p['cons'] * cyc
            if ok:
                amt = min(p['cap'], p['share'] * prof)
                if amt >= p['pmin']:
                    bal -= amt; paid += amt * p['split']; first = first or (i - i0); wins = 0; cyc_best = 0.0; cyc0 = bal
                    if acct != 'growth25': locked = True   # Lucid: floor locks at start + 100 on any payout
    return first, paid, spent, evals

def summary(acct, qe, qf, costB, stop_atr, intraday, dll_fail):
    rows = {}
    for grp, lo, hi in (('2012-24', 20120101, 20241231), ('2025-26', 20250101, 20251031)):
        R = [window(i, acct, qe, qf, costB, stop_atr, intraday, dll_fail)
             for i in range(0, len(trades), 5) if lo <= trades[i][1] <= hi]
        n = len(R); f = [r[0] for r in R]
        rows[grp] = (n, 100 * sum(x is not None and x <= 42 for x in f) / n, 100 * sum(x is not None and x <= 63 for x in f) / n,
                     100 * sum(x is not None and x <= 126 for x in f) / n, 100 * sum(x is not None for x in f) / n,
                     100 * sum(r[1] == 0 and r[2] >= 300 - P[acct]['fee'] + 1e-9 for r in R) / n,
                     st.mean(r[1] - r[2] for r in R), st.median([x for x in f if x is not None]) / 21 if any(x is not None for x in f) else float('nan'))
    return rows

print('\nper start (every 5th trading day), $300 budget of re-buys, 12-month window; months = 21 trading days')
print(f"{'acct':8} {'Qe/Qf':5} {'cost':4} {'stop':5} {'trail':5} {'dll':5} | {'grp':7} {'≤2mo':>5} {'≤3mo':>5} {'≤6mo':>5} {'≤12mo':>5} {'gone':>5} {'EV$':>6} {'med mo':>6}")
grid = []
for acct in P:
    for qe in (1, 2, 3, 4):
        for qf in (1, 2):
            for stop in (0, 0.5, 0.25):
                for intraday in ((False, True) if acct == 'growth25' else (False,)):
                    for dll_fail in ((False, True) if acct == 'growth25' else (False,)):
                        for costB in (True, False) if (stop == 0 and qf == 1) else (True,):
                            grid.append((acct, qe, qf, costB, stop, intraday, dll_fail))
best = []
for g in grid:
    acct, qe, qf, costB, stop, intraday, dll_fail = g
    rows = summary(*g)
    for grp, r in rows.items():
        print(f"{acct:8} {qe}/{qf}   {'B' if costB else 'A':4} {stop:5.2f} {'intr' if intraday else 'EOD':5} {'fail' if dll_fail else 'stop':5} | {grp:7} "
              f"{r[1]:5.0f} {r[2]:5.0f} {r[3]:5.0f} {r[4]:5.0f} {r[5]:5.0f} {r[6]:+6.0f} {r[7]:6.1f}", flush=True)
    if costB: best.append((min(rows['2012-24'][2], rows['2025-26'][2]), g, rows))
best.sort(key=lambda x: -x[0])
print('\nTOP 10 by worse-group ≤3-month odds (cost B):')
for v, g, rows in best[:10]:
    print(f'  {g}  ≤3mo {rows["2012-24"][2]:.0f} / {rows["2025-26"][2]:.0f} %, gone {rows["2012-24"][5]:.0f} / {rows["2025-26"][5]:.0f} %, EV {rows["2012-24"][6]:+.0f} / {rows["2025-26"][6]:+.0f}')
