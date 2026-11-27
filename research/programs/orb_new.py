#!/usr/bin/env python3
"""orb_new.py — research/preregistered/2026-11-08_test_all_round.md T1. Read-only. ORB 5/15/30 × direction filter × stop × target, NQ 1m."""
import math, numpy as np, pandas as pd
from numba import njit
ROOT = '/home/theone/Desktop/rithmic_engine'; COST = 0.25
A = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
d = pd.to_datetime(A.t, unit='s'); A['date'] = d.dt.strftime('%Y%m%d').astype(int); A['m'] = d.dt.hour * 60 + d.dt.minute
R = A[(A.m >= 570) & (A.m < 960)].reset_index(drop=True)
close16 = R.groupby('date').c.last(); prevc = close16.shift(1)
earn = set()
for ln in open(f'{ROOT}/research/programs/inputs_earnings/megacap_earnings_edgar.txt'):
    if ln[:1].isdigit():
        ts = ln.split(',')[0]; dd = int(ts[:10].replace('-', '')); hh = int(ts[11:13])
        earn.add(dd if hh < 10 else -dd)   # before 09:30 → that day; after the close → the next session (resolved below)
days = sorted(R.date.unique()); nxt = dict(zip(days, days[1:])); skip = set()
for e in earn:
    if e > 0: skip.add(e)
    elif -e in nxt: skip.add(nxt[-e])
starts = np.r_[0, np.flatnonzero(np.diff(R.date.values)) + 1]; ends = np.r_[starts[1:], len(R)]
o, h, l, c, m = R.o.values, R.h.values, R.l.values, R.c.values, R.m.values.astype(np.int64)
dd = R.date.values[starts]; gap = np.array([R.o.values[s] - prevc.get(x, np.nan) for s, x in zip(starts, dd)]); sk = np.array([x in skip for x in dd])

@njit(cache=True)
def run(o, h, l, c, m, starts, ends, gap, sk, orm, dirf, stopm, tgtm, out):
    n = 0
    for k in range(len(starts)):
        a, b = starts[k], ends[k]
        if sk[k] or np.isnan(gap[k]) or b - a < 300: continue
        hi = -1e18; lo = 1e18; i = a
        while i < b and m[i] < 570 + orm: hi = max(hi, h[i]); lo = min(lo, l[i]); i += 1
        if i >= b or hi <= lo: continue
        rng = hi - lo; gs = 1 if gap[k] > 0 else (-1 if gap[k] < 0 else 0)
        tl = hi + 0.25; ts = lo - 0.25
        while i < b and m[i] < 690:
            up = h[i] >= tl; dn = l[i] <= ts
            if up and dn: break
            if up or dn:
                d = 1 if up else -1
                if dirf == 1 and d != gs: break
                if dirf == 2 and d != -gs: break
                e = tl if up else ts
                if (up and o[i] > tl) or (dn and o[i] < ts): e = o[i]
                st = (lo - 0.25 if d == 1 else hi + 0.25) if stopm == 0 else ((hi + lo) / 2.0 - 0.25 * d)
                risk = d * (e - st)
                if risk <= 0.25: break
                tg = e + d * tgtm * rng if tgtm > 0 else np.nan
                x = np.nan; kind = 3; xm = m[i]
                if (d == 1 and l[i] <= st) or (d == -1 and h[i] >= st): x = st; kind = 1
                j = i + 1
                while np.isnan(x) and j < b:
                    if m[j] >= 955: x = o[j]; xm = m[j]; break
                    if (d == 1 and l[j] <= st) or (d == -1 and h[j] >= st): x = st; kind = 1; xm = m[j]; break
                    if tgtm > 0 and ((d == 1 and h[j] >= tg + 0.25) or (d == -1 and l[j] <= tg - 0.25)): x = tg; kind = 2; xm = m[j]; break
                    j += 1
                if np.isnan(x): x = c[b - 1]; xm = m[b - 1]
                # flipped control: same entry, opposite direction, same distances
                d2 = -d; st2 = e - d2 * risk; tg2 = e + d2 * tgtm * rng if tgtm > 0 else np.nan; x2 = np.nan; j = i + 1
                if (d2 == 1 and l[i] <= st2) or (d2 == -1 and h[i] >= st2): x2 = st2
                while np.isnan(x2) and j < b:
                    if m[j] >= 955: x2 = o[j]; break
                    if (d2 == 1 and l[j] <= st2) or (d2 == -1 and h[j] >= st2): x2 = st2; break
                    if tgtm > 0 and ((d2 == 1 and h[j] >= tg2 + 0.25) or (d2 == -1 and l[j] <= tg2 - 0.25)): x2 = tg2; break
                    j += 1
                if np.isnan(x2): x2 = c[b - 1]
                out[n, 0] = k; out[n, 1] = d; out[n, 2] = d * (x - e); out[n, 3] = risk; out[n, 4] = d2 * (x2 - e); out[n, 5] = kind; out[n, 6] = m[i]; out[n, 7] = xm; n += 1
                break
            i += 1
    return n

