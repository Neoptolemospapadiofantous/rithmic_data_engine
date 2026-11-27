#!/usr/bin/env python3
"""flag_rotation.py — research/preregistered/2026-11-04_flag_rotation.md. Read-only.
Wick flags (the bot as configured, out/wick_flag_replay_A.csv) on 4 Lucid Flex 50K accounts rotated four ways (F0 same, F1 round robin
by flag, F2 rotate on a green day, F3 rotate by day) at $130 / $260 evaluation risk, vs Book M on 4 accounts. Account rules, clock and
day/DLL logic from final_audit_accounts.py (the audited fresh simulator, lucid50 = Lucid's published rules + the 50 % add-on)."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
ROOT = FA.ROOT; RL = FA.RULES['lucid50']; CAL = FA.CAL; SZ, MLL, TARGET, LOCK_AT, LOCKED, FEE = FA.SZ, FA.MLL, FA.TARGET, FA.LOCK_AT, FA.LOCKED, FA.FEE
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
RAW = []                                       # (date, gross R, stop pts today-scaled, stopped)
for a in csv.reader(open(f'{ROOT}/research/programs/out/wick_flag_replay_A.csv')):
    d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
    if d not in ATR or sp <= 0: continue
    RAW.append((d, float(a[9]) / sp, sp * 307.0 / ATR[d], a[11] == 'stop'))
def fills(risk):
    """date → list of (net $, worst $) per flag at this $ risk, today's size"""
    out = {}
    for d, g, st_, stopped in RAW:
        n = max(1, round(risk / (st_ * 2.0)))
        net = (g * st_ - 1.36 - (0.5 if stopped else 0.0)) * 2.0 * n
        worst = (-st_ - 1.36) * 2.0 * n
        out.setdefault(d, []).append((net, worst))
    return out
YM = {}
def shrink_tables(F):
    by = {}
    for d, L in F.items():
        for x in L: by.setdefault(d // 10000, []).append(x[0])
    return {y: st.mean(v) for y, v in by.items()}

def run_day(trades, bal, floor, dll):
    """sequential flags on one account for one session → (day $, breached)"""
    day = 0.0
    for net, worst in trades:
        if bal + day + worst <= floor: return day + worst, True
        if dll and day + worst <= -dll: return -dll, bal - dll <= floor
        day += net
    return day, bal + day <= floor

def sim(scheme, risk_eval, risk_fund, keep, lo, hi, H, step, n_acct=4):
    FE, FF = fills(risk_eval), fills(risk_fund); ME, MF = shrink_tables(FE), shrink_tables(FF)
    adj = lambda F, M, d: [(n - (1 - keep) * M[d // 10000], w - (1 - keep) * M[d // 10000]) for n, w in F.get(d, [])]
    starts = [i for i in range(0, len(CAL), step) if lo <= CAL[i] <= hi and i + 25 + H <= len(CAL)]
    res = []
    for i0 in starts:
        # per-account state machine; accounts start 5 sessions apart; each slot ≤ 4 purchases
        A = [dict(start=i0 + 5 * k, phase='eval', buys=1, bal=SZ, peak=SZ, best=0.0, days=0, wins=0, cyc=SZ, locked=False, npay=0,
                  ev=[(5 * k, -FEE)], first=None) for k in range(n_acct)]
        turn = 0; flag_no = 0
        for i in range(i0, i0 + H):
            d = CAL[i]; live = [k for k in range(n_acct) if A[k]['start'] <= i and A[k]['phase'] != 'done']
            if not live: continue
            todays = adj(FE, ME, d); todays_f = adj(FF, MF, d)
            if not todays: continue
            assign = {k: [] for k in live}
            if scheme == 'F0': assign = {k: list(range(len(todays))) for k in live}
            elif scheme == 'F1':
                for j in range(len(todays)): assign[live[flag_no % len(live)]].append(j); flag_no += 1
            elif scheme == 'F2': k = live[turn % len(live)]; assign[k] = list(range(len(todays)))
            elif scheme == 'F3': assign[live[i % len(live)]] = list(range(len(todays)))
            for k, idx in assign.items():
                if not idx: continue
                s = A[k]; src = todays if s['phase'] == 'eval' else todays_f
                tr = [src[j] for j in idx if j < len(src)]
                floor = LOCKED if ((RL['lock_eval'] or s['phase'] == 'fund') and (s['locked'] or s['peak'] > LOCK_AT)) else s['peak'] - MLL
                dp, br = run_day(tr, s['bal'], floor, RL['dll'])
                if br:
                    if s['buys'] < 4 and s['phase'] == 'eval' or (s['phase'] == 'fund' and s['buys'] < 4):
                        s.update(phase='eval', buys=s['buys'] + 1, bal=SZ, peak=SZ, best=0.0, days=0, locked=False); s['ev'].append((i - i0, -FEE))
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
                if scheme == 'F2' and dp > 0: turn += 1
        firsts = [s['first'] for s in A]; net = sum(a for s in A for _, a in s['ev'])
        res.append((firsts, net))
    n = len(res); m = 21
    anyle = lambda mo: 100 * sum(any(f is not None and f <= m * mo for f in fs) for fs, _ in res) / n
    none = 100 * sum(all(f is None for f in fs) for fs, _ in res) / n
    return dict(n=n, le3=anyle(3), le6=anyle(6), none=none, net_med=st.median(v for _, v in res))

def bookm(keep, lo, hi, H, step):
    r = FA.run(RL, keep, lo, hi, H, step, 4)
    return dict(n=r['n'], le3=r['le3'], le6=r['le6'], none=r['none'], net_med=r['net_med'])

PER = (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20251031, 126, 5))
fmt = lambda r: f'paid ≤3 mo {r["le3"]:3.0f}%  ≤6 mo {r["le6"]:3.0f}%  none {r["none"]:3.0f}%  net med ${r["net_med"]:+6.0f}  ({r["n"]} starts)'
if __name__ == '__main__':
    print(f'flags in the stream: {len(RAW)} on {len({d for d, *_ in RAW})} flag-days 2010-26')
    for keep in (0.5, 0.0):
        print(f'\n######## edge kept {int(keep * 100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, H, step in PER:
            print(f'== {g} (horizon {H} sessions)')
            print(f'  {"Book M, 4 accounts (benchmark)":44} {fmt(bookm(keep, lo, hi, H, step))}', flush=True)
            for re in (130, 260):
                for sc, nm in (('F0', 'same flags on all'), ('F1', 'round robin by flag'), ('F2', 'rotate on a green day'), ('F3', 'rotate by day')):
                    print(f'  {sc} {nm:24} eval ${re:3d}/fund $130  {fmt(sim(sc, re, 130, keep, lo, hi, H, step))}', flush=True)
