#!/usr/bin/env python3
"""abk_e2l_v2.py — 2026-11-10. Research only. CORRECTS abk_e2l.py, which modelled the Phidias Express-to-Live bonus as paid on the
first pass with unlimited repeat purchases. The official rules page (phidiaspropfirm.com/rules, read 2026-11-10) says:
  * evaluation → funded CASH account with the SAME rules (static DD, same target) → reach the target AGAIN → "Switch to Live" →
    fixed bonus credited "subject to the 80/20 split" (modelled as 80 %: 25K $800, 50K $1,600, 100K $2,400, 150K $3,600) + a LIVE credit
    (25K $500, 50K $1,000, 100K $1,500, 150K $2,000);
  * max 5 E2L accounts per trader (CASH + LIVE, all sizes), one LIVE account; once switched, no NEW E2L challenges;
  * LIVE (real money via Dorman): static loss = cumulative LIVE credit, minimum balance = that credit (profit above it is withdrawable),
    daily payouts ≥ $500 at 80 %, max 5 lots (150K) / 2 (25K), no overnight; a LIVE failure bars new E2Ls for 1 month.
Model: up to 5 slots; a free slot buys a new attempt the same day (slots started the same day trade identically — copying is perfectly
correlated, as it would be live). A validated account parks in its slot. Switch rule: switch when 5 are validated, or SWITCH_DAYS
after the first validation; open attempts at the switch are abandoned (fee lost, conservative). LIVE then trades the LIVE book until
the static loss is hit, withdrawing each day's profit above the credit when ≥ $500 (80 % to us); then 21 sessions' wait and a new cycle.
Legs, scaling, cost and the minute-path breach test are abk_monthly_firms.py MODE=path. Fees: eval price + activation per attempt.
"""
import os, itertools, numpy as np
os.environ['MODE'] = 'path'
exec(open('/home/theone/Desktop/rithmic_engine/research/programs/abk_monthly_firms.py').read().split("out = []")[0])
SPEC = {'25K': (1500, 500, 800, 500, 138, 2), '50K': (2500, 650, 1600, 1000, 294, 5), '100K': (3500, 800, 2400, 1500, 329, 7),
        '150K': (4500, 1000, 3600, 2000, 394, 9)}          # target, static DD, bonus to us, LIVE credit, fee/attempt, eval max minis
def get(c):
    if c not in books: books[c] = book(*c); wbooks[c] = pworst(*c)
    return books[c].values, np.minimum(wbooks[c].values, books[c].values)
def cycle_sim(size, c_eval, c_live, x0, x1, switch_days=40, fee=None):
    tgt, dd, bonus, credit, fee0, _ = SPEC[size]; fee = fee0 if fee is None else fee
    v, w = get(c_eval); lv, lw = get(c_live); days = books[c_eval].index.values
    i = x0; cash = []; fees = 0.0; cycles = 0; live_days = []; tries = 0
    while i < x1:
        slots = []            # each: [phase(0 eval,1 cash,2 validated), bal]
        first_val = None; cycles += 1
        while i < x1:
            while len(slots) < 5: slots.append([0, 0.0]); fees += fee; tries += 1
            nxt = []
            for s in slots:
                if s[0] == 2: nxt.append(s); continue
                if s[1] + w[i] <= -dd: continue                       # breach → slot freed
                s[1] += v[i]
                if s[1] >= tgt:
                    if s[0] == 0: s[0], s[1] = 1, 0.0
                    else: s[0] = 2
                nxt.append(s)
            slots = nxt; nval = sum(1 for s in slots if s[0] == 2)
            if nval and first_val is None: first_val = i
            i += 1
            if nval == 5 or (first_val is not None and i - first_val >= switch_days):
                break
        nval = sum(1 for s in slots if s[0] == 2)
        if nval == 0: break
        for _ in range(nval): cash.append((days[i - 1], bonus))
        C = credit * nval; bal = 0.0; t0 = i
        while i < x1:                                               # LIVE
            if bal + lw[i] <= -C: i += 1; break
            bal += lv[i]
            if bal >= 500: cash.append((days[i], 0.8 * bal)); bal = 0.0
            i += 1
        live_days.append(i - t0); i += 21                           # 1-month bar
    return cash, fees, cycles, tries, live_days
