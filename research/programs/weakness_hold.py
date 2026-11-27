#!/usr/bin/env python3
"""weakness_hold.py — research/preregistered/2026-11-06_weakness_hold_globex.md. Read-only.
V1: the 2026-10-11 weakness × VIX hold (weak close + fear gate → long at the 18:00 reopen → exit 15:55) re-validated on NQ / ES 2010-26
with random 18:00 entries as the control. V2: the hold on the audited Lucid Flex 50K model, alone and as a fourth account."""
import bisect, csv, math, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; RT = 4.82; rng = np.random.default_rng(20261106); X = 384
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
VIX = {}
for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    try: m_, d_, y_ = r[0].split('/'); VIX[int(y_) * 10000 + int(m_) * 100 + int(d_)] = float(r[4])
    except (ValueError, IndexError): pass
VD = sorted(VIX)
def gate(d):
    i = bisect.bisect_right(VD, d) - 1
    if i < 252 or VD[i] < d - 7: return False
    v = VIX[VD[i]]; v5 = VIX[VD[i - 5]]; hist = [VIX[x] for x in VD[i - 252:i]]
    return v >= 18 or v / v5 - 1 > 0.10 or v >= np.percentile(hist, 200 / 3)
def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')

def trades(D, ATR):
    days = sorted(d for (d, s) in D if s == 'RTH')
    full = [d for d in days if D[(d, 'RTH')]['n_real'] >= 350 and not np.isnan(D[(d, 'RTH')]['c'][389])]
    closes = [D[(d, 'RTH')]['c'][389] for d in full]
    # Wilder RSI(2) of RTH closes
    rsi = {}; ag = al = None
    for i in range(1, len(full)):
        ch = closes[i] - closes[i - 1]; up, dn = max(ch, 0), max(-ch, 0)
        if ag is None: ag, al = up, dn
        else: ag = (ag * 1 + up) / 2; al = (al * 1 + dn) / 2
        rsi[full[i]] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    out, other = [], []
    for i in range(2, len(full) - 1):
        d, t = full[i], full[i + 1]
        if d < 20100701 or d not in ATR or t not in ATR: continue
        a = D[(d, 'RTH')]; hi, lo, cl, op = np.nanmax(a['h']), np.nanmin(a['l']), a['c'][389], a['o'][0]
        ibs = (cl - lo) / (hi - lo) if hi > lo else 0.5
        weak = ibs < 0.3 or rsi.get(d, 50) < 20 or (closes[i] < closes[i - 1] < closes[i - 2]) or cl <= op - ATR[d]
        A1, L1, R1 = D.get((t, 'ASIA')), D.get((t, 'LONDON')), D.get((t, 'RTH'))
        if A1 is None or L1 is None or R1 is None or np.isnan(A1['o'][0]) or np.isnan(R1['c'][X]): continue
        e = A1['o'][0]; ex = R1['c'][X]
        mae = min(np.nanmin(A1['l']), np.nanmin(L1['l']), np.nanmin(R1['l'][:X + 1])) - e
        row = dict(d=t, sig=d, usd=(ex - e) * 2 - RT, mae_usd=mae * 2 - RT, pts=ex - e, mae=mae,
                   day_usd=(ex - R1['o'][0]) * 2 - RT, atr=ATR[t])
        (out if (weak and gate(d)) else other).append(row)
    return out, other

