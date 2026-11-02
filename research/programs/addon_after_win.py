# 2026-10-30 addon_after_win.py (founder: "test our 5m flags if we have a winning vwap trade? possibly test 5m or 15m gaps after
# winning trade?"). Research only. Add-on entries in the direction of a VWAP trade that has PROVEN itself. Fixed before the run:
#  BOOK       the live VWAP plan (ny_e2e.py DUMP of the no-book-check version, r4/noveto.csv): entry time, side, entry, stop size, first target.
#  CONFIRM    the minute a VWAP trade's first contract reaches its target (1R, or +10 / +15 pts at today's ATR for P10B / P15B);
#             add-ons in that trade's direction from that minute to 15:00 ET. Days split: WIN (a confirmation happened) / NOWIN
#             (VWAP traded, never confirmed — direction = the day's first VWAP trade) / ALL (both, direction = first VWAP trade,
#             patterns from 09:35).
#  FLAG5      5m bars from 09:30: pole = 1-3 consecutive 5m bars in the direction with net move ≥ 0.15 × ATR; flag = the next 2-6 bars,
#             total range ≤ 0.5 × pole and never retracing more than half the pole; entry = the first 5m CLOSE beyond the flag (market),
#             stop = the flag's far side ∓ 1 tick.
#  FVG5/FVG15 a three-bar gap in the direction (buy: bar3 low > bar1 high) of ≥ 0.03 × ATR, formed after the start time; entry = a limit
#             at the gap's near edge (bar3 low for a buy) if price trades back to it within 60 minutes; stop = the far edge
#             (bar1 high) ∓ 1 tick, at least 0.03 × ATR.
#  EXITS      X2R target 2R else 15:55 · SPLIT two contracts, one off at 1R, runner to break-even, 15:55 (pts per contract).
#  One add-on per pattern per day, the first after the start time. 1.5 pts cost per contract; points at today's ATR (× 307 / ATR).
import csv, sys, collections, statistics as st
from datetime import datetime, timezone
S = sys.argv[1]; ROOT = '/home/theone/Desktop/rithmic_engine'; ANOW = 307.0; COST = 1.5; TICK = 0.25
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
T = collections.defaultdict(list)
for r in csv.DictReader(open(S + '/r4/noveto.csv')): T[int(r['date'])].append(r)
def agg(b, n):   # n-minute bars from 09:30: (start minute, o, h, l, c)
    out = []
    for i in range(0, len(b), n):
        g = b[i:i + n]
        if len(g) == n and g[0][0] == 570 + i: out.append((g[0][0], g[0][1], max(x[2] for x in g), min(x[3] for x in g), g[-1][4]))
    return out
def run_trade(b, t0, E, dr, stD, mode):
    """from minute t0 (inclusive) in 1m bars; returns per-contract pts (before cost) and exit minute."""
    stP = E - dr * stD; tg2 = E + dr * 2 * stD; tg1 = E + dr * stD; ra = None
    for (m, o, h, l, c) in b:
        if m < t0: continue
        if m >= 955: rb = dr * (o - E); return (rb if ra is None else (ra + rb) / 2) if mode == 'SPLIT' else rb, m
        if (l <= stP) if dr > 0 else (h >= stP): rb = dr * (stP - E); return (rb if ra is None else (ra + rb) / 2) if mode == 'SPLIT' else rb, m
        if mode == 'X2R' and ((h >= tg2) if dr > 0 else (l <= tg2)): return 2 * stD, m
        if mode == 'SPLIT' and ra is None and ((h >= tg1) if dr > 0 else (l <= tg1)): ra = stD; stP = E
    return 0.0, 955
def find_flag(b5, start, dr, A):
    for p in range(len(b5)):
        for L in (1, 2, 3):
            s0 = p - L + 1
            if s0 < 0 or b5[s0][0] < start - 30: continue
            move = dr * (b5[p][4] - b5[s0][1])
            if move < 0.15 * A or any(dr * (b5[q][4] - b5[q][1]) <= 0 for q in range(s0, p + 1)): continue
            top = b5[p][4]; poleLo = b5[s0][1]
            for F in range(2, 7):
                if p + F + 1 >= len(b5): break
                fl = b5[p + 1:p + F + 1]; fh = max(x[2] for x in fl); fl_ = min(x[3] for x in fl)
                if fh - fl_ > 0.5 * move: break
                if dr > 0 and fl_ < top - 0.5 * move: break
                if dr < 0 and fh > top + 0.5 * move: break
                nb = b5[p + F + 1]
                if nb[0] + 5 < start: continue
                if (nb[4] > fh) if dr > 0 else (nb[4] < fl_):
                    E = nb[4]; stP = (fl_ - TICK) if dr > 0 else (fh + TICK); return nb[0] + 5, E, max(abs(E - stP), 2.0)
    return None
