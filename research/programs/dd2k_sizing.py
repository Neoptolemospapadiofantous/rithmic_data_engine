#!/usr/bin/env python3
"""dd2k_sizing.py — DESCRIPTION, no verdict (2026-11-27; founder: "biggest drawdown should be 2k and how long it takes"). → out/dd2k_sizing.txt
Which books of our legs have a worst closed-balance drawdown under the Lucid Pro 50K $2,000 room, and how long ONE account (no rebuy, the same
book in the evaluation and funded) takes to pass and to be paid. Frozen lists, own exits, $5 + 1 tick slippage, fixed MNQ, daily closed $."""
import os, sys, itertools, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prop_pipeline import LUCID_PRO_50K, lists, net_pts, LEG, run_pipeline, PO, D
OUT = f'{PO}/dd2k_sizing.txt'; L = []
def say(s=''): L.append(s); print(s, flush=True)
LL = lists(live=False); LEGS = ['flags', 'hold', 'cascade', 'weak', 'gapretest']
DAY = {leg: (net_pts(LL, leg, 1) * LEG[leg][0]).groupby(LL[leg].date).sum() for leg in LEGS}                  # $ a day at 1 MNQ
allsess = sorted(set().union(*[set(s.index) for s in DAY.values()]))
def series(sz, lo, hi=20261105):
    idx = [d for d in allsess if lo <= d <= hi]; tot = pd.Series(0.0, index=idx)
    for leg, w in sz.items(): tot = tot.add(DAY[leg].reindex(idx).fillna(0) * w, fill_value=0)
    return tot
def maxdd(s): c = s.cumsum(); return float((np.maximum.accumulate(np.r_[0, c.values]) - np.r_[0, c.values]).max())
def ddlen(s):                                                   # longest stretch below a prior high, in sessions
    c = np.r_[0, s.cumsum().values]; pk = np.maximum.accumulate(c); best = cur = 0
    for a, b in zip(c, pk): cur = 0 if a >= b else cur + 1; best = max(best, cur)
    return best
say(__doc__.strip().splitlines()[0]); say()
say('worst drawdown of the daily closed balance, fixed size, $ (no intraday open loss; 2010s prices were 5-10× lower, so 2020-26 is the size that matters)')
say('book (MNQ)                         | 2011-19: $/yr  maxDD | 2020-26: $/yr  maxDD  worst day  longest under water | fits $2,000?')
BOOKS = [({leg: 1}, f'{leg} 1') for leg in LEGS] + [({'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1}, 'all four 1/1/1/1 (funded plan)'), ({'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1}, 'four, 10:00 at 2'),
         ({'flags': 1, 'hold': 1}, 'flags 1 + 10:00 1'), ({'hold': 1, 'weak': 1}, '10:00 1 + weak 1'), ({'hold': 1, 'cascade': 1}, '10:00 1 + cascade 1'), ({'flags': 1, 'hold': 1, 'weak': 1}, 'flags + 10:00 + weak'),
         ({'hold': 2}, '10:00 at 2'), ({'hold': 3}, '10:00 at 3'), ({'flags': 20}, 'flags at 2 NQ (evaluation plan)')]
FIT = []
for sz, lab in BOOKS:
    a, b = series(sz, 20110101, 20191231), series(sz, 20200101); d1, d2 = maxdd(a), maxdd(b); ok = d2 < 2000
    say(f'{lab:<35}| {a.sum() / 9:>13,.0f} {d1:>6,.0f} | {b.sum() / 6.85:>13,.0f} {d2:>6,.0f} {b.min():>10,.0f} {ddlen(b):>12} sessions | {"yes" if ok else "NO"}')
    FIT.append((sz, lab, ok))

say(); say('ONE account, bought once, never rebought; the same book in the evaluation (to +$3,000) and funded (first payout: balance > $2,100 + $500 profit, 40 % rule)')
say('starts every session 2020-01-02 → 2024-11-05, followed for 24 months; "breached" = the $2,000 end-of-day trailing room was lost at any point before the first payout')
say('book (MNQ)                         | breached | passed eval: share  median mo  90% by | first payout: ≤3mo ≤6mo ≤12mo ≤24mo  median  90% by')
sess = [d for d in allsess if 20200101 <= d <= 20261105]; idx = {d: i for i, d in enumerate(sess)}; starts = [d for d in sess if d <= 20241105]; P = LUCID_PRO_50K
def one(start, bk):
    """→ (months to pass | None, months to first payout | None, breached)"""
    bal = 0.0; floor = -P['room']; stage = 'eval'; tp = None; cyc = []; end = D(start).toordinal() + 730
    for d in sess[idx[start]:]:
        if D(d).toordinal() > end: break
        u = max(bk.get(d, 0.0), -P['dll']); bal += u; mo = (D(d) - D(start)).days / 30.4
        if stage == 'eval':
            if bal >= P['target']: stage = 'fund'; tp = mo; bal = 0.0; floor = -P['room']; cyc = []; continue
            if bal <= floor: return tp, None, True
            floor = max(floor, min(bal - P['room'], P['lock']))
        else:
            cyc.append(u)
            if bal <= floor: return tp, None, True
            floor = max(floor, min(bal - P['room'], P['lock'])); prof = sum(cyc)
            if bal > P['buffer'] and prof >= P['min_profit'] and max(max(cyc), 0.0) <= P['cons'] * prof and min(P['cap1'], bal - P['buffer']) >= P['min_pay']: return tp, mo, False
    return tp, None, False
for sz, lab, ok in FIT:
    bk = {int(d): float(u) for d, u in series(sz, 20200101).items()}; R = [one(s_, bk) for s_ in starts]; n = len(R)
    tp = [r[0] for r in R if r[0] is not None]; fp = [r[1] for r in R if r[1] is not None]; q = lambda v, p: (np.percentile(v + [99.0] * (n - len(v)), p) if v else float('nan'))
    sh = lambda m: 100 * sum(1 for x in fp if x <= m) / n
    say(f'{lab:<35}| {100 * sum(r[2] for r in R) / n:>7.0f}% | {100 * len(tp) / n:>17.0f}% {np.median(tp) if tp else float("nan"):>9.1f} {q(tp, 90):>7.1f} | {sh(3):>18.0f}% {sh(6):>3.0f}% {sh(12):>4.0f}% {sh(24):>4.0f}% {q(fp, 50):>7.1f} {q(fp, 90):>7.1f}')
say(); say('(99.0 in a median / 90 % column = not reached within 24 months for that share of starts)')
open(OUT, 'w').write('\n'.join(L) + '\n')
