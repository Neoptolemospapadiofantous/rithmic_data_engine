#!/usr/bin/env python3
"""funded_after_buffer.py (2026-11-06, founder: "I will build the buffer myself … just make sure that we get payouts and dont blow out").
Descriptive, read-only. Start = a funded 50K account just past its buffer: balance 52,100, floor LOCKED at 50,100 ($2,000 of room).
One strategy per account, 6-month windows (126 sessions) started every 5th session, the audited FA.day (soft daily loss at the
tighter of the firm's limit and our own stop, breach on the worst path).
Payout rules:
  SELECT DAILY (Tradeify, src/paper/payout_sim.hpp): any day profit > 2,100 and the cycle > 0 → min(1,250, 2 × cycle, profit − 2,100),
               ≥ 250; firm DLL 1,000.
  LUCID PRO    (memory, rules read 2026-10-23 — VERIFY): withdrawable = balance − 52,100; request when that is ≥ 500 and the best day
               of the cycle ≤ 40 % of the cycle's profit; amount = min(2,000 first / 2,500 later, withdrawable); trader gets 90 %;
               firm DLL 1,200. ASSUMED: no minimum days, a request any day the conditions hold."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
import account_per_strategy as A, final_audit_accounts as FA
NQ = G.load('NQ'); AN = G.atr_series(NQ)
def flags(risk):
    F = {}
    for a in csv.reader(open('/home/theone/Desktop/rithmic_engine/research/programs/out/flag_battery2/base_feat.csv')):
        d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
        if d in AN and sp > 0:
            s = sp * 307.0 / AN[d]; n = min(10, max(1, round(risk / (s * 2.0))))
            net = (float(a[9]) / sp * s - 1.36 - (0.5 if a[11] == 'stop' else 0.0)) * 2.0 * n; worst = (-s - 1.36) * 2.0 * n
            x = F.get(d, (0.0, 0.0)); F[d] = (x[0] + net, min(x[1], x[0] + worst))
    by = {}
    for d, (n_, _) in F.items(): by.setdefault(d // 10000, []).append(n_)
    M = {y: st.mean(v) for y, v in by.items()}
    return lambda d, keep: None if d not in F else (F[d][0] - (1 - keep) * M[d // 10000], min(F[d][1], F[d][0]) - (1 - keep) * M[d // 10000])
STRATS = {'GOR 1 MNQ': A.day_fn('gor', 1), 'GOR 2 MNQ': A.day_fn('gor', 2), 'Book M 1 MNQ': A.day_fn('M', 1), 'Book M 2 MNQ': A.day_fn('M', 2),
          'cascade 1 MNQ': A.day_fn('cascade', 1), 'flags $65': flags(65), 'flags $130': flags(130)}
def run(f, i0, H, keep, firm, stop):
    dll = 1000.0 if firm == 'SELECT DAILY' else 1200.0
    if stop: dll = min(dll, stop)
    bal = 52100.0; floor = 50100.0; cyc = 0.0; best = 0.0; paid = []; npay = 0
    for k in range(H):
        if i0 + k >= len(A.CAL): break
        x = f(A.CAL[i0 + k], keep)
        if x is None: continue
        net, br = FA.day(x, bal, floor, dll)
        if br: return True, paid
        bal += net; cyc += net; best = max(best, net)
        if firm == 'SELECT DAILY':
            prof = bal - 50000.0
            if prof > 2100.0 and cyc > 0:
                amt = min(1250.0, 2 * cyc, prof - 2100.0)
                if amt >= 250.0: bal -= amt; paid.append(amt); cyc = 0.0; best = 0.0
        else:
            w = bal - 52100.0
            if w >= 500.0 and cyc > 0 and best <= 0.40 * cyc:
                amt = min(2000.0 if npay == 0 else 2500.0, w); bal -= amt; paid.append(0.9 * amt); npay += 1; cyc = 0.0; best = 0.0
    return False, paid
for firm in ('SELECT DAILY', 'LUCID PRO'):
    for keep, lab in ((1.0, 'backtest as is'), (0.5, 'edge kept 50 %')):
        print(f'\n## {firm} — {lab}')
        for g, lo, hi in (('2019-24', 20190101, 20240630), ('2025-26', 20250101, 20260315)):
            starts = [i for i in range(0, len(A.CAL), 5) if lo <= A.CAL[i] <= hi]
            for nm, f in STRATS.items():
                for stop in (0, 500, 300):
                    R = [run(f, i0, 126, keep, firm, stop) for i0 in starts]
                    br = 100 * st.mean(b for b, _ in R); cash = [sum(p) for _, p in R]; npay = [len(p) for _, p in R]
                    print(f'  {g} {nm:14} our daily stop {("$" + str(stop)) if stop else "none":5} | blown {br:3.0f}% | ≥1 payout {100 * st.mean(n > 0 for n in npay):3.0f}% | '
                          f'payouts/6 mo median {st.median(npay):2.0f} | cash in 6 mo median ${st.median(cash):5.0f} (≈${st.median(cash) / 6:4.0f}/mo), mean ${st.mean(cash) / 6:4.0f}/mo')
