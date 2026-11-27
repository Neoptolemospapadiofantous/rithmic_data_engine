#!/usr/bin/env python3
"""v4_discretion_sim.py (2026-11-05, validation V4 of docs/plan_2026-11-05.md). Read-only, no data.
Lucid Flex 50K EVALUATION under the founder's discretionary rules, re-implemented independently of the inline sim:
$3,000 target, 2-day minimum, 50 % consistency (best day ≤ half the profit AT THE PASS — passing waits until it holds), $2,000 EOD
trailing MLL that locks at $50,100 once the balance closed above $52,100, soft DLL $1,200 (day ends at −$1,200), checked intraday on
every trade (a loss is −1 R in full). Founder rules: risk $R a trade, ≤ 2 trades a day, stop the day after −$600 or once ≥ +$600.
Frequency: a session has a tradeable flag with probability f (gap-side flags ≈ 0.25-0.5 of sessions); the 2nd trade only if the day
is still open under the rules. Outcomes per trade: +k R with prob p else −1 R (net of cost). 20,000 evaluations, ≤ 60 sessions."""
import random, statistics as st
def ev(p, k, risk, f, rng, maxs=60):
    bal, peak, best, days, locked = 50000.0, 50000.0, 0.0, 0, False
    for s in range(1, maxs + 1):
        if rng.random() >= f: continue
        day = 0.0; n = 0
        floor = 50100.0 if locked else peak - 2000.0
        while n < 2 and day > -600 and day < 600:
            r = (k if rng.random() < p else -1.0) * risk; n += 1
            if bal + day + min(r, 0) <= floor: return 'blown', s
            if day + r <= -1200: day = -1200.0; break
            day += r
        bal += day
        if bal <= floor: return 'blown', s
        days += 1; best = max(best, day); peak = max(peak, bal); locked = locked or peak > 52100
        prof = bal - 50000
        if prof >= 3000 and days >= 2 and best <= 0.5 * prof: return 'pass', s
    return 'open', maxs
rng = random.Random(20261105)
rows = [('zero edge, 50 % at 1:1', .5, 1.0), ('zero edge, 33 % at 2:1', 1 / 3, 2.0), ('rule-like 20 % at 5.4R (+0.28R)', .2, 5.4),
        ('50 % at 2R (+0.5R)', .5, 2.0), ('55 % at 1.5R (+0.38R)', .55, 1.5), ('60 % at 2R (+0.8R)', .6, 2.0)]
print('Lucid Flex 50K evaluation, founder rules (≤ 2 trades, day −$600 / +$600), with the 50 % consistency rule')
print(f'{"trader":34} {"risk":>5} {"f":>4}  pass≤10  pass≤21  pass≤60  blown  median sessions')
for nm, p, k in rows:
    for risk in (300, 600):
        for f in (0.5, 1.0):
            res = [ev(p, k, risk, f, rng) for _ in range(20000)]; n = len(res); ps = [s for x, s in res if x == 'pass']
            print(f'{nm:34} ${risk:<4} {f:4.1f}  {100*sum(s<=10 for s in ps)/n:5.0f}%  {100*sum(s<=21 for s in ps)/n:5.0f}%  {100*len(ps)/n:5.0f}%  '
                  f'{100*sum(x=="blown" for x,_ in res)/n:4.0f}%  {st.median(ps) if ps else float("nan"):5.0f}')
