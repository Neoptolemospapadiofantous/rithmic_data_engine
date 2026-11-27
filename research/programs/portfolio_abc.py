#!/usr/bin/env python3
"""portfolio_abc.py — 2026-11-09 (founder: "best pnl, lowest drawdown, highest sortino" → "sure" to a portfolio sim). Research only.

Legs, all on 1 NQ, $5 a contract (0.25 pt), daily P&L in $:
  A  arm F flags, target 2.0 × pole, ≤ 2/day, CPI + earnings skip  (out/flags_armF_k2.0_trades.csv = wick_flag_replay of
     cfg_k2.0, the 2026-11-09 round-2 run)
  B  ORB 15 gap side, midpoint stop, hold 15:55                     (out/orb_new_15_hold1555.csv)
  W  weak-day long: prior RTH IBS <= 0.3 and prior VIX close >= 20 → buy the 09:30 open, sell 15:55, no stop
     (prop25k_multi / tradeify_day spec; rebuilt here from the 1m cache, raw points)
  K  cascade: 09:50 |px−open| > 0.2 ATR, else 10:30 / 11:00 / 11:30 > 0.35 ATR → that side, stop 0.25 ATR, target 3R, flat 15:55
     (prop25k_multi spec; ATR = 14-day Wilder of RTH bars, prior days only; bar path O→L/H→H/L→C, stop first on a both-hit bar)
A+B uses the 'first trade owns the day' rule (orb_then_flags.py). W and K run as separate sleeves at a weight w (w = 0.1 = 1 MNQ).
Weights are chosen on 2010-19 by Sortino; 2020-26 and 2025-26 are reported untouched.
Sortino / Sharpe: daily series over every RTH day (0 on no-trade days), annualised √252; Sortino downside = RMS of negative days.
"""
import numpy as np, pandas as pd, itertools
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
C = 0.25; PV = 20.0

