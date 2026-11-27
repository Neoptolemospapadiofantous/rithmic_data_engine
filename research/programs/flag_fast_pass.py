#!/usr/bin/env python3
"""flag_fast_pass.py (2026-11-05, founder: "with discretionary flags … I can take it within 1-2 weeks" → "validate idea"). Read-only.
How fast can REAL flag sequences pass a Lucid Flex 50K evaluation (published rules + 50 % add-on: $3,000, $2,000 EOD MLL locking at
$50,100, 2-day minimum, best day ≤ 50 % of profit, DLL $1,200 soft)? Rule-based gap-side flags (arm D trades) and all flags (arm B), at
$130 / $300 / $600 risk per flag (≤ 10 / 20 MNQ), every start 2019-24 and 2025-26: P(pass ≤ 10 / ≤ 21 sessions), P(blown first),
median sessions to pass. Half edge and zero edge. Accounts model: final_audit_accounts.py."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
ROOT = FA.ROOT; CAL = FA.CAL; RL = FA.RULES['lucid50']
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
def stream(path):
    raw = {}
    for a in csv.reader(open(path)):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d in ATR and sp > 0: raw.setdefault(d, []).append((float(a[9]) / sp, sp * 307.0 / ATR[d], a[11] == 'stop'))
    return raw
S = {'gap-side flags (arm D)': stream(f'{ROOT}/research/programs/out/wick_flag_replay_D.csv'),
     'all flags (arm B rule)': stream(f'{ROOT}/research/programs/out/wick_flag_replay_A.csv')}
def table(raw, risk, cap):
    out, by = {}, {}
    for d, L in raw.items():
        for g, s_, stopped in L[:2]:                                    # at most 2 flags a day
            n = min(cap, max(1, round(risk / (s_ * 2.0))))
            net = (g * s_ - 1.36 - (0.5 if stopped else 0.0)) * 2.0 * n; worst = (-s_ - 1.36) * 2.0 * n
            out.setdefault(d, []).append((net, worst)); by.setdefault(d // 10000, []).append(net)
    return out, {y: st.mean(v) for y, v in by.items()}
def evals(F, M, keep, lo, hi, step):
    res = []
    for i0 in [i for i in range(0, len(CAL), step) if lo <= CAL[i] <= hi and i + 60 <= len(CAL)]:
        bal = peak = FA.SZ; best = 0.0; days = 0; out = None
        for i in range(i0, i0 + 60):
            L = [(n - (1 - keep) * M[CAL[i] // 10000], w - (1 - keep) * M[CAL[i] // 10000]) for n, w in F.get(CAL[i], [])]
            if not L: continue
            run = worst = 0.0
            for n, w in L: worst = min(worst, run + w); run += n
            floor = FA.LOCKED if peak > FA.LOCK_AT else peak - FA.MLL
            dp, br = FA.day((run, min(worst, run)), bal, floor, RL['dll'])
            if br: out = ('blown', i - i0 + 1); break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - FA.SZ
            if prof >= FA.TARGET and days >= RL['mind'] and best <= RL['cons'] * prof: out = ('pass', i - i0 + 1); break
        res.append(out or ('open', 60))
    n = len(res); p = [s for k, s in res if k == 'pass']
    return (f'pass ≤10 sessions {100 * sum(s <= 10 for s in p) / n:3.0f}%  ≤21 {100 * sum(s <= 21 for s in p) / n:3.0f}%  ≤60 {100 * len(p) / n:3.0f}%  '
            f'blown first {100 * sum(k == "blown" for k, _ in res) / n:3.0f}%  median to pass {st.median(p) if p else float("nan"):4.0f} sessions  ({n} starts)')
if __name__ == '__main__':
    for keep in (0.5, 0.0):
        print(f'\n######## edge kept {int(keep * 100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, step in (('2019-24', 20190101, 20241231, 5), ('2025-26', 20250101, 20260930, 3)):
            print(f'== {g}')
            for nm, raw in S.items():
                for risk, cap in ((130, 10), (300, 20), (600, 20)):
                    F, M = table(raw, risk, cap)
                    print(f'  {nm:24} ${risk:<4} {evals(F, M, keep, lo, hi, step)}', flush=True)
