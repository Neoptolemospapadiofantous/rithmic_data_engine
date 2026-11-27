#!/usr/bin/env python3
"""flag_funded.py — research/preregistered/2026-11-04_flag_funded.md. Read-only.
Book M evaluation (3 MNQ) → funded account trading the plan's gap retest, the flags ($130 / $260 per flag) or both, on the audited
Lucid model (final_audit_accounts.py, lucid50, real clock)."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
ROOT = FA.ROOT; RL = FA.RULES['lucid50']; CAL = FA.CAL
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
RAW = {}
for a in csv.reader(open(f'{ROOT}/research/programs/out/wick_flag_replay_A.csv')):
    d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
    if d in ATR and sp > 0: RAW.setdefault(d, []).append((float(a[9]) / sp, sp * 307.0 / ATR[d], a[11] == 'stop'))
def flag_table(risk):
    out, by = {}, {}
    for d, L in RAW.items():
        for g, s_, stopped in L:
            n = max(1, round(risk / (s_ * 2.0)))
            net = (g * s_ - 1.36 - (0.5 if stopped else 0.0)) * 2.0 * n; worst = (-s_ - 1.36) * 2.0 * n
            out.setdefault(d, []).append((net, worst)); by.setdefault(d // 10000, []).append(net)
    return out, {y: st.mean(v) for y, v in by.items()}
FT = {130: flag_table(130), 260: flag_table(260)}
def funded_day(cell, d, keep):
    """→ (day net $, day worst $) or None when nothing trades"""
    parts = []
    if cell in ('PLAN', 'BOTH'):
        x = FA.trade(['gor'], d, 2, keep)
        if x: parts.append([x])
    if cell in ('FLAGS130', 'FLAGS260', 'BOTH'):
        F, M = FT[260 if cell == 'FLAGS260' else 130]
        L = [(n - (1 - keep) * M[d // 10000], w - (1 - keep) * M[d // 10000]) for n, w in F.get(d, [])]
        if L: parts.append(L)
    if not parts: return None
    net = worst = run = 0.0
    for L in parts:                       # sequential: each trade dips to its worst before resolving
        for n, w in L: worst = min(worst, run + w); run += n
    return run, min(worst, run)
def account(S, i0, end, keep, cell):
    i, ev, first = i0, [], None
    for _ in range(4):
        if i >= end: break
        ev.append((i - i0, -FA.FEE)); bal = peak = FA.SZ; best = 0.0; days = 0; passed = False
        while i < end:
            x = FA.trade(['pair', 'cascade', 'weak'], S[i], 3, keep); i += 1
            if x is None: continue
            floor = FA.LOCKED if peak > FA.LOCK_AT else peak - FA.MLL
            dp, br = FA.day(x, bal, floor, RL['dll'])
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - FA.SZ
            if prof >= FA.TARGET and days >= RL['mind'] and best <= RL['cons'] * prof: passed = True; break
        if not passed: continue
        bal = peak = FA.SZ; locked = False; wins = 0; cyc = bal; npay = 0
        while i < end and npay < RL['maxpay']:
            x = funded_day(cell, S[i], keep); i += 1
            if x is None: continue
            dp, br = FA.day(x, bal, FA.LOCKED if locked else peak - FA.MLL, RL['dll'])
            if br: break
            bal += dp; peak = max(peak, bal); locked = locked or peak > FA.LOCK_AT; wins += dp >= 150
            if wins >= 5 and bal > cyc:
                amt = min(2000.0, 0.5 * (bal - FA.SZ))
                if amt >= 500:
                    bal -= amt; ev.append((i - i0, 0.9 * amt)); npay += 1; wins = 0; cyc = bal; locked = True
                    if first is None: first = i - i0
        if npay >= RL['maxpay']: break
    return ev, first
def run(cell, keep, lo, hi, H, step, n_acct):
    starts = [i for i in range(0, len(CAL), step) if lo <= CAL[i] <= hi and i + 25 + H <= len(CAL)]
    res = []
    for i0 in starts:
        A = [account(CAL, i0 + 5 * k, i0 + H, keep, cell) for k in range(n_acct)]
        firsts = [None if f is None else f + 5 * k for k, (_, f) in enumerate(A)]
        res.append((firsts, sum(a for ev, _ in A for _, a in ev), sum(1 for ev, _ in A for _, a in ev if a > 0)))
    n = len(res); m = 21
    anyle = lambda mo: 100 * sum(any(f is not None and f <= m * mo for f in fs) for fs, _, _ in res) / n
    paid = [min(f for f in fs if f is not None) / m for fs, _, _ in res if any(f is not None for f in fs)]
    pays = [p for fs, _, p in res if p > 0]
    return (f'paid ≤3 mo {anyle(3):3.0f}%  ≤6 mo {anyle(6):3.0f}%  none {100 * sum(all(f is None for f in fs) for fs, _, _ in res) / n:3.0f}%  '
            f'median first {st.median(paid) if paid else float("nan"):4.1f} mo  payouts {st.mean(pays) if pays else 0:3.1f}  net med ${st.median(v for _, v, _ in res):+6.0f}  ({n})')
PER = (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20251031, 126, 5))
CELLS = [('PLAN', 'funded = gap retest 2 MNQ (plan)'), ('FLAGS130', 'funded = flags $130'), ('FLAGS260', 'funded = flags $260'),
         ('BOTH', 'funded = gap retest + flags $130')]
if __name__ == '__main__':
    for keep in (0.5, 0.0):
        print(f'\n######## edge kept {int(keep * 100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, H, step in PER:
            for na in (1, 4):
                print(f'== {g}, {na} account(s); evaluation = Book M 3 MNQ')
                for c, nm in CELLS: print(f'  {nm:36} {run(c, keep, lo, hi, H, step, na)}', flush=True)
