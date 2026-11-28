#!/usr/bin/env python3
"""plan_speed_compare.py — DESCRIPTION, no verdict (2026-11-28; founder: "max 3 months for payout"). → out/plan_speed_compare.txt
Which account PLAN pays first cash soonest on our trades? Lucid Pro 50K (buffer + 40 % best-day rule) against the 'five winning days' plans
(Lucid Flex 50K, Tradeify Select Flex 50K) whose funded hurdle is about $1,000 instead of $2,600. Evaluation = flags (own exits), funded = the four
legs at a size multiple. 895 starts 2021-11-26 → 2025-11-05, one account at a time, rebuy the next session inside a fee budget, 12 months, list fees.
Rules as coded in src/paper/payout_sim.hpp (Flex rows from help pages / third-party summaries, NOT re-read today); day-level closed $, no intraday
open loss; first payout must be ≥ $500. The best rows are picked on the history they are measured on = a ceiling."""
import os, sys, statistics as S
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prop_pipeline import lists, flag_days, book_days, PO, D
OUT = f'{PO}/plan_speed_compare.txt'; L = []
def say(s=''): L.append(s); print(s, flush=True)
PLANS = {   # room, lock, eval target, eval best-day share (0 = none), eval min days, DLL (soft), funded model, fee, cash split
 'Lucid Pro 50K':        dict(room=2000, lock=100, target=3000, econs=0.0, emin=1, dll=1200, kind='buffer', buffer=2100, cons=0.40, cap=2000, minpay=500, fee=103.2, split=0.9),
 'Lucid Flex 50K':       dict(room=2000, lock=100, target=3000, econs=0.5, emin=2, dll=0,    kind='days', winmin=150, need=5, share=0.5, cap=2000, minpay=500, fee=80.5, split=0.9),
 'Tradeify Sel Flex 50K': dict(room=2000, lock=100, target=3000, econs=0.4, emin=3, dll=0,    kind='days', winmin=150, need=5, share=0.5, cap=2500, minpay=500, fee=116.0, split=1.0)}
LL = lists(live=False); fl = flag_days(LL, 1)
sess = sorted(d for d in set(LL['flags'].date) | set(LL['hold'].date) | set(LL['cascade'].date) | set(LL['weak'].date) if 20211126 <= d <= 20261105)
idx = {d: i for i, d in enumerate(sess)}; starts = [d for d in sess if d <= 20251105]

def one(start, P, ev_upp, book, budget):
    """→ (months to first cash | None, fees, evaluations)"""
    i = idx[start]; end = D(start).toordinal() + 365; spent = 0.0; nev = 0; stage = None
    while i < len(sess) and D(sess[i]).toordinal() <= end:
        d = sess[i]; i += 1
        if stage is None:
            if spent + P['fee'] > budget + 1e-9: break
            spent += P['fee']; nev += 1; stage = 'eval'; bal = 0.0; floor = -P['room']; days = []
        if stage == 'eval':
            day = 0.0; cap = P['econs'] * P['target'] if P['econs'] else P['target'] - bal; lim = P['dll'] if P['dll'] else 1000.0   # own daily stop where the plan has none
            for p in fl.get(d, ()):
                day += p * ev_upp
                if day <= -lim: day = -lim; break
                if day >= cap: day = cap if P['econs'] else day; break
            bal += day; days.append(day)
            if bal <= floor: stage = None; continue
            if bal >= P['target'] and len(days) >= P['emin'] and (not P['econs'] or max(days) <= P['econs'] * bal + 1e-9):
                stage = 'fund'; bal = 0.0; floor = -P['room']; cyc = []; wins = 0; continue
            floor = max(floor, min(bal - P['room'], P['lock']))
        else:
            u = book.get(d, 0.0); u = max(u, -P['dll']) if P['dll'] else u; bal += u; cyc.append(u)
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - P['room'], P['lock']))
            if P['kind'] == 'buffer':
                prof = sum(cyc); ok = bal > P['buffer'] and prof >= 500 and max(max(cyc), 0.0) <= P['cons'] * prof and min(P['cap'], bal - P['buffer']) >= P['minpay']
            else:
                wins += u >= P['winmin']; ok = wins >= P['need'] and min(P['cap'], P['share'] * bal) >= P['minpay']
            if ok: return (D(d) - D(start)).days / 30.4, spent, nev, P['split'] * (min(P['cap'], bal - P['buffer']) if P['kind'] == 'buffer' else min(P['cap'], P['share'] * bal))
    return None, spent, nev, 0.0
say(__doc__.strip().splitlines()[0]); say()
say('plan · eval size · funded (MNQ each of flags/10:00/cascade/weak) · budget | paid ≤1mo ≤2mo ≤3mo ≤6mo ≤12mo  median | evals  fees  first payout $ (when paid) | starts 2024-25: ≤3mo')
rows = []
for name, P in PLANS.items():
    for ev_nq in (1, 2):
        for m in (1, 2, 3, 5):
            book = book_days(LL, {'flags': m, 'hold': m, 'cascade': m, 'weak': m}, 1)
            for budget in (350.0, 600.0):
                R = [one(s_, P, 20.0 * ev_nq, book, budget) for s_ in starts]; n = len(R); t = [r[0] for r in R if r[0] is not None]
                sh = lambda mo, RR=R: 100 * sum(1 for r in RR if r[0] is not None and r[0] <= mo) / len(RR)
                late = [r for r, s_ in zip(R, starts) if s_ >= 20240101]; l3 = 100 * sum(1 for r in late if r[0] is not None and r[0] <= 3) / len(late)
                txt = f'{name:<21} · {ev_nq} NQ · {m}×4 · ${budget:>3.0f} | {sh(1):>8.0f}% {sh(2):>4.0f}% {sh(3):>4.0f}% {sh(6):>4.0f}% {sh(12):>5.0f}% {S.median(t) if t else float("nan"):>7.1f} | {sum(r[2] for r in R) / n:>5.1f} {sum(r[1] for r in R) / n:>5.0f} {S.mean([r[3] for r in R if r[0] is not None]) if t else 0:>12.0f} | {l3:>19.0f}%'
                rows.append((sh(3), name, txt)); say(txt)
    say()
say('best row per plan by paid within 3 months:')
for name in PLANS: say('  ' + max((r for r in rows if r[1] == name), key=lambda r: r[0])[2])
open(OUT, 'w').write('\n'.join(L) + '\n')
