#!/usr/bin/env python3
"""growth25_official.py — research/preregistered/2026-11-03_growth25_official.md. Read-only."""
import csv, collections, statistics as st, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
def wft(path, one_r=False):
    T = {}
    for r in csv.DictReader(open(path)):
        d = int(r['date']); sp = float(r['stop_pts']); k = 307.0 / float(r['atr'])
        net = float(r['net_pts']); mae = min(0.0, float(r['mae'])); mfe = max(0.0, float(r['mfe'])); ent = int(float(r['entry_epoch']))
        if one_r: net = sp - 1.0 if mfe >= sp else net; mae = max(mae, -sp)
        if d not in T or ent < T[d][0]: T[d] = [ent, net * k, mae * k, mfe * k]
    return T
pair = {**wft(f'{FULL}/pdm_mom__full.wf_trades.csv', True), **wft(f'{FULL}/pdm_gap__full.wf_trades.csv', True)}
EVAL = {'pair': pair, 'cascade': wft(f'{RR}/so_cascade__full.wf_trades.csv'), 'weak': wft(f'{RR}/weak_day_long__full.wf_trades.csv')}
FUND = {'gor075': wft(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')}
SES = sorted(set().union(*[set(L) for L in list(EVAL.values()) + list(FUND.values())]))
ORIG = {k: {d: list(v) for d, v in L.items()} for k, L in list(EVAL.items()) + list(FUND.items())}
YM = {k: {y: st.mean(v[1] for d, v in L.items() if d // 10000 == y) for y in {d // 10000 for d in L}} for k, L in ORIG.items()}
def shrink(keep):
    for k, L in ORIG.items():
        tgt = EVAL if k in EVAL else FUND
        tgt[k] = {d: [v[0], v[1] - (1 - keep) * YM[k][d // 10000], v[2], v[3]] for d, v in L.items()}
PV = 2.0
def pick(book, d):
    c = [v for L in book.values() if (v := L.get(d))]
    return min(c) if c else None
def window(i0, intraday=False, dll_fail=False, qe=4, qf=2, H=252, budget=300, fee=59.0):
    i = i0; end = min(i0 + H, len(SES)); spent = paid = 0.0; first = None
    while i < end and spent + fee <= budget:
        spent += fee; bal = peak = 25000.0; ok = False
        while i < end:
            tr = pick(EVAL, SES[i]); i += 1
            if not tr: continue
            _, net, mae, mfe = tr; p = net * PV * qe; dip = mae * PV * qe
            if dip <= -600:
                if dll_fail: break
                p = -600.0; dip = -600.0   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
            if intraday: peak = max(peak, bal + mfe * PV * qe)
            if bal + dip <= peak - 1000: break
            bal += p; peak = max(peak, bal)
            if bal - 25000 >= 1500: ok = True; break
        if not ok: continue
        bal = peak = 25000.0; locked = False; wins = 0; best = 0.0; c0 = bal
        while i < end:
            tr = pick(FUND, SES[i]); i += 1
            if not tr: continue
            _, net, mae, mfe = tr; p = net * PV * qf; dip = mae * PV * qf
            if dip <= -600:
                if dll_fail: break
                p = -600.0; dip = -600.0   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
            if intraday and not locked: peak = max(peak, bal + mfe * PV * qf)
            floor = 25100.0 if locked else peak - 1000
            if bal + dip <= floor: break
            bal += p; peak = max(peak, bal); locked = locked or peak - 1000 >= 25100
            wins += p >= 100; best = max(best, p)
            cyc = bal - c0
            if wins >= 5 and bal >= 26500 and cyc > 0 and best <= 0.35 * cyc:
                amt = min(1000.0, 0.5 * (bal - 25000))
                if amt >= 250:
                    bal -= amt; paid += amt; first = first if first is not None else i - i0; wins = 0; best = 0.0; c0 = bal
    return first, paid, spent
def report(lab, **kw):
    out = []
    for g, lo, hi in (('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20251031)):
        R = [window(i, **kw) for i in range(0, len(SES), 5) if lo <= SES[i] <= hi]; n = len(R); f = [r[0] for r in R]
        w = lambda D: 100 * sum(x is not None and x <= D for x in f) / n
        out.append(f'{g}: ≤2mo {w(42):3.0f} ≤3mo {w(63):3.0f} ≤6mo {w(126):3.0f} nothing {100*sum(r[1]==0 for r in R)/n:3.0f} EV {st.mean(r[1]-r[2] for r in R):+5.0f}' +
                   (f' med {st.median([x for x in f if x is not None])/21:.1f}mo' if any(x is not None for x in f) else ''))
    print(f'{lab:46} ' + ' | '.join(out), flush=True)
print('25K multi plan on Tradeify Growth 25K ($59, $300 budget, 12 months); eval pair/cascade/weak 4 MNQ, funded gap retest 0.75R 2 MNQ')
report('OFFICIAL: EOD trail, DLL pause')
report('old assumption: intraday trail, DLL pause', intraday=True)
report('old assumption: intraday trail, DLL fail', intraday=True, dll_fail=True)
report('official, funded 1 MNQ', qf=1)
shrink(0.5); report('official, edge kept 50 % per leg (per year)')
shrink(0.34); report('official, edge kept 34 % per leg (per year)')
shrink(0.0); report('control: zero edge', )
