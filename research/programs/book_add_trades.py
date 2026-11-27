#!/usr/bin/env python3
"""book_add_trades.py — research/preregistered/2026-11-19_book_add_trades.md. Read-only. → out/book_add_trades.txt
Usage: python3 book_add_trades.py <scratch dir with cache/NQ.csv, flags_filled.csv, flags6.csv>"""
import sys, itertools, numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'
src = open(f'{ROOTP}/hand_prop_firms.py').read().split("P = (('2020-23'")[0]; exec(src)
a = open(f'{ROOTP}/abk_monthly.py').read(); a = a[a.index('import numpy as np'):a.index('ANOW = atr')].replace(
    "f'{ROOT}/data/edge_lab/cache/NQ.csv'", "'/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv'")
ns = {}; exec(a, ns); Wp, Kp, ATRd = ns['Wp'], ns['Kp'], ns['ATR']
REP = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/out_filled/reports'
LEG = {}                                                   # leg → {day: (entry minute, gross pts, stop pts)}, $/pt
for leg, pv in (('gor', 2.0), ('es_gor', 5.0), ('gbo', 2.0), ('es_cas', 5.0)):
    f = {'gor': 'gap_or_retest', 'es_gor': 'es_gap_or_retest', 'gbo': 'gap_breakout', 'es_cas': 'es_cascade'}[leg]
    t = pd.read_csv(f'{REP}/{f}__full.wf_trades.csv').sort_values(['date', 'entry_epoch']).groupby('date').head(1)
    e = pd.to_datetime(t.entry_epoch, unit='s')
    LEG[leg] = ({int(d): (int(h * 60 + m), float(g), float(s)) for d, h, m, g, s in zip(t.date, e.dt.hour, e.dt.minute, t.gross_pts, t.stop_pts)}, pv)
def ev_of(d, fr, mr, w, k, x):
    """all events of the day: (minute, $ result, $ at risk, leg)"""
    ev = []
    if fr > 0:
        for tm, rp, pts in FD.get(d, []): q = max(1, min(40, round(fr / (rp * 2)))); ev.append((tm, pts * 2 * q - MC * q, rp * 2 * q, 'flags'))
    if mr > 0 and d in MD:
        R, p1, p2 = MD[d]; q = max(2, round(mr / (R * 2))); q = q - 1 if q > 2 and q * R * 2 > 1.1 * mr else q; q1 = (q + 1) // 2
        ev.append((600, (p1 * q1 + p2 * (q - q1)) * 2 - MC * q, R * 2 * q, 'm10'))
    if w > 0 and d in Wp: ev.append((570, Wp[d] * 2 * w - MC * w, 0.5 * ATRd[d] * 2 * w, 'weak'))
    if k > 0 and d in Kp: ev.append((620, Kp[d] * 2 * k - MC * k, 0.25 * ATRd[d] * 2 * k, 'cas'))
    for leg, q in x.items():
        T, pv = LEG[leg]
        if q > 0 and d in T: tm, g, s = T[d]; ev.append((tm, g * pv * q - MC * q, s * pv * q, leg))
    return sorted(ev)
def vw(fr, mr, w, k, x):
    out = {}
    for d in SES:
        c = 0.0; wv = 0.0
        for _, u, r, _ in ev_of(d, fr, mr, w, k, x): wv = min(wv, c - r); c += u; wv = min(wv, c)
        out[d] = (c, wv)
    return out
LPp = next(q for q in PL if q[0].startswith('Lucid Pro'))
def ops(seq, EV, FV, total=5, maxpay=5):
    acc = []; rows = []
    for kk, d in enumerate(seq):
        fee = 0.0; pay = 0.0; n = 0; hit = False
        if kk % 5 == 0 and len(acc) < total: acc.append(GA(LPp)); fee += LPp[22]
        keep = []
        for a_ in acc:
            v, w = (EV if a_.ph == 'eval' else FV)[d]; p_, f2, st = a_.step(d, v, w); pay += p_; fee += f2; n += p_ > 0
            if a_.ph == 'funded' and a_.npay >= maxpay: hit = True; continue
            if st == 'alive': keep.append(a_)
        acc = [] if hit else keep; rows.append((d, pay, fee, n))
    return pd.DataFrame(rows, columns=['d', 'pay', 'fee', 'n'])
starts = list(range(0, len(SES) - 252, 10)); L = []
def say(s=''): L.append(s); print(s, flush=True)
BOOKS = [('REF0 flags + 10:00', 0, 0, {}),
         ('REF1 + cascade 2 + weak-day 1', 1, 2, {}),
         ('A    REF1 + gap retest NQ', 1, 2, {'gor': 2}),
         ('B    A + gap retest ES', 1, 2, {'gor': 2, 'es_gor': 2}),
         ('C    B + gap breakout + ES cascade', 1, 2, {'gor': 2, 'es_gor': 2, 'gbo': 2, 'es_cas': 2}),
         ('D    REF0 + gap retest NQ only', 0, 0, {'gor': 2})]
