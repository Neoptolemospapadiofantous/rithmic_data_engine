#!/usr/bin/env python3
"""final_audit_accounts.py — check F2 of research/preregistered/2026-11-04_final_audit.md. Read-only.
An INDEPENDENT Lucid Flex 50K account simulator (written fresh; does not import lottery_accounts.py or payout_sim.hpp) for Book M:
evaluation = the first signal of the day from the 10:00 pair (1R), the strong-open cascade or the weak-day long at 3 MNQ; funded =
gap retest 0.75R at 2 MNQ. Points × 307/atr, − 1.36 pts (− 0.5 more on a stop), MNQ $2/pt.

Four rule sets, each at half edge and zero edge:
  replica   the reported assumptions AND the reported clock (one "session" = a day on which some leg has a trade; month = 21 of them)
  calendar  the same rules, but the clock is real NQ RTH sessions (from the edge_lab cache) — a month = 21 real sessions
  lucid50   Lucid's published rules with the 50 % consistency add-on: $2,000 EOD MLL that locks at $50,100 once the balance
            exceeds $52,100 (evaluation AND funded, support article 12945815), 2-day min, DLL $1,200 soft (amount unverified),
            payouts: 5 days ≥ $150 + positive cycle, 50 % of profit ≤ $2,000, ≥ $500, 90 %, MLL → $50,100 after a payout,
            at most 5 payouts; calendar clock
  lucid40   the same with the standard 40 % consistency and 3-day minimum (no add-on)
Intraday: the day's MAE (scaled, after cost) is checked against the MLL — a dip to the MLL breaches (Lucid does not say; conservative).
"""
import csv, bisect, statistics as st, sys
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; R = f'{ROOT}/data/readiness/reports'
COST, SLIP, USD, ATR_NOW, FEE = 1.36, 0.5, 2.0, 307.0, 45.15

def leg(paths, one_r=False):
    """date → per-MNQ dict (net $, worst intraday $, entry epoch); earliest trade of the day across the files."""
    out = {}
    for p in paths:
        for r in csv.DictReader(open(p)):
            d, e = int(r['date']), int(float(r['entry_epoch']))
            sp, g, mae, mfe, atr = float(r['stop_pts']), float(r['gross_pts']), float(r['mae']), float(r['mfe']), float(r['atr'])
            if one_r and sp > 0 and mfe >= sp: g = sp                 # 1R take: MFE reached +1R while the trade was open
            stopped = sp > 0 and g <= -0.98 * sp
            k = ATR_NOW / atr * USD
            net = (g - COST - (SLIP if stopped else 0.0)) * k
            worst = min(min(0.0, mae) * k - COST * k, net)
            if d not in out or e < out[d]['e']: out[d] = {'net': net, 'worst': worst, 'e': e}
    return out

