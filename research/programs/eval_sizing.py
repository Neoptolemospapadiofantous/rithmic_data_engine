# 2026-10-30 eval_sizing.py (founder: "we need to improve our payout period. needs to be faster with the same safety mechanism").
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


# ---- eval sizing × restart policy (2026-10-30, founder: "what about sizing on evals and if we blow we buy next week") ----
# Fees (Oct 2026 third-party summaries): Lucid Pro 50K ~$130 one-time, Tradeify Select 50K ~$165 one-time (was ~$103-159/month earlier in 2026).
import datetime as _dt
FIRMS = {
 'Tradeify Select → Flex': dict(fee=165, act=0, e_cons=0.40, e_min=3, e_dll=None, mode='flex', win_day=150, wins=5, frac=0.5, cap=2500, split=0.9),
 'Lucid Pro':              dict(fee=130, act=0, e_cons=None, e_min=1, e_dll=1200, mode='buffer', buf=52600, cons=0.40, cap=2000, split=0.9),
}
dow = [_dt.date(d // 10000, d // 100 % 100, d % 100).weekday() for d in ds]
def next_monday(i):
    j = i + 1
    while j < len(ds) and dow[j] != 0: j += 1
    return j
def day_usd(d, k, dll):
    c, pk, tr = PATH.get(d, (0.0, 0.0, 0.0)); c, pk, tr = c * 2 * k, pk * 2 * k, tr * 2 * k
    if dll and tr <= -dll: c = -dll; tr = -dll
    return c, pk, tr
def fsize(cushion): return max(1, min(4, int(cushion // 450)))      # funded: room for 1.5 worst days ($300 per MNQ each), 1-4 MNQ
def sim(F, ke, wait, i0):
    fees = 0; i = i0; n_evals = 0
    while True:
        fees += F['fee']; n_evals += 1; bal = 50000.0; hwm = bal; best = 0.0; nd = 0; failed = False; age = 0
        while i < len(ds):
            age += 1
            if MONTHLY and age > 1 and (age - 1) % 21 == 0: fees += F['fee']      # monthly billing: renews every 21 sessions while the eval is open
            c, pk, tr = day_usd(ds[i], ke, F['e_dll']); i += 1
            if bal + tr <= hwm - 2000: failed = True; break
            bal += c; nd += c != 0; best = max(best, c)
            if bal <= hwm - 2000: failed = True; break
            hwm = max(hwm, bal); prof = bal - 50000
            if prof >= 3000 and nd >= F['e_min'] and (F['e_cons'] is None or best <= F['e_cons'] * prof): break
        if i >= len(ds) or i - i0 > 500: return None
        if not failed: break
        if wait: i = next_monday(i - 1)
    passed_at = i - i0
    fees += F['act']; bal = 50000.0; hwm = bal; lock = False; best = 0.0; wins = 0; m = 0
    while i < len(ds) and m < 300:
        floor = 50100.0 if lock else hwm - 2000
        c, pk, tr = day_usd(ds[i], fsize(bal - floor), None); i += 1; m += 1
        if bal + tr <= floor: return ('blown', i - i0, fees, 0, n_evals, passed_at)
        bal += c; best = max(best, c); wins += c >= F.get('win_day', 1e9)
        if not lock: hwm = max(hwm, bal)
        if bal >= 52100: lock = True
        prof = bal - 50000
        if F['mode'] == 'buffer' and bal >= F['buf'] and (F['cons'] is None or best <= F['cons'] * prof): return ('paid', i - i0, fees, min(F['cap'], bal - 52100) * F['split'], n_evals, passed_at)
        if F['mode'] == 'flex' and wins >= F['wins'] and prof > 0: return ('paid', i - i0, fees, min(F['cap'], F['frac'] * prof) * F['split'], n_evals, passed_at)
    return None
import os
MONTHLY = os.environ.get('MONTHLY') == '1'   # 2026-10-30 (founder: "doesnt each account has a monthly fee?"): bill the eval fee every 21 sessions until it passes or blows
KE = [int(x) for x in os.environ.get('KE', '2,3,4,6,8,10,12').split(',')]; WAITS = (False,) if os.environ.get('NOWAIT') else (False, True)
print('fee model:', 'MONTHLY subscription while the eval is open' if MONTHLY else 'ONE-TIME per eval')
starts = list(range(0, len(ds) - 300, 5))
for name, F in FIRMS.items():
    print(f'\n== {name} (live version, no book check; funded sized by cushion 1-4 MNQ)')
    print(f'  {"eval MNQ":>8s} {"after a blow":>16s} {"payout":>7s} {"median sessions":>16s} {"evals bought":>13s} {"pass time":>10s} {"fees":>7s} {"avg payout":>11s} {"(payout−fees)/month":>20s}')
    for ke in KE:
        for wait in WAITS:
            res = [sim(F, ke, wait, s0) for s0 in starts]; res = [r for r in res if r]; paid = [r for r in res if r[0] == 'paid']
            p = len(paid) / len(res); med = st.median(r[1] for r in paid); fee = st.mean(r[2] for r in res); amt = st.mean(r[3] for r in paid)
            per_month = (p * amt - fee) / (st.mean(r[1] for r in res) / 21.0)
            print(f'  {ke:8d} {"wait to Monday" if wait else "buy at once":>16s} {100*p:6.0f}% {med:16.0f} {st.mean(r[4] for r in res):13.1f} {st.median(r[5] for r in res):10.0f} {fee:6.0f}$ {amt:10.0f}$ {per_month:19.0f}$')
