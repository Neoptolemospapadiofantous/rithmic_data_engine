#!/usr/bin/env python3
"""session_handoff.py — research/preregistered/2026-11-08_session_handoff.md. Read-only."""
import math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; S = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/48b92cb4-fc67-5ae4-a7b1-679085b46f05/scratchpad'
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
d = pd.to_datetime(B.t, unit='s'); B['cal'] = d.dt.strftime('%Y%m%d').astype(int); B['m'] = d.dt.hour * 60 + d.dt.minute
rth = B[(B.m >= 570) & (B.m < 960)]
days = sorted(rth.cal.unique()); nxt = dict(zip(days, days[1:]))
B['sess'] = np.where(B.m >= 1080, B.cal.map(nxt), B.cal)                 # 18:00 bars belong to the next RTH session
B = B.dropna(subset=['sess']); B['sess'] = B.sess.astype(int)
ON = B[(B.m >= 1080) | (B.m < 570)]; ASIA = B[(B.m >= 1080) | (B.m < 180)]; LDN = B[(B.m >= 180) & (B.m < 570)]
R = rth.groupby('cal').agg(o=('o', 'first'), hi=('h', 'max'), lo=('l', 'min'), c=('c', 'last'))
pc, ph, pl = R.c.shift(1), R.hi.shift(1), R.lo.shift(1)
ATR = {int(a): float(b) for a, b in (l.strip().split(',') for l in open(f'{ROOT}/research/programs/inputs_20261106/nq_atr_edge_lab.csv'))}
def agg(X): return X.groupby('sess').agg(o=('o', 'first'), c=('c', 'last'), hi=('h', 'max'), lo=('l', 'min'))
on, asia, ldn = agg(ON), agg(ASIA), agg(LDN)
# minute (minutes before 09:30) when the ON high / low was made
def ext_info(g):
    ih = g.h.values.argmax(); il = g.l.values.argmin()
    toend = lambda m: (570 - m) % 1440
    return pd.Series({'hi_age': toend(g.m.values[ih]), 'lo_age': toend(g.m.values[il]), 'hi_ldn': int(180 <= g.m.values[ih] < 570), 'lo_ldn': int(180 <= g.m.values[il] < 570)})
EX = ON.groupby('sess').apply(ext_info)
F = pd.DataFrame(index=R.index)
F['g'] = np.sign(R.o - pc); a = pd.Series(ATR).reindex(F.index)
mid = (on.hi + on.lo) / 2; half = (on.hi - on.lo) / 2
F['open_vs_on'] = F.g * (R.o - mid.reindex(F.index)) / half.reindex(F.index)
F['london_move'] = F.g * (ldn.c - ldn.o).reindex(F.index) / a
F['ext_age'] = np.where(F.g > 0, EX.hi_age.reindex(F.index), EX.lo_age.reindex(F.index))
F['ext_london'] = np.where(F.g > 0, EX.hi_ldn.reindex(F.index), EX.lo_ldn.reindex(F.index))
F['room_pd'] = np.where(F.g > 0, ph - R.o, R.o - pl) / a
F['on_used'] = (on.hi - on.lo).reindex(F.index) / a
F['asia_range'] = (asia.hi - asia.lo).reindex(F.index) / a
F['asia_straight'] = ((asia.c - asia.o).abs() / (asia.hi - asia.lo)).reindex(F.index)
F['asia_move'] = F.g * (asia.c - asia.o).reindex(F.index) / a
READS = ['open_vs_on', 'london_move', 'ext_age', 'ext_london', 'room_pd', 'on_used', 'asia_range', 'asia_straight', 'asia_move']
fl = pd.read_csv(f'{S}/mg/R2_base_reenter_upto2.csv', header=None).iloc[:, :12]; fl.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
fl['risk'] = (fl.entry - fl.stop).abs(); fl = fl[fl.risk > 0]; fl['R'] = (fl.pts - 0.25) / fl.risk
orb = pd.read_csv(f'{ROOT}/research/programs/out/orb_new_15_hold1555.csv'); orb['R'] = (orb.pts - 0.25) / orb.risk
SET = {'flags': fl[['date', 'R']], 'ORB15': orb[['date', 'R']]}
def welch(x, y):
    if len(x) < 15 or len(y) < 15: return np.nan, np.nan
    dm = x.mean() - y.mean(); se = math.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)); t = dm / se; return t, math.erfc(abs(t) / math.sqrt(2))
rows = []
for sn, T in SET.items():
    T = T.join(F, on='date')
    for f in READS:
        X = T.dropna(subset=[f]); Dd = X[X.date <= 20191231]; Cc = X[X.date >= 20200101]
        if f == 'ext_london': lo_ = lambda Z: Z[Z[f] == 0]; hi_ = lambda Z: Z[Z[f] == 1]; mid_ = lambda Z: Z.iloc[0:0]; cut = 'Asia | London'
        else:
            q1, q2 = Dd[f].quantile([1 / 3, 2 / 3]); cut = f'≤{q1:.2f} | >{q2:.2f}'
            lo_ = lambda Z, q1=q1: Z[Z[f] <= q1]; hi_ = lambda Z, q2=q2: Z[Z[f] > q2]; mid_ = lambda Z, q1=q1, q2=q2: Z[(Z[f] > q1) & (Z[f] <= q2)]
        t1, p1 = welch(hi_(Dd).R, lo_(Dd).R); t2, p2 = welch(hi_(Cc).R, lo_(Cc).R)
        rows.append(dict(setup=sn, read=f, cut=cut, d_lo=lo_(Dd).R.mean(), d_mid=mid_(Dd).R.mean(), d_hi=hi_(Dd).R.mean(), t1=t1, p1=p1,
                         c_lo=lo_(Cc).R.mean(), c_mid=mid_(Cc).R.mean(), c_hi=hi_(Cc).R.mean(), t2=t2, p2=p2, n_c=len(Cc)))
Rr = pd.DataFrame(rows).sort_values('p1').reset_index(drop=True); prev = 0
for i in Rr.index: adj = min(1, max(prev, (len(Rr) - i) * Rr.at[i, 'p1'])); Rr.at[i, 'holm'] = adj; prev = adj
Rr['same'] = np.sign(Rr.t1) == np.sign(Rr.t2); Rr['p2_one'] = np.where(Rr.same, Rr.p2 / 2, 1 - Rr.p2 / 2)
Rr['verdict'] = np.where((Rr.holm < 0.05) & Rr.same & (Rr.p2_one < 0.05), 'PASS', np.where(Rr.same & (Rr.p2_one < 0.10) & (Rr.p1 < 0.10), 'consistent', np.where(Rr.same, 'same sign, weak', 'flips')))
print('Session hand-off reads (signed with the gap direction), R per trade by group — low | mid | high (cuts from 2010-19)')
print(f'{"setup":6s} {"read":13s} {"cut":16s} | {"2010-19 low/mid/high":>22s} {"t":>5s} {"Holm":>5s} | {"2020-26 low/mid/high":>22s} {"t":>5s} {"p1s":>5s} verdict')
for r in Rr.sort_values(['setup', 'p1']).itertuples():
    print(f'{r.setup:6s} {r.read:13s} {r.cut:16s} | {r.d_lo:+6.2f} {r.d_mid:+6.2f} {r.d_hi:+6.2f} {r.t1:+5.1f} {r.holm:5.2f} | {r.c_lo:+6.2f} {r.c_mid:+6.2f} {r.c_hi:+6.2f} {r.t2:+5.1f} {r.p2_one:5.2f} {r.verdict}')
Rr.to_csv(f'{ROOT}/research/programs/out/session_handoff.csv', index=False)
