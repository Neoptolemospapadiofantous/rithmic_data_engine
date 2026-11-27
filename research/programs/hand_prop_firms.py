#!/usr/bin/env python3
"""hand_prop_firms.py — 2026-11-19, research/preregistered/2026-11-19_hand_prop_firms.md. Read-only. Output out/hand_prop_firms.txt."""
import sys, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
src = open(f'{ROOT}/research/programs/hand_prop_sim.py').read().split("def day_pnl(d, fr, mr):")[0]; exec(src)
def events(d, fr, mr):
    """the day's trades in entry order → [(usd, risk usd)]"""
    ev = []
    if fr > 0:
        for tm, rp, pts in FD.get(d, []):
            q = max(1, min(40, round(fr / (rp * 2)))); ev.append((tm, pts * 2 * q - MC * q, rp * 2 * q))
    if mr > 0 and d in MD:
        R, p1, p2 = MD[d]; q = max(2, round(mr / (R * 2)))
        if q > 2 and q * R * 2 > 1.1 * mr: q -= 1
        q1 = (q + 1) // 2; ev.append((600, (p1 * q1 + p2 * (q - q1)) * 2 - MC * q, R * 2 * q))
    return [(u, r) for _, u, r in sorted(ev)]
def day_vw(size, pess):
    """per session: (closed result, the day's worst running level) under the closed or the pessimistic bound"""
    out = {}
    for d in SES:
        c = 0.0; w = 0.0
        for u, r in events(d, *size):
            if pess: w = min(w, c - r)
            c += u; w = min(w, c)
        out[d] = (c, w)
    return out
# name, start, dd, lock, daily_loss, win_day_min, win_days, min_profit, consistency, share, caps, intraday, buffer, mult, min_payout,
# max_minis, eval_target, eval_consistency, eval_min_days, eval_daily_loss, cash_split, excess_over      (rows copied from abk_monthly_firms.py / abk_allfirms.py)
PL = [
 ("Lucid Pro 50K (best-day 40 %)",   50000,2000,100,0,   0,  0,2600,0.40,0,  [2000,2500],False,0,0,500,4,3000,0,1,0,     0.9,52100, 103.2, 0),
 ("Tradeify Growth 50K (best-day 35 %)",50000,2000,100,1250,150,5,3000,0.35,0.5,[1500,2000,2500,3000],False,0,0,0,4,3000,0,1,1250,1.0,0, 145, 0),
 ("Tradeify Select Flex 50K",        50000,2000,100,0,   150,5,0,   0,   0.5,[2500],False,0,   0,  0,  4,3000,0.40,3,0,   1.0,0, 116, 0),
 ("Tradeify Select Daily 50K",       50000,2000,100,1000,0,  0,0,   0,   0,  [1250],False,2100,2,  250,4,3000,0.40,3,0,   1.0,0, 116, 0),
 ("Lucid Flex 50K",                  50000,2000,100,0,   150,5,0,   0,   0.5,[2000],False,0,   0,  500,4,3000,0.40,3,0,   0.9,0, 80.5, 0),
 ("Elite Trader Funding EOD 50K",    50000,2000,100,1100,250,8,0,   0,   0.5,[1250,1250,1250,2000],False,0,0,250,5,3000,0,  5,1100,1.0,0, 347, 87),
 ("Take Profit Trader PRO 50K (intraday trail)",50000,2000,0,0,0,0,0,0,0,[99999],True, 2000,100,0,  5,3000,0.50,3,0,   0.8,0, 170, 130),
 ("TradeDay 50K (intraday trail)",   50000,2000,100,0,   1,  1,250, 0,   1.0,[99999],True, 0,   0,  250,5,3000,0.30,5,0,   0.5,0, 175, 0),
]
class GA:
    """one account under a plan tuple — the day logic of abk_monthly_firms.py sim()"""
    def __init__(s, p): s.p = p; s.ph = 'eval'; s.bal = s.peak = p[1]; s.floor = p[1] - p[2]; s.best = 0.0; s.nd = 0; s.wins = 0; s.cyc = 0.0; s.npay = 0
    def step(s, d, v, w):
        (name, start, dd, lock, dl, wmin, wneed, minp, cons, share, caps, intra, buf, mult, minpay, maxm, et, ec, emd, edl, split, exc, price, act) = s.p
        w = min(w, v)
        if s.ph == 'eval':
            s.nd += 1
            if edl > 0 and w <= -edl: v = w = -edl
            if s.bal + w <= s.floor: return 0.0, 0.0, 'dead'
            s.bal += v; s.best = max(s.best, v); s.peak = max(s.peak, s.bal); s.floor = max(s.floor, min(s.peak - dd, start + lock)); prof = s.bal - start
            if prof >= et and s.nd >= emd and (ec <= 0 or s.best <= ec * prof):
                s.ph = 'funded'; s.bal = s.peak = start; s.floor = start - dd; s.wins = 0; s.best = s.cyc = 0.0; s.npay = 0; return 0.0, act, 'alive'
            return 0.0, 0.0, 'alive'
        if dl > 0 and w <= -dl: v = w = -dl
        if s.bal + w <= s.floor: return 0.0, 0.0, 'dead'
        s.bal += v
        if v >= wmin and wmin > 0: s.wins += 1
        s.cyc += v; s.best = max(s.best, v); s.peak = max(s.peak, s.bal); s.floor = max(s.floor, min(s.peak - dd, start + lock))
        prof = s.bal - start; ok = cons <= 0 or (s.cyc > 0 and s.best <= cons * s.cyc); amt = 0.0
        if s.wins >= wneed and prof > 0 and ok and (s.npay == 0 or s.cyc > 0):
            cap = caps[min(s.npay, len(caps) - 1)]
            if exc: amt = min(cap, s.bal - exc) if s.bal >= exc + minpay else 0.0
            elif mult > 0:
                if prof > buf and s.cyc > 0: amt = min(cap, mult * s.cyc, prof - buf)
                if amt < minpay: amt = 0.0
            elif prof >= minp:
                amt = min(cap, share * prof)
                if amt < minpay: amt = 0.0
            if amt > 0: s.bal -= amt; s.npay += 1; s.wins = 0; s.best = s.cyc = 0.0; s.peak = s.bal
        return amt * split, 0.0, 'alive'
