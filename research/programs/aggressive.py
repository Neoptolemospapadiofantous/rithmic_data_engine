#!/usr/bin/env python3
"""aggressive.py — research/preregistered/2026-11-03_aggressive.md (built on)
fast_ideas2.py — research/preregistered/2026-11-03_fast_ideas2.md. Read-only."""
import csv, bisect, statistics as st, datetime as dt, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    VIX[int(dt.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y%m%d'))] = float(r['CLOSE'])
vd = sorted(VIX)
def vfell(d):
    i = bisect.bisect_left(vd, d) - 1; return i >= 1 and VIX[vd[i]] < VIX[vd[i - 1]]
take = {int(r['date']) for r in csv.DictReader(open(f'{FULL}/gap_or_retest__full__meta_live.trades.csv')) if r['take'] == '1'}
def wft(path, usd_per_pt=2.0, atr_today=307.0, cost=1.36, sx=0.5, one_r=False, keep=None):
    T = {}
    for r in csv.DictReader(open(path)):
        d = int(r['date'])
        if keep is not None and not keep(d): continue
        sp = float(r['stop_pts']); k = atr_today / float(r['atr']); ent = int(float(r['entry_epoch']))
        g = float(r['gross_pts']); mae = min(0.0, float(r['mae'])); mfe = max(0.0, float(r['mfe']))
        if one_r: g = sp if mfe >= sp else g; mae = max(mae, -sp)
        net = g - cost - (sx if (sp > 0 and g <= -0.98 * sp) else 0)
        if d not in T or ent < T[d][0]: T[d] = [ent, net * k * usd_per_pt, mae * k * usd_per_pt]   # $ per 1 contract
    return T
DIRS = {}
for f in (f'{A}/pdm_mom__full.wf_trades.csv', f'{A}/pdm_gap__full.wf_trades.csv'):
    for r in csv.DictReader(open(f)): DIRS.setdefault(int(r['date']), int(r['dir']))
pair = {**wft(f'{A}/pdm_mom__full.wf_trades.csv', one_r=True), **wft(f'{A}/pdm_gap__full.wf_trades.csv', one_r=True)}
import pandas as pd
_a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 4]).to_numpy(float)
_t = _a[:, 0].astype(np.int64); _day = _t // 86400; _mod = (_t % 86400) // 60
_op = {int(_day[i]): _a[i, 1] for i in np.nonzero(_mod == 570)[0]}; _cl = {int(_day[i]): _a[i, 2] for i in np.nonzero((_mod >= 950) & (_mod <= 959))[0]}
_cd = sorted(_cl); GAP = {}
for dd in sorted(_op):
    j = bisect.bisect_left(_cd, dd) - 1
    if j >= 0: GAP[int((dt.date(1970, 1, 1) + dt.timedelta(days=dd)).strftime('%Y%m%d'))] = np.sign(_op[dd] - _cl[_cd[j]])
