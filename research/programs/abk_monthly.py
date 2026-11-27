#!/usr/bin/env python3
"""abk_monthly.py — 2026-11-09 (founder: "find the best one so we run whichever would give us at least once a month"). Research only.

Which size of the ABK legs (A flags, W weak-day long, K cascade — definitions in portfolio_abc.py) on ONE Lucid Pro 50K, restarted
with a new evaluation after every blowup, pays out in the most months?
Fixes vs the quick sim in portfolio_abc's README row:
  * every trade's GROSS points are scaled to today's volatility (× ATR_now / ATR_that_day, ATR = 14-day Wilder of RTH bars known at
    the open); the $5/contract cost is charged unscaled (feedback: scaling the cost hides it) → 2010-19 is usable for choosing.
  * funded payout needs the 40 % rule: the cycle's best day ≤ 40 % of the cycle's profit (Lucid Pro, rulebook 2026-10-23).
Rules: eval +$3,000, $2,000 EOD trailing; funded $2,000 EOD trailing that locks at $50,100 once the balance reaches $52,100;
payout when balance ≥ $52,600 and the 40 % rule holds: withdraw the excess over $52,100, capped $2,000 (1st) / $2,500, 90 % to us;
blowup → new eval ($103.20). Closed daily P&L only (no intraday open-trade drawdown) — optimistic for W, which has no stop.
Grid: flags 1-10 MNQ × W 0-3 × K 0-3. Chosen on 2010-19 (most months with a payout, then fewest blowups, then net), checked 2020-26.
"""
import numpy as np, pandas as pd, itertools
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
B1 = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
dt = pd.to_datetime(B1.t, unit='s'); B1['date'] = dt.dt.strftime('%Y%m%d').astype(int); B1['m'] = dt.dt.hour * 60 + dt.dt.minute; B1['wd'] = dt.dt.weekday
R = B1[(B1.m >= 570) & (B1.m < 960) & (B1.wd < 5)]
G = {k: g.reset_index(drop=True) for k, g in R.groupby('date') if len(g) >= 350}
days = sorted(G)
vix = {}
for r in pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv').itertuples():
    mo, dd, yy = r.DATE.split('/'); vix[int(yy) * 10000 + int(mo) * 100 + int(dd)] = r.CLOSE
vd = np.array(sorted(vix))
def pvix(d):
    i = np.searchsorted(vd, d) - 1; return vix[vd[i]] if i >= 0 else None
KX = int(__import__('os').environ.get('KX', '955'))   # cascade forced exit minute (690 = flat at 11:30, flags_founder_hours.py 2026-11-10)
KSET = ((590, 0.2), (630, 0.35), (660, 0.35), (690, 0.35)) if KX > 690 else ((590, 0.2), (630, 0.35), (660, 0.35))
ATR = {}; Wp, Kp = {}, {}; atr = None; prev = None
for d in days:
    g = G[d]; o, h, l, c = g.o.iloc[0], g.h.max(), g.l.min(), g.c.iloc[-1]
    if prev is not None and atr is not None:
        ATR[d] = atr; ph, pl, pc = prev; v = pvix(d)
        if (pc - pl) / max(ph - pl, 1e-9) <= 0.3 and v is not None and v >= 20:
            ex = g[g.m >= 955]; Wp[d] = (ex.o.iloc[0] if len(ex) else c) - o
        side = 0
        for at, k in KSET:
            b = g[g.m == at - 1]
            if len(b) and abs(b.c.iloc[0] - o) > k * atr: side = 1 if b.c.iloc[0] > o else -1; em = at; E = b.c.iloc[0]; break
        if side:
            st = E - side * 0.25 * atr; tg = E + side * 0.75 * atr; res = None
            for b in g[g.m >= em].itertuples():
                if b.m >= KX: res = (b.o - E) * side; break
                if (b.l <= st) if side > 0 else (b.h >= st): res = -0.25 * atr; break
                if (b.h >= tg) if side > 0 else (b.l <= tg): res = 0.75 * atr; break
            Kp[d] = res if res is not None else (c - E) * side
    tr = (h - l) if prev is None else max(h - l, abs(h - prev[2]), abs(l - prev[2]))
    atr = tr if atr is None else atr + (tr - atr) / 14; prev = (h, l, c)
