#!/usr/bin/env python3
"""flag_sprint.py — research/preregistered/2026-11-05_flag_sprint.md. Read-only.
Gap-side flags (arm D) under 7 exits × 4 fixed sizes on 3 Lucid Flex 50K accounts ($300 budget) on the audited lucid50 model."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
ROOT = FA.ROOT; CAL = FA.CAL; RL = FA.RULES['lucid50']
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
EXITS = {'base': 's_wick_t_1_x_0', 't125': 's_wick_t_1.25_x_0', 'split': 's_wick_t_split_x_0', 'trail': 'trail',
         'r1.5': 'rt1.5', 'r2': 'rt2', 'be': 'be'}
SIZES = (1, 2, 10, 20)   # MNQ; 10 / 20 = 1 / 2 NQ

def load(f):
    out = {}
    for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_exit_series/{f}.csv')):
        d = int(a[0]); s = abs(float(a[4]) - float(a[5]))
        if d in ATR and s > 0:
            k = 307.0 / ATR[d]
            out.setdefault(d, []).append((float(a[9]) * k, s * k, a[11] in ('stop', 'trail')))
    return out
SER = {e: load(f) for e, f in EXITS.items()}

def day_fn(ex, n):
    F, by = {}, {}
    for d, L in SER[ex].items():
        for pts, stop, stopped in L:
            net = (pts - 1.36 - (0.5 if stopped else 0.0)) * 2.0 * n; worst = (-stop - 1.36) * 2.0 * n
            F.setdefault(d, []).append((net, worst)); by.setdefault(d // 10000, []).append(net)
    M = {y: st.mean(v) for y, v in by.items()}
    def f(d, keep):
        L = F.get(d)
        if not L: return None
        run = worst = 0.0
        for net, w in L:
            adj = (1 - keep) * M[d // 10000]; worst = min(worst, run + w - adj); run += net - adj
        return run, min(worst, run)
    return f

def account(i0, end, keep, fn, buys):   # account_per_strategy.account with the purchase cap as a parameter
    i, ev, first = i0, [], None
    for _ in range(buys):
        if i >= end: break
        ev.append((i - i0, -FA.FEE)); bal = peak = FA.SZ; best = 0.0; days = 0; passed = False
        while i < end:
            x = fn(CAL[i], keep); i += 1
            if x is None: continue
            dp, br = FA.day(x, bal, FA.LOCKED if peak > FA.LOCK_AT else peak - FA.MLL, RL['dll'])
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - FA.SZ
            if prof >= FA.TARGET and days >= RL['mind'] and best <= RL['cons'] * prof: passed = True; break
        if not passed: continue
        bal = peak = FA.SZ; locked = False; wins = 0; cyc = bal; npay = 0
        while i < end and npay < RL['maxpay']:
            x = fn(CAL[i], keep); i += 1
            if x is None: continue
            dp, br = FA.day(x, bal, FA.LOCKED if locked else peak - FA.MLL, RL['dll'])
            if br: break
            bal += dp; peak = max(peak, bal); locked = locked or peak > FA.LOCK_AT; wins += dp >= 150
            if wins >= 5 and bal > cyc:
                amt = min(2000.0, 0.5 * (bal - FA.SZ))
                if amt >= 500:
                    bal -= amt; ev.append((i - i0, 0.9 * amt)); npay += 1; wins = 0; cyc = bal; locked = True
                    if first is None: first = i - i0
        if npay >= RL['maxpay']: break
    return ev, first

PLANS = {'3 SAME': (3, 0, 2), '3 STAGGER': (3, 5, 2), '1 x6': (1, 0, 6)}   # accounts, stagger (sessions), purchases each
PER = (('2019-24', 20190101, 20241231, 5), ('2025-26', 20250101, 20251031, 2)); H = 126

def run(fn, plan, keep, lo, hi, step):
    na, stg, buys = PLANS[plan]
    starts = [i for i in range(0, len(CAL), step) if lo <= CAL[i] <= hi and i + H <= len(CAL)]
    res = []
    for i0 in starts:
        out = [account(i0 + stg * k, i0 + H, keep, fn, buys) for k in range(na)]
        firsts = [None if f is None else f + stg * k for k, (_, f) in enumerate(out)]
        res.append((firsts, sum(a for ev, _ in out for _, a in ev)))
    n = len(res)
    le = lambda mo: 100 * sum(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res) / n
    none = 100 * sum(all(f is None for f in fs) for fs, _ in res) / n
    return dict(n=n, le1=le(1), le2=le(2), le3=le(3), none=none, net=st.median(v for _, v in res))

if __name__ == '__main__':
    R = {}
    for ex in EXITS:
        for n in SIZES:
            fn = day_fn(ex, n)
            for plan in PLANS:
                for keep in (1.0, 0.5, 0.0):
                    for g, lo, hi, step in PER: R[(ex, n, plan, keep, g)] = run(fn, plan, keep, lo, hi, step)
    sz = lambda n: f'{n} MNQ' if n < 10 else f'{n // 10} NQ'
    for plan in PLANS:
        print(f'\n######## {plan}  ({PLANS[plan][0]} account(s), ≤ {PLANS[plan][2]} purchases each, stagger {PLANS[plan][1]} sessions)')
        print('exit  size    | period  | edge 100%: ≤1mo ≤3mo none net | edge 50%: ≤1mo ≤2mo ≤3mo none  net | ZERO edge: ≤3mo none  net | pass')
        for ex in EXITS:
            for n in SIZES:
                for g, *_ in PER:
                    f, h, z = R[(ex, n, plan, 1.0, g)], R[(ex, n, plan, 0.5, g)], R[(ex, n, plan, 0.0, g)]
                    ok = h['le3'] >= 50 and h['le3'] - z['le3'] >= 15 and h['net'] > 0
                    print(f'{ex:5} {sz(n):7} | {g} | {f["le1"]:3.0f}% {f["le3"]:3.0f}% {f["none"]:3.0f}% {f["net"]:+6.0f} | '
                          f'{h["le1"]:3.0f}% {h["le2"]:3.0f}% {h["le3"]:3.0f}% {h["none"]:3.0f}% {h["net"]:+6.0f} | '
                          f'{z["le3"]:3.0f}% {z["none"]:3.0f}% {z["net"]:+6.0f} | {"ok" if ok else ""}')
    print('\nVARIANTS PASSING IN BOTH PERIODS (edge 50%):')
    hits = [(ex, n, plan) for ex in EXITS for n in SIZES for plan in PLANS
            if all(R[(ex, n, plan, 0.5, g)]['le3'] >= 50 and R[(ex, n, plan, 0.5, g)]['le3'] - R[(ex, n, plan, 0.0, g)]['le3'] >= 15
                   and R[(ex, n, plan, 0.5, g)]['net'] > 0 for g, *_ in PER)]
    print('  ' + ('\n  '.join(f'{ex} {sz(n)} {plan}' for ex, n, plan in hits) if hits else 'none'))