def run(p, EV, FV, cap=5):
    acc = []; rows = []
    for k, d in enumerate(SES):
        fee = 0.0; pay = 0.0; npay = 0
        if k % 5 == 0 and len(acc) < cap: acc.append(GA(p)); fee += p[22]
        keep = []
        for a in acc:
            v, w = (EV if a.ph == 'eval' else FV)[d]; x, f2, st = a.step(d, v, w); pay += x; fee += f2; npay += x > 0
            if st == 'alive': keep.append(a)
        acc = keep; rows.append((d, pay, fee, npay))
    return pd.DataFrame(rows, columns=['d', 'pay', 'fee', 'n'])
def streak(v):
    b = c = 0
    for x in v: c = c + 1 if x else 0; b = max(b, c)
    return b
def stats(X, lo, hi):
    x = X[(X.d >= lo) & (X.d <= hi)]; m = x.groupby(x.d // 100).apply(lambda g: g.pay.sum() - g.fee.sum()); yrs = len(x) / 252
    return dict(pm=100 * (m > 0).mean(), med=m.median(), worst=m.min(), dry=streak((m <= 0).values), net=m.sum() / yrs, pays=x.n.sum() / yrs, fees=x.fee.sum() / yrs)
P = (('2020-23', 20200101, 20231231), ('2024-26', 20240101, 20261231))
L = [__doc__.strip().splitlines()[0], f'{len(SES)} sessions · one evaluation a week, up to 5 accounts alive, same trades · evaluation flags $130 / 10:00 $600 · rules as coded Oct-Nov 2026 (only Lucid Pro re-read today)',
     'per period: % of months with payouts > fees · median month · worst month · longest run without a positive month · net $ a year · payouts a year · fees a year', '']
res = {}
for pess in (False, True):
    EV = day_vw((130, 600), pess); FVs = {fs: day_vw(fs, pess) for fs in ((130, 600), (65, 300))}
    L.append('BOUND: ' + ('PESSIMISTIC — every trade first goes to its full stop' if pess else 'CLOSED — the running closed P&L of the day'))
    for p in PL:
        best = max(FVs, key=lambda fs: stats(run(p, EV, FVs[fs]), *P[0][1:])['pm']); X = run(p, EV, FVs[best]); st = [stats(X, lo, hi) for _, lo, hi in P]; res[(p[0], pess)] = st
        L.append(f'  {p[0]:44s} funded ${best[0]:3d}/${best[1]:3d}  ' + '   '.join(f'{nm}: {a["pm"]:3.0f} % · {a["med"]:+6,.0f} · {a["worst"]:+7,.0f} · {a["dry"]:2d} · {a["net"]:+8,.0f} · {a["pays"]:4.1f} · {a["fees"]:5,.0f}' for (nm, _, _), a in zip(P, st)))
    L.append('')
ref = res[(PL[0][0], True)]
L.append('STEADIER THAN LUCID PRO under the pessimistic bound in both periods: ' + (', '.join(p[0] for p in PL[1:] if all(res[(p[0], True)][i]['pm'] > ref[i]['pm'] for i in (0, 1))) or 'none'))
open(f'{ROOT}/research/programs/out/hand_prop_firms.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
