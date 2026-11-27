#!/usr/bin/env python3
"""flag_packages.py — research/preregistered/2026-11-05_flag_packages.md. Read-only."""
import os, io, runpy, contextlib, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flag_level_opt.py'))
T, D, INFO, ATR, cpts, YR = G['T'], G['D'], G['INFO'], G['ATR'], G['cpts'], G['YR']
def path(d, i, dr, e, s, tp, j0=None):
    """bars from i+1: returns (pts, stopped, mae_pts, exit_bar)"""
    O, H, L, C = D[d]; j0 = i + 1 if j0 is None else j0; hh, ll = H[j0:386], L[j0:386]
    adv = (e - ll) if dr > 0 else (hh - e); fav = (hh - e) if dr > 0 else (e - ll)
    hs = np.nonzero(adv >= s)[0]; ht = np.nonzero(fav >= tp)[0]
    a = hs[0] if len(hs) else 10 ** 9; b = ht[0] if len(ht) else 10 ** 9
    if a == b == 10 ** 9: k = len(hh) - 1; return dr * (C[385] - e), False, max(adv.max(), 0), j0 + k
    if a <= b: return -s, True, s, j0 + a
    return tp, False, max(adv[:b + 1].max(), 0), j0 + b
def trade(t, floor=0.0, k=1.0, split=None):
    s = max(t['s'], floor * t['atr'])
    legs = [split[0], split[1]] if split else [k]
    r = mae = 0.0; xb = 0
    for kk in legs:
        tp = kk * t['M'] if kk else 1e9
        p, st, m, x = path(t['d'], t['i'], t['dr'], t['e'], s, tp)
        r += (p - cpts(t['d'], s, st)) / s / len(legs); mae = max(mae, m / s); xb = max(xb, x)
    return dict(d=t['d'], i=t['i'], x=xb, r=r, mae=mae)
def keep(t, adayf, earnf):
    if earnf and t['earn']: return False
    if adayf and t['i'] >= 30 and not t['aday']: return False
    return True
def flags(floor=0.0, k=1.0, split=None, adayf=False, earnf=False):
    out = []; busy = {}
    for t in T:
        if not keep(t, adayf, earnf): continue
        out.append(trade(t, floor, k, split))
    return out
def rule1000():
    out = []
    for d in sorted(D):
        if d not in INFO or d not in ATR: continue
        I = INFO[d]; O, H, L, C = D[d]
        if not I['aday'] or abs(I['gap']) < 0.1 * ATR[d]: continue
        dr = I['gd']; e = C[30]; s = 0.25 * ATR[d]
        p, st, m, x = path(d, 30, dr, e, s, 2 * s)
        out.append(dict(d=d, i=30, x=x, r=(p - cpts(d, s, st)) / s, mae=m / s))
    return out
def merge(a, b):   # one position at a time: drop b trades that overlap an a trade the same day
    occ = {}
    for t in a: occ.setdefault(t['d'], []).append((t['i'], t['x']))
    o = list(a) + [t for t in b if not any(i0 <= t['i'] <= x0 for i0, x0 in occ.get(t['d'], []))]
    return sorted(o, key=lambda t: (t['d'], t['i']))
PK = {
    'P1 baseline': flags(),
    'P2 steady': flags(floor=0.10, earnf=True),
    'P3 steady filtered': flags(floor=0.10, earnf=True, adayf=True),
    'P4 runner': flags(k=0),
    'P5 runner filtered': flags(k=0, earnf=True, adayf=True),
    'P6 balanced': flags(floor=0.10, split=(1.0, 0), earnf=True, adayf=True),
    'P7 balanced wick': flags(split=(1.0, 0), earnf=True, adayf=True),
    'P8 10:00 rule': rule1000(),
}
PK['P9 10:00 rule + P6'] = merge(PK['P8 10:00 rule'], PK['P6 balanced'])
SES = [d for d in sorted(D) if d in ATR and YR[d] >= 2019]
def daymap(trs):
    m = {}
    for t in trs: m.setdefault(t['d'], []).append(t)
    return m
PL = {
    'Tradeify Select Flex 50K': dict(start=50000, target=3000, dd=2000, lock=100, dll=0, cons=0.40, min_days=3, win_day=150, win_days=5, share=0.5, cap=2500, min_pay=250, split=1.0, fee=85),
    'Lucid Pro 50K': dict(start=50000, target=3000, dd=2000, lock=100, dll=1200, cons=0.0, min_days=1, buffer=2100, min_pay=500, fcons=0.40, cap=2000, split=0.9, fee=50),
}
def day(dm, d, risk, P):
    pnl = 0.0; dip = 0.0
    for t in dm.get(d, []):
        dip = min(dip, pnl - t['mae'] * risk); pnl += t['r'] * risk
        if P['dll'] and pnl <= -P['dll']: pnl = -P['dll']; dip = min(dip, pnl); break
    return pnl, min(dip, pnl)
