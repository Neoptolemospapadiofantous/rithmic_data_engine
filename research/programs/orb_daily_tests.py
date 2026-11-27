#!/usr/bin/env python3
"""orb_daily_tests.py — research/preregistered/2026-11-09_orb_daily_tests.md. Read-only. T1 split-size ORB, T2 near-zero gap skip, T3 third leg."""
import sys, math, numpy as np, pandas as pd
from numba import njit
ROOT = '/home/theone/Desktop/rithmic_engine'; COST = 0.25
S = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/48b92cb4-fc67-5ae4-a7b1-679085b46f05/scratchpad'
sys.path.insert(0, f'{ROOT}/research/programs'); import globex_mr as GM
A = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
d = pd.to_datetime(A.t, unit='s'); A['date'] = d.dt.strftime('%Y%m%d').astype(int); A['m'] = d.dt.hour * 60 + d.dt.minute
R = A[(A.m >= 570) & (A.m < 960)].reset_index(drop=True)
prevc = R.groupby('date').c.last().shift(1)
earn = set()
for ln in open(f'{ROOT}/research/programs/inputs_earnings/megacap_earnings_edgar.txt'):
    if ln[:1].isdigit():
        ts = ln.split(',')[0]; dd_ = int(ts[:10].replace('-', '')); hh = int(ts[11:13]); earn.add(dd_ if hh < 10 else -dd_)
days = sorted(R.date.unique()); nxt = dict(zip(days, days[1:])); skip = set()
for e in earn:
    if e > 0: skip.add(e)
    elif -e in nxt: skip.add(nxt[-e])
starts = np.r_[0, np.flatnonzero(np.diff(R.date.values)) + 1]; ends = np.r_[starts[1:], len(R)]
o, h, l, c, m = R.o.values, R.h.values, R.l.values, R.c.values, R.m.values.astype(np.int64)
dd = R.date.values[starts]; gap = np.array([R.o.values[s] - prevc.get(x, np.nan) for s, x in zip(starts, dd)]); sk = np.array([x in skip for x in dd])
SESS = [int(x) for x, a, b in zip(dd, starts, ends) if b - a >= 300]
ATR = GM.atr_series(GM.load('NQ'))
gapatr = {int(x): (g / ATR[int(x)] if int(x) in ATR and ATR[int(x)] > 0 else np.nan) for x, g in zip(dd, gap)}

@njit(cache=True)
def run(o, h, l, c, m, starts, ends, gap, sk, orm, out):
    n = 0
    for k in range(len(starts)):
        a, b = starts[k], ends[k]
        if sk[k] or np.isnan(gap[k]) or b - a < 300: continue
        hi = -1e18; lo = 1e18; i = a
        while i < b and m[i] < 570 + orm: hi = max(hi, h[i]); lo = min(lo, l[i]); i += 1
        if i >= b or hi <= lo: continue
        gs = 1 if gap[k] > 0 else (-1 if gap[k] < 0 else 0); tl = hi + 0.25; ts = lo - 0.25
        while i < b and m[i] < 690:
            up = h[i] >= tl; dn = l[i] <= ts
            if up and dn: break
            if up or dn:
                dr = 1 if up else -1; e = tl if up else ts
                if (up and o[i] > tl) or (dn and o[i] < ts): e = o[i]
                st = (hi + lo) / 2.0 - 0.25 * dr; risk = dr * (e - st)
                if risk <= 0.25: break
                x = np.nan; xm = m[i]
                if (dr == 1 and l[i] <= st) or (dr == -1 and h[i] >= st): x = st
                j = i + 1
                while np.isnan(x) and j < b:
                    if m[j] >= 955: x = o[j]; xm = m[j]; break
                    if (dr == 1 and l[j] <= st) or (dr == -1 and h[j] >= st): x = st; xm = m[j]; break
                    j += 1
                if np.isnan(x): x = c[b - 1]; xm = m[b - 1]
                out[n, 0] = k; out[n, 1] = dr; out[n, 2] = dr * (x - e); out[n, 3] = risk; out[n, 4] = m[i]; out[n, 5] = xm; out[n, 6] = gs; n += 1
                break
            i += 1
    return n

