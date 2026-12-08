#!/usr/bin/env python3
"""direct_vs_eval.py — research/preregistered/2026-12-07_direct_vs_eval.md. Read-only research.
Direct (no evaluation) 50K accounts against the Lucid Pro evaluation route, on the refreshed trade lists. → out/direct_vs_eval.txt"""
import datetime as dt, statistics as S
import numpy as np
from prop_pipeline import LUCID_PRO_50K, lists, flag_days, book_days, run_pipeline, D, PO

OUT = f'{PO}/direct_vs_eval.txt'; LN = []
def say(s=''): print(s, flush=True); LN.append(s)

DIRECT = {'LucidDirect': dict(fees=(515.0, 360.5), dll=1200.0, goal1=3000.0, goaln=2500.0, cons=(0.20, 0.20, 0.20), strict=True, min_days=5, min_pay=500.0, max_pay=5),
          'Lightning': dict(fees=(492.0, 344.4), dll=1250.0, goal1=3000.0, goaln=2000.0, cons=(0.20, 0.25, 0.30), strict=False, min_days=0, min_pay=1000.0, max_pay=0)}
ROOM, LOCK, LOCKAT, KEEP = 2000.0, 100.0, 2100.0, 1100.0
BOOKS = {'flags 1': {'flags': 1}, 'flags 2': {'flags': 2}, 'flags 3': {'flags': 3}, 'flags 5': {'flags': 5},
         'all four 1/1/1/1': {'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1}, 'the plan': {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1, 'gapretest': 1},
         'all four 2/2/2/2': {'flags': 2, 'hold': 2, 'cascade': 2, 'weak': 2}, '3/1/3/1': {'flags': 3, 'hold': 1, 'cascade': 3, 'weak': 1}}
REFB = ('all four 1/1/1/1', 'the plan')


def run_direct(start, sess, idx, book, P, fee, months=12):
    i = idx[start]; end = D(start) + dt.timedelta(days=round(365 * months / 12))
    live = False; bal = floor = 0.0; cyc = []; npay = 0; spent = cash = 0.0; nacc = pays = 0; first = None; deep = 0.0
    while i < len(sess) and D(sess[i]) <= end:
        d = sess[i]; i += 1
        if not live:
            live = True; bal = 0.0; floor = -ROOM; cyc = []; npay = 0; spent += fee; nacc += 1; deep = max(deep, spent - cash)
        u = max(book.get(d, 0.0), -P['dll']); bal += u; cyc.append(u)
        if bal <= floor: live = False; continue
        floor = max(floor, min(bal - ROOM, LOCK)) if bal <= LOCKAT else max(floor, LOCK)
        prof = sum(cyc); best = max(max(cyc), 0.0); c = P['cons'][min(npay, 2)]
        ok = best < c * prof if P['strict'] else best <= c * prof
        if prof >= (P['goal1'] if npay == 0 else P['goaln']) and ok and sum(1 for x in cyc if x > 0) >= P['min_days']:
            amt = min(2000.0 if npay < 3 else 2500.0, bal - KEEP)
            if amt >= P['min_pay']:
                bal -= amt; npay += 1; pays += 1; cyc = []; cash += 0.9 * amt
                if first is None: first = (D(d) - D(start)).days / 30.4
                if P['max_pay'] and npay >= P['max_pay']: live = False
    return dict(first=first, net=cash - spent, fees=spent, cash=cash, evals=nacc, payouts=pays, deep=deep)


def summ(r):
    n = len(r); t = [x['first'] for x in r if x['first'] is not None]; net = [x['net'] for x in r]
    deep = [x.get('deep', x['fees']) for x in r]
    return dict(n=n, p3=sum(1 for x in t if x <= 3) / n, p6=sum(1 for x in t if x <= 6) / n, never=1 - len(t) / n, med=S.median(t) if t else float('nan'),
                net=float(np.mean(net)), mnet=float(np.median(net)), neg=sum(1 for x in net if x < 0) / n, acc=float(np.mean([x['evals'] for x in r])),
                pay=float(np.mean([x['payouts'] for x in r])), d50=float(np.median(deep)), d90=float(np.quantile(deep, 0.9)))


def row(lab, s):
    return (f'  {lab:<30} cash ≤3 mo {100*s["p3"]:3.0f}% ≤6 mo {100*s["p6"]:3.0f}% never {100*s["never"]:3.0f}% · median {s["med"]:4.1f} mo · accounts {s["acc"]:4.1f} · payouts {s["pay"]:3.1f}'
            f' · net mean ${s["net"]:+7,.0f} median ${s["mnet"]:+7,.0f} · below zero {100*s["neg"]:3.0f}% · out of pocket ${s["d50"]:,.0f} / ${s["d90"]:,.0f}')


L = lists(live=True)
last = max(int(L[k].date.max()) for k in ('flags', 'hold', 'cascade', 'weak', 'gapretest'))
sess = sorted(d for d in set().union(*[set(L[k].date.astype(int)) for k in ('flags', 'hold', 'cascade', 'weak', 'gapretest')]) if 20211126 <= d <= last)
idx = {d: i for i, d in enumerate(sess)}
cut = int((D(last) - dt.timedelta(days=365)).strftime('%Y%m%d')); MAIN = [d for d in sess if d <= cut]
E1 = [d for d in MAIN if d <= 20231231]; E2 = [d for d in MAIN if d >= 20240101]
say('# Direct (no evaluation) 50K accounts against the evaluation route — research/preregistered/2026-12-07_direct_vs_eval.md')
say(f'lists end {last}; starts {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}; ≤2023 {len(E1)}, 2024+ {len(E2)}); 12 months each; 1 tick slippage unless said\n')
bk = {s: {b: book_days(L, z, s) for b, z in BOOKS.items()} for s in (1, 2)}; fl = {s: flag_days(L, s) for s in (1, 2)}

say('## Per-day profile of each book (1 tick): what the 20 % best-day rule sees')
for b in BOOKS:
    v = np.array(list(bk[1][b].values())); w = v[v > 0]
    say(f'  {b:<18} days {len(v):5d} · mean ${v.mean():+6.1f} · win days {100*(v>0).mean():3.0f}% · median win ${np.median(w):5.0f} · 95th pct win ${np.quantile(w,.95):6.0f} · best ${w.max():6.0f} · worst ${v.min():7.0f}')

say('\n## Reference: Lucid Pro 50K, evaluation on the flags at 2 NQ')
ref = {}
for fi, fee in enumerate((103.2, 50.0)):
    for b in REFB:
        def rr(starts, s=1): return summ([run_pipeline(st, sess, idx, fl[s], 40.0, bk[s][b], fee=fee) for st in starts])
        ref[(fi, b)] = dict(m=rr(MAIN), e1=rr(E1), e2=rr(E2), s2=rr(MAIN, 2))
        say(row(f'{b} · fee ${fee:g}', ref[(fi, b)]['m']))
        say(f'      starts ≤2023 net ${ref[(fi,b)]["e1"]["net"]:+,.0f} · 2024+ ${ref[(fi,b)]["e2"]["net"]:+,.0f} · 2 ticks ${ref[(fi,b)]["s2"]["net"]:+,.0f}')
best = {fi: max(REFB, key=lambda b: ref[(fi, b)]['m']['net']) for fi in (0, 1)}

npass = 0; cells = 0
for firm, P in DIRECT.items():
    say(f'\n## {firm} 50K — fees ${P["fees"][0]:g} list / ${P["fees"][1]:g} discount')
    for b in BOOKS:
        oks = []
        for fi, fee in enumerate(P['fees']):
            def rd(starts, s=1): return summ([run_direct(st, sess, idx, bk[s][b], P, fee) for st in starts])
            m, e1, e2, s2 = rd(MAIN), rd(E1), rd(E2), rd(MAIN, 2); R = ref[(fi, best[fi])]
            ch = [m['net'] > R['m']['net'] and m['mnet'] >= R['m']['mnet'], m['p6'] >= R['m']['p6'], m['neg'] <= R['m']['neg'],
                  e1['net'] > R['e1']['net'] and e2['net'] > R['e2']['net'], s2['net'] > 0]
            oks.append(all(ch))
            say(row(f'{b} · ${fee:g}', m))
            say(f'      starts ≤2023 net ${e1["net"]:+,.0f} · 2024+ ${e2["net"]:+,.0f} · 2 ticks ${s2["net"]:+,.0f} · checks [{"".join("Y" if x else "n" for x in ch)}]')
        cells += 1; ok = all(oks); npass += ok
        say(f'    → {b}: {"PASS" if ok else "FAIL"}')
say('\nChecks: [net mean higher + median not lower | cash ≤6 mo not lower | below zero not higher | both eras | 2 ticks net > 0], against the better reference book at the same fee tier')
say(f'VERDICT: {"PASS" if npass else "FAIL"} {npass} of {cells} — a direct account better than the evaluation route')
open(OUT, 'w').write('\n'.join(LN) + '\n')
