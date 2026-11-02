# 2026-10-30 prop_firms.py (founder: "find the best prop firm for this strategy" → "a list"). Research only.
# The VWAP plan's out-of-sample trades (ny_e2e.py DUMP: 2 contracts, 1 off at the first target, runner to break-even, cap +150 /
# stop −150, one position) are replayed minute by minute on NQ 1m bars to get each day's close, intraday PEAK and TROUGH equity
# (points per contract at today's ATR) — intraday-trailing firms count open profit. Each firm's 50K rules (third-party summaries,
# Oct 2026; Apex excluded on the founder's word, Topstep excluded = TopstepX only, no Rithmic) are simulated from every 5th session
# 2018 →, failed evaluations restarted for a new fee, over a grid of sizes; the best size per firm is reported.
import csv, sys, collections, statistics as st
from datetime import datetime, timezone
S = sys.argv[1]; ROOT = '/home/theone/Desktop/rithmic_engine'; ANOW = 307.0; COST = 1.5
bars = collections.defaultdict(list)
with open(ROOT + '/data/edge_lab/cache/NQ.csv') as f:
    for line in f:
        p = line.split(','); t = int(p[0]); d = datetime.fromtimestamp(t, timezone.utc); m = d.hour * 60 + d.minute
        if 570 <= m < 960 and d.weekday() < 5: bars[d.year * 10000 + d.month * 100 + d.day].append((m, float(p[2]), float(p[3]), float(p[4])))
days = sorted(k for k, v in bars.items() if len(v) >= 350)
ATR = {}; atr = None; pc = None
for d in days:
    b = bars[d]; h, l, c = max(x[1] for x in b), min(x[2] for x in b), b[-1][3]
    ATR[d] = atr; tr = (h - l) if pc is None else max(h - l, abs(h - pc), abs(l - pc)); atr = tr if atr is None else atr + (tr - atr) / 14; pc = c
hm = lambda s: int(s[:2]) * 60 + int(s[3:])
T = collections.defaultdict(list)
for r in csv.DictReader(open(S + '/r4/base.csv')): T[int(r['date'])].append(r)
# ---- day paths: realized + open equity per contract (average of the 2 contracts), scaled to today's ATR ----
PATH = {}
for d, rs in T.items():
    A = ATR.get(d); b = bars.get(d)
    if not A or not b: continue
    k = ANOW / A; real = 0.0; peak = 0.0; trough = 0.0
    for r in rs:
        dr = 1 if r['side'] == 'BUY' else -1; E = float(r['entry_px']); stp = float(r['stop_pts']) or 0.1 * A
        t1 = {'P10B': 10 / k, 'P15B': 15 / k}.get(r['exit_rule'], stp); a_done = None
        real -= COST
        for (m, h, l, c) in b:
            if m < hm(r['entry_et']) or m > hm(r['exit_et']): continue
            fav = dr * ((h if dr > 0 else l) - E); adv = dr * ((l if dr > 0 else h) - E)
            if a_done is None and fav >= t1: a_done = t1
            oa = a_done if a_done is not None else None
            hi = ((oa if oa is not None else fav) + fav) / 2 * k; lo = ((oa if oa is not None else adv) + max(adv, 0 if a_done is not None else adv)) / 2 * k
            peak = max(peak, real + hi); trough = min(trough, real + lo)
        real += float(r['pts_net']) + COST
    close = sum(float(r['pts_net']) for r in rs)
    PATH[d] = (close, max(peak, close), min(trough, close))
alld = [int(x) for x in open(S + '/nydays.txt').read().split()]; ds = [d for d in alld if d >= 20180101]
print(f'day paths rebuilt: {len(PATH)} trading days; mean close {st.mean(v[0] for v in PATH.values()):+.2f}, mean intraday peak {st.mean(v[1] for v in PATH.values()):+.1f}, '
      f'mean peak − close on winning-peak days {st.mean(v[1]-v[0] for v in PATH.values() if v[1] > 0):.1f} pts')
