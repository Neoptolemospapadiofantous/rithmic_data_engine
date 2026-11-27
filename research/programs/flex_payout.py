#!/usr/bin/env python3
"""flex_payout.py — 2026-11-01 (founder: "WE WANNA GET PAID WITHIN 2 MONTHS"). The products whose funded rules have NO dollar buffer
before the first payout — Tradeify Select Flex 25K/50K and Lucid Flex 50K (rules as coded in src/paper/payout_sim.hpp from the firms'
help centres): after the evaluation, 5 winning days (≥ $100 / $150) and a positive balance let you withdraw 50 % of the profit (min $250
Tradeify / $500 Lucid, caps $1,250 / $2,500 / $2,000). Whole prop-legal book, k MNQ per leg (pair 2k). Also the personal-account view:
the distribution of any 2-month window's P&L. usage: flex_payout.py SCRATCH_FULL_REPORTS_DIR"""
import sys, statistics as st
src = open('/home/theone/Desktop/rithmic_engine/research/programs/book_payout_25k.py').read().split("def day_pnl(d, book):")[0]
exec(src)
PLANS = {
    'Select Flex 25K': dict(start=25000, target=1500, dd=1000, dll=0,    cons=0.40, min_days=3, win_day=100, win_days=5, share=0.5, cap=1250, min_pay=250, fee=100),
    'Select Flex 50K': dict(start=50000, target=3000, dd=2000, dll=0,    cons=0.40, min_days=3, win_day=150, win_days=5, share=0.5, cap=2500, min_pay=250, fee=170),
    'Lucid Flex 50K':  dict(start=50000, target=3000, dd=2000, dll=0,    cons=0.50, min_days=2, win_day=150, win_days=5, share=0.5, cap=2000, min_pay=500, fee=100),
    'Lucid Pro 50K (buffer $2,100, for comparison)': dict(start=50000, target=3000, dd=2000, dll=1200, cons=0.0, min_days=1, win_day=0, win_days=0, share=1.0, cap=2000, min_pay=500, fee=100, buffer=2100),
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
        if P['dll'] and dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('fail', i - i0, None, 0)
        bal += pnl; best = max(best, pnl); peak = max(peak, bal); days += pnl != 0; i += 1
        if bal - P['start'] >= P['target'] and (P['cons'] == 0 or best <= P['cons'] * (bal - P['start'])) and days >= P['min_days']: break
    else: return ('open', i - i0, None, 0)
    if bal - P['start'] < P['target']: return ('open', i - i0, None, 0)
    passed = i - i0; bal = peak = P['start']; wins = 0; j = i
    while j < len(SES) and j - i0 < H:
        pnl, dip = day_pnl(SES[j], book)
        if P['dll'] and dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('blown', j - i0, passed, 0)
        bal += pnl; peak = max(peak, bal); wins += pnl >= P['win_day'] and pnl > 0; j += 1
        prof = bal - P['start']
        if 'buffer' in P:
            if prof >= P['buffer'] + P['min_pay']: return ('paid', j - i0, passed, min(P['cap'], prof - P['buffer']))
        elif wins >= P['win_days'] and prof > 0:
            amt = min(P['cap'], P['share'] * prof)
            if amt >= P['min_pay']: return ('paid', j - i0, passed, amt)
    return ('open', j - i0, passed, 0)
BOOK = lambda k: [(pair, 2 * k), (gor, k), (eu, k), (flag, k), (weak, k)]
for lo, lab in ((20190101, '2019-26'), (20250101, '2025-26')):
    starts = [i for i in range(20, len(SES) - 1, 5) if SES[i] >= lo]
    print(f'\n== starts {lab} ({len(starts)}), whole book, k MNQ per leg (pair 2k); % of starts')
    print(f"{'plan':46} {'k':>2} | {'pass≤1mo':>8} {'≤2mo':>5} | {'PAID≤1mo':>8} {'≤2mo':>5} {'≤3mo':>5} {'≤6mo':>5} {'≤12mo':>6} | {'evalfail':>8} {'blown':>6} | {'median paid':>11} {'1st $':>6} {'$/start':>8}")
    for name, P in PLANS.items():
        for k in ((1, 2) if P['start'] == 25000 else (1, 2, 3)):
            Rs = [account(i, BOOK(k), P) for i in starts]; n = len(Rs)
            paid = [r for r in Rs if r[0] == 'paid']; passed = [r[2] for r in Rs if r[2] is not None]
            w = lambda D: 100 * sum(1 for r in paid if r[1] <= D) / n; pw = lambda D: 100 * sum(1 for p in passed if p <= D) / n
            print(f"{name:46} {k:2} | {pw(21):8.0f} {pw(42):5.0f} | {w(21):8.0f} {w(42):5.0f} {w(63):5.0f} {w(126):5.0f} {w(252):6.0f} | {100*sum(r[0]=='fail' for r in Rs)/n:8.0f} {100*sum(r[0]=='blown' for r in Rs)/n:6.0f} | {st.median(r[1] for r in paid) if paid else float('nan'):8.0f} ses {st.mean(r[3] for r in paid) if paid else 0:6.0f} {sum(r[3] for r in paid)/n - P['fee']:8.0f}")
# personal account: every 2-month (42-session) window's P&L
print('\n== PERSONAL ACCOUNT (no rules): P&L of every 42-session window, book at k MNQ per leg')
for k in (1, 2):
    S_ = [day_pnl(d, BOOK(k))[0] for d in SES]; idx = [i for i in range(len(SES) - 42) if SES[i] >= 20190101]
    W = [sum(S_[i:i + 42]) for i in idx]; W25 = [sum(S_[i:i + 42]) for i in idx if SES[i] >= 20250101]
    for lab, X in (('2019-26', W), ('2025-26', W25)):
        X = sorted(X); q = lambda p: X[int(p * (len(X) - 1))]
        print(f"  k={k} {lab}: windows {len(X)}, positive {100*sum(x>0 for x in X)/len(X):.0f} %, median ${st.mean(X):+,.0f} mean / ${q(0.5):+,.0f} median, worst 10 % ≤ ${q(0.1):+,.0f}, best 10 % ≥ ${q(0.9):+,.0f}")
