#!/usr/bin/env python3
"""chain_fullport.py — 2026-11-01 (founder: "4 accounts used after each one blows up. we use all highest WR strategies with full port").
Sequential chain: buy one account, trade it at FULL PORT; when it fails (eval or funded breach) buy the next, up to N accounts; stop after
the first chain that pays or when all N are gone. Strategies = the highest-WR passing shapes (edge_lab hw_*): 10:00 momentum 0.5R (2× stop),
10:00 gap 1R, gap retest 0.5R, ORB15 gap 0.75R (2× stop); 'book' = all four on one account (day P&L summed, worst-point = sum of MAEs).
Plans: Tradeify Select Daily 25K and Lucid Pro 50K (rules as in daily25_sim.py / lucid_gor_sim.py). Fee $100 (25K) / $100 (50K).
usage: chain_fullport.py SCRATCH SESSIONS.txt"""
import csv, sys, collections, statistics as st
S, sesf = sys.argv[1], sys.argv[2]
SES = [int(x) for x in open(sesf) if 20110101 <= int(x) <= 20260305]
def load(path):
    T = collections.defaultdict(list)
    for r in csv.DictReader(open(path)): T[int(r['date'])].append((int(r['entry_epoch']), float(r['net_pts']), min(0.0, float(r['mae'])), float(r['stop_pts']), int(r['exit_epoch'])))
    return T
HW = {'mom1': f'{S}/hw/out/reports/hw_pdm_mom_rr1_s1_full.wf_trades.csv', 'gor2': f'{S}/rank/out/reports/gap_retest.wf_trades.csv', 'mom05': f'{S}/hw/out/reports/hw_pdm_mom_rr05_s2_full.wf_trades.csv', 'gap1': f'{S}/hw/out/reports/hw_pdm_gap_rr1_s1_full.wf_trades.csv',
      'gor05': f'{S}/hw/out/reports/hw_gap_or_retest_rr05_s1_full.wf_trades.csv', 'orb075': f'{S}/hw/out/reports/hw_orbx15_gap_rr075_s2_full.wf_trades.csv'}
L = {k: load(v) for k, v in HW.items()}
PLANS = {'daily25k': dict(start=25000, target=1500, dd=1000, dll=500, cons=0.40, min_days=3, buffer=1100, pay_mult=2, cap=600, min_pay=250, lock=None),
         'lucid50k': dict(start=50000, target=3000, dd=2000, dll=1200, cons=0.0, min_days=1, buffer=2100, pay_mult=0, cap=2000, min_pay=500, lock=50100)}
LOCK = 'none'   # day rule, trades in time order: none · win1 (stop after the first winner) · loss1 (stop after the first loser)
                # · pl (stop once the day is ≥ +PL or ≤ −PL dollars) — founder 2026-11-01: "test profit locks on the day if needed or losses"
PL = 500.0
def day(d, names, q):
    trs = sorted((t for n in names for t in L[n].get(d, [])), key=lambda t: t[0])
    pnl = dip = 0.0; stop_from = None   # HONEST lock: a rule can only act once the deciding trade has EXITED; trades already entered run
    for te, net, mae, sp, tx in trs:
        if stop_from is not None and te >= stop_from: continue
        if LOCK == 'pl' and (pnl >= PL or pnl <= -PL): continue
        pnl += net * 2 * q; dip += mae * 2 * q
        if (LOCK == 'win1' and net > 0) or (LOCK == 'loss1' and net < 0): stop_from = tx if stop_from is None else min(stop_from, tx)
    return pnl, dip
def account(P, i0, names, qe, qf, horizon=250):
    """→ (outcome, sessions used, first payout session offset or None, paid $)."""
    bal = peak = P['start']; i = i0; best = 0.0; days = 0
    while i < len(SES) and i - i0 < horizon:
        pnl, dip = day(SES[i], names, qe)
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('fail', i - i0 + 1, None, 0.0)
        bal += pnl; best = max(best, pnl); peak = max(peak, bal); days += pnl != 0; i += 1
        if bal - P['start'] >= P['target'] and (P['cons'] == 0 or best <= P['cons'] * (bal - P['start'])) and days >= P['min_days']: break
    else: return ('open', i - i0, None, 0.0)
    if bal - P['start'] < P['target']: return ('open', i - i0, None, 0.0)
    bal = peak = P['start']; cyc = 0.0; paid = 0.0; first = None; j = i; locked = False; best = 0.0
    while j < len(SES) and j - i < horizon:
        pnl, dip = day(SES[j], names, qf)
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        floor = P['lock'] if (P['lock'] and locked) else peak - P['dd']
        if bal + dip <= floor: return ('blown', j - i0 + 1, first, paid)
        bal += pnl; cyc += pnl; peak = max(peak, bal); best = max(best, pnl); j += 1
        if P['lock'] and bal >= P['start'] + P['buffer']: locked = True
        if P['pay_mult']:                                    # Tradeify Daily: any day above the buffer, 2× cycle profit, capped
            if bal >= P['start'] + P['buffer'] and cyc > 0:
                amt = min(P['cap'], P['pay_mult'] * cyc, bal - (P['start'] + P['buffer']))
                if amt >= P['min_pay']: paid += amt; bal -= amt; cyc = 0.0; first = first or (j - i0)
        else:                                                # Lucid: balance ≥ start + buffer + 500, best day ≤ 40 % of profit
            if bal >= P['start'] + P['buffer'] + 500 and best <= 0.4 * (bal - P['start']):
                amt = min(bal - (P['start'] + P['buffer']), P['cap']) * 0.9
                if amt >= P['min_pay'] * 0.9: paid += amt; bal -= amt / 0.9; best = 0.0; first = first or (j - i0)
    return ('funded_open', j - i0, first, paid)
