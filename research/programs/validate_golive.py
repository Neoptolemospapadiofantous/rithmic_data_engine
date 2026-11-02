# 2026-10-30 validate_golive.py (founder: "overview, validate and lets see how many accounts I should expect to buy this month. and
# how long it will take to get a payout"). Research only. Fixed before the run:
#  PART A  readiness gates still open for the live VWAP plan (no book check), on its walk-forward trades (r4/noveto.csv), each trade
#          re-simulated from NQ 1m bars with its own exit (2 contracts, first off at its target, runner to break-even, 15:55):
#          R3a opposite direction — same minute, same price, same stop distance and target, the other way;
#          R3b random entry time — same day, same direction, a random minute 09:35-11:00 (entry at that minute's open), 20 seeds;
#          R7  one bar late — entry at the next minute's open, same stop PRICE. Per trade, 1.5 pts cost, today's ATR scale.
#  PART B  accounts and time to first payout at cost 1.5 / 2.5 / 3.5 pts (the walk-forward re-run at each cost): Lucid Pro 50K eval
#          10 MNQ and Tradeify Select 50K → Flex eval 4 MNQ, funded sized by cushion (room for 1.5 worst days, 1-4 MNQ); a failed eval
#          is replaced the next session. Accounts started every 5th session 2018 →; counts of evals bought in the first 21 / 63
#          sessions, P(first payout within 1 / 2 / 3 / 6 months), median sessions to the first payout, the payout, fees.
import csv, sys, collections, statistics as st, random, math
from datetime import datetime, timezone
S = sys.argv[1]; ROOT = '/home/theone/Desktop/rithmic_engine'; ANOW = 307.0; COST = 1.5
bars = collections.defaultdict(list)
with open(ROOT + '/data/edge_lab/cache/NQ.csv') as f:
    for line in f:
        p = line.split(','); t = int(p[0]); d = datetime.fromtimestamp(t, timezone.utc); m = d.hour * 60 + d.minute
        if 570 <= m < 960 and d.weekday() < 5: bars[d.year * 10000 + d.month * 100 + d.day].append((m, float(p[1]), float(p[2]), float(p[3]), float(p[4])))
days = sorted(k for k, v in bars.items() if len(v) >= 350)
ATR = {}; atr = None; pc = None
for d in days:
    b = bars[d]; h, l, c = max(x[2] for x in b), min(x[3] for x in b), b[-1][4]
    ATR[d] = atr; tr = (h - l) if pc is None else max(h - l, abs(h - pc), abs(l - pc)); atr = tr if atr is None else atr + (tr - atr) / 14; pc = c
hm = lambda s: int(s[:2]) * 60 + int(s[3:])
def split_trade(b, t0, E, dr, stD, tgt):
    stP = E - dr * stD; ra = None
    for (m, o, h, l, c) in b:
        if m < t0: continue
        if m >= 955: rb = dr * (o - E); return rb if ra is None else (ra + rb) / 2
        if (l <= stP) if dr > 0 else (h >= stP): rb = dr * (stP - E); return rb if ra is None else (ra + rb) / 2
        if ra is None and ((h >= E + dr * tgt) if dr > 0 else (l <= E + dr * tgt)): ra = tgt; stP = E   # target = E + dr·tgt for both sides (2026-10-30 fix: was E − dr·tgt for shorts)
    return 0.0
# ---------------- PART A ----------------
T = list(csv.DictReader(open(S + '/r4/noveto.csv')))
rng = random.Random(20261030)
out = collections.defaultdict(list)
for r in T:
    d = int(r['date']); A = ATR.get(d); b = bars.get(d)
    if not A or not b: continue
    k = ANOW / A; dr = 1 if r['side'] == 'BUY' else -1; E = float(r['entry_px']); stD = float(r['stop_pts']) or 0.1 * A
    tgt = {'P10B': 10 / k, 'P15B': 15 / k}.get(r['exit_rule'], stD); t0 = hm(r['entry_et'])
    per = '2015-20' if d < 20210101 else '2021-24' if d < 20250101 else '2025-26'
    base = split_trade(b, t0, E, dr, stD, tgt) * k - COST; out[('plan (re-simulated)', per)].append(base)
    out[('R3a opposite direction', per)].append(split_trade(b, t0, E, -dr, stD, tgt) * k - COST)
    late = next(((m, o) for (m, o, h, l, c) in b if m == t0 + 1), None)
    if late:
        E2 = late[1]; stD2 = dr * (E2 - (E - dr * stD))
        if stD2 > 1.0: out[('R7 one bar late', per)].append(split_trade(b, t0 + 1, E2, dr, stD2, tgt if r['exit_rule'] != 'P1RB' else stD2) * k - COST)
    for _ in range(20):
        mm = rng.randrange(575, 660); ob = next(((m, o) for (m, o, h, l, c) in b if m == mm), None)
        if ob: out[('R3b random entry time', per)].append(split_trade(b, mm, ob[1], dr, stD, tgt) * k - COST)
print('PART A — per trade, NQ pts at today\'s ATR after 1.5 cost')
for name in ('plan (re-simulated)', 'R3a opposite direction', 'R3b random entry time', 'R7 one bar late'):
    allv = [x for (n, p), v in out.items() if n == name for x in v]
    t = st.mean(allv) / (st.pstdev(allv) / math.sqrt(len(allv)))
    print(f'  {name:26s} n {len(allv):6d} avg {st.mean(allv):+6.2f} (t {t:5.1f}) | ' + ' '.join(f'{p} {st.mean(out[(name, p)]):+6.2f}' for p in ('2015-20', '2021-24', '2025-26')))