def pf(v): g = sum(x for x in v if x > 0); l = -sum(x for x in v if x < 0); return g / l if l else float('inf')
if __name__ == '__main__':
    RES = {}
    for sym in ('NQ', 'ES'):
        D = G.load(sym); ATR = G.atr_series(D); T, O = trades(D, ATR); RES[sym] = (T, O)
        yrs = sorted({t['d'] // 10000 for t in T})
        pos = sum(1 for y in yrs if sum(t['usd'] for t in T if t['d'] // 10000 == y) > 0)
        print(f'##### {sym}: {len(T)} trades ({len(T) / ((T[-1]["d"] - T[0]["d"]) / 10000):.0f}/yr), avg ${st.mean(t["usd"] for t in T):+.1f} / MNQ, '
              f'PF {pf([t["usd"] for t in T]):.2f}, years positive {pos}/{len(yrs)}, t {tstat([t["usd"] for t in T]):+.1f}')
        for g, lo, hi in ERAS:
            v = [t['usd'] for t in T if lo <= t['d'] <= hi]; w = [t['day_usd'] for t in T if lo <= t['d'] <= hi]
            print(f'  {g}: hold ${st.mean(v):+.1f} (t {tstat(v):+.1f}, PF {pf(v):.2f}, n {len(v)})   day-only 09:30 ${st.mean(w):+.1f}')
        m = [t['mae_usd'] for t in T]
        print(f'  MAE per MNQ: median ${st.median(m):.0f}, p90 ${np.percentile(m, 10):.0f}, p99 ${np.percentile(m, 1):.0f}')
        if sym == 'NQ':
            by_y = {}
            for o in O: by_y.setdefault(o['d'] // 10000, []).append(o['usd'])
            tw = np.array([[by_y[t['d'] // 10000][rng.integers(len(by_y[t['d'] // 10000]))] for t in T] for _ in range(200)])
            rm = st.mean(t['usd'] for t in T); twm = tw.mean(axis=1); p = float((twm >= rm).mean())
            print(f'  random 18:00 → 15:55 longs on non-signal sessions, same years: ${twm.mean():+.1f} → rule − random ${rm - twm.mean():+.1f}, p {p:.4f}')
            ok = all(st.mean([t['usd'] for t in T if lo <= t['d'] <= hi]) > 0 for _, lo, hi in ERAS) and tstat([t['usd'] for t in T]) >= 3 \
                 and rm - twm.mean() >= 15 and p <= 0.01
    T_ES = RES['ES'][0]; es = [t['usd'] for t in T_ES if t['d'] >= 20190101]
    print(f'V1 → {"PASS" if ok and st.mean(es) > 0 else "FAIL"} (ES 2019-26 ${st.mean(es):+.1f})')

    # ── V2 Lucid ──
    print('\nV2 LUCID FLEX 50K (50 % add-on, DLL on, fee $90.20) — the trade booked on its exit day, worst = its MAE, scaled to today like the plan legs')
    import final_audit_accounts as FA, account_per_strategy as A
    FA.FEE = 90.20
    T = RES['NQ'][0]; H = {}; by = {}
    for t in T:
        k = FA.ATR_NOW / t['atr'] * FA.USD
        net = (t['pts'] - FA.COST) * k; worst = min(t['mae'] * k - FA.COST * k, net)
        H[t['d']] = (net, worst); by.setdefault(t['d'] // 10000, []).append(net)
    YM = {y: st.mean(v) for y, v in by.items()}
    def hold(n):
        def f(d, keep):
            x = H.get(d)
            if x is None: return None
            sh = (1 - keep) * YM[d // 10000]; return ((x[0] - sh) * n, (x[1] - sh) * n)
        return f
    Mx, C, W, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('weak', 3), A.day_fn('gor', 2)
    PLANS = [('hold alone 1 MNQ', [(hold(1), hold(1))]), ('hold alone 2 MNQ', [(hold(2), hold(2))]),
             ('M · M · C · H(1)', [(Mx, GOR), (Mx, GOR), (C, GOR), (hold(1), GOR)]),
             ('M · M · C · H(2)', [(Mx, GOR), (Mx, GOR), (C, GOR), (hold(2), GOR)]),
             ('L8 M · M · C · W (plan)', [(Mx, GOR), (Mx, GOR), (C, GOR), (W, GOR)])]
    for keep in (0.5, 0.0):
        for g, lo, hi, H_, step in (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5)):
            print(f'  edge {int(keep * 100)} % {g}:')
            for nm, L in PLANS:
                starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H_ <= len(A.CAL)]
                res = []
                for i0 in starts:
                    out = [A.account(i0 + 5 * k, i0 + H_, keep, ev, fu) for k, (ev, fu) in enumerate(L)]
                    res.append(([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)], sum(a for ev, _ in out for _, a in ev)))
                le = lambda mo: 100 * st.mean(any(f is not None and f <= 21 * mo for f in fs) for fs, _ in res)
                print(f'    {nm:26} paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  '
                      f'median net ${st.median(v for _, v in res):+6.0f}')
