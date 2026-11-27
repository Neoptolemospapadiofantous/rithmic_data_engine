#!/usr/bin/env python3
"""flag_fullport.py — research/preregistered/2026-11-04_flag_fullport.md. Read-only.
Trail flags (≤ 2 a day, stop once green) sized "full port" just under Lucid's $1,200 DLL, on 1 and 4 Lucid Flex 50K accounts (the
audited model in final_audit_accounts.py, lucid50 rules, real clock) vs Book M."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
ROOT = FA.ROOT; RL = FA.RULES['lucid50']; CAL = FA.CAL; SZ, MLL, TARGET, LOCK_AT, LOCKED, FEE = FA.SZ, FA.MLL, FA.TARGET, FA.LOCK_AT, FA.LOCKED, FA.FEE
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
RAW = {}                                       # date → [(gross R, stop today, stopped)] in order
for a in csv.reader(open(f'{ROOT}/research/programs/out/wick_flag_replay_trail_max2.csv')):
    d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
    if d in ATR and sp > 0: RAW.setdefault(d, []).append((float(a[9]) / sp, sp * 307.0 / ATR[d], a[11] in ('stop', 'trail')))
def fills(risk, first_only):
    out, by = {}, {}
    for d, L in RAW.items():
        for g, s_, stopped in (L[:1] if first_only else L):
            n = min(20, max(1, round(risk / (s_ * 2.0))))
            net = (g * s_ - 1.36 - (0.5 if stopped else 0.0)) * 2.0 * n; worst = (-s_ - 1.36) * 2.0 * n
            out.setdefault(d, []).append((net, worst)); by.setdefault(d // 10000, []).append(net)
    return out, {y: st.mean(v) for y, v in by.items()}
def run_day(tr, bal, floor, dll):
    day = 0.0
    for net, worst in tr:
        if bal + day + worst <= floor: return day + worst, True
        if dll and day + worst <= -dll: return -dll, bal - dll <= floor
        day += net
    return day, bal + day <= floor
def sim(risk_e, first_e, risk_f, first_f, keep, lo, hi, H, step, n_acct):
    (FE, ME), (FF, MF) = fills(risk_e, first_e), fills(risk_f, first_f)
    adj = lambda F, M, d: [(n - (1 - keep) * M[d // 10000], w - (1 - keep) * M[d // 10000]) for n, w in F.get(d, [])]
    starts = [i for i in range(0, len(CAL), step) if lo <= CAL[i] <= hi and i + 25 + H <= len(CAL)]
    res = []
    for i0 in starts:
        A = [dict(start=i0 + 5 * k, phase='eval', buys=1, bal=SZ, peak=SZ, best=0.0, days=0, wins=0, cyc=SZ, locked=False, npay=0,
                  ev=[(5 * k, -FEE)], first=None) for k in range(n_acct)]
        for i in range(i0, i0 + H):
            d = CAL[i]
            for s in A:
                if s['start'] > i or s['phase'] == 'done': continue
                tr = adj(FE, ME, d) if s['phase'] == 'eval' else adj(FF, MF, d)
                if not tr: continue
                floor = LOCKED if (s['locked'] or s['peak'] > LOCK_AT) else s['peak'] - MLL
                dp, br = run_day(tr, s['bal'], floor, RL['dll'])
                if br:
                    if s['buys'] < 4: s.update(phase='eval', buys=s['buys'] + 1, bal=SZ, peak=SZ, best=0.0, days=0, locked=False); s['ev'].append((i - i0, -FEE))
                    else: s['phase'] = 'done'
                    continue
                s['bal'] += dp; s['peak'] = max(s['peak'], s['bal'])
                if s['phase'] == 'eval':
                    s['best'] = max(s['best'], dp); s['days'] += 1; prof = s['bal'] - SZ
                    if prof >= TARGET and s['days'] >= RL['mind'] and s['best'] <= RL['cons'] * prof:
                        s.update(phase='fund', bal=SZ, peak=SZ, wins=0, cyc=SZ, locked=False)
                else:
                    s['locked'] = s['locked'] or s['peak'] > LOCK_AT; s['wins'] += dp >= 150
                    if s['wins'] >= 5 and s['bal'] > s['cyc']:
                        amt = min(2000.0, 0.5 * (s['bal'] - SZ))
                        if amt >= 500:
                            s['bal'] -= amt; s['ev'].append((i - i0, 0.9 * amt)); s['npay'] += 1; s['wins'] = 0; s['cyc'] = s['bal']; s['locked'] = True
                            if s['first'] is None: s['first'] = i - i0
                            if s['npay'] >= RL['maxpay']: s['phase'] = 'done'
        res.append(([s['first'] for s in A], sum(a for s in A for _, a in s['ev'])))
    n = len(res); m = 21
    anyle = lambda mo: 100 * sum(any(f is not None and f <= m * mo for f in fs) for fs, _ in res) / n
    return dict(n=n, le3=anyle(3), le6=anyle(6), none=100 * sum(all(f is None for f in fs) for fs, _ in res) / n,
                net_med=st.median(v for _, v in res))
fmt = lambda r: f'paid ≤3 mo {r["le3"]:3.0f}%  ≤6 mo {r["le6"]:3.0f}%  none {r["none"]:3.0f}%  net med ${r["net_med"]:+6.0f}  ({r["n"]})'
PER = (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20251031, 126, 5))
CELLS = [('P575  eval $575 ≤2/day, funded same', 575, False, 575, False), ('P575  eval $575 ≤2/day, funded $130', 575, False, 130, False),
         ('P1150 eval $1,150 1/day, funded same', 1150, True, 1150, True), ('P1150 eval $1,150 1/day, funded $130', 1150, True, 130, False)]
if __name__ == '__main__':
    print(f'trail flags ≤ 2 a day: {sum(len(v) for v in RAW.values())} trades on {len(RAW)} flag-days 2010-26')
    for keep in (0.5, 0.0):
        print(f'\n######## edge kept {int(keep * 100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, H, step in PER:
            for na in (1, 4):
                print(f'== {g}, {na} account(s)')
                b = FA.run(RL, keep, lo, hi, H, step, na)
                print(f'  {"Book M (benchmark)":40} paid ≤3 mo {b["le3"]:3.0f}%  ≤6 mo {b["le6"]:3.0f}%  none {b["none"]:3.0f}%  net med ${b["net_med"]:+6.0f}  ({b["n"]})')
                for nm, re, fe, rf, ff in CELLS: print(f'  {nm:40} {fmt(sim(re, fe, rf, ff, keep, lo, hi, H, step, na))}', flush=True)
