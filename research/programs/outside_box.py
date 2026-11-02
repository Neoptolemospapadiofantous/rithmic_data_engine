# 2026-10-30 outside_box.py (founder: "think outside the box" → "yes run all 4"). Research only, on the VWAP plan's out-of-sample
# trades (ny_e2e.py DUMP, cap +150 / stop −150, one position) and NQ 1m bars. Everything fixed before the run:
#  1 TRAP  after 2 consecutive losing trades in the SAME direction, the 2nd closing before 10:30 ET: enter the OPPOSITE way at the next
#          minute's open, stop 0.10 × ATR, first contract off at 1R, runner to break-even, flat 15:55; the day's ±150 still applies;
#          the plan's later trades that day are dropped (one position). Control CONT: the same but a 3rd try in the failed direction.
#  2 CLUSTER  trend day = |16:00 close − 09:30 open| / RTH range ≥ 0.6; count of trend days in the last 5 sessions (n);
#          size the whole day × (0.5 + 0.25 n), max 1.5. Judged on mean/sd and at the same average size.
#  3 STATE  Lucid Pro 50K, eval 8 MNQ; funded sizes: fixed 3 · fixed 4 · CUSHION (cushion above the trailing floor < $800 → 2,
#          < $1,500 → 3, else 4; once the floor locks at $52,100 → 4) · LOCK (2 until the floor locks, then 4). Eval variant:
#          10 MNQ while ≥ $1,500 above failing, else 6. Failed evals are restarted (fee each).
# ATR = 14-day Wilder ATR of RTH bars; points scaled to today's ATR (× 307 / ATR); 1.5 pts cost per contract.
import csv, sys, collections, statistics as st
from datetime import datetime, timezone
S = sys.argv[1]; ROOT = '/home/theone/Desktop/rithmic_engine'; ANOW = 307.0; COST = 1.5; FEE = 103.2
bars = collections.defaultdict(list)
with open(ROOT + '/data/edge_lab/cache/NQ.csv') as f:
    for line in f:
        p = line.split(','); t = int(p[0]); d = datetime.fromtimestamp(t, timezone.utc); m = d.hour * 60 + d.minute
        if 570 <= m < 960 and d.weekday() < 5: bars[d.year * 10000 + d.month * 100 + d.day].append((m, float(p[1]), float(p[2]), float(p[3]), float(p[4])))
days = sorted(k for k, v in bars.items() if len(v) >= 350)
ATR = {}; trend = {}; atr = None; pc = None
for d in days:
    b = bars[d]; o, h, l, c = b[0][1], max(x[2] for x in b), min(x[3] for x in b), b[-1][4]
    ATR[d] = atr; trend[d] = abs(c - o) / max(h - l, 1e-9) >= 0.6
    tr = (h - l) if pc is None else max(h - l, abs(h - pc), abs(l - pc)); atr = tr if atr is None else atr + (tr - atr) / 14; pc = c
T = collections.defaultdict(list)
for r in csv.DictReader(open(S + '/r4/base.csv')): T[int(r['date'])].append(r)
hm = lambda s: int(s[:2]) * 60 + int(s[3:])
alld = [int(x) for x in open(S + '/nydays.txt').read().split()]
base = {d: sum(float(r['pts_net']) for r in T[d]) for d in T}

# ---------- 1 TRAP ----------
def trap(opposite):
    out = {}; fired = []
    for d, rs in T.items():
        A = ATR.get(d); b = bars.get(d)
        if not A or not b: out[d] = base[d]; continue
        k = ANOW / A; run_dir = None; nl = 0; real = 0.0; done = False
        for idx, r in enumerate(rs):
            p = float(r['pts_net']); real += p; dr = 1 if r['side'] == 'BUY' else -1
            if p < 0: nl = nl + 1 if run_dir == dr else 1; run_dir = dr
            else: nl = 0; run_dir = None
            if nl == 2 and hm(r['exit_et']) < 630 and r['how'] == 'exit' and -150 < real < 150:
                tdir = -dr if opposite else dr; t0 = hm(r['exit_et']) + 1
                bb = [x for x in b if x[0] >= t0]
                if not bb: break
                E = bb[0][1]; stD = 0.10 * A; stP = E - tdir * stD; tg = E + tdir * stD; ra = None; res = None
                for x in bb:
                    if x[0] >= 955: res = tdir * (x[1] - E); break
                    lo_pnl = (tdir * ((x[3] if tdir > 0 else x[2]) - E)) * k; hi_pnl = (tdir * ((x[2] if tdir > 0 else x[3]) - E)) * k
                    open_now = lambda px: tdir * (px - E)
                    if (x[3] <= stP) if tdir > 0 else (x[2] >= stP): res = tdir * (stP - E); break
                    if real - 2 * COST + (lo_pnl if ra is None else (ra * k + lo_pnl) / 2 * 2) / (1 if ra is None else 2) * 2 <= -150 and ra is None and real - 2 * COST + 2 * lo_pnl <= -150:
                        res = (-150 - real + 2 * COST) / (2 * k); break
                    if ra is None and ((x[2] >= tg) if tdir > 0 else (x[3] <= tg)): ra = stD; stP = E
                    if ra is not None and real - 2 * COST + (ra + tdir * ((x[2] if tdir > 0 else x[3]) - E)) * k >= 150: res = (150 - real + 2 * COST) / k - ra; break
                if res is None: res = tdir * (b[-1][4] - E)
                tp = ((ra if ra is not None else res) + res) / 2 * k - COST   # per contract, two contracts averaged
                out[d] = real + tp; fired.append((d, tp)); done = True; break
        if not done: out[d] = base[d]
    return out, fired
