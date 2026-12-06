#!/usr/bin/env python3
"""two_minute_oos.py — research/preregistered/2026-12-06_two_minute_oos.md. Read-only research.
The deployed flag rule on the 2-minute chart against the 1-minute chart, 2011-08 → 2021-10. → out/two_minute_oos.txt"""
import statistics as St
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/two_minute_oos.txt'
src = open(f'{ROOT}/research/programs/day_filter_oos.py').read(); src = src[:src.index("say('# The day filter on years")]
exec(src.replace('day_filter_oos.txt', 'two_minute_oos.txt'))          # day features (small, noex), PLAN, USD, CAP, the 1-minute list K / BY / FD
L.clear(); OUT = f'{ROOT}/research/programs/out/two_minute_oos.txt'
def load(path):
    f = pd.read_csv(path, header=None).iloc[:, :12]; f.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    f['risk'] = (f.entry - f.stop).abs(); f['net'] = f.pts - 0.25 - 0.25 - 0.25 * (f.reason == 'stop'); f['R'] = f.net / f.risk
    k = f[f.risk <= CAP]; return f, k, {int(d): g_.net.tolist() for d, g_ in k.groupby('date')}
A1, K1, B1 = load(f'{LIVE}/flags_abkcfg_trades.csv'); A2, K2, B2 = load(f'{ROOT}/research/programs/out/two_minute_oos/flags_tf2.csv')
ALLD = sorted(int(d) for d in S.index)                                   # every session: both charts start on the same days
def ev(i, by, days):
    bal = 0.0; floor = -PLAN['room']; n = 0
    for d in ALLD[i:]:
        if d not in by or (days is not None and d not in days): continue
        n += 1; day = 0.0; hit = False
        for p in by[d]:
            day += p * USD
            if day <= -PLAN['dll']: day = -PLAN['dll']; break
            if bal + day >= PLAN['target']: hit = True; break
        bal += day
        if hit: return 1, n, ALLD.index(d) - i + 1
        if bal <= floor: return 0, n, 0
        floor = max(floor, min(bal - PLAN['room'], PLAN['lock']))
    return None, n, 0
POS = {d: i for i, d in enumerate(ALLD)}
def rate(lo, hi, by, days):
    x = [ev(POS[d], by, days) for d in ALLD if lo <= d <= hi]; done = [a for a in x if a[0] is not None]; w = [a for a in done if a[0] == 1]
    return 100 * len(w) / max(1, len(done)), (St.median([a[2] for a in w]) if w else float('nan'))
say('# The 2-minute chart against the 1-minute chart on older years — research/preregistered/2026-12-06_two_minute_oos.md'); say()
say(f'1-minute list {len(A1)} flags ({len(K1)} with a stop ≤ 40 pts) · 2-minute list {len(A2)} flags ({len(K2)}) · one evaluation started on every session'); say()
ok_all = True; filt = small & noex
for lo, hi, nm in ((20110801, 20161231, '2011-08 → 2016-12'), (20170101, 20211031, '2017-01 → 2021-10'), (20211126, 20260930, '2021-11 → 2026-09 (the years it looked good on, for reference)')):
    a = rate(lo, hi, B1, None); b = rate(lo, hi, B2, None); af = rate(lo, hi, B1, filt); bf = rate(lo, hi, B2, filt)
    good = b[0] >= a[0] + 5
    if 'reference' not in nm: ok_all = ok_all and good
    q1 = K1[(K1.date >= lo) & (K1.date <= hi)]; q2 = K2[(K2.date >= lo) & (K2.date <= hi)]
    say(f'## {nm}')
    say(f'  pass rate: 1-minute {a[0]:.0f} % (median {a[1]:.0f} sessions) | 2-minute {b[0]:.0f} % (median {b[1]:.0f}) | difference {b[0]-a[0]:+.0f} points | {"meets the bar" if good else "does NOT meet the bar"}')
    say(f'  with the day filter: 1-minute {af[0]:.0f} % | 2-minute {bf[0]:.0f} % ({bf[0]-af[0]:+.0f})')
    say(f'  per flag: 1-minute {q1.R.mean():+.3f} R, {100*(q1.R>0).mean():.0f} % winners, n {len(q1)}, ${q1.net.sum()*USD:,.0f} | 2-minute {q2.R.mean():+.3f} R, {100*(q2.R>0).mean():.0f} % winners, n {len(q2)}, ${q2.net.sum()*USD:,.0f}'); say()
say(f"VERDICT: {'CONFIRMED' if ok_all else 'NOT CONFIRMED'} — the 2-minute chart against the 1-minute chart on 2011-08 → 2021-10")
open(OUT, 'w').write('\n'.join(L) + '\n')