def chain(P, i0, names, qe, qf, N, fee):
    k = i0; used = 0; paid = 0.0; first = None
    while used < N and k < len(SES) - 5:
        used += 1; o, n, f, p = account(P, k, names, qe, qf)
        paid += p
        if f is not None: first = first or (k - i0 + f)
        if o in ('fail', 'blown') and paid == 0: k += n; continue
        break
    return used, paid, first, paid - used * fee
import os
LOCKS = os.environ.get('LOCKS', 'none').split(',')
for plan in (os.environ.get('PLANS', 'daily25k,lucid50k').split(',')):
  P = PLANS[plan]
  for LOCK in LOCKS:
    globals()['LOCK'] = LOCK
    print(f"\n==== {plan.upper()} — lock {LOCK} — chain of up to 4 accounts, re-buy after each blow-up, fee $100")
    print(f"{'book / size (eval→funded MNQ)':44} {'starts':>6} {'P(any payout)':>13} {'by 3mo':>6} {'by 6mo':>6} {'accts used':>10} {'paid/chain':>10} {'net>0':>6} {'mean net':>9} {'1st payout med day':>18}")
    HW4 = ['mom05', 'gap1', 'gor05', 'orb075']
    if os.environ.get('BOOKSET') == '25k':
        BOOKS = [('10:00 mom 1R — 4→2', ['mom1'], 4, 2), ('10:00 mom 1R — 4→1', ['mom1'], 4, 1), ('10:00 mom 1R — 3→2', ['mom1'], 3, 2), ('10:00 mom 1R — 3→1', ['mom1'], 3, 1), ('10:00 mom 1R — 2→2', ['mom1'], 2, 2),
                 ('10:00 mom 0.5R (wide stop) — 2→2', ['mom05'], 2, 2), ('10:00 mom 0.5R — 2→1', ['mom05'], 2, 1),
                 ('mom 1R + gap retest 2R — 2→1', ['mom1', 'gor2'], 2, 1), ('mom 1R + gap retest 2R — 3→1', ['mom1', 'gor2'], 3, 1), ('gap retest 2R — 2→1', ['gor2'], 2, 1), ('gap retest 2R — 1→1', ['gor2'], 1, 1)]
    elif LOCK == 'none':
        BOOKS = [('10:00 mom 0.5R — full port 5→5', ['mom05'], 5, 5), ('10:00 mom 0.5R — 5→2', ['mom05'], 5, 2), ('10:00 mom 0.5R — 4→2', ['mom05'], 4, 2),
                 ('all 4 high-WR on one acct — 5→5', HW4, 5, 5), ('all 4 high-WR — 3→1', HW4, 3, 1), ('all 4 high-WR — 2→1', HW4, 2, 1), ('gap retest 0.5R — 5→5', ['gor05'], 5, 5)]
    else:
        BOOKS = [('all 4 high-WR — 5→5', HW4, 5, 5), ('all 4 high-WR — 3→1', HW4, 3, 1), ('all 4 high-WR — 2→1', HW4, 2, 1)]
    for lab, names, qe, qf in BOOKS:
        for per, lo, hi in (('all', 20110101, 20261231), ('25-26', 20250101, 20261231)):
            R = [chain(P, k, names, qe, qf, 4, 100) for k in range(20, len(SES) - 60, 5) if lo <= SES[k] <= hi]
            if not R: continue
            fs = sorted(r[2] for r in R if r[2] is not None)
            print(f"{lab + ' [' + per + ']':44} {len(R):6} {100*sum(r[2] is not None for r in R)/len(R):12.0f}% {100*sum(1 for f in fs if f<=63)/len(R):5.0f}% {100*sum(1 for f in fs if f<=126)/len(R):5.0f}% "
                  f"{st.mean(r[0] for r in R):10.2f} {st.mean(r[1] for r in R):10.0f} {100*sum(r[3]>0 for r in R)/len(R):5.0f}% {st.mean(r[3] for r in R):+9.0f} {fs[len(fs)//2] if fs else 'n/a':>18}")
