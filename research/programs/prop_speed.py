# 2026-10-30 prop_speed.py (founder: "we need to improve our payout period. needs to be faster with the same safety mechanism").
# Day paths as in prop_firms.py (founder: "find the best prop firm for this strategy" → "a list"). Research only.
# The VWAP plan's out-of-sample trades (ny_e2e.py DUMP: 2 contracts, 1 off at the first target, runner to break-even, cap +150 /
# stop −150, one position) are replayed minute by minute on NQ 1m bars to get each day's close, intraday PEAK and TROUGH equity
# (points per contract at today's ATR) — intraday-trailing firms count open profit. Each firm's 50K rules (third-party summaries,
# Oct 2026; Apex excluded on the founder's word, Topstep excluded = TopstepX only, no Rithmic) are simulated from every 5th session
# 2018 →, failed evaluations restarted for a new fee, over a grid of sizes; the best size per firm is reported.
import csv, sys, collections, statistics as st
from datetime import datetime, timezone
S = sys.argv[1]; BOOK = sys.argv[2] if len(sys.argv) > 2 else 'base'; ROOT = '/home/theone/Desktop/rithmic_engine'; ANOW = 307.0; COST = 1.5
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
for r in csv.DictReader(open(S + '/r4/' + BOOK + '.csv')): T[int(r['date'])].append(r)
# ---- day paths: realized + open equity per contract (average of the 2 contracts), scaled to today's ATR ----
def make_path(T):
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
  return PATH
PATH = make_path(T)
import os
EVALBOOK = os.environ.get('EVALBOOK')   # 2026-10-30: a different trade book for the EVALUATION phase only (e.g. noveto), funded keeps BOOK
def build_paths(book):
    TT = collections.defaultdict(list)
    for r in csv.DictReader(open(S + '/r4/' + book + '.csv')): TT[int(r['date'])].append(r)
    return TT
PATH_E = make_path(build_paths(EVALBOOK)) if EVALBOOK else PATH
alld = [int(x) for x in open(S + '/nydays.txt').read().split()]; ds = [d for d in alld if d >= 20180101]
print(f'day paths rebuilt: {len(PATH)} trading days; mean close {st.mean(v[0] for v in PATH.values()):+.2f}, mean intraday peak {st.mean(v[1] for v in PATH.values()):+.1f}, '
      f'mean peak − close on winning-peak days {st.mean(v[1]-v[0] for v in PATH.values() if v[1] > 0):.1f} pts')

# ---- risk-budget sizing: size = how many max-loss days (150 pts × $2/MNQ) the cushion above the floor can absorb ----
# k = clamp(floor(cushion / (R × $300)), kmin, kmax) MNQ; R = the number of worst days the account must survive (safety).
FIRMS = {
 'Lucid Pro':              dict(fee=103, act=0, e_cons=None, e_min=1, e_dll=1200, mode='buffer', buf=52600, cons=0.40, cap=2000, split=0.9),
 'Tradeify Select → Flex': dict(fee=159, act=0, e_cons=0.40, e_min=3, e_dll=None, mode='flex', win_day=150, wins=5, frac=0.5, cap=2500, split=0.9),
}
def day_usd(d, k, dll, P=None):
    c, pk, tr = (P or PATH).get(d, (0.0, 0.0, 0.0)); c, pk, tr = c * 2 * k, pk * 2 * k, tr * 2 * k
    if dll and tr <= -dll: c = -dll; tr = -dll
    return c, pk, tr
