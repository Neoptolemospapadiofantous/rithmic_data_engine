#!/usr/bin/env python3
"""abk_monthly_firms.py — 2026-11-09 (founder: "find the best one … at least once a month" → "any prop, not just lucid"). Research only.

Every plan coded in src/paper/payout_sim.hpp (Tradeify Select Flex/Daily 25-150K, Growth 25/50K, MFF Rapid, Apex EOD/Intraday,
Topstep, Lucid Flex 50K) plus Lucid Pro 25K/50K (25K buffer $26,100 and caps $1,000/$1,250 ASSUMED from the 50K shape), run with the SAME rules logic as payout_sim.hpp run_eval / run_account, over the ABK
legs from abk_monthly.py (today's-ATR scaled gross, $5 unscaled cost). ONE account at a time: evaluation → funded → on a breach, a
new evaluation. Size grid flags 1-10 × weak-day 0-3 × cascade 0-3 MNQ, capped at the plan's contract limit; chosen per plan on 2010-19
(months with a payout, then fewest blowups, then net), checked on 2020-26 and 2025-26.
Three modes (env MODE; 'path' = the minute-by-minute combined open loss, the one to trust): 'closed' = closed daily P&L (optimistic), 'worst' (default) = breach / DLL tested at a conservative worst open loss (all legs at their worst together); the truth sits between. Intraday-trail plans still ignore open PROFIT; eval fees ASSUMED (see FEE);
Apex excluded by the founder 2026-10-23, Topstep / MFF have no Rithmic login (2026-11-02) — shown for reference only.
"""
import numpy as np, itertools
exec(open('/home/theone/Desktop/rithmic_engine/research/programs/abk_monthly.py').read().split('FEE = 103.2')[0])

