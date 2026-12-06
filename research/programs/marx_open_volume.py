#!/usr/bin/env python3
"""marx_open_volume.py — research/preregistered/2026-12-06_marx_open_volume.md. Read-only research.
A: Marx (2026) opening-range rule with opening-candle direction and relative opening volume, on NQ. B: his day selection on our flags."""
import statistics as St
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/marx_open_volume.txt'; L = []
def say(s=''): print(s, flush=True); L.append(s)
X = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(6), names=['t', 'o', 'h', 'l', 'c', 'v'])
ts = pd.to_datetime(X.t, unit='s'); X['d'] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).values; X['m'] = (ts.dt.hour * 60 + ts.dt.minute).values
X = X[(X.m >= 570) & (X.m < 960) & (ts.dt.weekday < 5)]
rows = []; DAYS = {}
for d, g in X.groupby('d'):
    a = g[['m', 'o', 'h', 'l', 'c', 'v']].values
    if len(a) < 200: continue
    op = a[a[:, 0] < 575]
    if len(op) < 5: continue
    DAYS[int(d)] = a
    rows.append(dict(d=int(d), o=op[0, 1], c5=op[-1, 4], hi=op[:, 2].max(), lo=op[:, 3].min(), v4=op[op[:, 0] >= 571][:, 5].sum(), open=a[0, 1], close=a[-1, 4]))
S = pd.DataFrame(rows).set_index('d'); S['rv4'] = S.v4 / S.v4.rolling(14).mean().shift(1); S['kr'] = np.sign(S.c5 - S.o); S['gap'] = np.sign(S.open - S.close.shift(1))
def orb(d, side):
    a = DAYS[d]; r = S.loc[d]; rng = r.hi - r.lo
    if side == 0 or not rng > 0: return None
    trig, stop = (r.hi, r.lo) if side > 0 else (r.lo, r.hi); ent = None
    for m, o, h, l, c, v in a[a[:, 0] >= 575]:
        if ent is None:
            if m > 690: return None
            if (side > 0 and h >= trig) or (side < 0 and l <= trig):
                ent = max(trig, o) if side > 0 else min(trig, o)
                if (side > 0 and l <= stop) or (side < 0 and h >= stop): return (side * (stop - ent) - 0.75) / rng      # same bar back through the range
            continue
        if (side > 0 and l <= stop) or (side < 0 and h >= stop): return (side * (stop - ent) - 0.75) / rng
        if m >= 955: return (side * (c - ent) - 0.5) / rng
    return None if ent is None else (side * (a[-1, 4] - ent) - 0.5) / rng
say('# Marx (2026): opening-candle direction and opening volume — research/preregistered/2026-12-06_marx_open_volume.md'); say()
say('## Part A — the opening-range rule on NQ (futures volume; net R = net points ÷ the 5-minute range)')
T = S.dropna(subset=['rv4']).copy(); T['R_c'] = [orb(d, int(k)) for d, k in zip(T.index, T.kr)]; T['R_g'] = [orb(d, int(k)) if k == k else None for d, k in zip(T.index, T.gap.fillna(0))]
def st(x):
    x = x.dropna(); n = len(x)
    return (n, x.mean(), x.mean() / (x.std(ddof=1) / np.sqrt(n)), 100 * (x > 0).mean()) if n > 2 else (n, float('nan'), float('nan'), float('nan'))
okA = True
for lo, hi, nm in ((20110101, 20141231, '2011-14'), (20150101, 20191231, '2015-19'), (20200101, 20261231, '2020-26')):
    q = T[(T.index >= lo) & (T.index <= hi)]; a = st(q[q.rv4 >= 1].R_c); b = st(q[q.rv4 < 1].R_c); g_ = st(q[q.rv4 >= 1].R_g)
    okA = okA and a[1] > 0 and a[2] >= 2 and a[1] > b[1]
    say(f'  {nm}: RV4 ≥ 1, candle side: n {a[0]}, {a[1]:+.3f} R, t {a[2]:+.2f}, {a[3]:.0f} % winners | RV4 < 1: n {b[0]}, {b[1]:+.3f} R, t {b[2]:+.2f} | RV4 ≥ 1 on the gap side: n {g_[0]}, {g_[1]:+.3f} R, t {g_[2]:+.2f}')
