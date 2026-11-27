#!/usr/bin/env python3
"""hold_unfilled_gap.py — research/preregistered/2026-11-27_hold_unfilled_gap.md. The 10:00 trade on the side of an unfilled gap: confirmation on RTY (unseen),
what the lead is made of on NQ / ES, and what it would do to the Lucid Pro plan."""
import os, glob, datetime as dt, statistics as S, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
DB = '/media/theone/381C48C51C48803C/databento_20261110'; C = f'{DB}/edge_lab_filled'; OUT = f'{PO}/hold_unfilled_gap.txt'; L = []
def say(s=''): print(s); L.append(s)
def day_table(B):       # B: columns d, m (ET minute), o h l c → per day: 09:30 open, prior RTH close, low / high 09:30-09:59, ATR14 (prior)
    R = B[(B.m >= 570) & (B.m < 960)]; g = R.groupby('d'); D = pd.DataFrame({'open': g.o.first(), 'close': g.c.last(), 'high': g.h.max(), 'low': g.l.min(), 'n': g.c.size(), 'm0': g.m.first()})
    D = D[(D.n >= 150) & (D.m0 <= 572)]; E = R[R.m < 600].groupby('d'); D['lo30'] = E.l.min(); D['hi30'] = E.h.max(); D['prev'] = D.close.shift(1)
    tr = np.maximum(D.high - D.low, np.maximum((D.high - D.prev).abs(), (D.low - D.prev).abs())); D['atr'] = tr.rolling(14).mean().shift(1); return D