out = np.zeros((len(starts), 7)); n = run(o, h, l, c, m, starts, ends, gap, sk, 15, out)
O = pd.DataFrame(out[:n], columns=['k', 'dir', 'pts', 'risk', 'entry_m', 'exit_m', 'gs']); O['date'] = dd[O.k.astype(int)].astype(int)
O['with_gap'] = O.dir == O.gs; O['R'] = (O.pts - COST) / O.risk; O['usd1'] = 20 * (O.pts - COST); O['ga'] = O.date.map(gapatr)
chk = pd.read_csv(f'{ROOT}/research/programs/out/orb_new_15_hold1555.csv')
print(f'check: gap-side trades {int(O.with_gap.sum())} vs orb_new {len(chk)} (must match), any-side trades {len(O)}')

F = pd.read_csv(f'{S}/mg/R2_base_reenter_upto2.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['usd1'] = 20 * (F.pts - COST); F['entry_m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int); F['dir'] = np.where(F.side == 'LONG', 1, -1)
F['risk'] = (F.entry - F.stop).abs(); F['R'] = np.where(F.risk > 0, (F.pts - COST) / F.risk.where(F.risk > 0), np.nan); F['ga'] = F.date.map(gapatr)
G = {k: g for k, g in R[R.date.isin(set(F.date))].groupby('date')}
xm = []
for r in F.itertuples():
    g = G.get(r.date); e = 955
    if r.reason in ('stop', 'target') and g is not None:
        a_ = g[g.m > r.entry_m]
        hit = a_[(a_.l <= r.stop) | (a_.h >= r.tgt)] if r.dir > 0 else a_[(a_.h >= r.stop) | (a_.l <= r.tgt)]
        if len(hit): e = int(hit.m.iloc[0])
    xm.append(e)
F['exit_m'] = xm

PER = (('2010-19', 20100101, 20191231), ('2020-26', 20200101, 20261231))
def daily_first_come(legs):
    """legs: list of DataFrames with date, entry_m, exit_m, usd. First trade owns the account until it exits."""
    T = pd.concat([x[['date', 'entry_m', 'exit_m', 'usd']] for x in legs]).sort_values(['date', 'entry_m'])
    pnl = {}; busy_d, busy_until = None, -1
    for r in T.itertuples():
        if r.date == busy_d and r.entry_m < busy_until: continue
        if r.usd == 0: continue
        busy_d, busy_until = r.date, r.exit_m; pnl[r.date] = pnl.get(r.date, 0.0) + r.usd
    return pd.Series(pnl, dtype=float).sort_index()
