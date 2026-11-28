#!/usr/bin/env python3
"""funded_book_drawdown.py — research/preregistered/2026-11-28_funded_book_drawdown.md. Read-only research. → out/funded_book_drawdown.txt
The funded book's drawdown: a stop on the weak-day long (0.5 / 1.0 ATR) or fewer legs, judged on breaches, first cash and net."""
import os, sys, datetime as dt, statistics as S, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prop_pipeline import LUCID_PRO_50K as PL, lists, flag_days, book_days, run_pipeline, net_pts, LEG, FILLED
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = f'{ROOT}/research/programs/out/funded_book_drawdown.txt'; Lg = []
def say(s=''): print(s, flush=True); Lg.append(s)
D = lambda x: dt.date(int(x) // 10000, int(x) // 100 % 100, int(x) % 100)
L = lists(live=False); FL = flag_days(L, 1)
# ---------- weak-day long with a stop (honest fill) ----------
W = pd.read_csv(f'{FILLED}/out_filled/reports/weak_day_long__full.wf_trades.csv')
B = pd.read_csv(f'{FILLED}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
T, O, Lo = B.t.values.astype(np.int64), B.o.values.astype(float), B.l.values.astype(float)
def weak_with_stop(k):
    pts = []; nstop = 0
    for r in W.itertuples():
        i = np.searchsorted(T, r.entry_epoch); j = np.searchsorted(T, r.exit_epoch); g = float(r.gross_pts)
        if r.atr > 0 and i < len(T) and T[i] == r.entry_epoch and j > i:
            E = O[i]; st = E - k * r.atr
            for q in range(i, j):
                if q > i and O[q] <= st: g = O[q] - E; nstop += 1; break
                if Lo[q] <= st: g = st - E; nstop += 1; break
        pts.append(g)
    return pd.DataFrame({'date': W.date.astype(int).values, 'pts': pts}), nstop
assert len(W) == len(L['weak']) and (W.date.values == L['weak'].date.values).all()
ARMS = {'BASE (the plan)': (dict(flags=1, hold=2, cascade=1, weak=1), None), 'S1 weak stop 0.5 ATR': (dict(flags=1, hold=2, cascade=1, weak=1), 0.5),
        'S2 weak stop 1.0 ATR': (dict(flags=1, hold=2, cascade=1, weak=1), 1.0), 'X1 no weak-day long': (dict(flags=1, hold=2, cascade=1), None),
        'X2 no weak, no cascade': (dict(flags=1, hold=2), None)}
BOOK = {}; info = {}
for an, (sz, k) in ARMS.items():
    LL = dict(L)
    if k is not None: LL['weak'], ns = weak_with_stop(k); info[an] = f'{ns} of {len(W)} weak-day trades stopped'
    BOOK[an] = book_days(LL, sz, 1)
# ---------- pipeline copy with a breach counter ----------
def run(start, sessions, index, eval_trades, eval_usd_per_pt, book, plan=PL, months=12):
    fee = plan['fee']; i = index[start]; end = D(start) + dt.timedelta(days=round(365 * months / 12))
    stage = None; bal = floor = 0.0; cyc = []; npay = 0; spent = cash = 0.0; nev = 0; pays = 0; first = None; br = 0
    while i < len(sessions) and D(sessions[i]) <= end:
        d = sessions[i]; i += 1
        if stage is None: stage = 'eval'; bal = 0.0; floor = -plan['room']; spent += fee; nev += 1
        if stage == 'eval':
            day = 0.0; hit = False
            for p in eval_trades.get(d, ()):
                day += p * eval_usd_per_pt
                if plan['dll'] and day <= -plan['dll']: day = -plan['dll']; break
                if bal + day >= plan['target']: hit = True; break
            bal += day
            if hit: stage = 'fund'; bal = 0.0; floor = -plan['room']; cyc = []; npay = 0; continue
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - plan['room'], plan['lock']))
        else:
            u = book.get(d, 0.0); u = max(u, -plan['dll']) if plan['dll'] else u
            bal += u; cyc.append(u)
            if bal <= floor: stage = None; br += 1; continue
            floor = max(floor, min(bal - plan['room'], plan['lock'])); prof = sum(cyc)
            if bal > plan['buffer'] and prof >= plan['min_profit'] and max(max(cyc), 0.0) <= plan['cons'] * prof:
                amt = min(plan['cap1'] if npay == 0 else plan['capn'], bal - plan['buffer'])
                if amt >= plan['min_pay']:
                    bal -= amt; npay += 1; pays += 1; cyc = []; cash += plan['split'] * amt
                    if first is None: first = (D(d) - D(start)).days / 30.4
                    if plan['max_payouts'] and npay >= plan['max_payouts']: stage = None
    return dict(first=first, net=cash - spent, evals=nev, payouts=pays, breaches=br)