def find_fvg(bn, n, b1, start, dr, A):
    for t in range(2, len(bn)):
        if bn[t][0] + n < start or bn[t][0] + n > 900: continue
        gap = (bn[t][3] - bn[t - 2][2]) if dr > 0 else (bn[t - 2][3] - bn[t][2])
        if gap < 0.03 * A: continue
        near = bn[t][3] if dr > 0 else bn[t][2]; far = bn[t - 2][2] if dr > 0 else bn[t - 2][3]
        t_form = bn[t][0] + n
        for (m, o, h, l, c) in b1:
            if m < t_form: continue
            if m > t_form + 60 or m >= 900: break
            if (l <= near) if dr > 0 else (h >= near):
                E = min(o, near) if dr > 0 else max(o, near); stD = max(abs(E - (far - dr * TICK)), 0.03 * A)
                return m, E, stD
        return None
    return None
res = collections.defaultdict(list)   # (pattern, exit, daytype) -> [(date, pts)]
for d in days:
    if d not in T or not ATR.get(d): continue
    A = ATR[d]; k = ANOW / A; b = bars[d]; rs = T[d]
    conf = None
    for r in rs:   # first confirmation of the day
        dr = 1 if r['side'] == 'BUY' else -1; E = float(r['entry_px']); stp = float(r['stop_pts']) or 0.1 * A
        tgt = {'P10B': 10 / k, 'P15B': 15 / k}.get(r['exit_rule'], stp)
        for (m, o, h, l, c) in b:
            if m < hm(r['entry_et']) or m > hm(r['exit_et']): continue
            if (h >= E + tgt) if dr > 0 else (l <= E - tgt): conf = (m + 1, dr); break
        if conf: break
    first_dir = 1 if rs[0]['side'] == 'BUY' else -1
    setups = [('WIN', conf[0], conf[1])] if conf else [('NOWIN', 575, first_dir)]
    setups.append(('ALL', 575, first_dir))
    b5 = agg(b, 5); b15 = agg(b, 15)
    for dtype, start, dr in setups:
        if start > 900: continue
        for pat in ('FLAG5', 'FVG5', 'FVG15'):
            hit = find_flag(b5, start, dr, A) if pat == 'FLAG5' else find_fvg(b5 if pat == 'FVG5' else b15, 5 if pat == 'FVG5' else 15, b, start, dr, A)
            if not hit: continue
            t0, E, stD = hit
            if t0 > 900: continue
            for mode in ('X2R', 'SPLIT'):
                pts, _ = run_trade(b, t0, E, dr, stD, mode)
                res[(pat, mode, dtype)].append((d, pts * k - COST))
print('Add-on trades in the VWAP trade\'s direction (NQ pts per contract at today\'s ATR, after 1.5 cost), 2015-2026')
print(f'{"pattern":6s} {"exit":5s} {"days":6s} {"n":>5s} {"avg":>6s} {"win":>4s} {"2015-18":>8s} {"2019-22":>8s} {"2023-24":>8s} {"2025-26":>8s}')
for pat in ('FLAG5', 'FVG5', 'FVG15'):
    for mode in ('X2R', 'SPLIT'):
        for dtype in ('WIN', 'NOWIN', 'ALL'):
            v = res[(pat, mode, dtype)]
            if len(v) < 20: continue
            x = [p for _, p in v]; per = collections.defaultdict(list)
            for dd, p in v: per['2015-18' if dd < 20190101 else '2019-22' if dd < 20230101 else '2023-24' if dd < 20250101 else '2025-26'].append(p)
            print(f'{pat:6s} {mode:5s} {dtype:6s} {len(x):5d} {st.mean(x):+6.2f} {100*sum(p>0 for p in x)/len(x):3.0f}% ' + ' '.join(f'{st.mean(per[k2]):+8.2f}' if per[k2] else '       -' for k2 in ('2015-18', '2019-22', '2023-24', '2025-26')))
# effect on the book: VWAP plan day P&L + the WIN-day add-on (separate position), day total floored at −150
base = {d: sum(float(r['pts_net']) for r in rs) for d, rs in T.items()}
alld = [int(x) for x in open(S + '/nydays.txt').read().split() if int(x) >= 20150101]
print('\nBook per session (VWAP plan + add-on on WIN days):')
print(f'  VWAP plan alone: {st.mean(base.get(d, 0) for d in alld):+.2f}')
for pat in ('FLAG5', 'FVG5', 'FVG15'):
    for mode in ('X2R', 'SPLIT'):
        add = dict(res[(pat, mode, 'WIN')])
        tot = [base.get(d, 0) + add.get(d, 0) for d in alld]
        print(f'  + {pat} {mode}: {st.mean(tot):+.2f}  ({len(add)} add-ons, {len(add)/len(alld)*100:.0f}% of sessions)')
