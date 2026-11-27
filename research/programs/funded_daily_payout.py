#!/usr/bin/env python3
"""funded_daily_payout.py (2026-11-06, founder: "I will be passing the accounts myself … set this up to auto trade on a funded one and get
paid daily"). Descriptive, read-only. FUNDED phase only, Tradeify Select Daily 50K as modelled in src/paper/payout_sim.hpp (start 50,000,
EOD-trailing drawdown 2,000 locking at +100, soft DLL 1,000, payout any day profit > buffer 2,100 and the cycle > 0: amount =
min(1,250, 2 × cycle profit, profit − 2,100), ≥ 250, cycle resets; the day's worst = each strategy's own worst-case path).
One strategy per account; every 5th session a new start; horizon 126 sessions (6 months)."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
import account_per_strategy as A, final_audit_accounts as FA
NQ = G.load('NQ'); AN = G.atr_series(NQ)
def flags(risk=130):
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
STRATS = {'GOR 1 MNQ': A.day_fn('gor', 1), 'flags $65': flags(65), 'Book M 1 MNQ': A.day_fn('M', 1), 'GOR 2 MNQ': A.day_fn('gor', 2), 'GOR 4 MNQ': A.day_fn('gor', 4), 'Book M 3 MNQ': A.day_fn('M', 3), 'cascade 3 MNQ': A.day_fn('cascade', 3),
          'flags $130': flags(130)}
def run(f, i0, H, keep):
    bal = peak = 50000.0; floor = 48000.0; cyc = 0.0; paid = []; first = None
    for k in range(H):
        if i0 + k >= len(A.CAL): break
        x = f(A.CAL[i0 + k], keep)
        if x is None: continue
        net, br = FA.day(x, bal, floor, 1000.0)   # the audited day: soft DLL flat at −1,000, breach on the worst path
        if br: return dict(breach=True, paid=paid, first=first, days=k + 1)
        bal += net; cyc += net; peak = max(peak, bal); floor = max(floor, min(peak - 2000.0, 50100.0))
        prof = bal - 50000.0
        if prof > 2100.0 and cyc > 0:
            amt = min(1250.0, 2 * cyc, prof - 2100.0)
            if amt >= 250.0:
                bal -= amt; paid.append((k + 1, amt)); cyc = 0.0; peak = bal
                if first is None: first = k + 1
    return dict(breach=False, paid=paid, first=first, days=H)
for keep, lab in ((1.0, 'backtest as is'), (0.5, 'edge kept 50 %')):
    print(f'## {lab} — funded Select Daily 50K, 6-month windows')
    for g, lo, hi in (('2019-24', 20190101, 20240630), ('2025-26', 20250101, 20260315)):
        starts = [i for i in range(0, len(A.CAL), 5) if lo <= A.CAL[i] <= hi]
        for nm, f in STRATS.items():
            R = [run(f, i0, 126, keep) for i0 in starts]
            br = 100 * st.mean(r['breach'] for r in R); pd = [r['first'] for r in R if r['first']]
            npay = [len(r['paid']) for r in R]; cash = [sum(a for _, a in r['paid']) for r in R]
            print(f'  {g} {nm:14} breached {br:3.0f}% | ever paid {100 * len(pd) / len(R):3.0f}% | first payout median {st.median(pd) if pd else float("nan"):4.0f} sessions | '
                  f'payouts in 6 mo median {st.median(npay):3.0f} (≈{st.median(npay) / 6:.1f}/month) | paid out in 6 mo median ${st.median(cash):5.0f} (≈${st.median(cash) / 6:4.0f}/month)')