ANOW = atr
F = pd.read_csv(f"{OUT}/{__import__('os').environ.get('FLAGS_CSV', 'flags_armF_k2.0_trades.csv')}", header=None).iloc[:, :12]   # FLAGS_CSV=flags_abkcfg_trades.csv = config/abk_flags_config.json replayed by the current wick_flag_replay (2026-11-10)
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
idx = [d for d in days if d in ATR]
sc = pd.Series({d: ANOW / ATR[d] for d in idx})
Ag = F.groupby('date').pts.sum().reindex(idx, fill_value=0.0) * sc; An = F.groupby('date').size().reindex(idx, fill_value=0)
Wg = pd.Series(Wp).reindex(idx, fill_value=0.0) * sc; Wn = pd.Series({d: 1 for d in Wp}).reindex(idx, fill_value=0)
Kg = pd.Series(Kp).reindex(idx, fill_value=0.0) * sc; Kn = pd.Series({d: 1 for d in Kp}).reindex(idx, fill_value=0)
def book(a, w, k):   # MNQ counts → $ per day ($2/pt, $5 per contract)
    return 2.0 * (a * Ag + w * Wg + k * Kg) - 5.0 * (a * An + w * Wn + k * Kn)

FEE = 103.2
def lucid(s):
    st = 'eval'; bal = peak = 50000.0; floor = 48000.0; evals = 1; blows = 0; pays = []; npay = 0; cyc = 0.0; best = 0.0
    for d, v in s.items():
        bal += v
        if st == 'fund': cyc += v; best = max(best, v)
        if bal <= floor:
            blows += 1; evals += 1; st = 'eval'; bal = peak = 50000.0; floor = 48000.0; continue
        peak = max(peak, bal)
        if st == 'eval':
            floor = max(floor, peak - 2000)
            if bal >= 53000: st = 'fund'; bal = peak = 50000.0; floor = 48000.0; cyc = best = 0.0
        else:
            floor = min(max(floor, peak - 2000), 50100.0)
            if bal >= 52600 and cyc > 0 and best <= 0.4 * cyc:
                amt = min(bal - 52100, 2000.0 if npay == 0 else 2500.0); pays.append((d, 0.9 * amt)); npay += 1; bal -= amt; cyc = best = 0.0
    return evals, blows, pays
def score(s, lo, hi):
    x = s[(s.index >= lo) & (s.index <= hi)]; months = sorted(set(x.index // 100)); yrs = len(x) / 252
    ev, bl, pays = lucid(x); pm = set(d // 100 for d, _ in pays); paid = sum(a for _, a in pays)
    # longest gap in months between payouts (incl. the start)
    seq = [m in pm for m in months]; gap = run = 0
    for z in seq: run = 0 if z else run + 1; gap = max(gap, run)
    return dict(pm=100 * len(pm) / len(months), pays=len(pays) / yrs, blows=bl / yrs, net=(paid - ev * FEE) / yrs, gap=gap)
P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
rows = []
for a, w, k in itertools.product(range(1, 11), range(0, 4), range(0, 4)):
    s = book(a, w, k); rows.append(((a, w, k), {p: score(s, *P[p]) for p in P}))
rows.sort(key=lambda r: (-r[1]['2010-19']['pm'], r[1]['2010-19']['blows'], -r[1]['2010-19']['net']))
with open(f'{OUT}/abk_monthly.txt', 'w') as f:
    print(__doc__.strip().splitlines()[0], file=f); print(f'ATR now {ANOW:.0f} pts; flags {len(F)}, weak-day {len(Wp)}, cascade {len(Kp)}\n', file=f)
    hdr = f'{"flags/W/K MNQ":14s} ' + ' | '.join(f'{p}: {"%mo paid":>8s} {"pays/yr":>7s} {"blow/yr":>7s} {"net$/yr":>8s} {"gap mo":>6s}' for p in P)
    print('== top 15 by 2010-19 (months with a payout, then fewest blowups, then net)', file=f); print(hdr, file=f)
    def line(c, z): return f'{"%d/%d/%d" % c:14s} ' + ' | '.join(f'{p}: {z[p]["pm"]:7.0f}% {z[p]["pays"]:7.1f} {z[p]["blows"]:7.1f} {z[p]["net"]:+8.0f} {z[p]["gap"]:6d}' for p in P)
    for c, z in rows[:15]: print(line(c, z), file=f)
    print('\n== reference sizes', file=f); print(hdr, file=f)
    for c in ((1, 0, 0), (2, 0, 0), (3, 0, 0), (3, 1, 1), (5, 1, 1), (10, 2, 1)):
        print(line(c, dict(next(z for cc, z in rows if cc == c))), file=f)
print(open(f'{OUT}/abk_monthly.txt').read())