def stats(size, ce, cl, lo, hi, fast=False, **kw):
    get(ce); get(cl); ix = books[ce].index.values; x0 = int(np.searchsorted(ix, lo)); x1 = int(np.searchsorted(ix, hi, 'right')); yrs = (x1 - x0) / 252
    cash, fees, cyc, tries, ld = cycle_sim(size, ce, cl, x0, x1, **kw)
    months = sorted(set(ix[x0:x1] // 100)); pm = set(d // 100 for d, _ in cash); gap = run = 0
    for m in months: run = 0 if m in pm else run + 1; gap = max(gap, run)
    bon = sum(a for d, a in cash if a in (SPEC[size][2],)); tot = sum(a for _, a in cash)
    # first cash from a fresh start, every 20th session
    fc = []
    for o in ([] if fast else range(x0, x1 - 252, 20)):
        cc, *_ = cycle_sim(size, ce, cl, o, min(x1, o + 504), **kw)
        fc.append((np.searchsorted(ix, cc[0][0]) - o) / 21 if cc else 99)
    fc = np.array(fc) if fc else np.array([99.0])
    return dict(pm=100 * len(pm) / len(months), gap=gap, net=(tot - fees) / yrs, bon=bon / yrs, live=(tot - bon) / yrs, fees=fees / yrs,
                cyc=cyc / yrs, tries=tries / yrs, ld=np.median(ld) if ld else 0, fc50=np.median(fc), fc3=100 * (fc <= 3).mean(), fc6=100 * (fc <= 6).mean())
L = [__doc__.strip().splitlines()[0], '']
H = f'{"size":5s} {"eval":7s} {"live":7s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"gap":>3s} {"net$/yr":>8s} {"bonus$":>7s} {"LIVE$":>7s} {"fees$":>6s} {"cyc":>4s} {"tries":>5s} {"liveD":>5s} {"1st mo":>6s} {"<=3mo":>5s} {"<=6mo":>5s}' for k in P)
def line(size, ce, cl, tag='', **kw):
    z = {k: stats(size, ce, cl, *P[k], **kw) for k in P}
    return f'{size:5s} {"%d/%d/%d" % ce:7s} {"%d/%d/%d" % cl:7s} ' + ' | '.join(f'{k}: {z[k]["pm"]:3.0f}% {z[k]["gap"]:3d} {z[k]["net"]:+8.0f} {z[k]["bon"]:7.0f} {z[k]["live"]:7.0f} {z[k]["fees"]:6.0f} {z[k]["cyc"]:4.1f} {z[k]["tries"]:5.0f} {z[k]["ld"]:5.0f} {z[k]["fc50"]:6.1f} {z[k]["fc3"]:4.0f}% {z[k]["fc6"]:4.0f}%' for k in P) + tag
# 1) eval size per account size, chosen on 2010-19 by net with LIVE fixed at 1/1/1
best = {}
for size in SPEC:
    mx = SPEC[size][5] * 10
    grid = [c for c in itertools.product(range(0, 8), range(0, 3), range(0, 4)) if 0 < sum(c) <= mx]
    best[size] = max(grid, key=lambda c: stats(size, c, (1, 1, 1), *P['2010-19'], fast=True)['net'])
L.append('== eval size chosen on 2010-19 net (LIVE book 1/1/1 MNQ, switch 40 sessions after the first validation)'); L.append(H)
for size in SPEC: L.append(line(size, best[size], (1, 1, 1)))
L.append(''); L.append('== 150K: LIVE book size (static loss = cumulative credit, up to $10,000)'); L.append(H)
for cl in ((1, 0, 1), (1, 1, 1), (2, 1, 1), (3, 1, 3), (5, 1, 3)): L.append(line('150K', best['150K'], cl))
L.append(''); L.append('== 150K: switch rule and fee'); L.append(H)
for sd in (10, 40, 120): L.append(line('150K', best['150K'], (1, 1, 1), f'  switch {sd} sessions', switch_days=sd))
for fe in (225, 600, 1125): L.append(line('150K', best['150K'], (1, 1, 1), f'  fee ${fe}', fee=fe))
open(f'{OUT}/abk_e2l_v2.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
