#!/usr/bin/env python3
"""day_filter_oos.py — research/preregistered/2026-12-06_day_filter_oos.md. Read-only research.
The live day filter (small gap AND not expiry week) on 2011-07 → 2021-10, years it was not chosen on. → out/day_filter_oos.txt"""
import calendar, datetime as dt, statistics as St
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/day_filter_oos.txt'; L = []
def say(s=''): print(s, flush=True); L.append(s)
PLAN = dict(room=2000.0, lock=100.0, target=3000.0, dll=1200.0); USD = 40.0; CAP = 40.0
F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['risk'] = (F.entry - F.stop).abs(); F['net'] = F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop'); F['R'] = F.net / F.risk
X = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
X['m'] = (X.t % 86400) // 60; X['dd'] = X.t // 86400; R = X[(X.m >= 570) & (X.m <= 959)]; g = R.groupby('dd')
S = pd.DataFrame({'open': g.o.first(), 'high': g.h.max(), 'low': g.l.min(), 'close': g.c.last(), 'n': g.o.size()})
S['d'] = [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in S.index]
S = S[[dt.date(d // 10000, d // 100 % 100, d % 100).weekday() < 5 for d in S.d]]; S = S[S.n >= 200].set_index('d')
atr = (S.high - S.low).rolling(14).mean().shift(1); gapx = (S.open - S.close.shift(1)).abs() / atr; med = gapx.rolling(250).median().shift(1)
def opex(d):
    x = dt.date(d // 10000, d // 100 % 100, d % 100); fr = [w[calendar.FRIDAY] for w in calendar.monthcalendar(x.year, x.month) if w[calendar.FRIDAY]][2]
    f = dt.date(x.year, x.month, fr); return f - dt.timedelta(days=4) <= x <= f
small = {int(d) for d in S.index if gapx[d] < med[d]}; noex = {int(d) for d in S.index if not opex(int(d))}
K = F[F.risk <= CAP]; BY = {int(d): g_.net.tolist() for d, g_ in K.groupby('date')}; FD = sorted(BY)
def ev(start_i, days):
    bal = 0.0; floor = -PLAN['room']; n = 0
    for d in FD[start_i:]:
        if days is not None and d not in days: continue
        n += 1; day = 0.0; hit = False
        for p in BY[d]:
            day += p * USD
            if day <= -PLAN['dll']: day = -PLAN['dll']; break
            if bal + day >= PLAN['target']: hit = True; break
        bal += day
        if hit: return 1, n
        if bal <= floor: return 0, n
        floor = max(floor, min(bal - PLAN['room'], PLAN['lock']))
    return None, n
def rate(lo, hi, days):
    x = [ev(i, days) for i, d in enumerate(FD) if lo <= d <= hi]; done = [a for a in x if a[0] is not None]
    return 100 * sum(a[0] for a in done) / max(1, len(done)), (St.median([a[1] for a in done if a[0] == 1]) if any(a[0] == 1 for a in done) else float('nan')), len(x)
say('# The day filter on years it was not chosen on — research/preregistered/2026-12-06_day_filter_oos.md'); say()
rng = np.random.default_rng(20261206); ok_all = True
for lo, hi, nm in ((20110801, 20161231, '2011-08 → 2016-12'), (20170101, 20211031, '2017-01 → 2021-10'), (20211126, 20260930, '2021-11 → 2026-09 (the years it was chosen on, for reference)')):
    filt = small & noex; base = rate(lo, hi, None); f = rate(lo, hi, filt)
    pool = [d for d in FD if lo <= d]; nk = sum(d in filt for d in pool)
    rnd = [rate(lo, hi, set(rng.choice(pool, nk, replace=False).tolist()))[0] for _ in range(200)]; p95 = float(np.percentile(rnd, 95))
    good = f[0] >= base[0] + 5 and f[0] > p95
    if 'reference' not in nm: ok_all = ok_all and good
    say(f'## {nm} — {base[2]} starts')
    say(f'  every day {base[0]:.0f} % (median {base[1]:.0f} flag days) | filter {f[0]:.0f} % (median {f[1]:.0f}) | gain {f[0]-base[0]:+.0f} points | random day sets: mean {np.mean(rnd):.0f} %, 95th pct {p95:.0f} % | {"meets the bar" if good else "does NOT meet the bar"}')
    for lab, ds in (('small gap only', small), ('not expiry week only', noex)):
        r_ = rate(lo, hi, ds); say(f'  {lab}: {r_[0]:.0f} % ({r_[0]-base[0]:+.0f})')
    q = K[(K.date >= lo) & (K.date <= hi)]; a = q[q.date.isin(filt)].R; b = q[~q.date.isin(filt)].R
    say(f'  net R per flag: filter days {a.mean():+.3f} (n {len(a)}) | other days {b.mean():+.3f} (n {len(b)})'); say()
say(f"VERDICT: {'CONFIRMED' if ok_all else 'NOT CONFIRMED'} — the day filter on 2011-08 → 2021-10, the years it was not chosen on")
open(OUT, 'w').write('\n'.join(L) + '\n')
