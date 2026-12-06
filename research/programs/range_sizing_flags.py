#!/usr/bin/env python3
"""range_sizing_flags.py — research/preregistered/2026-12-06_range_sizing_flags.md. Read-only research.
A walk-forward range forecast at 09:30 used to size / skip the evaluation's flags. → out/range_sizing_flags.txt"""
import statistics as St
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
ROOT = '/home/theone/Desktop/rithmic_engine'
src = open(f'{ROOT}/research/programs/day_filter_oos.py').read(); src = src[:src.index("small = {int(d)")]
exec(src.replace('day_filter_oos.txt', 'range_sizing_flags.txt'))      # F (flags), X (all bars), S (sessions), atr, gapx
L.clear(); OUT = f'{ROOT}/research/programs/out/range_sizing_flags.txt'
# ── features known at 09:30 ──
t = X.t.values; hi = X.h.values; lo = X.l.values; dd_of = {int(d): int(k) for k, d in zip(g.o.first().index, [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in g.o.first().index])}
on = []
for d in S.index:
    t0 = dd_of[int(d)] * 86400 + 570 * 60; a = np.searchsorted(t, t0 - 55800); b = np.searchsorted(t, t0)
    on.append(hi[a:b].max() - lo[a:b].min() if b > a else np.nan)
rng_ = S.high - S.low
V = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); V['d'] = pd.to_datetime(V.DATE).dt.strftime('%Y%m%d').astype(int); V = V.set_index('d').CLOSE
vix = pd.Series([V[V.index < d].iloc[-1] if (V.index < d).any() else np.nan for d in S.index], index=S.index)
FE = pd.DataFrame({'y': np.log(rng_), 'r1': np.log(rng_.shift(1)), 'r5': np.log(rng_.rolling(5).mean().shift(1)), 'r22': np.log(rng_.rolling(22).mean().shift(1)),
                   'gap': gapx, 'on': np.log(pd.Series(on, index=S.index).clip(lower=1.0)), 'vix': np.log(vix)}).dropna()
COLS_ = ['r1', 'r5', 'r22', 'gap', 'on', 'vix']; pred = pd.Series(dtype=float); rel = pd.Series(dtype=float); top3 = pd.Series(dtype=float)
for y in range(2014, 2027):
    tr = FE[FE.index < y * 10000]; te = FE[(FE.index >= y * 10000) & (FE.index < (y + 1) * 10000)]
    if len(tr) < 500 or not len(te): continue
    sc = StandardScaler().fit(tr[COLS_]); m = Ridge(alpha=1.0).fit(sc.transform(tr[COLS_]), tr.y)
    ptr = np.exp(m.predict(sc.transform(tr[COLS_]))); pte = pd.Series(np.exp(m.predict(sc.transform(te[COLS_]))), index=te.index)
    pred = pd.concat([pred, pte]); rel = pd.concat([rel, pte / np.median(ptr[-500:])]); top3 = pd.concat([top3, pd.Series(float(np.quantile(ptr[-500:], 2 / 3)), index=te.index)])
act = rng_.reindex(pred.index)
say('# Flags sized by a forecast of the day\'s range — research/preregistered/2026-12-06_range_sizing_flags.md'); say()
say(f'Forecast, out of sample 2014-26 ({len(pred)} sessions): correlation of forecast and real range {np.corrcoef(np.log(pred), np.log(act))[0, 1]:+.2f} (log), '
    f'against yesterday\'s range alone {np.corrcoef(FE.r1.reindex(pred.index), np.log(act))[0, 1]:+.2f}.')
