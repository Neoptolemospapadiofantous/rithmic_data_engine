#!/usr/bin/env python3
"""growth_25k_vs_50k.py — research/preregistered/2026-11-29_growth_25k_vs_50k.md. Read-only research.
Tradeify Growth 25K at 1 NQ vs 50K at 2 NQ, same plan. growth_vs_lucid.py's code is executed unchanged up to its start sets."""
import os, datetime as dt, statistics as S
PR = os.path.dirname(os.path.abspath(__file__)); OUT = f'{PR}/out/growth_25k_vs_50k.txt'
src = open(f'{PR}/growth_vs_lucid.py').read().split('MAIN = [d for d in SESS')[0]
ns = {'__file__': f'{PR}/growth_vs_lucid.py'}; exec(compile(src, 'growth_vs_lucid.py[setup]', 'exec'), ns)
SESS, IDX, D, book_days, flag_days = ns['SESS'], ns['IDX'], ns['D'], ns['book_days'], ns['flag_days']
L = []
def say(s=''): print(s, flush=True); L.append(s)
def acct(start, ev, ev_usd, fund, fee, P, budget=300.0):
    i = IDX[start]; end = D(start) + dt.timedelta(days=365); spent = 0.0; evals = 0; stage = None; bal = floor = 0.0; cyc = []; blown = 0
    while i < len(SESS) and D(SESS[i]) <= end:
        d = SESS[i]; i += 1
        if stage is None:
            if spent + fee > budget + 1e-9: return False, None, spent, evals, 0.0, blown
            spent += fee; evals += 1; stage = 'eval'; bal = 0.0; floor = -P['room']
        if stage == 'eval':
            day = 0.0; passed = False
            for p in ev.get(d, ()):
                day += p * ev_usd
                if day <= -P['dll']: day = -P['dll']; break
                if bal + day >= P['target']: passed = True; break
            bal += day
            if passed: stage = 'fund'; bal = 0.0; floor = -P['room']; cyc = []; continue
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - P['room'], 100.0))
        else:
            u = max(fund.get(d, 0.0), -P['dll']); bal += u; cyc.append(u)
            if bal <= floor: stage = None; blown += 1; continue
            floor = max(floor, min(bal - P['room'], 100.0)); prof = sum(cyc)
            if bal >= P['target'] and sum(1 for x in cyc if x >= P['win']) >= 5 and prof > 0 and max(cyc) <= 0.35 * prof:
                return True, (D(d) - D(start)).days / 30.4, spent, evals, min(P['cap'], bal), blown
    return False, None, spent, evals, 0.0, blown
P50 = dict(room=2000.0, dll=1250.0, target=3000.0, win=150.0, cap=1500.0); P25 = dict(room=1000.0, dll=600.0, target=1500.0, win=100.0, cap=1000.0)
PLAN = {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1, 'gap': 1}; SMALL = {'flags': 1, 'cascade': 1, 'gap': 1}
ev = flag_days(1); FP = book_days(PLAN, 1); FS = book_days(SMALL, 1)
ARMS = {'G50  50K · 2 NQ · plan book': (P50, 40.0, FP), 'G25a 25K · 1 NQ · plan book': (P25, 20.0, FP), 'G25b 25K · 1 NQ · small book': (P25, 20.0, FS)}
MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
def run(arm, starts, fee):
    P, usd, fund = ARMS[arm]; rr = [acct(s, ev, usd, fund, fee, P) for s in starts]; n = len(rr); mo = [x[1] for x in rr if x[0]]
    return dict(p6=sum(1 for x in rr if x[0] and x[1] <= 6) / n, p12=sum(1 for x in rr if x[0]) / n, net=sum(0.9 * x[4] - x[2] if x[0] else -x[2] for x in rr) / n,
                med=S.median(mo) if mo else float('nan'), ev=sum(x[3] for x in rr) / n, blown=sum(x[5] for x in rr) / n)
def row(lab, x): return (f'  {lab:<30} paid ≤6 mo {100*x["p6"]:3.0f}% · ≤12 mo {100*x["p12"]:3.0f}% · median months {x["med"]:4.1f} · evaluations {x["ev"]:.2f} · '
                         f'funded accounts lost {x["blown"]:.2f} · mean net cash ${x["net"]:+6.0f}')
say('TRADEIFY GROWTH 25K AT 1 NQ vs 50K AT 2 NQ — $300 budget, first payout, S1 (no wide-stop skip, no pass exit on any arm)')
say(f'starts: main {len(MAIN)} ({MAIN[0]} → {MAIN[-1]})'); R = {}
for fee in (35.0, 50.0, 65.0, 100.0, 126.0):
    say(); say(f'fee ${fee:g} ({int(300 // fee)} attempt(s) on $300)')
    for a in ARMS: R[(a, fee)] = run(a, MAIN, fee); say(row(a, R[(a, fee)]))
say(); say('by era — 25K arms at $50, 50K at $100:')
for lab, st in (('starts → 2023', ERA1), ('starts 2024-25', ERA2)):
    for a in ARMS: say(row(f'{a[:4]} · {lab}', run(a, st, 100.0 if a.startswith('G50') else 50.0)))
say(); base = R[('G50  50K · 2 NQ · plan book', 100.0)]; win = []
for a in list(ARMS)[1:]:
    x = R[(a, 50.0)]; ok = x['net'] > base['net'] and x['p12'] >= base['p12'] - 0.05
    if ok: win.append(a[:4].strip())
    say(f"  {a}: at $50 net ${x['net']:+.0f} vs 50K at $100 ${base['net']:+.0f} · paid ≤12 mo {100*x['p12']:.0f}% vs {100*base['p12']:.0f}% → {'better' if ok else 'not better'}")
say(); say(f"VERDICT: {'PASS (' + ', '.join(win) + ') — the 25K is the better use of the same money' if win else 'FAIL — the 50K stays the plan'}")
open(OUT, 'w').write('\n'.join(L) + '\n')
