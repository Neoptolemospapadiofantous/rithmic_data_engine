#!/usr/bin/env python3
"""fast_cash.py — research/preregistered/2026-11-03_fast_cash.md (built on)
speed_levers.py — research/preregistered/2026-11-03_speed_levers.md (legs copied from)
three_a_day.py — research/preregistered/2026-11-03_three_a_day.md. Read-only.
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
        'late': wft(f'{A}/late_hv_pool__full.wf_trades.csv'), 'hw': {**wft(f'{FULL}/pdm_mom_hw__full.wf_trades.csv'), **wft(f'{FULL}/pdm_gap_hw__full.wf_trades.csv')}, 'wide': wft(f'{A}/m1_10am_wide__full.wf_trades.csv'), 'gor075': wft(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')}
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

FB = {'HW': ['hw'], 'W': ['wide'], 'G': ['gor075'], 'E': ['pair', 'cascade', 'weak'], 'GP': ['gor075', 'pair'], 'GE': ['gor075', 'pair', 'cascade', 'weak']}
def trades(legs, d):
    x = first_of(legs, d); return [x] if x else []
def play(trs, q, bal, floor, dll=1200):
    dp = 0.0
    for _, net, mae, _ in trs:
        p, dip = net * 2 * q, mae * 2 * q
        if dp + dip <= -dll: dp = -dll; return dp, bal + dp <= floor
        if bal + dp + dip <= floor: return dp + dip, True
        dp += p
    return dp, bal + dp <= floor
def run(product, i0, eq, fq, fbook, H=252):
    i = i0; end = min(i0 + H, len(SES)); ev = []
    fee, attempts = {'FLEX': (45.15, 4), 'PRO': (62.5, 4), 'DIRECT': (167.5, 2)}[product]
    for _a in range(attempts):
        if i >= end: break
        ev.append((i - i0, -fee))
        if product != 'DIRECT':
            bal = peak = 50000.0; best = 0.0; days = 0; ok = False
            while i < end:
                trs = trades(FB['E'], SES[i]); i += 1
                if not trs: continue
                dp, br = play(trs, eq, bal, peak - 2000)
                if br: break
                bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - 50000
                if product == 'FLEX' and prof >= 3000 and days >= 2 and best <= 0.5 * prof: ok = True; break
                if product == 'PRO' and prof >= 3000: ok = True; break
            if not ok: continue
        bal = peak = 50000.0; locked = False; wins = 0; cyc0 = bal; cbest = 0.0; npay = 0
        while i < end:
            trs = trades(FB[fbook], SES[i]); i += 1
            if not trs: continue
            floor = 50100.0 if locked else peak - 2000
            dp, br = play(trs, fq, bal, floor)
            if br: break
            bal += dp; peak = max(peak, bal); cyc = bal - cyc0; cbest = max(cbest, dp)
            if product == 'FLEX':
                locked = locked or bal - 50000 > 2100; wins += dp >= 150
                if wins >= 5 and cyc > 0:
                    amt = min(2000, 0.5 * (bal - 50000))
                    if amt >= 500: bal -= amt; ev.append((i - i0, amt * 0.9)); wins = 0; cyc0 = bal; cbest = 0.0; locked = True
            elif product == 'PRO':
                locked = locked or bal >= 52100
                if bal >= 52100 and cyc >= 500 and cbest <= 0.4 * cyc:
                    amt = min(2000 if npay == 0 else 2500, bal - 52100)
                    if amt >= 500: bal -= amt; ev.append((i - i0, amt * 0.9)); npay += 1; cyc0 = bal; cbest = 0.0
            else:   # DIRECT
                goal = 3000 if npay == 0 else 2500
                if bal - 50000 > 2100: locked = True
                if cyc >= goal and cbest <= 0.2 * cyc:
                    amt = min(2000, 0.5 * (bal - 50000))
                    if amt >= 500: bal -= amt; ev.append((i - i0, amt * 0.9)); npay += 1; cyc0 = bal; cbest = 0.0
        # a blown funded account: next attempt (DIRECT buys again; eval products re-take the evaluation)
    return ev

def phidias(i0, q, H=252):
    i = i0; end = min(i0 + H, len(SES)); ev = []
    for _a in range(4):
        if i >= end: break
        ev.append((i - i0, -55.0)); bal = 25000.0; ok = False
        while i < end:
            trs = trades(FB['E'], SES[i]); i += 1
            if not trs: continue
            dp, br = play(trs, q, bal, 24500.0, dll=10 ** 9)
            if br: break
            bal += dp
            if bal - 25000 >= 1500: ok = True; break
        if ok: ev.append((i - i0, -83.0)); ev.append((min(i - i0 + 1, H), 800.0)); break
    return ev
def flex25(i0, eq, fq, H=252):
    i = i0; end = min(i0 + H, len(SES)); ev = []
    for _a in range(4):
        if i >= end: break
        ev.append((i - i0, -32.0)); bal = peak = 25000.0; best = 0.0; days = 0; ok = False
        while i < end:
            trs = trades(FB['E'], SES[i]); i += 1
            if not trs: continue
            dp, br = play(trs, eq, bal, peak - 1000, dll=10 ** 9)
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - 25000
            if prof >= 1250 and days >= 2 and best <= 0.5 * prof: ok = True; break
        if not ok: continue
        bal = peak = 25000.0; locked = False; wins = 0; cyc0 = bal
        while i < end:
            trs = trades(FB['G'], SES[i]); i += 1
            if not trs: continue
            dp, br = play(trs, fq, bal, 25100.0 if locked else peak - 1000, dll=10 ** 9)
            if br: break
            bal += dp; peak = max(peak, bal); locked = locked or bal - 25000 > 1100; wins += dp >= 100
            if wins >= 5 and bal - cyc0 > 0:
                amt = min(1000, 0.5 * (bal - 25000))
                if amt >= 500: bal -= amt; ev.append((i - i0, amt * 0.9)); wins = 0; cyc0 = bal; locked = True
    return ev
def summary(name, evs):
    first = [min([t for t, a in e if a > 0], default=None) for e in evs]; n = len(first)
    q = lambda m: 100 * sum(1 for f in first if f is not None and f <= 21 * m) / n
    paid = st.mean(sum(a for _, a in e if a > 0) for e in evs); fees = st.mean(-sum(a for _, a in e if a < 0) for e in evs)
    return f'{q(1):3.0f}/{q(2):3.0f}/{q(3):3.0f}/{q(6):3.0f} never {100*sum(f is None for f in first)/n:3.0f} paid ${paid:5.0f} fees ${fees:4.0f}'
SINGLE = [('plan: Flex 50K, funded gap retest 2', lambda i, H: run('FLEX', i, 3, 2, 'G', H)),
          ('Phidias 25K pass bonus, 1 MNQ', lambda i, H: phidias(i, 1, H)), ('Phidias 25K, 2 MNQ', lambda i, H: phidias(i, 2, H)),
          ('Phidias 25K, 3 MNQ', lambda i, H: phidias(i, 3, H)),
          ('Flex 50K funded high-win pair 2', lambda i, H: run('FLEX', i, 3, 2, 'HW', H)), ('Flex 50K funded high-win pair 3', lambda i, H: run('FLEX', i, 3, 3, 'HW', H)),
          ('Flex 50K funded 10:00 wide 2', lambda i, H: run('FLEX', i, 3, 2, 'W', H)), ('Flex 50K funded 10:00 wide 3', lambda i, H: run('FLEX', i, 3, 3, 'W', H)),
          ('Flex 25K eval 2 / funded 1', lambda i, H: flex25(i, 2, 1, H)), ('Flex 25K eval 2 / funded 2', lambda i, H: flex25(i, 2, 2, H))]
def port(i, H, mix):
    ev = []
    for k, f in enumerate(mix):
        ev += [(t + 5 * k, a) for t, a in f(i + 5 * k, H - 5 * k)]
    return ev
MIXES = [('5 × Flex plan', [lambda i, H: run('FLEX', i, 3, 2, 'G', H)] * 5),
         ('3 Flex + 1 PRO 5/4 + 1 Phidias 2', [lambda i, H: run('FLEX', i, 3, 2, 'G', H)] * 3 + [lambda i, H: run('PRO', i, 5, 4, 'G', H), lambda i, H: phidias(i, 2, H)]),
         ('3 Flex + 2 Phidias 2', [lambda i, H: run('FLEX', i, 3, 2, 'G', H)] * 3 + [lambda i, H: phidias(i, 2, H)] * 2)]
print('first cash ≤1 / ≤2 / ≤3 / ≤6 months % | never % | money paid (cash, 12 mo) | fees')
for keep in (0.5, 0.0):
    shrink(keep); print(f'== edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
    for g, lo, hi, H in (('2019-24', 20190101, 20241231, 252), ('2025-26', 20250101, 20251031, 126)):
        starts = [i for i in range(0, len(SES), 5) if lo <= SES[i] <= hi]
        print(f' {g}')
        for nm, f in SINGLE: print(f'   {nm:38} ' + summary(nm, [f(i, H) for i in starts]), flush=True)
        st2 = [i for i in starts if i + 25 + H <= len(SES)]
        for nm, mix in MIXES: print(f'   MIX {nm:34} ' + summary(nm, [port(i, H, mix) for i in st2]), flush=True)
