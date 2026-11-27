#!/usr/bin/env python3
"""hand_prop_sim.py — 2026-11-19, research/preregistered/2026-11-19_hand_prop_sim.md. Read-only. Output out/hand_prop_sim.txt."""
import sys, numpy as np, pandas as pd, itertools
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; SC = sys.argv[1]
FILLED = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv'; MC = 2.32
def load(p, lo=0):
    B = pd.read_csv(p, header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v']); B = B[B.t >= lo].reset_index(drop=True)
    t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute - 570; B['wd'] = t.dt.weekday; return B
def unit2(i0, p, d, R, m, h, l, c):
    ps = d * p; r1 = r2 = None; be = False; last = i0
    for i in range(i0, len(m)):
        if m[i] > 384: break
        last = i; a = min(d * h[i], d * l[i]); f = max(d * h[i], d * l[i])
        if r1 is None and a <= ps - R: r1 = -R
        if r2 is None and a <= (ps if be else ps - R): r2 = 0.0 if be else -R
        if f >= ps + R:
            if r1 is None: r1 = R
            be = True
        if r1 is not None and r2 is not None: break
    e = d * c[last] - ps
    return (e if r1 is None else r1), (e if r2 is None else r2)
def m10(B):
    Call = B.c.values; R_ = B[(B.m >= 0) & (B.m < 390) & (B.wd < 5)]; days = [(k, g) for k, g in R_.groupby('d') if len(g) >= 350]; rng = [g.h.max() - g.l.min() for _, g in days]; out = []
    for n in range(14, len(days)):
        day, g = days[n]; m = g.m.values; o, h, l, c, v = (g[x].values.astype(float) for x in 'ohlcv')
        if m[0] != 0 or 29 not in m or 30 not in m: continue
        i59 = int(np.where(m == 29)[0][0]); i10 = int(np.where(m == 30)[0][0]); G = g.index[0] + i59
        if G < 45: continue
        sg = Call[G - 45:G + 1]; mv = sg[-1] - sg[0]; path = np.abs(np.diff(sg)).sum(); d = int(np.sign(mv))
        tp = (h + l + c) / 3; vw = np.cumsum(tp * v) / np.maximum(np.cumsum(v), 1)
        if d == 0 or path <= 0 or abs(mv) / path < 0.30 or (c[i59] - vw[i59]) * d <= 0 or (c[i59] - o[0]) * d <= 0: continue
        R = max(0.25, round(0.15 * float(np.mean(rng[n - 14:n])) * 4) / 4); p1, p2 = unit2(i10, o[i10], d, R, m, h, l, c); out.append((day, R, p1, p2))
    return out, [k for k, _ in days], sorted(set(R_.d))
A = load(FILLED, 1569888000); Bt = load(f'{SC}/cache/NQ.csv')                      # filled history from 2019-10; the scratch tail to 2026-11-18
mA, _, sesA = m10(A); mB, _, sesB = m10(Bt); CUT = 20261105
M10 = [x for x in mA if x[0] <= CUT] + [x for x in mB if x[0] > CUT]; SES = [d for d in sesA if 20200101 <= d <= CUT] + [d for d in sesB if d > CUT]
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F = pd.concat([pd.read_csv(f'{SC}/flags_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1).query('date <= @CUT'), pd.read_csv(f'{SC}/flags6.csv', header=None).iloc[:, :12].set_axis(cols, axis=1).query('date > @CUT')])
F = F[F.date >= 20200101]; FD = {}
for r in F.itertuples():
    rp = abs(r.entry - r.stop)
    if rp > 0: FD.setdefault(r.date, []).append((int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]), rp, r.pts))
MD = {d: (R, p1, p2) for d, R, p1, p2 in M10 if d >= 20200101}
def day_pnl(d, fr, mr):
    """the day's trades in entry order → list of $"""
    ev = []
    if fr > 0:
        for tm, rp, pts in FD.get(d, []):
            q = max(1, min(40, round(fr / (rp * 2)))); ev.append((tm, pts * 2 * q - MC * q))
    if mr > 0 and d in MD:
        R, p1, p2 = MD[d]; q = max(2, round(mr / (R * 2)))
        if q > 2 and q * R * 2 > 1.1 * mr: q -= 1
        q1 = (q + 1) // 2; ev.append((600, (p1 * q1 + p2 * (q - q1)) * 2 - MC * q))
    return [x for _, x in sorted(ev)]
PNL = {}
def pnl(d, size):
    k = (d, size)
    if k not in PNL: PNL[k] = day_pnl(d, *size)
    return PNL[k]
FEE = 100.0
class Acct:
    __slots__ = ('ph', 'bal', 'hwm', 'lock', 'cyc0', 'best', 'npay')
    def __init__(s): s.ph = 'eval'; s.bal = 50000.0; s.hwm = 50000.0; s.lock = False; s.cyc0 = 50000.0; s.best = 0.0; s.npay = 0
    def mll(s): return 50100.0 if s.lock else s.hwm - 2000.0
    def step(s, d, es, fs):
        """→ (payout to the trader today, state: alive | dead | done)"""
        b0 = s.bal
        for x in pnl(d, es if s.ph == 'eval' else fs):
            s.bal += x
            if s.bal <= s.mll(): return 0.0, 'dead'
        day = s.bal - b0
        if s.ph == 'eval':
            s.hwm = max(s.hwm, s.bal)
            if s.bal >= 53000: s.ph = 'funded'; s.bal = 50000.0; s.hwm = 50000.0; s.lock = False; s.cyc0 = 50000.0; s.best = 0.0
            return 0.0, 'alive'
        s.hwm = max(s.hwm, s.bal); s.best = max(s.best, day)
        if s.hwm >= 52100: s.lock = True
        prof = s.bal - s.cyc0; pay = 0.0
        if s.bal >= 52600 and prof > 0 and s.best <= 0.4 * prof:
            amt = min(2000.0 if s.npay == 0 else 2500.0, s.bal - 52100); s.bal -= amt; s.npay += 1; s.cyc0 = s.bal; s.best = 0.0; pay = 0.9 * amt
            if s.npay >= 5: return pay, 'done'
        return pay, 'alive'
def run(ses, es, fs, cap):
    acc = []; rows = []                                   # rows: (day, payout $, fee $, evals bought)
    for k, d in enumerate(ses):
        fee = 0.0; nb = 0
        if k % 5 == 0 and len(acc) < cap: acc.append(Acct()); fee = FEE; nb = 1
        pay = 0.0; keep = []
        for a in acc:
            p, st = a.step(d, es, fs); pay += p
            if st == 'alive': keep.append(a)
        acc = keep; rows.append((d, pay, fee, nb))
    return pd.DataFrame(rows, columns=['d', 'pay', 'fee', 'buys'])
def summ(X, lo, hi):
    x = X[(X.d >= lo) & (X.d <= hi)]; yrs = len(x) / 252
    mon = x.groupby(x.d // 100).pay.sum()
    return (x.pay.sum() - x.fee.sum()) / yrs, (x.pay > 0).sum() / yrs, x.buys.sum() / yrs, 100 * (mon > 0).mean()
ES = [(a, b) for a in (65, 130, 260, 400) for b in (0, 300, 600, 1000)]; FS = [(65, 300), (130, 600), (260, 1000)]
P = (('2020-23', 20200101, 20231231), ('2024-26', 20240101, 20261231), ('2025-26', 20250101, 20261231))
L = [__doc__.strip().splitlines()[0], f'{len(SES)} sessions 2020-01 → 2026-11-18 · flags {len(F)} · 10:00 signal days {len(MD)} · Lucid Pro 50K as recorded 2026-10-23 · one eval a week · $2.32 a micro',
     'per cell: net $/yr · payouts/yr · evals/yr · % of months with a payout', '']
own = lambda size, lo, hi: pd.Series({d: sum(pnl(d, size)) for d in SES if lo <= d <= hi})
for size in ((130, 600), (65, 300)):
    s = own(size, 20200101, 20261231); eq = s.cumsum(); L.append(f'OWN ACCOUNT flags ${size[0]} / 10:00 ${size[1]}: ' + ' · '.join(f'{p} {own(size, lo, hi).sum() / (len(own(size, lo, hi)) / 252):+,.0f} $/yr' for p, lo, hi in P) + f' · deepest drawdown ${(eq.cummax() - eq).max():,.0f} · worst day ${s.min():,.0f}')
L.append('')
best = {}
for cap in (5, 10):
    res = []
    for es, fs in itertools.product(ES, FS):
        X = run(SES, es, fs, cap); res.append((es, fs, [summ(X, lo, hi) for _, lo, hi in P]))
    res.sort(key=lambda r: -r[2][0][0]); best[cap] = res[0]
    L.append(f'CAP {cap} accounts alive — top 8 by 2020-23 net (the first row is the pick; read it on 2024-26)')
    for es, fs, s in res[:8]:
        L.append(f'  eval flags ${es[0]:3d} / 10:00 ${es[1]:4d} → funded ${fs[0]:3d} / ${fs[1]:4d}:  ' + '   '.join(f'{p} {a[0]:+8,.0f} · {a[1]:4.1f} pay · {a[2]:4.1f} evals · {a[3]:3.0f} %' for (p, _, _), a in zip(P, s)))
    w = res[-1]; L.append(f'  worst cell: eval {w[0]} funded {w[1]}: ' + ' / '.join(f'{a[0]:+,.0f}' for a in w[2]))
    pg = next(r for r in res if r[0] == (130, 600) and r[1] == (130, 600)); L.append(f'  the page\'s sizes in both stages (130 / 600): ' + '   '.join(f'{p} {a[0]:+8,.0f} · {a[1]:4.1f} pay · {a[2]:4.1f} evals · {a[3]:3.0f} %' for (p, _, _), a in zip(P, pg[2])))
    L.append(f'  cells with 2024-26 net > 0: {sum(1 for r in res if r[2][1][0] > 0)} of {len(res)} · 2020-23 → 2024-26 rank correlation {pd.Series([r[2][0][0] for r in res]).corr(pd.Series([r[2][1][0] for r in res]), method="spearman"):+.2f}')
    L.append('')
L.append('STAGGERED STARTS (a fresh operation every 20 sessions, 252 sessions each), the CAP-5 pick:')
es, fs, _ = best[5]; fp = []; net = []
for s0 in range(0, len(SES) - 252, 20):
    X = run(SES[s0:s0 + 252], es, fs, 5); k = np.flatnonzero(X.pay.values > 0); fp.append(k[0] + 1 if len(k) else np.nan); net.append(X.pay.sum() - X.fee.sum())
fp = np.array(fp); net = np.array(net)
L.append(f'  starts {len(net)} · first payout: median {np.nanmedian(fp):.0f} sessions, within 60 sessions {100 * np.mean(fp <= 60):.0f} %, none in 12 months {100 * np.mean(np.isnan(fp)):.0f} % · 12-month net: median {np.median(net):+,.0f}, 10th-90th {np.percentile(net, 10):+,.0f} … {np.percentile(net, 90):+,.0f}, net > 0 in {100 * np.mean(net > 0):.0f} % of starts')
late = [i for i, s0 in enumerate(range(0, len(SES) - 252, 20)) if SES[s0] >= 20240101]
if late: L.append(f'  starts from 2024 ({len(late)}): 12-month net median {np.median(net[late]):+,.0f}, net > 0 in {100 * np.mean(net[late] > 0):.0f} %, first payout median {np.nanmedian(fp[late]):.0f} sessions')
open(f'{OUT}/hand_prop_sim.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
