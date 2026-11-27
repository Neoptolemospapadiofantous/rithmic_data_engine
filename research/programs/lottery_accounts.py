#!/usr/bin/env python3
"""lottery_accounts.py — research/preregistered/2026-11-04_lottery_accounts.md. Read-only.
5 Lucid Flex 50K accounts as lottery tickets: bigger size + daily profit cap + daily stop, rotation R0/R1/R2, funded only on
'amazing days' (A1 model take / A2 VIX fell / A3 both). Account rules = fast_ideas2.py (DLL-fixed)."""
import csv, bisect, statistics as st, datetime as dt, itertools
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
VIX = {int(dt.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y%m%d')): float(r['CLOSE']) for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv'))}
vd = sorted(VIX)
def vfell(d):
    i = bisect.bisect_left(vd, d) - 1; return i >= 1 and VIX[vd[i]] < VIX[vd[i - 1]]
take = {int(r['date']) for r in csv.DictReader(open(f'{FULL}/gap_or_retest__full__meta_live.trades.csv')) if r['take'] == '1'}
def load(path, usd=2.0, atr_today=307.0, cost=1.36, sx=0.5, one_r=False, keep=None):
    T = {}
    for r in csv.DictReader(open(path)):
        d = int(r['date'])
        if keep is not None and not keep(d): continue
        sp = float(r['stop_pts']); k = atr_today / float(r['atr']) * usd; ent = int(float(r['entry_epoch']))
        g = float(r['gross_pts']); mae = min(0.0, float(r['mae'])); mfe = max(0.0, float(r['mfe']))
        if one_r: g = sp if mfe >= sp else g; mae = max(mae, -sp)
        net = g - cost - (sx if (sp > 0 and g <= -0.98 * sp) else 0)
        if d not in T or ent < T[d]['ent']:
            T[d] = dict(ent=ent, net=net * k, mae=mae * k, mfe=(min(mfe, sp) if one_r else mfe) * k, c=cost * k, sx=sx * k)
    return T
pair = {**load(f'{A}/pdm_mom__full.wf_trades.csv', one_r=True), **load(f'{A}/pdm_gap__full.wf_trades.csv', one_r=True)}
L = {'pair': pair, 'cascade': load(f'{RR}/so_cascade__full.wf_trades.csv'), 'weak': load(f'{RR}/weak_day_long__full.wf_trades.csv'),
     'gor': load(f'{A}/gap_or_retest__full.wf_trades.csv', keep=lambda d: d in take), 'gor075': load(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')}
import numpy as np, pandas as pd
_a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 4]).to_numpy(float)
_t = _a[:, 0].astype(np.int64); _day = _t // 86400; _mod = (_t % 86400) // 60
_op = {int(_day[i]): _a[i, 1] for i in np.nonzero(_mod == 570)[0]}; _cl = {int(_day[i]): _a[i, 2] for i in np.nonzero((_mod >= 950) & (_mod <= 959))[0]}
_cd = sorted(_cl); GAP = {}
for dd in sorted(_op):
    j = bisect.bisect_left(_cd, dd) - 1
    if j >= 0: GAP[int((dt.date(1970, 1, 1) + dt.timedelta(days=dd)).strftime('%Y%m%d'))] = np.sign(_op[dd] - _cl[_cd[j]])
DIRS = {}
for f in (f'{A}/pdm_mom__full.wf_trades.csv', f'{A}/pdm_gap__full.wf_trades.csv'):
    for r in csv.DictReader(open(f)): DIRS.setdefault(int(r['date']), int(r['dir']))