ORIG = {'pair': pair, 'cascade': wft(f'{RR}/so_cascade__full.wf_trades.csv'), 'weak': wft(f'{RR}/weak_day_long__full.wf_trades.csv'),
        'gor': wft(f'{A}/gap_or_retest__full.wf_trades.csv', keep=lambda d: d in take), 'gor075': wft(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv'),
        'es_casc': wft(f'{RR}/es_cascade__full.wf_trades.csv', 5.0, 57.0, 0.5, 0.25), 'es_weak': wft(f'{RR}/es_weak_day__full.wf_trades.csv', 5.0, 57.0, 0.5, 0.25),
        'es_gor': wft(f'{RR}/es_gap_or_retest__full.wf_trades.csv', 5.0, 57.0, 0.5, 0.25)}
ORIG['pairH'] = {d: v for d, v in pair.items() if vfell(d) or GAP.get(d, 0) == DIRS.get(d, 0)}
YM = {k: {y: st.mean(v[1] for d, v in L.items() if d // 10000 == y) for y in {d // 10000 for d in L}} for k, L in ORIG.items()}
LEG = {}
def shrink(keep):
    for k, L in ORIG.items(): LEG[k] = {d: [v[0], v[1] - (1 - keep) * YM[k][d // 10000], v[2]] for d, v in L.items()}
shrink(1.0)
SES = sorted(set(ORIG['pair']) | set(ORIG['cascade']) | set(ORIG['weak']) | set(ORIG['gor075']))
def first_of(legs, d):
    c = [LEG[k][d] for k in legs if d in LEG[k]]; return min(c, key=lambda v: v[0]) if c else None
# a book returns the day's list of (net$, mae$) at its sizes
def book(name, d):
    if name == 'M_eval': x = first_of(['pair', 'cascade', 'weak'], d); return [(x[1] * 3, x[2] * 3)] if x else []
    if name == 'PHG_eval': x = first_of(['pairH', 'gor'], d); return [(x[1] * 3, x[2] * 3)] if x else []
    if name == 'G2': return [(LEG['gor075'][d][1] * 2, LEG['gor075'][d][2] * 2)] if d in LEG['gor075'] else []
    if name == 'G2E1':
        if d in LEG['gor075']: return [(LEG['gor075'][d][1] * 2, LEG['gor075'][d][2] * 2)]
        x = first_of(['pair', 'cascade', 'weak'], d); return [(x[1], x[2])] if x else []
    if name == 'G2E1_2legs':   # gap retest AND (if any) a second leg the same day at 1 MNQ — the day-stop can bite
        out = []
        if d in LEG['gor075']: out.append((LEG['gor075'][d][0], LEG['gor075'][d][1] * 2, LEG['gor075'][d][2] * 2))
        x = first_of(['pair', 'cascade', 'weak'], d)
        if x: out.append((x[0], x[1], x[2]))
        return [(n, m) for _, n, m in sorted(out)]
    if name == 'ES_eval': x = first_of(['es_casc', 'es_weak'], d); return [(x[1] * 6, x[2] * 6)] if x else []
    if name == 'ES_fund': return [(LEG['es_gor'][d][1] * 4, LEG['es_gor'][d][2] * 4)] if d in LEG['es_gor'] else []
def play(trs, bal, floor, dll=1200, daystop=None):
    dp = 0.0
    for net, mae in trs:
        if daystop is not None and dp >= daystop: break
        if dp + mae <= -dll: dp = -dll; return dp, bal + dp <= floor
        if bal + dp + mae <= floor: return dp + mae, True
        dp += net
    return dp, bal + dp <= floor
FIRM = {'LUCID': dict(fee=45.15, cons=0.5, mind=2, cap=2000, minpay=500, dll=1200),
        'TRADEIFY': dict(fee=59.4, cons=0.4, mind=3, cap=2500, minpay=250, dll=1250)}
def account(firm, ebook, fbook, i0, H=252, daystop=None):
    R = FIRM[firm]; i = i0; end = min(i0 + H, len(SES)); ev = []
    for _a in range(4):
        if i >= end: break
        ev.append((i - i0, -R['fee'])); bal = peak = 50000.0; best = 0.0; days = 0; ok = False
        while i < end:
            trs = book(ebook, SES[i]); i += 1
            if not trs: continue
            dp, br = play(trs, bal, peak - 2000, R['dll'])
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - 50000
            if prof >= 3000 and days >= R['mind'] and best <= R['cons'] * prof: ok = True; break
        if not ok: continue
        bal = peak = 50000.0; locked = False; wins = 0; cyc0 = bal
        while i < end:
            trs = book(fbook, SES[i]); i += 1
            if not trs: continue
            dp, br = play(trs, bal, 50100.0 if locked else peak - 2000, R['dll'], daystop)
            if br: break
            bal += dp; peak = max(peak, bal); locked = locked or bal - 50000 > 2100; wins += dp >= 150
            if wins >= 5 and bal - cyc0 > 0:
                amt = min(R['cap'], 0.5 * (bal - 50000))
                if amt >= R['minpay']: bal -= amt; ev.append((i - i0, amt * 0.9)); wins = 0; cyc0 = bal; locked = True
    return ev
def summ(evs):
    first = [min([t for t, a in e if a > 0], default=None) for e in evs]; n = len(first)
    q = lambda m: 100 * sum(1 for f in first if f is not None and f <= 21 * m) / n
    net = st.mean(sum(a for _, a in e) for e in evs)
    return f'{q(2):3.0f}/{q(3):3.0f}/{q(6):3.0f} never {100*sum(f is None for f in first)/n:3.0f} net ${net:+5.0f}'
SINGLE = [('Lucid Flex: M eval, G2 funded (plan)', lambda i, H: account('LUCID', 'M_eval', 'G2', i, H)),
          ('Lucid Flex: funded G2E1 (extra leg 1 MNQ)', lambda i, H: account('LUCID', 'M_eval', 'G2E1', i, H)),
          ('Lucid Flex: funded G2 + 2nd leg same day', lambda i, H: account('LUCID', 'M_eval', 'G2E1_2legs', i, H)),
          ('   … with day-stop at +$150', lambda i, H: account('LUCID', 'M_eval', 'G2E1_2legs', i, H, 150)),
          ('Tradeify Select Flex: book M', lambda i, H: account('TRADEIFY', 'M_eval', 'G2', i, H)),
          ('Tradeify Select Flex: book PHG', lambda i, H: account('TRADEIFY', 'PHG_eval', 'G2', i, H)),
          ('Lucid Flex on MES (6 / 4 MES)', lambda i, H: account('LUCID', 'ES_eval', 'ES_fund', i, H))]
def port(i, H, mix):
    ev = []
    for k, f in enumerate(mix): ev += [(t + 5 * k, a) for t, a in f(i + 5 * k, H - 5 * k)]
    return ev
LM = lambda i, H: account('LUCID', 'M_eval', 'G2', i, H)
MIXES = [('5 × Lucid Flex M', [LM] * 5),
         ('3 Lucid M + 2 Tradeify Select PHG', [LM] * 3 + [lambda i, H: account('TRADEIFY', 'PHG_eval', 'G2', i, H)] * 2),
         ('3 Lucid M (NQ) + 2 Lucid MES', [LM] * 3 + [lambda i, H: account('LUCID', 'ES_eval', 'ES_fund', i, H)] * 2)]

def mk(eq):
    def f(d):
        x = first_of(['pair', 'cascade', 'weak'], d); return [(x[1] * eq, x[2] * eq)] if x else []
    return f
def fk(gq, eq_idle):
    def f(d):
        if d in LEG['gor075']: return [(LEG['gor075'][d][1] * gq, LEG['gor075'][d][2] * gq)]
        if eq_idle == 0: return []
        x = first_of(['pair', 'cascade', 'weak'], d); return [(x[1] * eq_idle, x[2] * eq_idle)] if x else []
    return f
def acct(kind, ef, ff, i0, H=252):
    i = i0; end = min(i0 + H, len(SES)); ev = []; fee = 45.15 if kind == 'FLEX' else 62.5
    for _a in range(4):
        if i >= end: break
        ev.append((i - i0, -fee)); bal = peak = 50000.0; best = 0.0; days = 0; ok = False
        while i < end:
            trs = ef(SES[i]); i += 1
            if not trs: continue
            dp, br = play(trs, bal, peak - 2000, 1200)
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - 50000
            if kind == 'FLEX' and prof >= 3000 and days >= 2 and best <= 0.5 * prof: ok = True; break
            if kind == 'PRO' and prof >= 3000: ok = True; break
        if not ok: continue
        bal = peak = 50000.0; locked = False; wins = 0; cyc0 = bal; cbest = 0.0; npay = 0
        while i < end:
            trs = ff(SES[i]); i += 1
            if not trs: continue
            dp, br = play(trs, bal, 50100.0 if locked else peak - 2000, 1200)
            if br: break
            bal += dp; peak = max(peak, bal); cyc = bal - cyc0; cbest = max(cbest, dp)
            if kind == 'FLEX':
                locked = locked or bal - 50000 > 2100; wins += dp >= 150
                if wins >= 5 and cyc > 0:
                    amt = min(2000, 0.5 * (bal - 50000))
                    if amt >= 500: bal -= amt; ev.append((i - i0, amt * 0.9)); wins = 0; cyc0 = bal; locked = True
            else:
                locked = locked or bal >= 52100
                if bal >= 52100 and cyc >= 500 and cbest <= 0.4 * cyc:
                    amt = min(2000 if npay == 0 else 2500, bal - 52100)
                    if amt >= 500: bal -= amt; ev.append((i - i0, amt * 0.9)); npay += 1; cyc0 = bal; cbest = 0.0
    return ev
G = []
for eq in (3, 4, 5, 6):
    for nm, gq, idle in (('G2', 2, 0), ('G3', 3, 0), ('G4', 4, 0), ('G2E1', 2, 1), ('G3E1', 3, 1), ('G4E2', 4, 2)):
        G.append((f'FLEX eval {eq} / {nm}', 'FLEX', mk(eq), fk(gq, idle)))
for eq, gq in ((5, 4), (8, 6), (8, 4), (5, 6)):
    G.append((f'PRO  eval {eq} / G{gq}', 'PRO', mk(eq), fk(gq, 0)))
def stats(evs):
    first = [min([t for t, a in e if a > 0], default=None) for e in evs]; n = len(first)
    q = lambda m: 100 * sum(1 for f in first if f is not None and f <= 21 * m) / n
    nets = [sum(a for _, a in e) for e in evs]
    return q(2), q(3), 100 * sum(f is None for f in first) / n, st.mean(nets), st.median(nets)
out = {}
for keep in (0.5, 1.0, 0.0):
    shrink(keep); print(f'\n== edge kept {int(keep*100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
    print('   ≤2mo/≤3mo % | never % | MEAN / MEDIAN net $ per account   (2019-24 | 2025-26)')
    for nm, kind, ef, ff in G:
        row = []
        for g, lo, hi, H in (('19-24', 20190101, 20241231, 252), ('25-26', 20250101, 20251031, 126)):
            S = [i for i in range(0, len(SES), 5) if lo <= SES[i] <= hi]
            s = stats([acct(kind, ef, ff, i, H) for i in S]); out[(keep, g, nm)] = s
            row.append(f'{s[0]:3.0f}/{s[1]:3.0f} nv {s[2]:3.0f} {s[3]:+6.0f}/{s[4]:+6.0f}')
        print(f'  {nm:24} ' + ' | '.join(row), flush=True)
shrink(0.5)
top = sorted([g for g in G], key=lambda g: -min(out[(0.5, '19-24', g[0])][3], out[(0.5, '25-26', g[0])][3]))[:3]
print('\n5 accounts a week apart, half edge — total net: mean / median / no payout at all')
for nm, kind, ef, ff in [G[0]] + top:
    for g, lo, hi, H in (('19-24', 20190101, 20241231, 252), ('25-26', 20250101, 20251031, 126)):
        S2 = [i for i in range(0, len(SES), 5) if lo <= SES[i] <= hi and i + 25 + H <= len(SES)]
        tot = []; nv = 0
        for i in S2:
            e = []
            for k in range(5): e += [(t + 5 * k, a) for t, a in acct(kind, ef, ff, i + 5 * k, H - 5 * k)]
            tot.append(sum(a for _, a in e)); nv += not any(a > 0 for _, a in e)
        print(f'  {nm:24} {g}: mean ${st.mean(tot):+7.0f}  median ${st.median(tot):+7.0f}  none {100*nv/len(S2):3.0f}%')