def t(x): return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
rows = []
for orm in (5, 15, 30):
    for dirf, dn in ((0, 'any'), (1, 'gap side'), (2, 'against gap')):
        for stopm, sn in ((0, 'other side'), (1, 'midpoint')):
            for tgtm, tn in ((1.0, '1x range'), (2.0, '2x range'), (0.0, 'hold 15:55')):
                out = np.zeros((len(starts), 8)); n = run(o, h, l, c, m, starts, ends, gap, sk, orm, dirf, stopm, tgtm, out)
                T = pd.DataFrame(out[:n], columns=['k', 'd', 'pts', 'risk', 'flip', 'kind', 'entry_m', 'exit_m']); T['date'] = dd[T.k.astype(int)]
                T['R'] = (T.pts - COST) / T.risk; T['Rf'] = (T.flip - COST) / T.risk; T['usd'] = 20 * (T.pts - COST)
                D = T[T.date <= 20191231]; C = T[T.date >= 20200101]; Z = T[T.date >= 20250101]
                rows.append(dict(orb=orm, dir=dn, stop=sn, tgt=tn, tr_yr=len(T) / 16.35, win=100 * (T.pts > COST).mean(), R_dis=D.R.mean(), R_con=C.R.mean(), t_con=t(C.R),
                                 R_2526=Z.R.mean(), flip_dis=D.Rf.mean(), flip_con=C.Rf.mean(), usd_yr_dis=D.usd.sum() / 9.5, usd_yr_con=C.usd.sum() / 6.85))
G = pd.DataFrame(rows)
G['pass'] = (G.R_dis >= 0.10) & (G.R_con >= 0.10) & (G.t_con >= 2) & (G.R_dis > G.flip_dis) & (G.R_con > G.flip_con) & (G.tr_yr >= 50)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 100)
print(f'54 ORB cells, NQ 1m 2010-07 → 2026-11, one trade a day, earnings mornings skipped, cost 0.25 pts. Confirmation > 0 in {100*(G.R_con>0).mean():.0f}% of cells; rank corr discovery→confirmation {G.R_dis.rank().corr(G.R_con.rank()):+.2f}')
print(G.sort_values('R_dis', ascending=False).round(3).to_string(index=False))
best = G.sort_values('R_dis', ascending=False).iloc[0]
print(f'\nDISCOVERY-BEST: ORB {best.orb} · {best.dir} · stop {best.stop} · target {best.tgt} → confirmation {best.R_con:+.3f} R (t {best.t_con:+.1f}), flipped {best.flip_con:+.3f}; PASS {bool(best["pass"])}')
print('by direction filter (mean over cells): ' + ', '.join(f'{k}: dis {v.R_dis.mean():+.3f} con {v.R_con.mean():+.3f}' for k, v in G.groupby('dir')))
print('by target: ' + ', '.join(f'{k}: dis {v.R_dis.mean():+.3f} con {v.R_con.mean():+.3f}' for k, v in G.groupby('tgt')))
print('by ORB length: ' + ', '.join(f'{k}m: dis {v.R_dis.mean():+.3f} con {v.R_con.mean():+.3f}' for k, v in G.groupby('orb')))
print(f'cells passing: {int(G["pass"].sum())}')
G.to_csv(f'{ROOT}/research/programs/out/orb_new.csv', index=False)
# dump the passing cells' trades (for per-year and the combined book)
for _, g in G[G['pass']].iterrows():
    tg = {'1x range': 1.0, '2x range': 2.0, 'hold 15:55': 0.0}[g.tgt]
    out = np.zeros((len(starts), 8)); n = run(o, h, l, c, m, starts, ends, gap, sk, int(g.orb), {'any': 0, 'gap side': 1, 'against gap': 2}[g.dir], 0 if g.stop == 'other side' else 1, tg, out)
    T = pd.DataFrame(out[:n], columns=['k', 'd', 'pts', 'risk', 'flip', 'kind', 'entry_m', 'exit_m']); T['date'] = dd[T.k.astype(int)]
    T.to_csv(f'{ROOT}/research/programs/out/orb_new_{int(g.orb)}_{g.tgt.replace(" ", "").replace(":", "")}.csv', index=False)