say(__doc__.strip().splitlines()[0]); say(f'{len(SES)} sessions 2020-01 → {SES[-1]} · Lucid Pro 50K verified rules, closes at a 5th payout · 5 accounts · one evaluation a week · pessimistic bound · funded = half size')
say('')
RES = {}
for label, w, k, x in BOOKS:
    E = vw(130, 600, w, k, x); Fd = vw(65, 300, w * 0.5, k * 0.5, {l: q * 0.5 for l, q in x.items()})
    X = ops(SES, E, Fd); m = X.groupby(X.d // 100).apply(lambda g: g.pay.sum() - g.fee.sum())
    per = lambda lo, hi: (lambda z: (z.pay.sum() - z.fee.sum()) / (len(z) / 252))(X[(X.d >= lo) & (X.d <= hi)])
    n1, n2 = per(20200101, 20231231), per(20240101, 20261231); m2 = m[m.index >= 202401]
    fp = []; net = []
    for s0 in starts:
        Y = ops(SES[s0:s0 + 252], E, Fd); kx = np.flatnonzero(Y.pay.values > 0); fp.append(kx[0] + 1 if len(kx) else 9999); net.append(Y.pay.sum() - Y.fee.sum())
    fp = np.array(fp); own = pd.Series({d: Fd[d][0] for d in SES}); eq = own.cumsum(); wd = min(Fd[d][1] for d in SES)
    RES[label[:4].strip()] = (np.median(fp), 100 * np.mean(fp > 252), n1, n2, wd)
    say(f'{label:36s} first payout median {np.median(fp):4.0f} sessions · within 2 / 3 months {100*np.mean(fp<=42):2.0f} / {100*np.mean(fp<=63):2.0f} % · none in a year {100*np.mean(fp>252):2.0f} % · months positive {100*(m>0).mean():2.0f} % (2024-26 {100*(m2>0).mean():2.0f} %) · net/yr 2020-23 {n1:+8,.0f} · 2024-26 {n2:+8,.0f} · 12-month net median {np.median(net):+7,.0f}')
    say(f'{"":36s} funded size on its own: {own.sum()/(len(SES)/252):+8,.0f} $/yr · deepest drawdown ${(eq.cummax()-eq).max():,.0f} · worst closed day ${own.min():,.0f} · worst day under the bound ${wd:,.0f}')
say('')
r1 = RES['REF1']
for b in ('A', 'B', 'C'):
    r = RES[b]; ok = r[0] < r1[0] and r[1] <= r1[1] + 2 and r[2] > r1[2] and r[3] > r1[3]
    say(f'STEP 1 book {b}: {"PASS" if ok else "FAIL"} vs REF1' + ('' if r[4] > -1200 else f' · FLAGGED: worst funded day under the bound ${r[4]:,.0f} exceeds the $1,200 daily limit'))
# step 2 — overlap, per leg at evaluation size (flags $130, 10:00 $600, cascade 2, weak 1, new legs 2 micros)
say(''); say('STEP 2 — legs since 2020 at evaluation size: $/yr · trade days/yr · then pairwise: daily-P&L correlation on days both trade / share of those days both lose (n days)')
legs = ['flags', 'm10', 'cas', 'weak', 'gor', 'es_gor', 'gbo', 'es_cas']; PD = {l: {} for l in legs}
for d in SES:
    for _, u, r, l in ev_of(d, 130, 600, 1, 2, {'gor': 2, 'es_gor': 2, 'gbo': 2, 'es_cas': 2}): PD[l][d] = PD[l].get(d, 0.0) + u
yrs = len(SES) / 252
for l in legs: say(f'  {l:7s} {sum(PD[l].values())/yrs:+8,.0f} $/yr · {len(PD[l])/yrs:4.0f} days/yr · win days {100*np.mean([v>0 for v in PD[l].values()]):3.0f} %')
say('  ' + ' ' * 8 + ''.join(f'{l:>18s}' for l in legs[1:]))
for i, a_ in enumerate(legs[:-1]):
    row = f'  {a_:8s}' + ' ' * 18 * i
    for b_ in legs[i + 1:]:
        sh = [d for d in PD[a_] if d in PD[b_]]
        if len(sh) < 20: row += f'{"-":>18s}'; continue
        xa = np.array([PD[a_][d] for d in sh]); xb = np.array([PD[b_][d] for d in sh])
        row += f'{np.corrcoef(xa, xb)[0,1]:+.2f}/{100*np.mean((xa<0)&(xb<0)):3.0f}% ({len(sh)})'.rjust(18)
    say(row)
allc = pd.DataFrame(PD).reindex(SES).fillna(0.0)
say(f'  days ALL trading legs lose (≥ 3 legs trading): {100*np.mean([(r[r!=0]<0).all() for _, r in allc.iterrows() if (r!=0).sum()>=3]):.0f} % of such days · full-book daily-P&L correlation of old legs (flags+m10+cas+weak) with new legs (gor+es_gor+gbo+es_cas): {np.corrcoef(allc[legs[:4]].sum(1), allc[legs[4:]].sum(1))[0,1]:+.2f}')
open(f'{ROOTP}/out/book_add_trades.txt', 'w').write('\n'.join(L) + '\n')
