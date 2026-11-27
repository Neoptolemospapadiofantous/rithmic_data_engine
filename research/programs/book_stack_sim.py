#!/usr/bin/env python3
"""book_stack_sim.py — 2026-11-01 (founder: "TEST ALL" — win rate, payout time and risk with every adopted lever stacked).
Levers: (1) gap retest with the take/skip model (set_gap_or_retest__meta.trades.csv take flags, 2015+), (2) conviction + VIX sizing
(skips everywhere; ×2 only where allowed), (3) multi-strategy book on ONE account: 10:00 pair 1R (momentum side, else gap side) +
gap retest + 5-min flag with VWAP slope, (4) no duplicate bets (ORB15 excluded), (5) chain of ≤ 4 accounts. Plans: Tradeify Select Daily 25K
(skips only, 2 → 1 MNQ) and Lucid Pro 50K (×2 allowed, 3 → 2). Starts every 5 sessions 2015-01 → 2026-03; outcomes per chain.
usage: book_stack_sim.py SCRATCH SESSIONS.txt"""
import csv, sys, os, collections, statistics as st
S, sesf = sys.argv[1], sys.argv[2]
exec(open('research/programs/daily25_sim.py').read().split("P = dict(")[0].split("def load(path):")[0])   # SES, score(), vix_chg()
SES = [int(x) for x in open(sesf) if 20150101 <= int(x) <= 20260305]
take = {int(r['date']) for r in csv.DictReader(open('data/edge_lab/reports/set_gap_or_retest__meta.trades.csv')) if r['take'] == '1'}
def load(path, meta=False, sizing=True):
    T = collections.defaultdict(list)
    for r in csv.DictReader(open(path)):
        d = int(r['date'])
        if d < 20150101 or (meta and d not in take): continue
        s = int(r['dir']); sc = score(d, s); vc = vix_chg(d)
        skip = sc <= 1 or vc >= 0.03; up = (sc == 4) + (vc <= -0.03)
        T[d].append(dict(te=int(r['entry_epoch']), tx=int(r['exit_epoch']), net=float(r['net_pts']), mae=min(0.0, float(r['mae'])), sp=float(r['stop_pts']),
                         skip=skip if sizing else False, mult=(2 if up else 1) if sizing else 1))
    return T
R = f'{S}/rank/out/reports'; H = f'{S}/hw/out/reports'
LEGS = {'gor': load(f'{R}/gap_retest.wf_trades.csv'), 'gor_meta': load(f'{R}/gap_retest.wf_trades.csv', meta=True),
        'gor_plain': load(f'{R}/gap_retest.wf_trades.csv', sizing=False),
        'mom1': load(f'{H}/hw_pdm_mom_rr1_s1_full.wf_trades.csv'), 'gap1': load(f'{H}/hw_pdm_gap_rr1_s1_full.wf_trades.csv'),
        'flag': load(f'{S}/flagr/out/reports/fr_vwd_full.wf_trades.csv')}
def pair(d):   # the 10:00 pair: momentum side if it fired, else the gap side
    return LEGS['mom1'].get(d) or LEGS['gap1'].get(d, [])
PLANS = {'daily25k': dict(start=25000, target=1500, dd=1000, dll=500, cons=0.40, min_days=3, buffer=1100, pay_mult=2, cap=600, min_pay=250, lock=None),
         'lucid50k': dict(start=50000, target=3000, dd=2000, dll=1200, cons=0.0, min_days=1, buffer=2100, pay_mult=0, cap=2000, min_pay=500, lock=50100)}
def day_trades(d, book):
    out = []
    for leg in book:
        out += pair(d) if leg == 'pair' else LEGS[leg].get(d, [])
    return sorted(out, key=lambda t: t['te'])
def day_pnl(d, book, q, allow_mult):
    pnl = dip = 0.0; wins = losses = 0
    for t in day_trades(d, book):
        if t['skip']: continue
        qq = q * (t['mult'] if allow_mult else 1)
        pnl += t['net'] * 2 * qq; dip += t['mae'] * 2 * qq; wins += t['net'] > 0; losses += t['net'] <= 0
    return pnl, dip, wins, losses
