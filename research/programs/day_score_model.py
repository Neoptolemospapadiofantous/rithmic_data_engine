#!/usr/bin/env python3
"""day_score_model.py — research/preregistered/2026-12-06_day_score_model.md. Read-only research.
A walk-forward ridge score of the flag day from readings known at 09:30. → out/day_score_model.txt"""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
src = open(f'{ROOT}/research/programs/range_sizing_flags.py').read(); src = src[:src.index("act = rng_.reindex(pred.index)")]
exec(src.replace('range_sizing_flags.txt', 'day_score_model.txt'))      # F, S, atr, gapx, opex(), FE, rel, vix, on, rng_
L.clear(); OUT = f'{ROOT}/research/programs/out/day_score_model.txt'
import statistics as St
gap = S.open - S.close.shift(1); sg = np.sign(gap); yb = (S.close - S.open).shift(1); yr = (S.high - S.low).shift(1)
ypos = ((S.close - S.low) / (S.high - S.low)).shift(1); m50 = S.close.rolling(50).mean().shift(1); pc = S.close.shift(1)
D = pd.DataFrame({'gapx': gapx, 'gap_up': (sg > 0).astype(float), 'opex': [float(opex(int(d))) for d in S.index], 'yrng': yr / atr, 'yeff': yb.abs() / yr,
                  'ypos_g': np.where(sg > 0, ypos, 1 - ypos), 'trend_g': (pc - m50) / atr * sg, 'on': pd.Series(on, index=S.index) / atr, 'vix': np.log(vix),
                  'rel': rel.reindex(S.index)}, index=S.index)
wd = pd.Series([dt.date(d // 10000, d // 100 % 100, d % 100).weekday() for d in S.index], index=S.index)
for k, nm in enumerate(('mon', 'tue', 'wed', 'thu')): D[nm] = (wd == k).astype(float)
K = F[F.risk <= 40.0]; dayR = K.groupby('date').R.sum(); BY = {int(d): g_.net.tolist() for d, g_ in K.groupby('date')}; FD = sorted(BY)
T = D.join(dayR.rename('y'), how='inner').dropna(); COLS_ = [c for c in T.columns if c != 'y']
take = {}; last_w = None
for y in range(2016, 2027):
    tr = T[T.index < y * 10000]; te = T[(T.index >= y * 10000) & (T.index < (y + 1) * 10000)]
    if len(tr) < 400 or not len(te): continue
    lo_, hi_ = tr.y.quantile(0.01), tr.y.quantile(0.99); sc = StandardScaler().fit(tr[COLS_]); m = Ridge(alpha=10.0).fit(sc.transform(tr[COLS_]), tr.y.clip(lo_, hi_))
    cut = float(np.median(m.predict(sc.transform(tr[COLS_])))); p = m.predict(sc.transform(te[COLS_]))
    for d, v in zip(te.index, p): take[int(d)] = bool(v > cut)
    last_w = sorted(zip(COLS_, m.coef_), key=lambda z: -abs(z[1]))
MODEL = {d for d, v in take.items() if v}
small = {int(d) for d in S.index if gapx[d] < gapx.rolling(250).median().shift(1)[d]}; FILT = {d for d in small if not opex(d)}
PLAN = dict(room=2000.0, lock=100.0, target=3000.0, dll=1200.0)
def ev(i, days):
    bal = 0.0; floor = -PLAN['room']; n = 0
    for d in FD[i:]:
        if days is not None and d not in days: continue
        n += 1; day = 0.0; hit = False
        for p in BY[d]:
            day += p * 40.0
            if day <= -PLAN['dll']: day = -PLAN['dll']; break
            if bal + day >= PLAN['target']: hit = True; break
        bal += day
        if hit: return 1, n
        if bal <= floor: return 0, n
        floor = max(floor, min(bal - PLAN['room'], PLAN['lock']))
    return None, n
def rate(lo_, hi_, days):
    x = [ev(i, days) for i, d in enumerate(FD) if lo_ <= d <= hi_]; done = [a for a in x if a[0] is not None]
    return 100 * sum(a[0] for a in done) / max(1, len(done))
say('# A regression score for the day — research/preregistered/2026-12-06_day_score_model.md'); say()
say(f'{len(take)} flag days scored out of sample 2016-26; the model trades {100 * len(MODEL) / len(take):.0f} % of them (the two-rule filter trades {100 * sum(d in FILT for d in take) / len(take):.0f} %).'); say()
rng = np.random.default_rng(20261206); ok_all = True
for lo_, hi_, nm in ((20160101, 20181231, '2016-18'), (20190101, 20211031, '2019-21'), (20211126, 20260930, '2021-26')):
    base = rate(lo_, hi_, None); mo = rate(lo_, hi_, MODEL); fi = rate(lo_, hi_, FILT)
    pool = [d for d in FD if d >= lo_ and d in take]; nk = sum(d in MODEL for d in pool)
    rnd = [rate(lo_, hi_, set(rng.choice(pool, nk, replace=False).tolist())) for _ in range(200)]; p95 = float(np.percentile(rnd, 95))
    good = mo >= base + 5 and mo > p95; ok_all = ok_all and good
    k = K[(K.date >= lo_) & (K.date <= hi_)]; a = k[k.date.isin(MODEL)].R; b = k[~k.date.isin(MODEL)].R
    say(f'## {nm}: every day {base:.0f} % | model days {mo:.0f} % ({mo - base:+.0f}) | two-rule filter {fi:.0f} % ({fi - base:+.0f}) | random day sets 95th pct {p95:.0f} % | {"meets the bar" if good else "does NOT meet the bar"}')
    say(f'   net R per flag: model days {a.mean():+.3f} (n {len(a)}) | skipped days {b.mean():+.3f} (n {len(b)})')
say(); say('Weights in the last fit (standardised, largest first): ' + ' · '.join(f'{n} {w:+.3f}' for n, w in last_w))
say(); say(f"VERDICT: {'PASS' if ok_all else 'FAIL'} — a walk-forward regression score for the flag day")
open(OUT, 'w').write('\n'.join(L) + '\n')
