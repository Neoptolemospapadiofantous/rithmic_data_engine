#!/usr/bin/env python3
"""data_audit_roll.py (2026-11-06) — the edge_lab NQ/ES cache drops every quarterly expiry Friday's RTH (NQ.c.0 calendar roll). Does the
next session's gap (09:30 open vs the prior RTH close, the gap the flags take their side from) carry the roll spread? Compares the
post-roll session's gap with the overnight move measured INSIDE one contract (prior session's 16:59 close → 09:29 close, if present)
and with ES; lists arm D trades on those sessions."""
import csv, datetime as dt, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT
for sym in ('NQ', 'ES'):
    D = G.load(sym); AN = G.atr_series(D)
    days = sorted(d for (d, s) in D if s == 'RTH'); ix = {d: i for i, d in enumerate(days)}
    def third_friday(y, m):
        x = dt.date(y, m, 15); return x + dt.timedelta(days=(4 - x.weekday()) % 7)
    exp = [third_friday(y, m) for y in range(2010, 2027) for m in (3, 6, 9, 12)]
    post = []
    for x in exp:
        n = next((d for d in days if dt.date(d // 10000, d // 100 % 100, d % 100) > x), None)
        if n is None or ix[n] == 0: continue
        p = days[ix[n] - 1]
        a, b = D[(p, 'RTH')], D[(n, 'RTH')]
        pc = a['c'][~np.isnan(a['c'])][-1]; no = b['o'][0]
        if np.isnan(no): continue
        gap = no - pc
        # the same-contract move from the reopen: first Asia bar of n (18:00 prior evening) vs the 09:30 open
        asia = D.get((n, 'ASIA')); lon = D.get((n, 'LONDON'))
        ao = asia['o'][~np.isnan(asia['o'])][0] if asia is not None and (~np.isnan(asia['o'])).any() else np.nan
        post.append((n, p, gap, no - ao, gap - (no - ao), AN.get(n, np.nan)))
    # normal sessions: gap minus overnight move (should be ≈ the 16:00-18:00 move, small)
    norm = []
    for i in range(1, len(days)):
        n, p = days[i], days[i - 1]
        if any(n == q[0] for q in post): continue
        a, b, asia = D[(p, 'RTH')], D[(n, 'RTH')], D.get((n, 'ASIA'))
        if asia is None or np.isnan(b['o'][0]) or not (~np.isnan(asia['o'])).any(): continue
        pc = a['c'][~np.isnan(a['c'])][-1]; norm.append((b['o'][0] - pc) - (b['o'][0] - asia['o'][~np.isnan(asia['o'])][0]))
    print(f'##### {sym}: {len(post)} post-roll sessions; prior-close→reopen jump (16:00 close → 18:00 reopen): post-roll median {st.median(q[4] for q in post):+.1f} pts, '
          f'normal median {st.median(norm):+.1f}, normal |p95| {np.percentile(np.abs(norm), 95):.1f}')
    for q in post[-14:]: print(f'   {q[0]} (prior {q[1]}): gap {q[2]:+8.2f}  reopen→open {q[3]:+8.2f}  close→reopen jump {q[4]:+8.2f}  ({q[4] / q[5] * 100 if q[5] == q[5] else float("nan"):+.0f} % ATR)')
    if sym == 'NQ':
        pd_ = {q[0]: q for q in post}
        tr = [a for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_pullback/nq_break.csv')) if int(a[0]) in pd_]
        flip = [a for a in tr if np.sign(pd_[int(a[0])][2]) != np.sign(pd_[int(a[0])][3])]
        print(f'   arm D trades on post-roll sessions: {len(tr)}; of them on a session whose gap sign flips once the jump is removed: {len(flip)}')
        for a in tr: print(f'     {a[0]} {a[2]} {a[11]} {a[10]}  gap {pd_[int(a[0])][2]:+.1f} true-ish {pd_[int(a[0])][3]:+.1f}')