B1 = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
B1['date'] = (B1.t // 86400); dt = pd.to_datetime(B1.t, unit='s')
B1['date'] = dt.dt.strftime('%Y%m%d').astype(int); B1['m'] = dt.dt.hour * 60 + dt.dt.minute; B1['wd'] = dt.dt.weekday
R = B1[(B1.m >= 570) & (B1.m < 960) & (B1.wd < 5)]
G = {k: g.reset_index(drop=True) for k, g in R.groupby('date') if len(g) >= 350}
days = sorted(G)

# ---- A: flags (exit minute from bars, as orb_then_flags.py)
F = pd.read_csv(f'{OUT}/flags_armF_k2.0_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['usd'] = PV * (F.pts - C); F['em'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int); F['dir'] = np.where(F.side == 'LONG', 1, -1)
xm = []
for r in F.itertuples():
    g = G.get(r.date); e = 955
    if r.reason in ('stop', 'target') and g is not None:
        a = g[g.m > r.em]
        hit = a[(a.l <= r.stop) | (a.h >= r.tgt)] if r.dir > 0 else a[(a.h >= r.stop) | (a.l <= r.tgt)]
        if len(hit): e = int(hit.m.iloc[0])
    xm.append(e)
F['xm'] = xm
# ---- B: ORB 15
O = pd.read_csv(f'{OUT}/orb_new_15_hold1555.csv'); O['usd'] = PV * (O.pts - C)
orb = {int(r.date): (r.entry_m, r.exit_m, r.usd) for r in O.itertuples()}

def ab_day(d, use_b):
    o = orb.get(d) if use_b else None; fl = F[F.date == d].sort_values('em'); pnl = 0.0; take = o is not None
    if take and len(fl):
        f0 = fl.iloc[0]
        if f0.em < o[0] and f0.xm > o[0]: take = False
    if take: pnl += o[2]
    for f in fl.itertuples():
        if take and o[0] <= f.em < o[1]: continue
        pnl += f.usd
    return pnl
FA = F.groupby('date')

# ---- W and K from bars
vix = {}
for r in pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv').itertuples():
    mo, dd, yy = r.DATE.split('/'); vix[int(yy) * 10000 + int(mo) * 100 + int(dd)] = r.CLOSE
vd = np.array(sorted(vix))
def pvix(d):
    i = np.searchsorted(vd, d) - 1; return vix[vd[i]] if i >= 0 else None
W, K = {}, {}; atr = None; prev = None
for d in days:
    g = G[d]; o, h, l, c = g.o.iloc[0], g.h.max(), g.l.min(), g.c.iloc[-1]
    if prev is not None and atr is not None:
        ph, pl, pc = prev
        ibs = (pc - pl) / max(ph - pl, 1e-9); v = pvix(d)
        if ibs <= 0.3 and v is not None and v >= 20:
            ex = g[g.m >= 955]; px = ex.o.iloc[0] if len(ex) else c
            W[d] = PV * (px - o - C)
        # cascade
        side = 0; em = None
        for at, k in ((590, 0.2), (630, 0.35), (660, 0.35), (690, 0.35)):
            b = g[g.m == at - 1]
            if not len(b): continue
            px = b.c.iloc[0]
            if abs(px - o) > k * atr: side = 1 if px > o else -1; em = at; E = px; break
        if side:
            st = E - side * 0.25 * atr; tg = E + side * 0.75 * atr; res = None
            for b in g[g.m >= em].itertuples():
                if b.m >= 955: res = b.o - E if side > 0 else E - b.o; break
                hs = (b.l <= st) if side > 0 else (b.h >= st); ht = (b.h >= tg) if side > 0 else (b.l <= tg)
                if hs: res = -0.25 * atr; break
                if ht: res = 0.75 * atr; break
            if res is None: res = (c - E) * side
            K[d] = PV * (res - C)
    tr = (h - l) if prev is None else max(h - l, abs(h - prev[2]), abs(l - prev[2]))
    atr = tr if atr is None else atr + (tr - atr) / 14; prev = (h, l, c)

idx = pd.Index(days)
legA = pd.Series({d: FA.get_group(d).usd.sum() if d in FA.groups else 0.0 for d in days})
legAB = pd.Series({d: ab_day(d, True) for d in days})
legB = pd.Series({d: orb[d][2] if d in orb else 0.0 for d in days})
legW = pd.Series(W).reindex(idx, fill_value=0.0); legK = pd.Series(K).reindex(idx, fill_value=0.0)

P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
def stats(s, p):
    lo, hi = P[p]; x = s[(s.index >= lo) & (s.index <= hi)]; yrs = len(x) / 252
    eq = x.cumsum(); dd = (eq.cummax() - eq).max(); dn = np.sqrt((np.minimum(x, 0) ** 2).mean())
    mo = x.groupby(x.index // 100).sum()
    return dict(yr=x.sum() / yrs, dd=dd, sortino=x.mean() / dn * np.sqrt(252) if dn else np.nan,
                sharpe=x.mean() / x.std() * np.sqrt(252) if x.std() else np.nan, mar=(x.sum() / yrs) / dd if dd else np.nan,
                lm=100 * (mo < 0).mean(), worst=x.min())
def row(lab, s, f):
    for p in P:
        z = stats(s, p)
        print(f'{(lab if p == "2010-19" else ""):34s} {p:8s} {z["yr"]:+9.0f} {z["dd"]:8.0f} {z["mar"]:6.2f} {z["sortino"]:7.2f} {z["sharpe"]:6.2f} {z["lm"]:6.0f}% {z["worst"]:+8.0f}', file=f)

with open(f'{OUT}/portfolio_abc.txt', 'w') as f:
    print(__doc__.strip().splitlines()[0], file=f)
    print(f'flags {len(F)} · ORB {len(O)} · weak-day {len(W)} · cascade {len(K)} trades; 1 NQ unless weighted; $5/contract\n', file=f)
    hdr = f'{"book":34s} {"period":8s} {"$/yr":>9s} {"max DD":>8s} {"$/yr÷DD":>6s} {"Sortino":>7s} {"Sharpe":>6s} {"los.mo":>7s} {"worst d":>8s}'
    print('== single legs (1 NQ)', file=f); print(hdr, file=f)
    for lab, s in (('A flags', legA), ('B ORB 15', legB), ('W weak-day long', legW), ('K cascade', legK), ('A+B first trade owns day', legAB)):
        row(lab, s, f)
    print('\n== correlation of daily P&L 2010-26', file=f)
    print(pd.DataFrame({'A': legA, 'B': legB, 'W': legW, 'K': legK}).corr().round(2).to_string(), file=f)
    # weight grid, chosen on 2010-19 Sortino
    grid = [0, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0]
    res = []
    for base_lab, base in (('A', legA), ('A+B', legAB)):
        for wW, wK in itertools.product(grid, grid):
            s = base + wW * legW + wK * legK; z = stats(s, '2010-19'); res.append((base_lab, wW, wK, z['sortino'], z['mar'], s))
    print('\n== sleeves added (W, K weights in NQ; 0.1 = 1 MNQ). Top 5 per base by 2010-19 Sortino, then their untouched 2020-26 / 2025-26', file=f)
    print(hdr, file=f)
    for base_lab in ('A', 'A+B'):
        best = sorted([r for r in res if r[0] == base_lab], key=lambda r: -r[3])[:5]
        for b, wW, wK, so, mar, s in best:
            row(f'{b} + {wW:.1f} W + {wK:.1f} K', s, f)
    print('\n== reference points', file=f); print(hdr, file=f)
    for lab, s in (('A + 0.3 W + 0.3 K (3 MNQ each)', legA + 0.3 * legW + 0.3 * legK), ('A + 1 W + 1 K (equal NQ)', legA + legW + legK),
                   ('A+B + 0.3 W + 0.3 K', legAB + 0.3 * legW + 0.3 * legK), ('W + K only (1 NQ each)', legW + legK)):
        row(lab, s, f)
print(open(f'{OUT}/portfolio_abc.txt').read())