q = pd.qcut(rel, 5, labels=False); say('Real range ÷ ATR14 by forecast fifth (low → high REL): ' + ' · '.join(f'{(act / atr.reindex(pred.index))[q == k].mean():.2f}' for k in range(5))); say()
# ── the evaluation with a size and a stop limit per day ──
PLAN = dict(room=2000.0, lock=100.0, target=3000.0, dll=1200.0)
FL = F[F.date.isin(pred.index)]; BYF = {int(d): list(zip(g_.net, g_.risk)) for d, g_ in FL.groupby('date')}; FD = sorted(BYF)
def ev(i, usd_of, cap_of, skip):
    bal = 0.0; floor = -PLAN['room']; n = 0
    for d in FD[i:]:
        if skip(d): continue
        n += 1; day = 0.0; hit = False; u = usd_of(d); cap = cap_of(d)
        for p, r in BYF[d]:
            if r > cap: continue
            day += p * u
            if day <= -PLAN['dll']: day = -PLAN['dll']; break
            if bal + day >= PLAN['target']: hit = True; break
        bal += day
        if hit: return 1, n
        if bal <= floor: return 0, n
        floor = max(floor, min(bal - PLAN['room'], PLAN['lock']))
    return None, n
def rate(lo_, hi_, v):
    x = [ev(i, *v) for i, d in enumerate(FD) if lo_ <= d <= hi_]; done = [a for a in x if a[0] is not None]; w = [a[1] for a in done if a[0] == 1]
    return 100 * len(w) / max(1, len(done)), (St.median(w) if w else float('nan'))
clip = lambda v: float(min(60.0, max(20.0, round(v / 2) * 2)))
VAR = {'BASE $40 a point, limit 40 pts': (lambda d: 40.0, lambda d: 40.0, lambda d: False),
       'V1 smaller on big days ($40 ÷ REL)': (lambda d: clip(40.0 / rel[d]), lambda d: 40.0, lambda d: False),
       'V2 skip the top third of forecasts': (lambda d: 40.0, lambda d: 40.0, lambda d: pred[d] >= top3[d]),
       'V3 bigger on big days ($40 × REL)': (lambda d: clip(40.0 * rel[d]), lambda d: 40.0, lambda d: False),
       'V4 stop limit 40 × REL points': (lambda d: 40.0, lambda d: 40.0 * rel[d], lambda d: False)}
PERS = ((20140101, 20171231, '2014-17'), (20180101, 20211031, '2018-21'), (20211126, 20260930, '2021-26'))
res = {nm: [rate(lo_, hi_, v) for lo_, hi_, _ in PERS] for nm, v in VAR.items()}
say(f"{'variant':<38} | " + ' | '.join(f'{p[2]} pass, median days' for p in PERS) + ' | vs BASE | rule'); wins = []
for nm, r in res.items():
    d_ = [r[k][0] - res['BASE $40 a point, limit 40 pts'][k][0] for k in range(3)]; good = nm[0] == 'V' and all(x >= 5 for x in d_)
    if good: wins.append(nm)
    say(f"{nm:<38} | " + ' | '.join(f'{a:5.0f}% {b:6.0f}' for a, b in r) + (' | ' + ' / '.join(f'{x:+.0f}' for x in d_) + f" | {'RECOMMENDED' if good else 'no'}" if nm[0] == 'V' else ' |'))
say(); say('Printed, not judged — net R per flag (stop ≤ 40 pts) by forecast third of the day (low / middle / high REL):')
K = FL[FL.risk <= 40.0].copy(); K['rel'] = K.date.map(rel)
for lo_, hi_, nm in PERS:
    k = K[(K.date >= lo_) & (K.date <= hi_)]; c1, c2 = k.rel.quantile(1 / 3), k.rel.quantile(2 / 3)
    parts = [k[k.rel <= c1], k[(k.rel > c1) & (k.rel <= c2)], k[k.rel > c2]]
    say(f'  {nm}: ' + ' / '.join(f'{p.R.mean():+.3f} R, {100 * (p.R > 0).mean():.0f} % win, avg stop {p.risk.mean():.1f} pts (n {len(p)})' for p in parts))
say(); say(f"VERDICT: {'PASS ' + str(len(wins)) + ' of 4 — ' + '; '.join(wins) if wins else 'FAIL 0 of 4'} — flags sized or skipped by a walk-forward range forecast, Lucid Pro 50K evaluation")
open(OUT, 'w').write('\n'.join(L) + '\n')
