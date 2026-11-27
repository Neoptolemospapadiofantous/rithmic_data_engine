#!/usr/bin/env python3
"""short_handling.py — research/preregistered/2026-11-06_short_handling.md. Read-only. Smaller / no size on shorts: flags (lineup) and
the cascade (Lucid Pro funded past the buffer)."""
import csv, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
import account_per_strategy as A, final_audit_accounts as FA
FA.FEE = 90.20
NQ = G.load('NQ'); AN = G.atr_series(NQ)
FL = []
for a in csv.reader(open('/home/theone/Desktop/rithmic_engine/research/programs/out/flag_battery2/base_feat.csv')):
    d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
    if d in AN and sp > 0: FL.append(dict(d=d, long=a[2] == 'LONG', g=float(a[9]) / sp, s=sp * 307.0 / AN[d], stop=a[11] == 'stop'))
CA = {}
for r in csv.DictReader(open(f'{FA.R}/so_cascade__full.wf_trades.csv')):
    d, e = int(r['date']), int(float(r['entry_epoch']))
    sp, g, mae, atr = float(r['stop_pts']), float(r['gross_pts']), float(r['mae']), float(r['atr'])
    k = FA.ATR_NOW / atr * FA.USD; stopped = sp > 0 and g <= -0.98 * sp
    net = (g - FA.COST - (FA.SLIP if stopped else 0.0)) * k; worst = min(min(0.0, mae) * k - FA.COST * k, net)
    if d not in CA or e < CA[d]['e']: CA[d] = dict(e=e, long=int(float(r['dir'])) > 0, net=net, worst=worst)
ERAS = (('2010-18', 20100101, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
print('descriptive, $ per trade at today\'s ATR')
for g, lo, hi in ERAS:
    fl = lambda L: st.mean((t['g'] * t['s'] - 1.36 - (0.5 if t['stop'] else 0)) * 2 * min(10, max(1, round(130 / (t['s'] * 2)))) for t in L) if L else float('nan')
    print(f'  {g}: flags long ${fl([t for t in FL if t["long"] and lo <= t["d"] <= hi]):+6.1f} (n {sum(1 for t in FL if t["long"] and lo <= t["d"] <= hi)}) '
          f'short ${fl([t for t in FL if not t["long"] and lo <= t["d"] <= hi]):+6.1f} (n {sum(1 for t in FL if not t["long"] and lo <= t["d"] <= hi)}) | '
          f'cascade 1 MNQ long ${st.mean(v["net"] for d, v in CA.items() if v["long"] and lo <= d <= hi):+6.1f} (n {sum(1 for d, v in CA.items() if v["long"] and lo <= d <= hi)}) '
          f'short ${st.mean(v["net"] for d, v in CA.items() if not v["long"] and lo <= d <= hi):+6.1f} (n {sum(1 for d, v in CA.items() if not v["long"] and lo <= d <= hi)})')
def flags_fn(rl, rs):
    F, by = {}, {}
    for t in FL:
        r = rl if t['long'] else rs
        if r <= 0: continue
        n = min(10, max(1, round(r / (t['s'] * 2.0))))
        net = (t['g'] * t['s'] - 1.36 - (0.5 if t['stop'] else 0.0)) * 2.0 * n; worst = (-t['s'] - 1.36) * 2.0 * n
        x = F.get(t['d'], (0.0, 0.0)); F[t['d']] = (x[0] + net, min(x[1], x[0] + worst))
    for d, (n_, _) in F.items(): by.setdefault(d // 10000, []).append(n_)
    M = {y: st.mean(v) for y, v in by.items()}
    return lambda d, keep: None if d not in F else (F[d][0] - (1 - keep) * M[d // 10000], min(F[d][1], F[d][0]) - (1 - keep) * M[d // 10000])
def casc_fn(shorts):
    by = {}
    for d, v in CA.items():
        if v['long'] or shorts: by.setdefault(d // 10000, []).append(v['net'])
    M = {y: st.mean(x) for y, x in by.items()}
    def f(d, keep):
        v = CA.get(d)
        if v is None or (not v['long'] and not shorts): return None
        sh = (1 - keep) * M[d // 10000]; return (v['net'] - sh, v['worst'] - sh)
    return f
Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
FV = {'S0 long $130 / short $130 (now)': flags_fn(130, 130), 'S1 short $65': flags_fn(130, 65), 'S2 longs only': flags_fn(130, 0),
      'S3 long $195 / short $65': flags_fn(195, 65)}
for keep in (0.5, 0.0):
    for g, lo, hi, H_, step in (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5)):
        print(f'\nflags in M · M · C · F (Lucid Flex 50K), edge {int(keep * 100)} % {g}')
        for nm, f_ in FV.items():
            Ls = [(Mx, GOR), (Mx, GOR), (C, GOR), (f_, GOR)]
            starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H_ <= len(A.CAL)]
            res = []
            for i0 in starts:
                out = [A.account(i0 + 5 * k, i0 + H_, keep, ev, fu) for k, (ev, fu) in enumerate(Ls)]
                res.append(([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)], sum(a for ev, _ in out for _, a in ev)))
            le = lambda mo: 100 * st.mean(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res)
            print(f'  {nm:32} paid ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  median net ${st.median(v for _, v in res):+6.0f}')
# cascade on the Lucid Pro funded past-buffer model (funded_after_buffer.py rules)
def funded(f, i0, H, keep):
    bal = 52100.0; floor = 50100.0; cyc = 0.0; best = 0.0; paid = []; npay = 0
    for k in range(H):
        if i0 + k >= len(A.CAL): break
        x = f(A.CAL[i0 + k], keep)
        if x is None: continue
        net, br = FA.day(x, bal, floor, 1200.0)
        if br: return True, paid
        bal += net; cyc += net; best = max(best, net); w = bal - 52100.0
        if w >= 500.0 and cyc > 0 and best <= 0.40 * cyc:
            amt = min(2000.0 if npay == 0 else 2500.0, w); bal -= amt; paid.append(0.9 * amt); npay += 1; cyc = 0.0; best = 0.0
    return False, paid
for keep in (0.5, 0.0):
    for g, lo, hi in (('2019-24', 20190101, 20240630), ('2025-26', 20250101, 20260315)):
        starts = [i for i in range(0, len(A.CAL), 5) if lo <= A.CAL[i] <= hi]
        print(f'\ncascade 1 MNQ, Lucid Pro funded past the buffer, edge {int(keep * 100)} % {g}')
        for nm, shorts in (('C0 both sides (now)', True), ('C1 longs only', False)):
            R = [funded(casc_fn(shorts), i0, 126, keep) for i0 in starts]
            cash = [sum(p) for _, p in R]
            print(f'  {nm:22} blown {100 * st.mean(b for b, _ in R):3.0f}% | ≥1 payout {100 * st.mean(len(p) > 0 for _, p in R):3.0f}% | cash 6 mo median ${st.median(cash):5.0f} mean ${st.mean(cash):5.0f}')