def stats(s, lo, hi):
    sess = [x for x in SESS if lo <= x <= hi]; x = s[(s.index >= lo) & (s.index <= hi)].reindex(sess, fill_value=0.0)
    yrs = len(sess) / 245.0; eq = x.cumsum(); traded = set(s[(s.index >= lo) & (s.index <= hi)].index)
    idx = [i for i, dte in enumerate(sess) if dte in traded]; runs = np.diff(idx) - 1 if len(idx) > 1 else np.array([0])
    return dict(usd=x.sum() / yrs, dd=(eq.cummax() - eq).max(), neg=100 * (x.groupby(x.index // 100).sum() < 0).mean(),
                traded=100 * len(idx) / len(sess), idle_max=int(runs.max()), idle3=100 * (runs >= 3).mean())
def line(lab, s, pers=PER):
    out_ = []
    for p, lo, hi in pers:
        r = stats(s, lo, hi); out_.append(r)
        print(f'  {lab if p == pers[0][0] else "":44s} {p}: {r["usd"]:+8.0f} $/yr  DD {r["dd"]:6.0f}  losing months {r["neg"]:3.0f}%  days traded {r["traded"]:3.0f}%  longest wait {r["idle_max"]:2d}  waits≥3 {r["idle3"]:3.0f}%')
    return out_

print('\n=== T1 — ORB on every break, against-gap break at w units (1 NQ = 1 unit) ===')
base = None; ok_w = 0.0
for w in (0.0, 0.1, 0.2, 0.3, 0.5, 1.0):
    X = O.copy(); X['usd'] = np.where(X.with_gap, X.usd1, w * X.usd1)
    s = X[X.usd != 0].groupby('date').usd.sum(); r = line(f'ORB alone, w {w}', s)
    if w == 0: base = r
    elif all(r[i]['usd'] >= base[i]['usd'] and r[i]['dd'] <= 1.15 * base[i]['dd'] for i in range(2)): ok_w = w
    Fx = F.copy(); Fx['usd'] = Fx.usd1
    line(f'ORB w {w} + flags (first trade owns the day)', daily_first_come([X, Fx]))
ag = O[~O.with_gap]
print(f'  against-gap breaks alone: n {len(ag)}, R 2010-19 {ag[ag.date < 20200101].R.mean():+.3f}, 2020-26 {ag[ag.date >= 20200101].R.mean():+.3f}, 2025-26 {ag[ag.date >= 20250101].R.mean():+.3f}')
print(f'  T1 VERDICT: adopt w = {ok_w}' + (' (gap side only stays)' if ok_w == 0 else ''))

print('\n=== T2 — skip near-zero gaps ===')
for lab, X in (('ORB gap side', O[O.with_gap].copy()), ('flags arm F', F.copy())):
    X['usd'] = X.usd1
    for thr in (0.05, 0.10):
        small = X[X.ga.abs() < thr]; rs = [small[(small.date >= lo) & (small.date <= hi)].R for _, lo, hi in PER]
        full = X.groupby('date').usd.sum(); kept = X[~(X.ga.abs() < thr)].groupby('date').usd.sum()
        ddf = [stats(full, lo, hi)['dd'] for _, lo, hi in PER]; ddk = [stats(kept, lo, hi)['dd'] for _, lo, hi in PER]
        uf = [stats(full, lo, hi)['usd'] for _, lo, hi in PER]; uk = [stats(kept, lo, hi)['usd'] for _, lo, hi in PER]
        ok = thr == 0.05 and all(len(x) >= 30 and x.mean() <= 0 for x in rs) and all(ddk[i] <= ddf[i] for i in range(2))
        print(f'  {lab:13s} |gap| < {thr:.2f} ATR: n {len(rs[0])}/{len(rs[1])}  R {rs[0].mean():+.3f} / {rs[1].mean():+.3f}  | leg $/yr {uf[0]:+.0f}→{uk[0]:+.0f} / {uf[1]:+.0f}→{uk[1]:+.0f}  DD {ddf[0]:.0f}→{ddk[0]:.0f} / {ddf[1]:.0f}→{ddk[1]:.0f}'
              + (f'  → {"ADOPT" if ok else "keep the trades"}' if thr == 0.05 else '  (info)'))

print('\n=== T3 — a third leg for the quiet days (2011-07 → 2026-11, 1 NQ, legs summed) ===')
Xo = O[O.with_gap].copy(); Xo['usd'] = Xo.usd1; Fx = F.copy(); Fx['usd'] = Fx.usd1
core = daily_first_come([Xo, Fx])
L = {}
for nme in ('weak_day_long', 'so_cascade'):
    W = pd.read_csv(f'{ROOT}/data/readiness/reports/{nme}__full.wf_trades.csv'); L[nme] = (20 * (W.gross_pts - COST)).groupby(W.date).sum()
P3 = (('2011-26', 20110701, 20261231), ('2020-26', 20200101, 20261231))
line('flags + ORB', core, P3)
for lab, parts in (('+ weak_day_long', ['weak_day_long']), ('+ so_cascade', ['so_cascade']), ('+ both', ['weak_day_long', 'so_cascade'])):
    s = pd.concat([core] + [L[p] for p in parts], axis=1).fillna(0.0).sum(axis=1); s = s[s != 0]
    line(f'flags + ORB {lab}', s, P3)