def cache(sym):
    B = pd.read_csv(f'{C}/cache/{sym}.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
    B['d'] = pd.to_datetime(B.t, unit='s').dt.strftime('%Y%m%d').astype(int); B['m'] = ((B.t % 86400) // 60).astype(int); return day_table(B)
def rty():
    B = pd.read_csv(glob.glob(f'{DB}/rty_1m/*.zst')[0], usecols=['ts_event', 'open', 'high', 'low', 'close'])
    et = pd.to_datetime(B.ts_event, utc=True).dt.tz_convert('America/New_York'); B['d'] = (et.dt.year * 10000 + et.dt.month * 100 + et.dt.day).astype(int); B['m'] = (et.dt.hour * 60 + et.dt.minute).astype(int)
    return day_table(B.rename(columns={'open': 'o', 'high': 'h', 'low': 'l', 'close': 'c'}))
def trades(path, cost, D, min_gap=0.0):
    T = pd.read_csv(path); T = T[T.stop_pts > 0]; X = pd.DataFrame({'d': T.date.astype(int), 's': T.dir.astype(int), 'R': (T.gross_pts - cost) / T.stop_pts, 'pts': T.gross_pts - cost}).join(D, on='d')
    X = X[X.prev.notna() & X.lo30.notna()].reset_index(drop=True); gap = X.open - X.prev; side = (np.sign(gap) == X.s) & (gap.abs() >= min_gap * X.atr.fillna(np.inf) if min_gap > 0 else True)
    unf = np.where(X.s > 0, X.lo30 > X.prev, X.hi30 < X.prev); X['cls'] = np.where(side & unf, 'UNFILLED', np.where(side, 'FILLED', 'AGAINST')); X['G'] = X.cls == 'UNFILLED'; return X
rng = np.random.default_rng(20261127)
def pdrop(R, k, n_s=5000):
    n = int(k.sum()); obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(n_s)
    for q in range(n_s): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
say(__doc__.strip().splitlines()[0])
# ---- A: RTY
DR = rty(); XR = trades(f'{PO}/hold_xmkt/reports/hold_rty.wf_trades.csv', 0.20, DR); k = XR.G.values; Rv = XR.R.values; half = (XR.d <= XR.d.median()).values
d_all = Rv[k].mean() - Rv[~k].mean(); d1 = Rv[k & half].mean() - Rv[~k & half].mean(); d2 = Rv[k & ~half].mean() - Rv[~k & ~half].mean(); p = pdrop(Rv, k)
c1 = k.sum() >= 30 and (~k).sum() >= 30; c2 = d_all > 0 and d1 > 0 and d2 > 0; c3 = p <= 0.10; conf = c1 and c2 and c3
say(); say(f'A — RTY (unseen): {len(XR)} trades {XR.d.min()} → {XR.d.max()} · kept {int(k.sum())} {Rv[k].mean():+.2f} R (win {100*(Rv[k] > 0).mean():.0f}%) · rest {int((~k).sum())} {Rv[~k].mean():+.2f} R (win {100*(Rv[~k] > 0).mean():.0f}%)')
say(f'    kept − rest {d_all:+.2f} R · first half {d1:+.2f} · second half {d2:+.2f} · random-drop p {p:.3f} → {"CONFIRMED" if conf else "NOT CONFIRMED"} [{"n" if not c1 else ""}{"s" if not c2 else ""}{"p" if not c3 else ""}]')
# ---- B: NQ / ES anatomy
DN = cache('NQ'); DE = cache('ES'); say(); say('B — what the lead is made of (descriptive):')
for lab, path, cost, D in (('NQ', f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv', 0.25, DN), ('ES', f'{PO}/hold_es_edge_lab/reports/hold_es.wf_trades.csv', 0.10, DE)):
    X = trades(path, cost, D)
    for pl, M in (('2010-19', X.d <= 20191231), ('2020-26', X.d >= 20200101)):
        say(f'  {lab} {pl}: ' + ' · '.join(f'{c} {int(((X.cls == c) & M).sum())} trades {X.R[(X.cls == c) & M].mean():+.2f} R win {100*(X.R[(X.cls == c) & M] > 0).mean():.0f}%' for c in ('UNFILLED', 'FILLED', 'AGAINST')))
    if lab == 'NQ':
        XN = X; yr = X.groupby([X.d // 10000, 'G']).R.mean().unstack(); pos = int((yr[True] > yr[False]).sum()); say(f'  NQ by year: kept beat rest in {pos} of {len(yr.dropna())} years · ' + ' '.join(f'{int(y)}:{a - b:+.1f}' for y, a, b in zip(yr.index, yr[True], yr[False]) if np.isfinite(a) and np.isfinite(b)))
        Xg = trades(path, cost, D, 0.1); kk = Xg.G.values; say(f'  NQ with a minimum gap of 0.1 ATR: kept {int(kk.sum())} {Xg.R[kk].mean():+.2f} R · rest {int((~kk).sum())} {Xg.R[~kk].mean():+.2f} R · 2010-19 {Xg.R[kk & (Xg.d <= 20191231)].mean() - Xg.R[~kk & (Xg.d <= 20191231)].mean():+.2f} · 2020-26 {Xg.R[kk & (Xg.d >= 20200101)].mean() - Xg.R[~kk & (Xg.d >= 20200101)].mean():+.2f}')
# ---- C: the plan
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
fp = F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop'); fl = {}
for d, x in zip(F.date.astype(int), fp): fl.setdefault(d, []).append(float(x))
def wf(pth): T = pd.read_csv(pth); return pd.DataFrame({'date': T.date.astype(int), 'pts': T.gross_pts - 0.25 - 0.50})
RP = f'{C}/out_filled/reports'; base = (fp * 2).groupby(F.date.astype(int)).sum()
for n_ in ('so_cascade', 'weak_day_long'): t = wf(f'{RP}/{n_}__full.wf_trades.csv'); base = base.add((t.pts * 2).groupby(t.date).sum(), fill_value=0)
H = pd.DataFrame({'d': XN.d, 'usd': (XN.pts - 0.50) * 2, 'G': XN.G})
def book(wG, wN): return {int(d): float(u) for d, u in base.add((H.usd * np.where(H.G, wG, wN)).groupby(H.d).sum(), fill_value=0).items()}
SESS = sorted(d for d in set(base.index) | set(H.d) if 20211126 <= d <= 20261105); IDX = {d: i for i, d in enumerate(SESS)}; Dd = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100)
def run_start(start, bk):
    i = IDX[start]; end = Dd(start) + dt.timedelta(days=365); stage = None; bal = floor = 0.0; cyc = []; npay = 0; spent = cash = 0.0; nev = 0; first = None
    while i < len(SESS) and Dd(SESS[i]) <= end:
        d = SESS[i]; i += 1
        if stage is None: stage = 'eval'; bal = 0.0; floor = -2000.0; spent += 103.2; nev += 1
        if stage == 'eval':
            day = 0.0; hit = False
            for p_ in fl.get(d, ()):
                day += p_ * 40.0
                if day <= -1200: day = -1200.0; break
                if bal + day >= 3000: hit = True; break
            bal += day
            if hit: stage = 'fund'; bal = 0.0; floor = -2000.0; cyc = []; npay = 0; continue
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - 2000, 100.0))
        else:
            u = max(bk.get(d, 0.0), -1200.0); bal += u; cyc.append(u)
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - 2000, 100.0)); prof = sum(cyc)
            if bal > 2100 and prof >= 500 and max(max(cyc), 0.0) <= 0.40 * prof:
                amt = min(2000.0 if npay == 0 else 2500.0, bal - 2100)
                if amt >= 500:
                    bal -= amt; npay += 1; cyc = []; cash += 0.9 * amt
                    if first is None: first = (Dd(d) - Dd(start)).days / 30.4
                    if npay >= 5: stage = None
    return first, cash - spent, nev
MAIN = [d for d in SESS if d <= 20251105]; say(); say(f'C — what it would do to the plan (descriptive; {len(MAIN)} starts, 1 tick, fee $103.20; funded = flags 1 + cascade 1 + weak-day 1 + the 10:00 trade as stated):')
for lab, wG, wN in (('BASE 1 MNQ always', 1, 1), ('SKIP 1 MNQ only on unfilled-gap days', 1, 0), ('TILT 2 MNQ on unfilled-gap days, 1 otherwise', 2, 1), ('2 MNQ always', 2, 2)):
    bk = book(wG, wN); r = [run_start(s, bk) for s in MAIN]; n = len(r); t = [x[0] for x in r if x[0] is not None]; s_ = pd.Series(bk).sort_index(); s2 = s_[s_.index >= 20200101]; e = s2.cumsum()
    e1 = [x for x, s in zip(r, MAIN) if s <= 20231231]; e2 = [x for x, s in zip(r, MAIN) if s >= 20240101]; p6 = lambda rr: 100 * sum(1 for x in rr if x[0] is not None and x[0] <= 6) / len(rr)
    say(f'  {lab:<46} first cash ≤6 mo {p6(r):3.0f}% (→ 2023 {p6(e1):.0f}%, 2024-25 {p6(e2):.0f}%) · median {S.median(t):.1f} mo · evaluations {sum(x[2] for x in r)/n:.1f} · 12-month net ${sum(x[1] for x in r)/n:+,.0f} · below zero {100*sum(1 for x in r if x[1] < 0)/n:.0f}% · 2020-26 ${s2.sum()/6.85:,.0f} a year, drawdown ${float((e.cummax() - e).max()):,.0f}')
say(); say('D — forward test registered: tag every 10:00 dry signal G / not-G from 2026-11-30; judge at 40 tagged trades (≥ 12 a side).')
say(); say(f'VERDICT: {"PASS" if conf else "FAIL"} — the unfilled-gap read is {"CONFIRMED" if conf else "NOT CONFIRMED"} on RTY (kept − rest {d_all:+.2f} R, p {p:.3f})')
open(OUT, 'w').write('\n'.join(L) + '\n')