# ---------------- PART B ----------------
def make_path(fn):
    TT = collections.defaultdict(list)
    for r in csv.DictReader(open(fn)): TT[int(r['date'])].append(r)
    P = {}
    for d, rs in TT.items():
        A = ATR.get(d); b = bars.get(d)
        if not A or not b: continue
        k = ANOW / A; real = 0.0; peak = 0.0; trough = 0.0
        for r in rs:
            dr = 1 if r['side'] == 'BUY' else -1; E = float(r['entry_px']); stp = float(r['stop_pts']) or 0.1 * A
            t1 = {'P10B': 10 / k, 'P15B': 15 / k}.get(r['exit_rule'], stp); a_done = None
            for (m, o, h, l, c) in b:
                if m < hm(r['entry_et']) or m > hm(r['exit_et']): continue
                fav = dr * ((h if dr > 0 else l) - E); adv = dr * ((l if dr > 0 else h) - E)
                if a_done is None and fav >= t1: a_done = t1
                hi = ((a_done if a_done is not None else fav) + fav) / 2 * k; lo = ((a_done if a_done is not None else adv) + (max(adv, 0) if a_done is not None else adv)) / 2 * k
                peak = max(peak, real + hi); trough = min(trough, real + lo)
            real += float(r['pts_net'])
        close = sum(float(r['pts_net']) for r in rs); P[d] = (close, max(peak, close), min(trough, close))
    return P
FIRMS = {'Lucid Pro (eval 10 MNQ)': dict(fee=130, e_cons=None, e_min=1, e_dll=1200, ke=10, mode='buffer', buf=52600, cons=0.40, cap=2000, split=0.9),
         'Tradeify Select → Flex (eval 4 MNQ)': dict(fee=165, e_cons=0.40, e_min=3, e_dll=None, ke=4, mode='flex', win_day=150, wins=5, frac=0.5, cap=2500, split=0.9)}
alld = [int(x) for x in open(S + '/nydays.txt').read().split()]; ds = [d for d in alld if d >= 20180101]
def sim(P, F, i0):
    def day(d, k, dll):
        c, pk, tr = P.get(d, (0.0, 0.0, 0.0)); c, pk, tr = c * 2 * k, pk * 2 * k, tr * 2 * k
        if dll and tr <= -dll: c = -dll; tr = -dll
        return c, tr
    i = i0; buys = []   # session offsets at which an eval was bought
    while True:
        buys.append(i - i0); bal = 50000.0; hwm = bal; best = 0.0; nd = 0; failed = False
        while i < len(ds):
            c, tr = day(ds[i], F['ke'], F['e_dll']); i += 1
            if bal + tr <= hwm - 2000: failed = True; break
            bal += c; nd += c != 0; best = max(best, c)
            if bal <= hwm - 2000: failed = True; break
            hwm = max(hwm, bal); prof = bal - 50000
            if prof >= 3000 and nd >= F['e_min'] and (F['e_cons'] is None or best <= F['e_cons'] * prof): break
        if i >= len(ds) or i - i0 > 600: return None
        if not failed: break
    bal = 50000.0; hwm = bal; lock = False; best = 0.0; wins = 0; m = 0
    while i < len(ds) and m < 300:
        floor = 50100.0 if lock else hwm - 2000; k = max(1, min(4, int((bal - floor) // 450)))
        c, tr = day(ds[i], k, None); i += 1; m += 1
        if bal + tr <= floor: return ('blown', i - i0, buys, 0)
        bal += c; best = max(best, c); wins += c >= F.get('win_day', 1e9)
        if not lock: hwm = max(hwm, bal)
        if bal >= 52100: lock = True
        prof = bal - 50000
        if F['mode'] == 'buffer' and bal >= F['buf'] and (F['cons'] is None or best <= F['cons'] * prof): return ('paid', i - i0, buys, min(F['cap'], bal - 52100) * F['split'])
        if F['mode'] == 'flex' and wins >= F['wins'] and prof > 0: return ('paid', i - i0, buys, min(F['cap'], F['frac'] * prof) * F['split'])
    return None
print('\nPART B — one account slot from the day you buy the first eval (accounts started every 5th session 2018 →)')
for cost, fn in (('1.5', '/r4/noveto.csv'), ('2.5', '/ready/c25.csv'), ('3.5', '/ready/c35.csv')):
    P = make_path(S + fn)
    for name, F in FIRMS.items():
        res = [sim(P, F, s0) for s0 in range(0, len(ds) - 320, 5)]; res = [r for r in res if r]
        paid = [r for r in res if r[0] == 'paid']; n = len(res)
        m1 = st.mean(sum(1 for b in r[2] if b < 21) for r in res); m3 = st.mean(sum(1 for b in r[2] if b < 63) for r in res)
        within = lambda s: 100 * sum(1 for r in paid if r[1] <= s) / n
        print(f'  cost {cost} | {name:36s} evals bought: month 1 {m1:.1f}, first 3 months {m3:.1f} | first payout within 1 mo {within(21):3.0f}%  2 mo {within(42):3.0f}%  3 mo {within(63):3.0f}%  6 mo {within(126):3.0f}% | ever {100*len(paid)/n:3.0f}% | median {st.median(r[1] for r in paid):3.0f} sessions | payout ${st.mean(r[3] for r in paid):,.0f} | fees ${F["fee"]*st.mean(len(r[2]) for r in res):,.0f}')