L = {'pair': leg([f'{A}/pdm_mom__full.wf_trades.csv', f'{A}/pdm_gap__full.wf_trades.csv'], one_r=True),
     'cascade': leg([f'{R}/so_cascade__full.wf_trades.csv']), 'weak': leg([f'{R}/weak_day_long__full.wf_trades.csv']),
     'gor': leg([f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv'])}
YEARMEAN = {k: {} for k in L}
for k, T in L.items():
    by = {}
    for d, t in T.items(): by.setdefault(d // 10000, []).append(t['net'])
    YEARMEAN[k] = {y: st.mean(v) for y, v in by.items()}

def trade(legs, d, size, keep):
    c = [k for k in legs if d in L[k]]
    if not c: return None
    k = min(c, key=lambda x: L[x][d]['e']); t = L[k][d]; sh = (1 - keep) * YEARMEAN[k][d // 10000]
    return ((t['net'] - sh) * size, (t['worst'] - sh) * size)

# clocks
TRADE_DAYS = sorted(set().union(*[set(T) for T in L.values()]))
def cache_sessions():
    days = set()
    import time
    with open(f'{ROOT}/data/edge_lab/cache/NQ.csv') as f:
        for ln in f:
            ep = int(ln.split(',', 1)[0])
            if (ep % 86400) // 60 == 600:                               # a bar at 10:00 ET = an RTH session
                g = time.gmtime(ep); days.add(g.tm_year * 10000 + g.tm_mon * 100 + g.tm_mday)
    return days
CAL = sorted(cache_sessions() | {d for d in TRADE_DAYS if d > 20260305})   # cache ends 2026-03; later trade days are sessions too

RULES = {
    'replica':  dict(clock='trade', cons=0.5, mind=2, dll=1200, lock_eval=False, maxpay=99),
    'calendar': dict(clock='cal',   cons=0.5, mind=2, dll=1200, lock_eval=False, maxpay=99),
    'lucid50':  dict(clock='cal',   cons=0.5, mind=2, dll=1200, lock_eval=True,  maxpay=5),
    'lucid40':  dict(clock='cal',   cons=0.4, mind=3, dll=1200, lock_eval=True,  maxpay=5),
}
SZ, MLL, TARGET, LOCK_AT, LOCKED = 50000.0, 2000.0, 3000.0, 52100.0, 50100.0

def day(x, bal, floor, dll):
    net, worst = x
    if dll and worst <= -dll:                                          # soft DLL: flat at −DLL for the day
        return -dll, bal - dll <= floor
    if bal + worst <= floor: return worst, True
    return net, bal + net <= floor

def account(S, i0, end, keep, rl):
    """events (session offset, $) for one account slot: fees negative, payouts (90 %) positive; ≤ 4 purchases."""
    i, ev = i0, []
    for _ in range(4):
        if i >= end: break
        ev.append((i - i0, -FEE)); bal = peak = SZ; best = 0.0; days = 0; passed = False
        while i < end:
            x = trade(['pair', 'cascade', 'weak'], S[i], 3, keep); i += 1
            if x is None: continue
            floor = LOCKED if (rl['lock_eval'] and peak > LOCK_AT) else peak - MLL
            dp, br = day(x, bal, floor, rl['dll'])
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - SZ
            if prof >= TARGET and days >= rl['mind'] and best <= rl['cons'] * prof: passed = True; break
        if not passed: continue
        bal = peak = SZ; locked = False; wins = 0; cyc = bal; npay = 0
        while i < end and npay < rl['maxpay']:
            x = trade(['gor'], S[i], 2, keep); i += 1
            if x is None: continue
            dp, br = day(x, bal, LOCKED if locked else peak - MLL, rl['dll'])
            if br: break
            bal += dp; peak = max(peak, bal); locked = locked or peak > LOCK_AT; wins += dp >= 150
            if wins >= 5 and bal > cyc:
                amt = min(2000.0, 0.5 * (bal - SZ))
                if amt >= 500: bal -= amt; ev.append((i - i0, 0.9 * amt)); npay += 1; wins = 0; cyc = bal; locked = True
        if npay >= rl['maxpay']: break                                 # moved live: out of the prop model
    return ev

def run(rl, keep, lo, hi, H, step, n_acct):
    S = TRADE_DAYS if rl['clock'] == 'trade' else CAL
    starts = [i for i in range(0, len(S), step) if lo <= S[i] <= hi and i + 25 + H <= len(S)]
    res = []
    for i0 in starts:
        accts = [account(S, i0 + 5 * k, i0 + H, keep, rl) for k in range(n_acct)]
        firsts = [min([t + 5 * k for t, a in ev if a > 0], default=None) for k, ev in enumerate(accts)]
        res.append((firsts, sum(a for ev in accts for _, a in ev)))
    n = len(res); m = 21
    anyle = lambda mo: 100 * sum(any(f is not None and f <= m * mo for f in fs) for fs, _ in res) / n
    none = 100 * sum(all(f is None for f in fs) for fs, _ in res) / n
    paid = [min(f for f in fs if f is not None) / m for fs, _ in res if any(f is not None for f in fs)]
    nets = [v for _, v in res]
    return dict(n=n, le3=anyle(3), le6=anyle(6), none=none, med_mo=st.median(paid) if paid else float('nan'),
                net_med=st.median(nets), net_mean=st.mean(nets))

PER = (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20251031, 126, 5))
if __name__ == '__main__':
    print(f'sessions per year on the reported clock (days with a trade) vs real: '
          f'{len([d for d in TRADE_DAYS if 20190101 <= d <= 20241231]) / 6:.0f} vs {len([d for d in CAL if 20190101 <= d <= 20241231]) / 6:.0f}')
    for keep in (0.5, 0.0):
        print(f'\n######## edge kept {int(keep * 100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for name, rl in RULES.items():
            for g, lo, hi, H, step in PER:
                one = run(rl, keep, lo, hi, H, step, 1); five = run(rl, keep, lo, hi, H, step, 5)
                print(f'  {name:9} {g}  ONE acct (≤4 buys): paid ≤3 mo {one["le3"]:3.0f}%  none {one["none"]:3.0f}%  median first '
                      f'{one["med_mo"]:4.1f} mo  net med ${one["net_med"]:+6.0f} | FIVE: any ≤3 mo {five["le3"]:3.0f}%  none {five["none"]:3.0f}%  '
                      f'net med ${five["net_med"]:+6.0f} mean ${five["net_mean"]:+6.0f}  ({one["n"]} starts)', flush=True)