# name, start, dd, lock, daily_loss, win_day_min, win_days, min_profit, consistency, share, caps, intraday, buffer, mult, min_payout,
# max_minis, eval_target, eval_consistency, eval_min_days, eval_daily_loss, cash_split, excess_over (Lucid Pro: payout = excess over it)
PL = [
 ("select_flex_25k",  25000,1000,100,0,   100,5,0,   0,   0.5,[1250],False,0,   0,  0,  1,1500,0.40,3,0,   1.0,0),
 ("select_flex_50k",  50000,2000,100,0,   150,5,0,   0,   0.5,[2500],False,0,   0,  0,  4,3000,0.40,3,0,   1.0,0),
 ("select_daily_25k", 25000,1000,100,500, 0,  0,0,   0,   0,  [600], False,1100,2,  250,1,1500,0.40,3,0,   1.0,0),
 ("select_daily_50k", 50000,2000,100,1000,0,  0,0,   0,   0,  [1250],False,2100,2,  250,4,3000,0.40,3,0,   1.0,0),
 ("select_flex_100k",100000,3000,100,0,   200,5,0,   0,   0.5,[3500],False,0,   0,  0,  3,6000,0.40,3,0,   1.0,0),
 ("select_flex_150k",150000,4500,100,0,   250,5,0,   0,   0.5,[4500],False,0,   0,  0,  3,9000,0.40,3,0,   1.0,0),
 ("select_daily_100k",100000,2500,100,1250,0, 0,0,   0,   0,  [1750],False,2600,2,  250,3,6000,0.40,3,0,   1.0,0),
 ("select_daily_150k",150000,3500,100,1750,0, 0,0,   0,   0,  [2500],False,3600,2,  250,3,9000,0.40,3,0,   1.0,0),
 ("growth_25k",       25000,1000,100,600, 100,5,1500,0.35,0.5,[1000],False,0,   0,  0,  1,1500,0,   1,600, 1.0,0),
 ("growth_50k",       50000,2000,100,1250,150,5,3000,0.35,0.5,[1500,2000,2500,3000],False,0,0,0,4,3000,0,1,1250,1.0,0),
 ("lucid_flex_50k",   50000,2000,100,0,   150,5,0,   0,   0.5,[2000],False,0,   0,  500,4,3000,0.50,2,0,   0.9,0),
 ("lucid_pro_25k",    25000,1000,100,0,   0,  0,1600,0.40,0,  [1000,1250],False,0,0,500,2,1250,0,1,0,     0.9,26100),
 ("lucid_pro_50k",    50000,2000,100,0,   0,  0,2600,0.40,0,  [2000,2500],False,0,0,500,4,3000,0,1,0,     0.9,52100),
 ("mff_rapid_50k*",   50000,2000,100,0,   0,  0,0,   0,   0,  [2000],True, 2100,100,500,5,3000,0.50,1,0,   1.0,0),
 ("mff_rapid_eod_50k*",50000,2000,100,0,  0,  0,0,   0,   0,  [2000],False,2100,100,500,3,3000,0.30,4,0,   1.0,0),
 ("apex_eod_50k*",    50000,2000,100,0,   250,5,2600,0.50,0.5,[2000],False,0,   0,  0,  10,3000,0,  1,0,   1.0,0),
 ("topstep_50k*",     50000,2000,0,  1000,150,5,0,   0,   0.5,[5000],False,0,   0,  0,  5,3000,0.50,1,1000,0.9,0),
]
# Worst open loss of the day per leg (CONSERVATIVE bound: every leg at its worst at the same time): flags = −(sum of the day's stop
# distances), cascade = −0.25 ATR (its stop), weak-day = the day's lowest low − the 09:30 open; scaled like the gross, cost added.
Fr = F.assign(r=(F.entry - F.stop).abs()).groupby('date').r.sum().reindex(idx, fill_value=0.0) * sc
Km = pd.Series({d: -0.25 * ATR[d] for d in Kp}).reindex(idx, fill_value=0.0) * sc
Wm = pd.Series({d: min(0.0, G[d][G[d].m < 955].l.min() - G[d].o.iloc[0]) for d in Wp}).reindex(idx, fill_value=0.0) * sc
def worst(a, w, k): return 2.0 * (-a * Fr + w * Wm + k * Km) - 5.0 * (a * An + w * Wn + k * Kn)
# MODE path (2026-11-09): the real combined open P&L, minute by minute — each leg marked at its adverse bar extreme (long: low, short:
# high; flags never beyond their stop), closed legs at their result; the day's worst = min over minutes of the weighted sum.
M0, M1 = 570, 955; NM = M1 - M0
def leg_paths():
    di = {d: j for j, d in enumerate(idx)}; Ap = np.zeros((len(idx), NM)); Wpp = np.zeros_like(Ap); Kpp = np.zeros_like(Ap)
    for r in F.itertuples():
        if r.date not in di: continue
        g = G[r.date]; lo = g.l.values; hi = g.h.values; mm = g.m.values; j = di[r.date]
        em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]); dr = 1 if r.side == 'LONG' else -1; xm = 690 if r.reason == 'flat1130' else 955
        if r.reason in ('stop', 'target'):
            for t in range(len(mm)):
                if mm[t] > em and ((lo[t] <= r.stop or hi[t] >= r.tgt) if dr > 0 else (hi[t] >= r.stop or lo[t] <= r.tgt)): xm = int(mm[t]); break
        path = np.zeros(NM)
        for t in range(len(mm)):
            k = mm[t] - M0
            if k < 0 or k >= NM or mm[t] < em: continue
            if mm[t] < xm: adv = (lo[t] - r.entry) if dr > 0 else (r.entry - hi[t]); path[k] = max(adv, -abs(r.entry - r.stop))
            else: path[k] = r.pts
        path[(xm - M0):] = r.pts
        Ap[j] += path
    for d, x in Wp.items():
        g = G[d]; j = di[d]; o = g.o.iloc[0]
        for t in range(len(g)):
            k = g.m.iloc[t] - M0
            if 0 <= k < NM: Wpp[j, k] = g.l.iloc[t] - o
    for d in Kp:
        g = G[d]; j = di[d]; a = ATR[d]; o = g.o.iloc[0]; side = 0
        for at, kk in KSET:
            b = g[g.m == at - 1]
            if len(b) and abs(b.c.iloc[0] - o) > kk * a: side = 1 if b.c.iloc[0] > o else -1; em = at; E = b.c.iloc[0]; break
        st = E - side * 0.25 * a; done = None
        for b in g[g.m >= em].itertuples():
            k = b.m - M0
            if k >= NM: break
            if done is None and b.m >= KX: done = (b.o - E) * side
            if done is not None: Kpp[j, k] = done; continue
            if (b.l <= st) if side > 0 else (b.h >= st): done = -0.25 * a; Kpp[j, k] = done; continue
            if (b.h >= E + side * 0.75 * a) if side > 0 else (b.l <= E + side * 0.75 * a): done = 0.75 * a; Kpp[j, k] = done; continue
            Kpp[j, k] = (b.l - E) if side > 0 else (E - b.h)
    s_ = sc.values[:, None]
    return Ap * s_, Wpp * s_, Kpp * s_
FEE = {"150k": 300.0, "100k": 200.0, "25k": 65.0, "50k": 103.2}   # longest suffix first ("150k" also ends in "50k")   # ASSUMED evaluation price per attempt
def fee(n): return next(v for k, v in FEE.items() if n.split('*')[0].endswith(k))