def account(i0, dm, risk, P, H=252):
    bal = peak = P['start']; best = 0.0; days = 0; i = i0
    floor = lambda pk: min(pk - P['dd'], P['start'] + P['lock'])
    while True:
        if i >= len(SES) or i - i0 >= H: return ('open', None, None, 0)
        pnl, dip = day(dm, SES[i], risk, P)
        if bal + dip <= floor(peak): return ('evalfail', i - i0, None, 0)
        bal += pnl; best = max(best, pnl); peak = max(peak, bal); days += pnl != 0; i += 1
        prof = bal - P['start']
        if prof >= P['target'] and (P['cons'] == 0 or best <= P['cons'] * prof) and days >= P['min_days']: break
    passed = i - i0; bal = peak = P['start']; wins = 0; cbest = 0.0
    while i < len(SES) and i - i0 < H:
        pnl, dip = day(dm, SES[i], risk, P)
        if bal + dip <= floor(peak): return ('blown', i - i0, passed, 0)
        bal += pnl; peak = max(peak, bal); i += 1; prof = bal - P['start']; cbest = max(cbest, pnl)
        if 'buffer' in P:
            cyc = prof - P['buffer']
            if cyc >= P['min_pay'] and cbest <= P['fcons'] * prof:      # best day ≤ 40 % of the cycle's profit
                return ('paid', i - i0, passed, min(P['cap'], cyc) * P['split'])
        else:
            wins += pnl >= P['win_day']
            if wins >= P['win_days'] and prof * P['share'] >= P['min_pay']: return ('paid', i - i0, passed, min(P['cap'], prof * P['share']) * P['split'])
    return ('open', None, passed, 0)
out = []
def Pr(s=''): print(s); out.append(s)
Pr('Packages: trade stats 2019-26 (net R at today\'s cost)')
for n, trs in PK.items():
    tr = [t for t in trs if YR[t['d']] >= 2019]; r = np.array([t['r'] for t in tr]); L = c = 0
    for x in r: c = c + 1 if x <= 0 else 0; L = max(L, c)
    nd = len({t['d'] for t in tr}); yrs = (SES[-1] - SES[0]) / 365.25
    Pr(f'  {n:22} trades {len(r):4d} ({len(r) / yrs:4.0f}/yr, {nd / yrs:4.0f} days/yr)  net {r.mean():+.3f} R  win {(r > 0).mean() * 100:3.0f}%  longest losing streak {L}')
for pn, P in PL.items():
    Pr(f'\n=== {pn} (fee ≈ ${P["fee"]}); accounts started every 2nd session 2019-01 → 2026-10, horizon 252 sessions')
    Pr(f'  {"package":22} {"risk":>5} | eval pass  fail  med days | paid ≤1mo ≤3mo ≤6mo  never | med sessions to pay | 1st pay $ | fee/payout')
    for n, trs in PK.items():
        dm = daymap(trs)
        for risk in (130, 165, 200, 300):
            R = [account(i0, dm, risk, P) for i0 in range(0, len(SES) - 30, 2)]
            N = len(R); ps = [x for x in R if x[0] != 'evalfail' and x[2] is not None]; paid = [x for x in R if x[0] == 'paid']
            f = lambda k: sum(1 for x in paid if x[1] <= k) / N * 100
            med_pass = np.median([x[2] for x in ps]) if ps else np.nan; med_pay = np.median([x[1] for x in paid]) if paid else np.nan
            fpp = P['fee'] / (len(paid) / N) if paid else float('inf')
            Pr(f'  {n:22} ${risk:4d} | {len(ps) / N * 100:8.0f}% {sum(x[0] == "evalfail" for x in R) / N * 100:4.0f}% {med_pass:6.0f}   | {f(21):6.0f}% {f(63):3.0f}% {f(126):3.0f}% {(1 - len(paid) / N) * 100:5.0f}% | {med_pay:10.0f}        | {np.mean([x[3] for x in paid]) if paid else 0:7.0f}  | {fpp:7.0f}')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/flag_packages.txt'), 'w').write('\n'.join(out) + '\n')
