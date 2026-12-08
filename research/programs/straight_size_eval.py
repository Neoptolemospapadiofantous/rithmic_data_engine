#!/usr/bin/env python3
"""straight_size_eval.py — research/preregistered/2026-12-08_straight_size_eval.md. Read-only research.
Evaluation pass rate when the flags are sized by the straight-path tag. → out/straight_size_eval.txt"""
import os, calendar, datetime as dt, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); src = open(f'{PR}/calm_ema_flags.py').read(); exec(src[:src.index("say('# Flags taken while")])
OUT = f'{ROOT}/research/programs/out/straight_size_eval.txt'; LN.clear()
TARGET, ROOM, LOCK, DLL, H = 3000.0, 2000.0, 100.0, 1200.0, 120

def tag(W):                                          # 1 STRAIGHT / 0 REST per flag of F, walk-forward over the classified flags
    v = np.array([(lambda m: m[0] if m else np.nan)(measures(epoch(t.date, t.hhmm), t.sg, W)) for t in F.itertuples()])
    out = np.zeros(len(F), int); ok = np.where(~np.isnan(v))[0]
    for n, i in enumerate(ok):
        if n >= WIN and v[i] > np.quantile(v[ok[n - WIN:n]], 1 - Q): out[i] = 1
    return out
F['t90'] = tag(90); F['t30'] = tag(30); F['risk'] = (F.entry - F.stop).abs()
# the live day filter (as scripts/gap_limit_refresh.sh: |09:30 open − prior RTH close| under the 250-session median of gap ÷ ATR14)
m = (B.ep % 86400) // 60; Rb = B[(m >= 570) & (m <= 959)].assign(dd=lambda x: x.ep // 86400, o=np.nan)
O = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1], names=['ep', 'o']); Rb = Rb.merge(O, on='ep', suffixes=('_x', '')); g = Rb.groupby('dd')
SN = pd.DataFrame({'open': g.o.first(), 'high': g.h.max(), 'low': g.l.min(), 'close': g.c.last(), 'n': g.c.size()})
SN['d'] = [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in SN.index]; SN = SN[SN.n >= 200].set_index('d')
SN['gapx'] = (SN.open - SN.close.shift(1)).abs() / (SN.high - SN.low).rolling(14).mean().shift(1); SN['med'] = SN.gapx.rolling(250).median().shift(1)
def opex(d):
    x = dt.date(d // 10000, d // 100 % 100, d % 100); fr = [w[calendar.FRIDAY] for w in calendar.monthcalendar(x.year, x.month) if w[calendar.FRIDAY]][2]
    f = dt.date(x.year, x.month, fr); return f - dt.timedelta(days=4) <= x <= f
fomc = {int(l.split()[0].replace('-', '')) for l in open(f'{ROOT}/config/skip_days/fomc.txt') if l.strip() and l[0].isdigit()}
small = set(SN.index[SN.gapx < SN.med])
F['live'] = (F.hhmm <= '11:00') & (F.risk <= 40) & F.date.isin(small) & ~F.date.map(opex) & ~F.date.isin(fomc)
SESS = [d for d in SN.index if d >= 20200102]; IDX = {d: i for i, d in enumerate(SESS)}
STARTS = [d for d in SESS if d <= 20260630]; E1 = [d for d in STARTS if d <= 20221231]; E2 = [d for d in STARTS if d >= 20230101]

def days(T, slip, tagcol, hi, lo, labels=None):
    """{date: [$ per flag in order]} — tagged flags at hi NQ, the rest at lo NQ (0 = skipped)"""
    net = (T.pts - 0.25 - 0.25 * slip - 0.25 * slip * (T.reason == 'stop')).values; tg = T[tagcol].values if labels is None else labels; out = {}
    for d, p, k in zip(T.date.values, net, tg):
        q = hi if k else lo
        if q: out.setdefault(int(d), []).append(p * 20.0 * q)
    return out
def attempt(i, dd):
    bal = 0.0; floor = -ROOM
    for k in range(i, min(i + H, len(SESS))):
        day = 0.0
        for u in dd.get(SESS[k], ()):
            day += u
            if day <= -DLL: day = -DLL; break
            if bal + day >= TARGET: return 1, k - i + 1
        bal += day
        if bal <= floor: return 0, k - i + 1
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
def rate(starts, dd):
    r = [attempt(IDX[s], dd) for s in starts]; fin = [x for x in r if x[0] is not None]; ps = [x[1] for x in fin if x[0] == 1]
    return (len(ps) / max(1, len(fin)), S.median(ps) if ps else float('nan'), 1 - len(fin) / len(r))

say('# Sizing the evaluation\'s flags by the straight-path tag — research/preregistered/2026-12-08_straight_size_eval.md')
LV = F[F.live & (F.date >= 20200102)].reset_index(drop=True); AL = F[F.date >= 20200102].reset_index(drop=True)
say(f'starts {len(STARTS)} (2020-22 {len(E1)}, 2023-26 {len(E2)}) · live-filtered flags since 2020: {len(LV)} (STRAIGHT 90: {int(LV.t90.sum())}, 30: {int(LV.t30.sum())}) · unfiltered {len(AL)}')
VAR = {'A90 straight 2 / rest 1': ('t90', 2, 1), 'B90 straight 2 / rest skipped': ('t90', 2, 0), 'A30 straight 2 / rest 1': ('t30', 2, 1), 'B30 straight 2 / rest skipped': ('t30', 2, 0)}
def line(lab, T, slip, col, hi, lo):
    dd = days(T, slip, col, hi, lo); a, e1, e2 = rate(STARTS, dd), rate(E1, dd), rate(E2, dd)
    say(f'  {lab:<32} pass {100*a[0]:4.1f}% (2020-22 {100*e1[0]:4.1f}%, 2023-26 {100*e2[0]:4.1f}%) · median sessions to pass {a[1]:4.0f} · unfinished {100*a[2]:3.0f}% · evaluations per pass {1/max(a[0],1e-9):.1f}')
    return a, e1, e2
say('\n## Live-filtered list, 1 tick'); base = line('BASE every flag 2 NQ', LV, 1, 't90', 2, 2); res = {k: line(k, LV, 1, *v) for k, v in VAR.items()}
say('\n## Live-filtered list, 2 ticks'); base2 = line('BASE every flag 2 NQ', LV, 2, 't90', 2, 2); res2 = {k: line(k, LV, 2, *v) for k, v in VAR.items()}
say('\n## Unfiltered list, 1 tick (not judged)'); line('BASE every flag 2 NQ', AL, 1, 't90', 2, 2)
for k, v in VAR.items(): line(k, AL, 1, *v)
say('\n## Control: the same number of tagged flags per year, chosen at random (200 draws)')
rng_ = np.random.default_rng(11); yr = LV.date.values // 10000; npass = 0
for k, (col, hi, lo) in VAR.items():
    ctl = []
    for _ in range(200):
        lab = np.zeros(len(LV), int)
        for y in np.unique(yr):
            ix = np.where(yr == y)[0]; lab[rng_.choice(ix, int(LV[col].values[ix].sum()), replace=False)] = 1
        ctl.append(rate(STARTS, days(LV, 1, col, hi, lo, lab))[0])
    a, e1, e2 = res[k]; beat = float(np.mean(np.array(ctl) < a[0]))
    ch = [a[0] - base[0][0] >= 0.05, e1[0] > base[1][0] and e2[0] > base[2][0], res2[k][0][0] > base2[0][0], beat >= 0.95, a[1] <= 2 * base[0][1]]
    ok = all(ch); npass += ok
    say(f'  {k:<32} control median {100*np.median(ctl):4.1f}% (5-95 %: {100*np.quantile(ctl,.05):4.1f}-{100*np.quantile(ctl,.95):4.1f}) · beats {100*beat:3.0f}% of controls · checks [{"".join("Y" if x else "n" for x in ch)}] → {"PASS" if ok else "FAIL"}')
say('\nChecks: [+5 points over BASE | both eras | 2 ticks | beats 95 % of random tags | sessions to pass ≤ 2× BASE]')
say(f'VERDICT: {"PASS" if npass else "FAIL"} {npass} of 4 — sizing the evaluation\'s flags by the straight-path tag')
open(OUT, 'w').write('\n'.join(LN) + '\n')
