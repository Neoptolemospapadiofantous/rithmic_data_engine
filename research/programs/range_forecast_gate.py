#!/usr/bin/env python3
"""range_forecast_gate.py — research/preregistered/2026-11-06_range_forecast_gate.md. Read-only.
Forecast the day's RTH range (M_OPEN at 09:30, M_EVE at 16:00 for the 18:00 hold) on 2010-18, then G1 gate each strategy on forecast-big days
and G2 size the Lucid lineup by the forecast."""
import bisect, csv, datetime as dt, math, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
import weakness_hold as WH
ROOT = G.ROOT; rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
VIX = {}
for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    try: m_, d_, y_ = r[0].split('/'); VIX[int(y_) * 10000 + int(m_) * 100 + int(d_)] = float(r[4])
    except (ValueError, IndexError): pass
VD = sorted(VIX)
def vix5(d, inclusive):
    i = (bisect.bisect_right(VD, d) if inclusive else bisect.bisect_left(VD, d)) - 1
    return VIX[VD[i]] / VIX[VD[i - 5]] - 1 if i >= 5 else np.nan

D = G.load('NQ'); ATR = G.atr_series(D)
def summ(a, a0=0, a1=None):
    if a is None: return None
    c = a['c'][a0:a1]; ok = ~np.isnan(c)
    if ok.sum() < 0.6 * len(c): return None
    return dict(o=a['o'][a0:a1][ok][0], c=c[ok][-1], h=np.nanmax(a['h'][a0:a1]), l=np.nanmin(a['l'][a0:a1]), v=float(np.nansum(a['v'][a0:a1])))