L['pairH'] = {d: v for d, v in pair.items() if vfell(d) or GAP.get(d, 0) == DIRS.get(d, 0)}
YM = {k: {y: st.mean(v['net'] for d, v in T.items() if d // 10000 == y) for y in {d // 10000 for d in T}} for k, T in L.items()}
SES = sorted(set(L['pair']) | set(L['cascade']) | set(L['weak']) | set(L['gor075']))
KEEP = [0.5]
def out(leg, d, s, cap, stop):
    t = L[leg][d]; mae, mfe = t['mae'] * s, t['mfe'] * s
    if stop and mae <= -stop: o = -stop - (t['c'] + t['sx']) * s; m = -stop
    elif cap and mfe >= cap: o = cap - t['c'] * s; m = mae
    else: o = t['net'] * s; m = mae
    return o - (1 - KEEP[0]) * YM[leg][d // 10000] * s, m
def first(legs, d):
    c = [k for k in legs if d in L[k]]; return min(c, key=lambda k: L[k][d]['ent']) if c else None
# a "book" = (legs, size, cap, stop, day filter) → day list
def make(legs, s, cap=None, stop=None, filt=None):
    def b(d, acct):
        if filt and not filt(d, acct): return None
        k = first(legs, d); return out(k, d, s, cap, stop) if k else None
    return b
M = ['pair', 'cascade', 'weak']
A1 = lambda d, a: d in take; A2 = lambda d, a: vfell(d); A3 = lambda d, a: d in take and vfell(d)
FEE, CONS, MIND, CAP, MINPAY, DLL = 45.15, 0.5, 2, 2000, 500, 1200
def play(x, bal, floor):
    o, m = x
    if m <= -DLL: return -DLL, bal - DLL <= floor
    if bal + m <= floor: return m, True
    return o, bal + o <= floor
def account(ebook, fbook, i0, H, acct):
    i = i0; end = min(i0 + H, len(SES)); ev = []
    for _ in range(4):
        if i >= end: break
        ev.append((i - i0, -FEE)); bal = peak = 50000.0; best = 0.0; days = 0; ok = False
        while i < end:
            x = ebook(SES[i], (acct, i)); i += 1
            if not x: continue
            dp, br = play(x, bal, peak - 2000)
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - 50000
            if prof >= 3000 and days >= MIND and best <= CONS * prof: ok = True; break
        if not ok: continue
        bal = peak = 50000.0; locked = False; wins = 0; cyc0 = bal
        while i < end:
            x = fbook(SES[i], (acct, i)); i += 1
            if not x: continue
            dp, br = play(x, bal, 50100.0 if locked else peak - 2000)
            if br: break
            bal += dp; peak = max(peak, bal); locked = locked or bal - 50000 > 2100; wins += dp >= 150
            if wins >= 5 and bal - cyc0 > 0:
                amt = min(CAP, 0.5 * (bal - 50000))
                if amt >= MINPAY: bal -= amt; ev.append((i - i0, amt * 0.9)); wins = 0; cyc0 = bal; locked = True
    return ev
def port(i0, H, books):   # books = 5 (ebook, fbook); account k starts 5k sessions later
    return [[(t + 5 * k, a) for t, a in account(e, f, i0 + 5 * k, H - 5 * k, k)] for k, (e, f) in enumerate(books)]
def summ(P):
    n = len(P); paid = [[min([t for t, a in e if a > 0], default=None) for e in p] for p in P]
    anyq = lambda m: 100 * sum(1 for p in paid if any(f is not None and f <= 21 * m for f in p)) / n
    nets = [sum(a for e in p for _, a in e) for p in P]
    return (anyq(2), anyq(3), anyq(6), 100 * sum(all(f is None for f in p) for p in paid) / n, st.mean(nets), st.median(nets),
            st.mean(sum(f is not None for f in p) for p in paid))
fmt = lambda r: f'any paid ≤2/≤3/≤6 mo {r[0]:3.0f}/{r[1]:3.0f}/{r[2]:3.0f}  none {r[3]:3.0f}  net mean ${r[4]:+6.0f} median ${r[5]:+6.0f}  accts paid {r[6]:.2f}'
G2 = make(['gor075'], 2)
FUND = {'plan G2': G2, 'G4 cap600 stop600': make(['gor075'], 4, 600, 600), 'G6 cap1000 stop900': make(['gor075'], 6, 1000, 900)}
FUNDA = {f'{nm} {s} MNQ': make(['gor075'], s, filt=f) for nm, f in (('A1 model take', A1), ('A2 VIX fell', A2), ('A3 both', A3)) for s in (2, 4)}
EVAL = {(s, c, p): make(M, s, c, p) for s in (3, 6, 9) for c in (None, 750, 1000, 1500) for p in (None, 600)}
PER = (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20251031, 126, 5))
def starts(lo, hi, H, step): return [i for i in range(0, len(SES), step) if lo <= SES[i] <= hi and i + 25 + H <= len(SES)]
def ename(k): s, c, p = k; return f'eval {s} MNQ cap {c or "-"} stop {p or "-"}'
if __name__ == '__main__':
    print('5 Lucid Flex 50K accounts, a week apart, 12 months (2025-26: 6) — portfolio reads; edge kept 50 % and 0 % (control)')
    res = {}
    for keep in (0.5, 0.0):
        KEEP[0] = keep; print(f'\n######## edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, H, step in PER:
            S = starts(lo, hi, H, step); print(f'\n== {g} ({len(S)} starts)  STAGE 1, R0 (same book on all 5)')
            for ek, eb in EVAL.items():
                for fn, fb in FUND.items():
                    r = summ([port(i, H, [(eb, fb)] * 5) for i in S]); res[(keep, g, ek, fn)] = r
                    print(f'  {ename(ek):34} {fn:20} {fmt(r)}', flush=True)
            print(f'  -- funded only on amazing days (eval = plan 3 MNQ)')
            for fn, fb in FUNDA.items():
                r = summ([port(i, H, [(EVAL[(3, None, None)], fb)] * 5) for i in S]); res[(keep, g, 'A', fn)] = r
                print(f'  {"eval 3 MNQ (plan)":34} {fn:20} {fmt(r)}', flush=True)
    # stage 2: top 3 stage-1 cells by P(any ≤3 mo) at half edge 2019-24 (ties → higher median net)
    cells = sorted([(k[2], k[3]) for k in res if k[0] == 0.5 and k[1] == '2019-24' and k[2] != 'A'],
                   key=lambda c: (-res[(0.5, '2019-24') + c][1], -res[(0.5, '2019-24') + c][5]))[:3]
    print('\n######## STAGE 2 rotations on the top 3:', [(ename(e), f) for e, f in cells])
    R1 = [['pair'], ['cascade'], ['weak'], ['gor'], ['pairH']]
    for keep in (0.5, 0.0):
        KEEP[0] = keep; print(f'\n######## edge kept {int(keep*100)} %')
        for g, lo, hi, H, step in PER:
            S = starts(lo, hi, H, step); print(f'== {g}')
            for ek, fn in cells:
                s, c, p = ek; fb = FUND[fn]
                r1 = summ([port(i, H, [(make(l, s, c, p), fb) for l in R1]) for i in S])
                rr = lambda d, a: a[1] % 5 == a[0]
                r2 = summ([port(i, H, [(make(M, s, c, p, rr), make(['gor075'], {'plan G2': 2, 'G4 cap600 stop600': 4}.get(fn, 6),
                          *( (None, None) if fn == 'plan G2' else ((600, 600) if fn.startswith('G4') else (1000, 900)) ), rr))] * 5) for i in S])
                print(f'  {ename(ek):34} {fn:20}\n    R0 {fmt(res[(keep, g, ek, fn)])}\n    R1 {fmt(r1)}\n    R2 {fmt(r2)}', flush=True)