def size(cushion, R, kmin, kmax):
    if R is None: return kmax
    return max(kmin, min(kmax, int(cushion // (R * 300))))
def sim(F, E, Fd, i0):
    fees = 0; n = 0; i = i0
    while True:
        fees += F['fee']; bal = 50000.0; hwm = bal; best = 0.0; nd = 0
        while i < len(ds):
            k = size(bal - (hwm - 2000), *E); c, pk, tr = day_usd(ds[i], k, F['e_dll'], PATH_E); i += 1; n += 1
            if bal + tr <= hwm - 2000: bal = hwm - 2000; break
            bal += c; nd += c != 0; best = max(best, c)
            if bal <= hwm - 2000: break
            hwm = max(hwm, bal); prof = bal - 50000
            if prof >= 3000 and nd >= F['e_min'] and (F['e_cons'] is None or best <= F['e_cons'] * prof): break
        if i >= len(ds) or n > 500: return None
        if bal - 50000 >= 3000: break
    fees += F['act']; bal = 50000.0; hwm = bal; lock = False; best = 0.0; wins = 0; m = 0
    while i < len(ds) and m < 300:
        floor = 50100.0 if lock else hwm - 2000; k = size(bal - floor, *Fd)
        c, pk, tr = day_usd(ds[i], k, None); i += 1; n += 1; m += 1
        if bal + tr <= floor: return ('blown', n, fees, 0)
        bal += c; best = max(best, c); wins += c >= F.get('win_day', 1e9)
        if not lock: hwm = max(hwm, bal)
        if bal >= 52100: lock = True
        prof = bal - 50000
        if F['mode'] == 'buffer' and bal >= F['buf'] and (F['cons'] is None or best <= F['cons'] * prof): return ('paid', n, fees, min(F['cap'], bal - 52100) * F['split'])
        if F['mode'] == 'flex' and wins >= F['wins'] and prof > 0: return ('paid', n, fees, min(F['cap'], F['frac'] * prof) * F['split'])
    return None
def run(F, E, Fd, starts):
    res = [sim(F, E, Fd, s0) for s0 in starts]; res = [r for r in res if r]; paid = [r for r in res if r[0] == 'paid']
    if not res or not paid: return None
    return (len(paid) / len(res), st.median(r[1] for r in paid), st.mean(r[3] for r in paid), st.mean(r[2] for r in res))
split = next(i for i, d in enumerate(ds) if d >= 20230101)
TRAIN = list(range(0, split - 60, 5)); TEST = list(range(split, len(ds) - 250, 5))
EV = [(None, 4, 4), (None, 6, 6), (None, 8, 8)] + [(R, 2, km) for R in (1.0, 1.5, 2.0) for km in (6, 8, 10, 12)]
FU = [(None, 3, 3), (None, 4, 4)] + [(R, 1, km) for R in (1.5, 2.0, 2.5, 3.0) for km in (4, 6, 8, 10)]
lab = lambda x: (f'fixed {x[2]}' if x[0] is None else f'R{x[0]:g} {x[1]}-{x[2]}')
for name, F in FIRMS.items():
    print(f'\n== {name}  (funded book: {BOOK}, eval book: {EVALBOOK or BOOK})')
    base_cfg = ((None, 4, 4), (None, 3, 3)) if 'Flex' in name else ((None, 4, 4), (None, 4, 4))
    rows = []
    for E in EV:
        for Fd in FU:
            r = run(F, E, Fd, TRAIN)
            if r: rows.append((r, E, Fd))
    ok = [x for x in rows if x[0][0] >= 0.90]; ok.sort(key=lambda x: x[0][1])
    b = run(F, *base_cfg, TRAIN); bt = run(F, *base_cfg, TEST)
    print(f'  current ({lab(base_cfg[0])} / {lab(base_cfg[1])}): TRAIN 2018-22 payout {100*b[0]:.0f}% median {b[1]:.0f} sessions ${b[2]:.0f} | TEST 2023-26 payout {100*bt[0]:.0f}% median {bt[1]:.0f} ${bt[2]:.0f}')
    print('  fastest with ≥ 90 % payout on TRAIN, checked on TEST:')
    for r, E, Fd in ok[:5]:
        t = run(F, E, Fd, TEST)
        print(f'    eval {lab(E):12s} funded {lab(Fd):12s} TRAIN {100*r[0]:3.0f}% {r[1]:4.0f} sessions ${r[2]:5.0f} | TEST {100*t[0]:3.0f}% {t[1]:4.0f} sessions ${t[2]:5.0f} fees ${t[3]:.0f}')
