#!/usr/bin/env python3
"""lineup_combos.py — research/preregistered/2026-11-05_lineup_combos.md. Read-only.
Bot lineups on the audited Lucid Flex 50K model (final_audit_accounts.py 'lucid50' via account_per_strategy.account): Book M, cascade,
weak-day, gap-side flags (measured move / 1.25× + earnings skip), with and without standing aside on mega-cap earnings sessions."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
import account_per_strategy as A
ROOT = FA.ROOT; CAL = A.CAL
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
EARN = {int(l) for l in open(f'{ROOT}/research/programs/inputs_earnings/earnings_sessions_engine_rule.txt') if l.strip()}

def flags(series, risk=130, skip_earn=False):   # gap-side flags sized to $risk (1-10 MNQ), the same table as flag_gap_accounts.gflags
    F, by = {}, {}
    for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_exit_series/{series}.csv')):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d not in ATR or sp <= 0 or (skip_earn and d in EARN): continue
        s_ = sp * 307.0 / ATR[d]; g = float(a[9]) / sp; n = min(10, max(1, round(risk / (s_ * 2.0)))); stopped = a[11] == 'stop'
        net = (g * s_ - 1.36 - (0.5 if stopped else 0.0)) * 2.0 * n; worst = (-s_ - 1.36) * 2.0 * n
        F.setdefault(d, []).append((net, worst)); by.setdefault(d // 10000, []).append(net)
    M = {y: st.mean(v) for y, v in by.items()}
    def f(d, keep):
        L = F.get(d)
        if not L: return None
        run = worst = 0.0
        for n_, w in L:
            sh = (1 - keep) * M[d // 10000]; worst = min(worst, run + w - sh); run += n_ - sh
        return run, min(worst, run)
    return f

def skip(fn):   # stand aside on an earnings session
    return lambda d, keep: None if d in EARN else fn(d, keep)

Mx, C, W, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('weak', 3), A.day_fn('gor', 2)
F, FP = flags('s_wick_t_1_x_0'), flags('s_wick_t_1.25_x_0', skip_earn=True)
E = skip
LINEUPS = [
    ('L0  M · M · C · F (reference)', [(Mx, GOR), (Mx, GOR), (C, GOR), (F, GOR)]),
    ('L1  M · M · C · F+', [(Mx, GOR), (Mx, GOR), (C, GOR), (FP, GOR)]),
    ('L2  M+E · M+E · C+E · F+', [(E(Mx), E(GOR)), (E(Mx), E(GOR)), (E(C), E(GOR)), (FP, E(GOR))]),
    ('L3  M · M · W · F+', [(Mx, GOR), (Mx, GOR), (W, GOR), (FP, GOR)]),
    ('L4  M · C · W · F+', [(Mx, GOR), (C, GOR), (W, GOR), (FP, GOR)]),
    ('L5  M · M · M · M', [(Mx, GOR)] * 4),
    ('L6  M · M · C · C', [(Mx, GOR), (Mx, GOR), (C, GOR), (C, GOR)]),
    ('L7  2 accounts: M · F+', [(Mx, GOR), (FP, GOR)]),
    ('L8  M · M · C · W', [(Mx, GOR), (Mx, GOR), (C, GOR), (W, GOR)]),
    ('L9  M+E ×4', [(E(Mx), E(GOR))] * 4),
    ('L10 M+E · M+E · C+E · W+E', [(E(Mx), E(GOR)), (E(Mx), E(GOR)), (E(C), E(GOR)), (E(W), E(GOR))]),
]

def run(lineup, keep, lo, hi, H, step):
    starts = [i for i in range(0, len(CAL), step) if lo <= CAL[i] <= hi and i + 25 + H <= len(CAL)]
    res = []
    for i0 in starts:
        out = [A.account(i0 + 5 * k, i0 + H, keep, ev, fu) for k, (ev, fu) in enumerate(lineup)]
        firsts = [None if f is None else f + 5 * k for k, (_, f) in enumerate(out)]
        res.append((firsts, sum(a for ev, _ in out for _, a in ev)))
    n = len(res); m = 21
    le = lambda mo: 100 * sum(any(f is not None and f <= m * mo for f in fs) for fs, _ in res) / n
    paid = [min(f for f in fs if f is not None) / m for fs, _ in res if any(f is not None for f in fs)]
    return dict(le3=le(3), le6=le(6), none=100 * sum(all(f is None for f in fs) for fs, _ in res) / n,
                med=st.median(paid) if paid else float('nan'), net=st.median(v for _, v in res), n=n)

if __name__ == '__main__':
    R = {}
    for keep in (0.5, 0.0):
        print(f'\n######## edge kept {int(keep * 100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, H, step in A.PER:
            print(f'== {g}')
            for nm, L in LINEUPS:
                r = R[(nm, keep, g)] = run(L, keep, lo, hi, H, step)
                print(f'  {nm:32} paid ≤3 mo {r["le3"]:3.0f}%  ≤6 mo {r["le6"]:3.0f}%  NEVER {r["none"]:3.0f}%  first payout median '
                      f'{r["med"]:4.1f} mo  net med ${r["net"]:+6.0f}  ({r["n"]})', flush=True)
    g1, g2 = A.PER[0][0], A.PER[1][0]
    print('\nRANKING at 50 % edge by P(never), mean of the two periods:')
    for nm, _ in sorted(LINEUPS, key=lambda x: (R[(x[0], 0.5, g1)]['none'] + R[(x[0], 0.5, g2)]['none']) / 2):
        a, b = R[(nm, 0.5, g1)], R[(nm, 0.5, g2)]
        print(f'  {nm:32} never {a["none"]:3.0f}% / {b["none"]:3.0f}%  ≤6 mo {a["le6"]:3.0f}% / {b["le6"]:3.0f}%   '
              f'(zero edge never {R[(nm, 0.0, g1)]["none"]:3.0f}% / {R[(nm, 0.0, g2)]["none"]:3.0f}%)')
    # per-trade check, descriptive: each leg on earnings vs other sessions, $ per MNQ, edge kept 100 %
    print('\nper-trade (descriptive), $ per MNQ at today\'s cost, 2010-26: earnings sessions vs others')
    for k in ('pair', 'cascade', 'weak', 'gor'):
        T = FA.L[k]; e = [t['net'] for d, t in T.items() if d in EARN]; o = [t['net'] for d, t in T.items() if d not in EARN]
        print(f'  {k:8} earnings n {len(e):4d} {st.mean(e) if e else float("nan"):+7.2f}   others n {len(o):4d} {st.mean(o):+7.2f}')