SESS = sorted(d for d in set(L['flags'].date) | set(L['hold'].date) | set(L['cascade'].date) | set(L['weak'].date) if 20200102 <= d <= 20261105)
IDX = {d: i for i, d in enumerate(SESS)}
SETS = {'UNSEEN': [d for d in SESS if d <= 20211125], 'SEEN': [d for d in SESS if 20211126 <= d <= 20251105]}
# self-check against prop_pipeline
for s_ in SETS['SEEN'][::40]:
    a = run(s_, SESS, IDX, FL, 40.0, BOOK['BASE (the plan)']); b = run_pipeline(s_, SESS, IDX, FL, 40.0, BOOK['BASE (the plan)'])
    assert (a['first'] == b['first']) and abs(a['net'] - b['net']) < 1e-6 and a['evals'] == b['evals'], (s_, a, b)
say(__doc__.strip().splitlines()[0]); say('self-check: the copied pipeline reproduces prop_pipeline.run_pipeline (first / net / evaluations) on BASE — ok')
for an, t in info.items(): say(f'  {an}: {t}')
def stats(starts, bk):
    r = [run(s_, SESS, IDX, FL, 40.0, bk) for s_ in starts]; n = len(r); t = [x['first'] for x in r if x['first'] is not None]
    return dict(br=sum(x['breaches'] for x in r) / n, p3=sum(1 for x in t if x <= 3) / n, p6=sum(1 for x in t if x <= 6) / n, never=1 - len(t) / n,
                med=S.median(t) if t else float('nan'), ev=sum(x['evals'] for x in r) / n, net=sum(x['net'] for x in r) / n, neg=sum(1 for x in r if x['net'] < 0) / n)
R = {}
for sn, starts in SETS.items():
    say(); say(f'== {sn} starts {starts[0]} → {starts[-1]} ({len(starts)})')
    for an in ARMS:
        x = R[(sn, an)] = stats(starts, BOOK[an])
        say(f"  {an:<24} funded lost {x['br']:.2f}/start · first cash ≤3 mo {100*x['p3']:3.0f}% · ≤6 mo {100*x['p6']:3.0f}% · never {100*x['never']:3.0f}% · median {x['med']:4.1f} mo · evaluations {x['ev']:.1f} · 12-month net ${x['net']:+,.0f} · below zero {100*x['neg']:3.0f}%")
say(); say('funded book alone, 2020-01 → 2026-11, daily closed $ (no verdict)')
for an in ARMS:
    s_ = pd.Series(BOOK[an]); s_ = s_[(s_.index >= 20200101)].sort_index(); eq = s_.cumsum(); dd = (eq - eq.cummax()).min(); yrs = (D(s_.index[-1]) - D(s_.index[0])).days / 365.25
    say(f'  {an:<24} ${s_.sum() / yrs:+8,.0f} a year · worst day ${s_.min():+7,.0f} · worst drawdown ${dd:+8,.0f}')
say(); passes = []
for an in list(ARMS)[1:]:
    ok = []
    for sn in SETS:
        b, x = R[(sn, 'BASE (the plan)')], R[(sn, an)]
        ok.append(x['br'] < b['br'] and x['p6'] >= b['p6'] - 0.02 and x['net'] >= b['net'])
    v = all(ok); passes += [an] if v else []
    say(f'  {an:<24} ' + ' · '.join(f"{sn}: lost {R[(sn, an)]['br'] - R[(sn, 'BASE (the plan)')]['br']:+.2f} ≤6 mo {100*(R[(sn, an)]['p6'] - R[(sn, 'BASE (the plan)')]['p6']):+.0f} pts net ${R[(sn, an)]['net'] - R[(sn, 'BASE (the plan)')]['net']:+,.0f} {'ok' if o else 'NO'}" for sn, o in zip(SETS, ok)) + f" → {'PASS' if v else 'FAIL'}")
say(); say(f"VERDICT: {'PASS — ' + ', '.join(passes) if passes else 'FAIL — no arm lowers the funded losses without costing first cash or net, on both start sets'}")
open(OUT, 'w').write('\n'.join(Lg) + '\n')