say(f"  → Part A {'PASS' if okA else 'FAIL'}"); say()

F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['risk'] = (F.entry - F.stop).abs(); F['net'] = F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop'); F['em'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int)
say(f'## Part B — his day selection on our flags ({int((F.em < 575).sum())} of {len(F)} flags were entered before 09:35 and are left out of every row)')
K = F[(F.risk <= 40.0) & (F.em >= 575)]; BY = {int(d): g_.net.tolist() for d, g_ in K.groupby('date')}; FD = sorted(BY)
PLAN = dict(room=2000.0, lock=100.0, target=3000.0, dll=1200.0)
def ev(i, days):
    bal = 0.0; floor = -PLAN['room']
    for d in FD[i:]:
        if days is not None and d not in days: continue
        day = 0.0; hit = False
        for p in BY[d]:
            day += p * 40.0
            if day <= -PLAN['dll']: day = -PLAN['dll']; break
            if bal + day >= PLAN['target']: hit = True; break
        bal += day
        if hit: return 1
        if bal <= floor: return 0
        floor = max(floor, min(bal - PLAN['room'], PLAN['lock']))
    return None
def rate(lo, hi, days):
    x = [ev(i, days) for i, d in enumerate(FD) if lo <= d <= hi]; x = [a for a in x if a is not None]; return 100 * sum(x) / max(1, len(x))
SETS = {'B1 opening volume ≥ its 14-session mean': {int(d) for d in S.index[S.rv4 >= 1]}, 'B2 opening candle with the gap': {int(d) for d in S.index[(S.kr == S.gap) & (S.kr != 0)]}}
SETS['B3 both'] = SETS['B1 opening volume ≥ its 14-session mean'] & SETS['B2 opening candle with the gap']
rng = np.random.default_rng(20261206); wins = []
PERS = ((20110801, 20161231, '2011-16'), (20170101, 20211031, '2017-21'), (20211126, 20260930, '2021-26'))
base = [rate(lo, hi, None) for lo, hi, _ in PERS]; say('  every day: ' + ' · '.join(f'{p[2]} {b:.0f} %' for p, b in zip(PERS, base)))
for nm, ds in SETS.items():
    good = True; parts = []
    for (lo, hi, pn), b in zip(PERS, base):
        r = rate(lo, hi, ds); pool = [d for d in FD if d >= lo]; nk = sum(d in ds for d in pool)
        p95 = float(np.percentile([rate(lo, hi, set(rng.choice(pool, nk, replace=False).tolist())) for _ in range(200)], 95))
        good = good and r >= b + 5 and r > p95; parts.append(f'{pn} {r:.0f} % ({r - b:+.0f}; random 95th pct {p95:.0f} %)')
    q = K[K.date.isin(ds)]; z = K[~K.date.isin(ds)]
    if good: wins.append(nm)
    say(f"  {nm} — trades {100 * len(set(FD) & ds) / len(FD):.0f} % of flag days: " + ' · '.join(parts) + f" | net R per flag {(q.net / q.risk).mean():+.3f} against {(z.net / z.risk).mean():+.3f} | {'RECOMMENDED' if good else 'no'}")
say(); n_ = int(okA) + len(wins)
say(f"VERDICT: {'PASS ' + str(n_) + ' of 4' if n_ else 'FAIL 0 of 4'} — Marx (2026) opening-candle direction and opening volume: his rule on NQ, and his day selection on our flags")
open(OUT, 'w').write('\n'.join(L) + '\n')
