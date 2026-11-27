#!/usr/bin/env python3
"""flag_gap_accounts.py — tests 4-6 of research/preregistered/2026-11-05_gap_flags_battery.md. Read-only.
Gap-side flags (arm D, out/wick_flag_replay_D.csv) as a prop account, added to Book M's evaluation, and in the 4-account lineup, on
the audited Lucid model (final_audit_accounts.py lucid50 via account_per_strategy.py)."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
import account_per_strategy as A
ROOT = FA.ROOT; CAL = FA.CAL
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
RAW = {}
for a in csv.reader(open(f'{ROOT}/research/programs/out/wick_flag_replay_D.csv')):
    d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
    if d in ATR and sp > 0: RAW.setdefault(d, []).append((float(a[9]) / sp, sp * 307.0 / ATR[d], a[11] == 'stop'))
def table(risk):
    out, by = {}, {}
    for d, L in RAW.items():
        for g, s_, stopped in L:
            n = min(10, max(1, round(risk / (s_ * 2.0))))
            net = (g * s_ - 1.36 - (0.5 if stopped else 0.0)) * 2.0 * n; worst = (-s_ - 1.36) * 2.0 * n
            out.setdefault(d, []).append((net, worst)); by.setdefault(d // 10000, []).append(net)
    return out, {y: st.mean(v) for y, v in by.items()}
GT = {130: table(130), 260: table(260)}
def gflags(risk):
    F, M = GT[risk]
    def f(d, keep):
        L = [(n - (1 - keep) * M[d // 10000], w - (1 - keep) * M[d // 10000]) for n, w in F.get(d, [])]
        if not L: return None
        run = worst = 0.0
        for n, w in L: worst = min(worst, run + w); run += n
        return run, min(worst, run)
    return f
def combo(*fns):
    def f(d, keep):
        parts = [x for x in (g(d, keep) for g in fns) if x]
        if not parts: return None
        run = worst = 0.0
        for n, w in parts: worst = min(worst, run + w); run += n
        return run, min(worst, run)
    return f
def run(lineup, keep, lo, hi, H, step):
    starts = [i for i in range(0, len(CAL), step) if lo <= CAL[i] <= hi and i + 25 + H <= len(CAL)]
    res = []
    for i0 in starts:
        out = [A.account(i0 + 5 * k, i0 + H, keep, ev, fu) for k, (ev, fu) in enumerate(lineup)]
        firsts = [None if f is None else f + 5 * k for k, (_, f) in enumerate(out)]
        res.append((firsts, sum(a for ev, _ in out for _, a in ev)))
    n = len(res); m = 21
    anyle = lambda mo: 100 * sum(any(f is not None and f <= m * mo for f in fs) for fs, _ in res) / n
    paid = [min(f for f in fs if f is not None) / m for fs, _ in res if any(f is not None for f in fs)]
    return (f'paid ≤3 mo {anyle(3):3.0f}%  ≤6 mo {anyle(6):3.0f}%  none {100 * sum(all(f is None for f in fs) for fs, _ in res) / n:3.0f}%  '
            f'first payout {st.median(paid) if paid else float("nan"):4.1f} mo  net med ${st.median(v for _, v in res):+6.0f}  ({n})')
M, GOR, CAS, ALLF = A.day_fn('M', 3), A.day_fn('gor', 2), A.day_fn('cascade', 3), A.day_fn('flags', 3)
G130, G260 = gflags(130), gflags(260)
LINEUPS = [
    ('1 account: Book M (plan)', [(M, GOR)]),
    ('1 account: gap flags $130, funded $130', [(G130, G130)]),
    ('1 account: gap flags $260, funded gap retest', [(G260, GOR)]),
    ('1 account: Book M + gap flags $130 on the eval, funded gap retest', [(combo(M, G130), GOR)]),
    ('4 accounts: Book M x4 (plan)', [(M, GOR)] * 4),
    ('4 accounts: gap flags $130 x4, funded gap retest', [(G130, GOR)] * 4),
    ('4 accounts: (Book M + gap flags) x4, funded gap retest', [(combo(M, G130), GOR)] * 4),
    ('4 accounts: M / M / cascade / all flags (best so far)', [(M, GOR), (M, GOR), (CAS, GOR), (ALLF, GOR)]),
    ('4 accounts: M / M / cascade / GAP flags', [(M, GOR), (M, GOR), (CAS, GOR), (G130, GOR)]),
]
if __name__ == '__main__':
    for keep in (0.5, 0.0):
        print(f'\n######## edge kept {int(keep * 100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, H, step in A.PER:
            print(f'== {g}')
            for nm, L in LINEUPS: print(f'  {nm:62} {run(L, keep, lo, hi, H, step)}', flush=True)