def sim(p, x, wx=None):
    (name, start, dd, lock, dl, wmin, wneed, minp, cons, share, caps, intra, buf, mult, minpay, maxm, et, ec, emd, edl, split, exc) = p
    days = x.index.values; vals = x.values; wv = wx.values if wx is not None else vals; N = len(vals); i = 0; evals = blows = 0; pays = []
    while i < N:
        evals += 1; bal = peak = start; floor = start - dd; best = 0.0; nd = 0; passed = False
        while i < N:                                   # evaluation
            v = vals[i]; w = min(wv[i], v); i += 1; nd += 1
            if edl > 0 and w <= -edl: v = w = -edl
            if bal + w <= floor: blows += 1; break
            bal += v; best = max(best, v); peak = max(peak, bal); floor = max(floor, min(peak - dd, start + lock))
            prof = bal - start
            if prof >= et and nd >= emd and (ec <= 0 or best <= ec * prof): passed = True; break
        if not passed: continue
        bal = peak = start; floor = start - dd; wins = 0; best = cyc = 0.0; npay = 0
        while i < N:                                   # funded
            v = vals[i]; w = min(wv[i], v); d = days[i]; i += 1
            if dl > 0 and w <= -dl: v = w = -dl
            if bal + w <= floor: blows += 1; break
            bal += v
            if v >= wmin and wmin > 0: wins += 1
            cyc += v; best = max(best, v); peak = max(peak, bal); floor = max(floor, min(peak - dd, start + lock))
            prof = bal - start; ok = cons <= 0 or (cyc > 0 and best <= cons * cyc)
            if wins >= wneed and prof > 0 and ok and (npay == 0 or cyc > 0):
                cap = caps[min(npay, len(caps) - 1)]; amt = 0.0
                if exc: amt = min(cap, bal - exc) if bal >= exc + minpay else 0.0
                elif mult > 0:
                    if prof > buf and cyc > 0: amt = min(cap, mult * cyc, prof - buf)
                    if amt < minpay: amt = 0.0
                elif prof >= minp:
                    amt = min(cap, share * prof)
                    if amt < minpay: amt = 0.0
                if amt > 0: bal -= amt; pays.append((d, amt * split)); npay += 1; wins = 0; best = cyc = 0.0; peak = bal
    return evals, blows, pays
def score(p, s, lo, hi, ws=None):
    x = s[(s.index >= lo) & (s.index <= hi)]; wx = None if ws is None else ws[(ws.index >= lo) & (ws.index <= hi)]; months = sorted(set(x.index // 100)); yrs = len(x) / 252
    ev, bl, pays = sim(p, x, wx); pm = set(d // 100 for d, _ in pays); gap = run = 0
    for m in months: run = 0 if m in pm else run + 1; gap = max(gap, run)
    return dict(pm=100 * len(pm) / len(months), pays=len(pays) / yrs, blows=bl / yrs, net=(sum(a for _, a in pays) - ev * fee(p[0])) / yrs, gap=gap)
P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
books = {c: book(*c) for c in itertools.product(range(1, 11), range(0, 4), range(0, 4))}
MODE = __import__('os').environ.get('MODE', 'worst')
if MODE == 'path':
    Ap_, Wp_, Kp_ = leg_paths()
    def pworst(a, w, k): return pd.Series((2.0 * (a * Ap_ + w * Wp_ + k * Kp_)).min(axis=1), index=idx) - 5.0 * (a * An + w * Wn + k * Kn)
    wbooks = {c: pworst(*c) for c in books}
else:
    wbooks = {c: worst(*c) for c in books} if MODE == 'worst' else {c: None for c in books}
out = []
for p in PL:
    cand = [c for c in books if c[0] + c[1] + c[2] <= p[15] * 10]
    best = max(cand, key=lambda c: (lambda z: (z['pm'], -z['blows'], z['net']))(score(p, books[c], *P['2010-19'], wbooks[c])))
    out.append((p[0], best, {k: score(p, books[best], *P[k], wbooks[best]) for k in P}))
out.sort(key=lambda r: -r[2]['2020-26']['pm'])
with open(f'{OUT}/abk_monthly_firms_{MODE}.txt', 'w') as f:
    print(__doc__.strip().splitlines()[0], file=f); print(f'MODE {MODE}: ' + ('each day breaches / hits the DLL at the conservative worst open loss' if MODE == 'worst' else ('breach / DLL tested at the real minute-by-minute combined open loss (adverse bar extremes)' if MODE == 'path' else 'closed daily P&L only (optimistic)'))); print('* = not usable (Apex: founder excluded; Topstep/MFF: no Rithmic). Sorted by 2020-26 months paid.\n', file=f)
    print(f'{"plan":20s} {"flags/W/K":9s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"pay/yr":>6s} {"blow/yr":>7s} {"net$/yr":>8s} {"gap":>3s}' for k in P), file=f)
    for n, c, z in out:
        print(f'{n:20s} {"%d/%d/%d" % c:9s} ' + ' | '.join(f'{k}: {z[k]["pm"]:3.0f}% {z[k]["pays"]:6.1f} {z[k]["blows"]:7.1f} {z[k]["net"]:+8.0f} {z[k]["gap"]:3d}' for k in P), file=f)
print(open(f'{OUT}/abk_monthly_firms_{MODE}.txt').read())