days = sorted(d for d in ATR if d >= 20100601 and (d, 'RTH') in D and D[(d, 'RTH')]['n_real'] >= 350)
R = {d: summ(D[(d, 'RTH')]) for d in days}
FO, FE = {}, {}   # day → features (M_OPEN keyed by the trading day; M_EVE keyed by the NEXT trading day, from this day's close)
lon_v, rth_v = [], []
for i, d in enumerate(days):
    if i < 6: continue
    pd, atr = days[i - 1], ATR[d]; P = R[pd]; As = summ(D.get((d, 'ASIA'))); Lo = summ(D.get((d, 'LONDON'))); X = R[d]
    wd = dt.date(d // 10000, d // 100 % 100, d % 100).weekday()
    if As and Lo and P and X:
        lv = st.mean(lon_v[-20:]) if len(lon_v) >= 20 else np.nan
        FO[d] = dict(x=[(Lo['h'] - Lo['l']) / atr, Lo['v'] / lv if lv else np.nan, (As['h'] - As['l']) / atr, vix5(d, False),
                        (P['c'] - P['o']) / atr, (P['c'] - P['l']) / (P['h'] - P['l']) if P['h'] > P['l'] else 0.5,
                        (P['c'] - R[days[i - 5]]['c']) / atr, abs(X['o'] - P['c']) / atr, float(wd == 0)],
                     y=math.log((X['h'] - X['l']) / atr))
        lon_v.append(Lo['v'])
    if i + 1 < len(days) and X:
        t = days[i + 1]; at = ATR[t]; Y = R[t]; rv = st.mean(rth_v[-20:]) if len(rth_v) >= 20 else np.nan
        wt = dt.date(t // 10000, t // 100 % 100, t % 100).weekday()
        if Y:
            FE[t] = dict(x=[(X['h'] - X['l']) / at, X['v'] / rv if rv else np.nan, vix5(d, True), (X['c'] - X['o']) / at,
                            (X['c'] - X['l']) / (X['h'] - X['l']) if X['h'] > X['l'] else 0.5, (X['c'] - R[days[i - 4]]['c']) / at, float(wt == 0)],
                         y=math.log((Y['h'] - Y['l']) / at))
    if X: rth_v.append(X['v'])
def fit(F, name):
    tr = [(v['x'], v['y']) for d, v in F.items() if d <= 20181231 and not np.isnan(v['x']).any()]
    Xm = np.column_stack([np.ones(len(tr)), np.array([x for x, _ in tr])]); y = np.array([y for _, y in tr])
    b = np.linalg.lstsq(Xm, y, rcond=None)[0]
    pred = {d: float(b[0] + np.dot(b[1:], v['x'])) for d, v in F.items() if not np.isnan(v['x']).any()}
    te = [(pred[d], F[d]['y']) for d in pred if d >= 20190101]
    r2 = 1 - sum((y - p) ** 2 for p, y in te) / sum((y - st.mean(y_ for _, y_ in te)) ** 2 for _, y in te)
    ins = [(pred[d], F[d]['y']) for d in pred if d <= 20181231]
    r2i = 1 - sum((y - p) ** 2 for p, y in ins) / sum((y - st.mean(y_ for _, y_ in ins)) ** 2 for _, y in ins)
    cut = np.percentile([pred[d] for d in pred if d <= 20181231], 200 / 3); med = np.median([pred[d] for d in pred if d <= 20181231])
    print(f'{name}: R² in-sample 2010-18 {r2i:.3f}, OUT-OF-SAMPLE 2019-26 {r2:.3f} (n {len(te)}); top-tercile cut {math.exp(cut):.2f} × ATR')
    return pred, cut, med
PO, CO, MO = fit(FO, 'M_OPEN (09:30)'); PE, CE, ME = fit(FE, 'M_EVE (16:00 → next day)')

# trades
A_, R_ = f'{ROOT}/data/readiness/all/reports', f'{ROOT}/data/readiness/reports'
def legs(paths, one_r=False, weak=False):
    out = []
    for p in paths:
        for r in csv.DictReader(open(p)):
            d = int(r['date']); sp, g, mfe, atr = float(r['stop_pts']), float(r['gross_pts']), float(r['mfe']), float(r['atr'])
            net = float(r['net_pts'])
            if one_r and sp > 0 and mfe >= sp: net = sp - (g - net)
            unit = 0.2 * atr if weak else sp
            if unit > 0: out.append((d, net / unit))
    return out
STR = {'FLAGS': [], 'PAIR': legs([f'{A_}/pdm_mom__full.wf_trades.csv', f'{A_}/pdm_gap__full.wf_trades.csv'], one_r=True),
       'CASCADE': legs([f'{R_}/so_cascade__full.wf_trades.csv']), 'GOR': legs([f'{A_}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv']),
       'WEAK': legs([f'{R_}/weak_day_long__full.wf_trades.csv'], weak=True)}
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_tf_series/tf_12345.csv')):
    d = int(a[0]); s_ = abs(float(a[4]) - float(a[5]))
    if d in ATR and s_ > 0: STR['FLAGS'].append((d, float(a[9]) / s_ - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (s_ * 307.0 / ATR[d])))
HT, _ = WH.trades(D, ATR); STR['HOLD ($/MNQ)'] = [(t['d'], t['usd']) for t in HT]

print('\nG1 GATE — per trade, forecast-BIG days (top tercile) vs the rest')
for name, T in STR.items():
    P, C = (PE, CE) if name.startswith('HOLD') else (PO, CO)
    L = [(d, P[d] >= C, r) for d, r in T if d in P]
    res = {}
    for g, lo, hi in ERAS:
        a = [r for d, b, r in L if lo <= d <= hi and b]; b_ = [r for d, b, r in L if lo <= d <= hi and not b]
        res[g] = (st.mean(a) - st.mean(b_)) if a and b_ else float('nan')
        print(f'  {name:13} {g}: BIG {st.mean(a) if a else float("nan"):+.3f} (n {len(a)})  rest {st.mean(b_) if b_ else float("nan"):+.3f} (n {len(b_)})  diff {res[g]:+.3f}')
    test = [(d, b, r) for d, b, r in L if d >= 20190101]; lab = np.array([b for _, b, _ in test]); rr = np.array([r for *_, r in test])
    yrs = np.array([d // 10000 for d, _, _ in test]); obs = rr[lab].mean() - rr[~lab].mean(); null = []
    for _ in range(5000):
        l2 = lab.copy()
        for y in np.unique(yrs): idx = np.nonzero(yrs == y)[0]; l2[idx] = rng.permutation(lab[idx])
        null.append(rr[l2].mean() - rr[~l2].mean())
    p = float((np.array(null) >= obs).mean()); ok = res['2019-22'] > 0 and res['2023-26'] > 0 and p <= 0.0083
    print(f'  {name:13} 2019-26 diff {obs:+.3f}, one-sided p {p:.4f} → {"PASS" if ok else "FAIL"}')

print('\nG2 SIZE BY THE FORECAST — Lucid Flex 50K (50 % add-on, DLL on, fee $90.20)')
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
HD, by = {}, {}
for t in HT:
    k = FA.ATR_NOW / t['atr'] * FA.USD; net = (t['pts'] - FA.COST) * k; worst = min(t['mae'] * k - FA.COST * k, net)
    HD[t['d']] = (net, worst); by.setdefault(t['d'] // 10000, []).append(net)
YM = {y: st.mean(v) for y, v in by.items()}
def hold(n):
    def f(d, keep):
        x = HD.get(d)
        if x is None: return None
        sh = (1 - keep) * YM[d // 10000]; return ((x[0] - sh) * n, (x[1] - sh) * n)
    return f
def scaled(fn, P, med):
    def f(d, keep):
        x = fn(d, keep)
        if x is None: return None
        s = min(2.0, max(0.5, math.exp(med) / math.exp(P[d]))) if d in P else 1.0
        return (x[0] * s, x[1] * s)
    return f
Mx, C, W, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('weak', 3), A.day_fn('gor', 2)
so = lambda fn: scaled(fn, PO, MO); se = lambda fn: scaled(fn, PE, ME)
PLANS = [('L8 M·M·C·W fixed', [(Mx, GOR), (Mx, GOR), (C, GOR), (W, GOR)]),
         ('L8 M·M·C·W scaled', [(so(Mx), so(GOR)), (so(Mx), so(GOR)), (so(C), so(GOR)), (so(W), so(GOR))]),
         ('M·M·C·H(2) fixed', [(Mx, GOR), (Mx, GOR), (C, GOR), (hold(2), GOR)]),
         ('M·M·C·H(2) scaled', [(so(Mx), so(GOR)), (so(Mx), so(GOR)), (so(C), so(GOR)), (se(hold(2)), so(GOR))])]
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
            print(f'    {nm:22} paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(all(f is None for f in fs) for fs, _ in res):3.0f}%  '
                  f'median net ${st.median(v for _, v in res):+6.0f}')