def account(P, i0, book, qe, qf, allow_mult):
    bal = peak = P['start']; i = i0; best = 0.0; days = 0; W = Lz = 0
    while i < len(SES) and i - i0 < 250:
        pnl, dip, w, l = day_pnl(SES[i], book, qe, allow_mult); W += w; Lz += l
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('fail', i - i0 + 1, None, 0.0, W, Lz)
        bal += pnl; best = max(best, pnl); peak = max(peak, bal); days += pnl != 0; i += 1
        if bal - P['start'] >= P['target'] and (P['cons'] == 0 or best <= P['cons'] * (bal - P['start'])) and days >= P['min_days']: break
    else: return ('open', i - i0, None, 0.0, W, Lz)
    if bal - P['start'] < P['target']: return ('open', i - i0, None, 0.0, W, Lz)
    bal = peak = P['start']; cyc = paid = 0.0; first = None; j = i; locked = False; best = 0.0
    while j < len(SES) and j - i < 250:
        pnl, dip, w, l = day_pnl(SES[j], book, qf, allow_mult); W += w; Lz += l
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        floor = P['lock'] if (P['lock'] and locked) else peak - P['dd']
        if bal + dip <= floor: return ('blown', j - i0 + 1, first, paid, W, Lz)
        bal += pnl; cyc += pnl; peak = max(peak, bal); best = max(best, pnl); j += 1
        if P['lock'] and bal >= P['start'] + P['buffer']: locked = True
        if P['pay_mult']:
            if bal >= P['start'] + P['buffer'] and cyc > 0:
                amt = min(P['cap'], P['pay_mult'] * cyc, bal - (P['start'] + P['buffer']))
                if amt >= P['min_pay']: paid += amt; bal -= amt; cyc = 0.0; first = first or (j - i0)
        elif bal >= P['start'] + P['buffer'] + 500 and best <= 0.4 * (bal - P['start']):
            amt = min(bal - (P['start'] + P['buffer']), P['cap']) * 0.9
            if amt >= P['min_pay'] * 0.9: paid += amt; bal -= amt / 0.9; best = 0.0; first = first or (j - i0)
    return ('funded_open', j - i0, first, paid, W, Lz)
def chain(P, i0, book, qe, qf, allow_mult, N=4, fee=100):
    k = i0; used = 0; paid = 0.0; first = None; W = Lz = 0
    while used < N and k < len(SES) - 5:
        used += 1; o, n, f, p, w, l = account(P, k, book, qe, qf, allow_mult); paid += p; W += w; Lz += l
        if f is not None: first = first or (k - i0 + f)
        if o in ('fail', 'blown') and paid == 0: k += n; continue
        break
    return used, paid, first, paid - used * fee, W, Lz
def report(lab, plan, book, qe, qf, allow_mult):
    P = PLANS[plan]
    for per, lo, hi in (('2015-26', 20150101, 20261231), ('2025-26', 20250101, 20261231)):
        Rr = [chain(P, k, book, qe, qf, allow_mult) for k in range(20, len(SES) - 60, 5) if lo <= SES[k] <= hi]
        fs = sorted(r[2] for r in Rr if r[2] is not None); n = len(Rr); W = sum(r[4] for r in Rr); Lz = sum(r[5] for r in Rr)
        by = lambda d: 100 * sum(1 for f in fs if f <= d) / n
        print(f"{lab:46} {per:8} win {100*W/max(1,W+Lz):3.0f}% | paid by 3mo {by(63):3.0f}%  6mo {by(126):3.0f}%  12mo {by(252):3.0f}%  ever {100*len(fs)/n:3.0f}% | "
              f"accts {st.mean(r[0] for r in Rr):.2f}  net/chain {st.mean(r[3] for r in Rr):+6.0f}  P(net>0) {100*sum(r[3]>0 for r in Rr)/n:3.0f}% | 1st pay med {fs[len(fs)//2] if fs else 'n/a':>4}")
print("Chain of ≤ 4 accounts, fee $100; sessions from the first purchase (21 ≈ 1 month). Trades 2015+ (the take/skip model starts 2015).\n")
print("=== DAILY 25K (skips on, no size multipliers)")
report('A  gap retest alone, flat 1→1 (today\'s baseline)', 'daily25k', ['gor_plain'], 1, 1, False)
report('B  + skips (score≤1, VIX rise)', 'daily25k', ['gor'], 1, 1, False)
report('C  + take/skip model', 'daily25k', ['gor_meta'], 1, 1, False)
report('D  book: 10:00 pair + gap retest(meta), 2→1', 'daily25k', ['pair', 'gor_meta'], 2, 1, False)
report('E  book + 5m flag+slope, 2→1', 'daily25k', ['pair', 'gor_meta', 'flag'], 2, 1, False)
report('F  E at 3→1', 'daily25k', ['pair', 'gor_meta', 'flag'], 3, 1, False)
print("\n=== LUCID 50K (skips on, ×2 multipliers allowed)")
report('A  gap retest alone, flat 2→2', 'lucid50k', ['gor_plain'], 2, 2, False)
report('C  gap retest take/skip + sizing, 2→2', 'lucid50k', ['gor_meta'], 2, 2, True)
report('D  book pair + gap(meta), 3→2 + sizing', 'lucid50k', ['pair', 'gor_meta'], 3, 2, True)
report('E  book + flag, 3→2 + sizing', 'lucid50k', ['pair', 'gor_meta', 'flag'], 3, 2, True)
report('E\' book + flag, 3→2 NO multipliers', 'lucid50k', ['pair', 'gor_meta', 'flag'], 3, 2, False)
report('G  book + flag, 5→3 + sizing', 'lucid50k', ['pair', 'gor_meta', 'flag'], 5, 3, True)
