#!/usr/bin/env python3
"""tier_payout.py — 2026-11-01 (founder: "sure do that"): the whole prop-legal book (book_payout_25k.py legs) through every Tradeify
Select Daily tier whose rules are in src/paper/payout_sim.hpp (help.tradeify.co, read 2026-10-20): 25K / 50K / 100K / 150K, at
1-6 MNQ per leg (the pair at 2×). Eval pass and first payout timing, every 5th start, 12-month horizon. Read-only.
usage: tier_payout.py SCRATCH_FULL_REPORTS_DIR"""
import sys, statistics as st
src = open('/home/theone/Desktop/rithmic_engine/research/programs/book_payout_25k.py').read().split("def day_pnl(d, book):")[0]
exec(src)
TIERS = {   # start, target, EOD trail, DLL, consistency, min days | funded buffer, payout = 2 × cycle capped, min $250
    'Select Daily 25K':  dict(start=25000,  target=1500, dd=1000, dll=500,  cons=0.40, min_days=3, buffer=1100, pay_mult=2, cap=600,  min_pay=250, fee=100),
    'Select Daily 50K':  dict(start=50000,  target=3000, dd=2000, dll=1000, cons=0.40, min_days=3, buffer=2100, pay_mult=2, cap=1250, min_pay=250, fee=170),
    'Select Daily 100K': dict(start=100000, target=6000, dd=2500, dll=1250, cons=0.40, min_days=3, buffer=2600, pay_mult=2, cap=1750, min_pay=250, fee=300),
    'Select Daily 150K': dict(start=150000, target=9000, dd=3500, dll=1750, cons=0.40, min_days=3, buffer=3600, pay_mult=2, cap=2500, min_pay=250, fee=400),
}
def day_pnl(d, book):
    pnl = dip = 0.0
    for L, q in book:
        for net, mae in L.get(d, []): pnl += net * PV * q; dip += mae * PV * q
    return pnl, dip
def account(i0, book, P, H=252):
    bal = peak = P['start']; best = 0.0; days = 0; i = i0
    while i < len(SES) and i - i0 < H:
        pnl, dip = day_pnl(SES[i], book)
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('fail', i - i0, None)
        bal += pnl; best = max(best, pnl); peak = max(peak, bal); days += pnl != 0; i += 1
        if bal - P['start'] >= P['target'] and best <= P['cons'] * (bal - P['start']) and days >= P['min_days']: break
    else: return ('open', i - i0, None)
    if bal - P['start'] < P['target']: return ('open', i - i0, None)
    passed = i - i0; bal = peak = P['start']; cyc = 0.0; j = i
    while j < len(SES) and j - i0 < H:
        pnl, dip = day_pnl(SES[j], book)
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('blown', j - i0, passed)
        bal += pnl; cyc += pnl; peak = max(peak, bal); j += 1
        if bal >= P['start'] + P['buffer'] and cyc > 0 and min(P['cap'], P['pay_mult'] * cyc, bal - P['start'] - P['buffer']) >= P['min_pay']:
            return ('paid', j - i0, passed, min(P['cap'], P['pay_mult'] * cyc, bal - P['start'] - P['buffer']))
    return ('open', j - i0, passed)
BOOK = lambda k: [(pair, 2 * k), (gor, k), (eu, k), (flag, k), (weak, k)]
for lo, lab in ((20190101, '2019-26'), (20250101, '2025-26')):
    starts = [i for i in range(20, len(SES) - 1, 5) if SES[i] >= lo]
    print(f'\n== starts {lab} ({len(starts)}), whole book, k MNQ per leg (pair 2k), 12-month horizon; % of starts')
    print(f"{'tier':18} {'k':>2} | {'pass≤2mo':>8} {'pass≤6mo':>8} | {'paid≤2mo':>8} {'≤3mo':>5} {'≤6mo':>5} {'≤12mo':>6} | {'evalfail':>8} {'blown':>6} | {'median paid':>11} {'1st payout $':>12} {'$/start':>8}")
    for name, P in TIERS.items():
        for k in (1, 2, 3, 4, 6):
            if P['start'] == 25000 and k > 2 or P['start'] == 50000 and k > 4: continue
            Rs = [account(i, BOOK(k), P) for i in starts]; n = len(Rs)
            paid = [r for r in Rs if r[0] == 'paid']; passed = [r[2] for r in Rs if r[2] is not None]
            w = lambda D: 100 * sum(1 for r in paid if r[1] <= D) / n; pw = lambda D: 100 * sum(1 for p in passed if p <= D) / n
            ev = sum(r[3] for r in paid) / n - P['fee']
            print(f"{name:18} {k:2} | {pw(42):8.0f} {pw(126):8.0f} | {w(42):8.0f} {w(63):5.0f} {w(126):5.0f} {w(252):6.0f} | {100*sum(r[0]=='fail' for r in Rs)/n:8.0f} {100*sum(r[0]=='blown' for r in Rs)/n:6.0f} | {st.median(r[1] for r in paid) if paid else float('nan'):8.0f} ses {st.mean(r[3] for r in paid) if paid else 0:12.0f} {ev:8.0f}")
