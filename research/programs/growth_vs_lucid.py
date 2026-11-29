#!/usr/bin/env python3
"""growth_vs_lucid.py — research/preregistered/2026-11-29_growth_vs_lucid.md. Read-only research.
The plan (evaluation NY flags at 2 NQ, funded plan book) on Tradeify Growth 50K vs Lucid Pro 50K. → out/growth_vs_lucid.txt"""
import os, datetime as dt, statistics as S, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); PO = f'{PR}/out'; OUT = f'{PO}/growth_vs_lucid.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
L = []
def say(s=''): print(s, flush=True); L.append(s)
src = open(f'{PR}/pass_big_fund_small.py').read().split('BOOKS = {')[0]
ns = {'__file__': f'{PR}/pass_big_fund_small.py'}
exec(compile(src, 'pass_big_fund_small.py[account code]', 'exec'), ns)
ns['OTH']['gap'] = ns['wf'](f'{C}/out_filled/reports/gap_or_retest__full.wf_trades.csv')
F, OTH, flag_pts, oth_pts, D = ns['F'], ns['OTH'], ns['flag_pts'], ns['oth_pts'], ns['D']
def book_days(sz, slip):
    tot = pd.Series(dtype=float)
    if 'flags' in sz: tot = tot.add((flag_pts(slip) * 2 * sz['flags']).groupby(F.date.astype(int)).sum(), fill_value=0)
    for k in OTH:
        if k in sz: tot = tot.add((oth_pts(k, slip) * 2 * sz[k]).groupby(OTH[k].date).sum(), fill_value=0)
    return {int(d): float(u) for d, u in tot.items()}
SESS = sorted(set(F.date.astype(int)) | set().union(*[set(o.date) for o in OTH.values()]))
SESS = [d for d in SESS if 20200101 <= d <= 20261105]; ns['SESS'] = SESS; ns['IDX'] = IDX = {d: i for i, d in enumerate(SESS)}
lucid, flag_days = ns['pipeline'], ns['flag_days']
PLAN = {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1, 'gap': 1}

def growth(start, ev_trades, ev_usd, fund, fee, cap, budget=300.0, ROOM=2000.0, LOCK=100.0, TARGET=3000.0, DLL=1250.0):
    """Tradeify Growth 50K. Returns (paid, months, fees, evals, payout$) like the Lucid pipeline."""
    i = IDX[start]; end = D(start) + dt.timedelta(days=365); spent = 0.0; evals = 0; stage = None; bal = floor = 0.0; cyc = []
    while i < len(SESS) and D(SESS[i]) <= end:
        d = SESS[i]; i += 1
        if stage is None:
            if spent + fee > budget + 1e-9: return False, None, spent, evals, 0.0
            spent += fee; evals += 1; stage = 'eval'; bal = 0.0; floor = -ROOM
        if stage == 'eval':
            day = 0.0; passed = False
            for p in ev_trades.get(d, ()):
                day += p * ev_usd
                if day <= -DLL: day = -DLL; break
                if bal + day >= TARGET: passed = True; break
            bal += day
            if passed: stage = 'fund'; bal = 0.0; floor = -ROOM; cyc = []; continue
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - ROOM, LOCK))
        else:
            u = max(fund.get(d, 0.0), -DLL); bal += u; cyc.append(u)
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - ROOM, LOCK)); prof = sum(cyc)
            if bal >= 3000.0 and sum(1 for x in cyc if x >= 150.0) >= 5 and prof > 0 and max(cyc) <= 0.35 * prof:
                return True, (D(d) - D(start)).days / 30.4, spent, evals, min(cap, bal)
    return False, None, spent, evals, 0.0

MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
fund = book_days(PLAN, 1); ev = flag_days(1)
def summ(rr):
    n = len(rr); net = [0.9 * x[4] - x[2] if x[0] else -x[2] for x in rr]; mo = [x[1] for x in rr if x[0]]
    return dict(p6=sum(1 for x in rr if x[0] and x[1] <= 6) / n, p12=sum(1 for x in rr if x[0]) / n, net=sum(net) / n, med=S.median(mo) if mo else float('nan'),
                ev=sum(x[3] for x in rr) / n, pay=S.mean([x[4] for x in rr if x[0]]) if mo else 0.0)
def run(firm, starts, fee, cap=1500.0):
    return summ([lucid(s, ev, 40.0, None, fund, fee) if firm == 'L' else growth(s, ev, 40.0, fund, fee, cap) for s in starts])
def row(lab, x): return (f'  {lab:<40} paid ≤6 mo {100*x["p6"]:3.0f}% · ≤12 mo {100*x["p12"]:3.0f}% · median months {x["med"]:4.1f} · evaluations {x["ev"]:.2f} · '
                         f'mean payout ${x["pay"]:,.0f} · mean net cash ${x["net"]:+6.0f}')
say('TRADEIFY GROWTH 50K vs LUCID PRO 50K — the plan (evaluation NY flags at 2 NQ, funded plan book), $300 budget, first payout, S1')
say(f'starts: main {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}; era1 {len(ERA1)}, era2 {len(ERA2)}) · no wide-stop skip, no pass exit on either side'); R = {}
for fee in (50.0, 100.0, 126.0, 145.0):
    say(); say(f'fee ${fee:g} ({int(300 // fee)} attempt(s) on $300)')
    R[('L', fee)] = run('L', MAIN, fee); R[('G', fee)] = run('G', MAIN, fee)
    say(row('Lucid Pro 50K', R[('L', fee)])); say(row('Growth 50K (first payout cap $1,500)', R[('G', fee)])); say(row('Growth 50K (cap $2,000)', run('G', MAIN, fee, 2000.0)))
say(); say('by era at $100:')
for lab, st in (('starts → 2023', ERA1), ('starts 2024-25', ERA2)):
    say(row(f'Lucid · {lab}', run('L', st, 100.0))); say(row(f'Growth · {lab}', run('G', st, 100.0)))
a, b = R[('L', 100.0)], R[('G', 100.0)]; ok = b['p12'] >= a['p12'] - 0.05 and b['net'] >= 0.8 * a['net']
say(); say(f"VERDICT at $100: Growth paid ≤12 mo {100*b['p12']:.0f}% vs Lucid {100*a['p12']:.0f}% · mean net ${b['net']:+.0f} vs ${a['net']:+.0f} → "
           f"{'PASS — Growth is as good as Lucid for this plan' if ok else 'FAIL — Lucid stays the plan'}")
open(OUT, 'w').write('\n'.join(L) + '\n')