def stats(name, dd):
    x = [dd.get(d, 0.0) for d in alld if d >= min(T)]
    per = collections.defaultdict(list)
    for d in alld:
        if d >= min(T): per['2015-18' if d < 20190101 else '2019-22' if d < 20230101 else '2023-24' if d < 20250101 else '2025-26'].append(dd.get(d, 0.0))
    print(f'  {name:34s} pts/session {st.mean(x):+5.2f} | mean/sd {st.mean(x)/st.pstdev(x):.3f} | worst {min(x):+5.0f} | ' + ' '.join(f'{k} {st.mean(v):+5.2f}' for k, v in sorted(per.items())))
    return dd
print('1. TRAP TRADE (after 2 losers in a row in one direction before 10:30)')
stats('current plan', base)
for opp, nm in ((True, 'TRAP: reverse'), (False, 'CONTROL: 3rd try same way')):
    dd, fired = trap(opp); stats(nm, dd)
    v = [p for _, p in fired]; h1 = [p for d, p in fired if d < 20210101]; h2 = [p for d, p in fired if d >= 20210101]
    print(f'      the extra trade: n {len(v)} ({len(v)/11.8:.0f}/yr) avg {st.mean(v):+.1f} win {100*sum(p>0 for p in v)/len(v):.0f}% | 2015-20 {st.mean(h1):+.1f} (n {len(h1)}) | 2021-26 {st.mean(h2):+.1f} (n {len(h2)})')
    if opp: TRAPD = dd

# ---------- 2 CLUSTER ----------
print('\n2. TREND CLUSTERING (trend days among the last 5 sessions)')
idx = {d: i for i, d in enumerate(days)}
def n5(d):
    i = idx.get(d); return None if i is None or i < 5 else sum(trend[days[j]] for j in range(i - 5, i))
g = collections.defaultdict(lambda: [[], []])
for d in alld:
    if d < min(T): continue
    n = n5(d)
    if n is not None: g[n][0 if d < 20210101 else 1].append(base.get(d, 0.0))
for n in sorted(g): a, b = g[n]; print(f'  {n} of last 5 trended: sessions {len(a)+len(b):4d} | 2015-20 {st.mean(a):+6.2f}/session | 2021-26 {st.mean(b):+6.2f}/session | traded-day win {100*sum(x>0 for x in a+b if x!=0)/max(1,sum(1 for x in a+b if x!=0)):.0f}%')
W = {d: min(1.5, 0.5 + 0.25 * (n5(d) or 0)) for d in alld}
cl = {d: base[d] * W[d] for d in base}; mw = st.mean(W[d] for d in base)
stats('current plan', base); stats('cluster sizing', cl); clm = stats(f'cluster sizing, same avg size (/{mw:.2f})', {d: v / mw for d, v in cl.items()})

# ---------- 3 STATE + prop for every book ----------
ds = [d for d in alld if d >= 20180101]
def prop(daily, ev, fund, i0):
    fees = 0; n = 0; i = i0
    while True:
        fees += FEE; bal = 50000.0; peak = bal
        while i < len(ds):
            k = ev(bal, peak); x = max(-1200.0, daily.get(ds[i], 0) * 2 * k); bal += x; i += 1; n += 1
            if bal <= peak - 2000: break
            peak = max(peak, bal)
            if bal >= 53000: break
        if i >= len(ds) or n > 400: return None
        if bal >= 53000: break
    bal = 50000.0; peak = bal; lock = False; best = 0.0; m = 0
    while i < len(ds) and m < 300:
        floor = 50100.0 if lock else peak - 2000; k = fund(bal, floor, lock)
        x = max(-1200.0, daily.get(ds[i], 0) * 2 * k); bal += x; best = max(best, x); m += 1; i += 1; n += 1
        if bal <= (50100.0 if lock else peak - 2000): return ('blown', n, fees)
        peak = max(peak, bal); lock |= bal >= 52100
        if bal >= 52600 and best <= 0.4 * (bal - 50000): return ('paid', n, fees)
    return None
def psum(name, daily, ev, fund):
    res = [prop(daily, ev, fund, s0) for s0 in range(0, len(ds) - 200, 5)]; res = [r for r in res if r]; paid = [r for r in res if r[0] == 'paid']
    print(f'  {name:46s} first payout {100*len(paid)/len(res):3.0f}% | median {st.median(r[1] for r in paid):4.0f} sessions | fees ${st.mean(r[2] for r in res):4.0f}')
print('\n3. ACCOUNT-STATE SIZING (Lucid Pro 50K, eval restarted on failure)')
e8 = lambda bal, peak: 8
ecush = lambda bal, peak: 10 if bal - (peak - 2000) >= 1500 else 6
f3 = lambda bal, floor, lock: 3
f4 = lambda bal, floor, lock: 4
fc = lambda bal, floor, lock: 4 if lock else (2 if bal - floor < 800 else 3 if bal - floor < 1500 else 4)
fl = lambda bal, floor, lock: 4 if lock else 2
for nm, ev, fu in (('eval 8, funded fixed 3 (current advice)', e8, f3), ('eval 8, funded fixed 4', e8, f4), ('eval 8, funded CUSHION 2/3/4', e8, fc),
                   ('eval 8, funded LOCK 2 then 4', e8, fl), ('eval 10/6 by cushion, funded CUSHION', ecush, fc)):
    psum(nm, base, ev, fu)
print('\n   the other ideas through the same prop setup (eval 8, funded CUSHION):')
psum('TRAP added', TRAPD, e8, fc); psum('cluster sizing (same avg size)', clm, e8, fc)