# ---- firms (50K) ----
FIRMS = {
 'Lucid Pro':              dict(fee=103, act=0,   e_cons=None, e_min=1, e_dll=1200, f_trail='eod', f_dll=None, mode='buffer', buf=52600, cons=0.40, cap=2000, split=0.9),
 'Tradeify Select → Flex': dict(fee=159, act=0,   e_cons=0.40, e_min=3, e_dll=None, f_trail='eod', f_dll=None, mode='flex',   win_day=150, wins=5, frac=0.5, cap=2500, split=0.9),
 'Tradeify Select → Daily':dict(fee=159, act=0,   e_cons=0.40, e_min=3, e_dll=None, f_trail='eod', f_dll=1000, mode='buffer', buf=52350, cons=None, cap=1250, split=0.9),
 'MyFundedFutures Rapid':  dict(fee=180, act=0,   e_cons=0.50, e_min=2, e_dll=None, f_trail='intraday', f_dll=None, mode='buffer', buf=52600, cons=None, cap=99999, split=0.9),
 'Take Profit Trader PRO': dict(fee=170, act=130, e_cons=0.50, e_min=5, e_dll=None, f_trail='intraday', f_dll=None, mode='buffer', buf=52500, cons=None, cap=99999, split=0.8),
}
def day_usd(d, k, dll):
    c, pk, tr = PATH.get(d, (0.0, 0.0, 0.0)); c, pk, tr = c * 2 * k, pk * 2 * k, tr * 2 * k
    if dll and tr <= -dll: c = -dll; tr = -dll; pk = min(pk, 0) if pk < 0 else pk
    return c, pk, tr
def sim(F, ke, kf, i0):
    fees = 0; n = 0; i = i0
    while True:   # evaluations
        fees += F['fee']; bal = 50000.0; hwm = bal; best = 0.0; nd = 0
        while i < len(ds):
            c, pk, tr = day_usd(ds[i], ke, F['e_dll']); i += 1; n += 1
            if tr + bal <= hwm - 2000: bal = hwm - 2000; break       # an intraday low below the EOD floor of the prior close is a breach too
            bal += c; nd += c != 0; best = max(best, c)
            if bal <= hwm - 2000: break
            hwm = max(hwm, bal); prof = bal - 50000
            if prof >= 3000 and nd >= F['e_min'] and (F['e_cons'] is None or best <= F['e_cons'] * prof): break
        if i >= len(ds) or n > 500: return None
        if bal - 50000 >= 3000: break
    fees += F['act']; bal = 50000.0; hwm = bal; lock = False; best = 0.0; wins = 0; m = 0
    while i < len(ds) and m < 300:
        c, pk, tr = day_usd(ds[i], (4 if lock else 2) if kf == 'LOCK' else kf, F['f_dll']); i += 1; n += 1; m += 1
        floor = 50100.0 if lock else hwm - 2000
        if F['f_trail'] == 'intraday':
            if bal + tr <= floor: return ('blown', n, fees, 0)
            if not lock: hwm = max(hwm, bal + pk); floor = hwm - 2000
            if bal + c <= floor: return ('blown', n, fees, 0)
        else:
            if bal + tr <= floor: return ('blown', n, fees, 0)
        bal += c; best = max(best, c); wins += c >= F.get('win_day', 1e9)
        if F['f_trail'] == 'eod' and not lock: hwm = max(hwm, bal)
        if bal >= 52100: lock = True
        prof = bal - 50000
        if F['mode'] == 'buffer' and bal >= F['buf'] and (F['cons'] is None or best <= F['cons'] * prof):
            return ('paid', n, fees, min(F['cap'], bal - 52100) * F['split'])
        if F['mode'] == 'flex' and wins >= F['wins'] and prof > 0:
            return ('paid', n, fees, min(F['cap'], F['frac'] * prof) * F['split'])
    return None
print(f"\n{'firm':26s} {'eval/funded MNQ':>15s} {'first payout':>12s} {'median sessions':>16s} {'avg 1st payout':>15s} {'avg fees':>9s} {'payout − fees per try':>22s}")
best_rows = []
for name, F in FIRMS.items():
    rows = []
    for ke in (4, 6, 8, 10):
        for kf in (2, 3, 4, 'LOCK'):
            res = [sim(F, ke, kf, s0) for s0 in range(0, len(ds) - 250, 5)]; res = [r for r in res if r]
            paid = [r for r in res if r[0] == 'paid']
            if not res: continue
            p = len(paid) / len(res); amt = st.mean(r[3] for r in paid) if paid else 0; fee = st.mean(r[2] for r in res)
            rows.append((p * amt - fee, p, st.median(r[1] for r in paid) if paid else 0, amt, fee, ke, kf))
    rows.sort(reverse=True)
    for ev, p, med, amt, fee, ke, kf in rows[:2]:
        print(f"{name:26s} {str(ke)+' / '+str(kf):>15s} {100*p:11.0f}% {med:16.0f} {amt:14.0f}$ {fee:8.0f}$ {ev:21.0f}$")
    best_rows.append((rows[0][0], name, rows[0]))
print('\nRANKING by first payout minus fees, per account attempt (best size for each firm):')
for ev, name, r in sorted(best_rows, reverse=True): print(f'  {name:26s} ${ev:6.0f}   (first payout {100*r[1]:.0f}%, ~{r[2]:.0f} sessions, eval {r[5]} MNQ / funded {r[6]})')
