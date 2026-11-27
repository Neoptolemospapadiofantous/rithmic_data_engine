#!/usr/bin/env python3
"""mr_round2.py — research/preregistered/2026-11-06_mr_round2.md. Read-only.
T1 weak-day long × VWAP entries · T2 weak-day long × size on the Lucid model · T3 European-open drift 02:00-02:59 · T4 overnight-midpoint
first touch. NQ decides, ES confirms (T3, T4)."""
import csv, math, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; TICK = 0.25; COST, SLIP = 1.36, 0.5; rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')
def era_line(rows, key='r'):
    out = []
    for g, lo, hi in ERAS:
        v = [x[key] for x in rows if lo <= x['d'] <= hi]
        out.append(f'{g} {st.mean(v):+.3f} (t {tstat(v):+.1f}, n {len(v)})' if v else f'{g} –')
    return '  '.join(out)

NQ = G.load('NQ'); ATRN = G.atr_series(NQ)
ES = G.load('ES'); ATRE = G.atr_series(ES)
def rth(D, d):
    a = D.get((d, 'RTH'))
    if a is None or a['n_real'] < 350 or np.isnan(a['o'][0]): return None
    return a

# ── T1 ──
print('=== T1 WEAK-DAY LONG × VWAP ENTRY (pts per contract, real cost, no-trade days = 0)')
wk = {}
for r in csv.DictReader(open(f'{ROOT}/data/readiness/reports/weak_day_long__full.wf_trades.csv')):
    wk[int(r['date'])] = float(r['gross_pts'])
X = 384   # the 15:54 bar closes at 15:55
rows, chk = [], []
for d in sorted(wk):
    a = rth(NQ, d)
    if a is None or d not in ATRN: continue
    o, h, l, c, v = a['o'], a['h'], a['l'], a['c'], a['v']; ex = c[X]
    tp = (h + l + c) / 3; cv = np.cumsum(v); vw = np.where(cv > 0, np.cumsum(tp * v) / np.maximum(cv, 1e-9), c)
    e0 = ex - o[0] - COST; chk.append((ex - o[0]) - wk[d])
    # E1 / E3: below VWAP first, then a 5-min close back above it (block ends ≤ 12:00), enter next open
    e1 = e3 = 0.0; below = None
    for k in range(5, 150):
        if below is None and l[k] < vw[k - 1]: below = k
        if below is not None and k > below and k % 5 == 4 and c[k] > vw[k]:
            ent = o[k + 1]; e1 = ex - ent - COST
            stop = np.min(l[:k + 1]) - TICK; hit = np.nonzero(l[k + 1:X + 1] <= stop)[0]
            e3 = (stop - ent - COST - SLIP) if len(hit) else (ex - ent - COST)
            break
    # E2: limit at VWAP − 0.25 ATR, touched 09:35-12:00
    e2 = 0.0
    for k in range(5, 150):
        lim = vw[k - 1] - 0.25 * ATRN[d]
        if l[k] <= lim: e2 = ex - min(lim, o[k]) - COST; break
    rows.append(dict(d=d, E0=float(e0), E1=float(e1), E2=float(e2), E3=float(e3), f1=bool(e1 != 0.0), f2=bool(e2 != 0.0)))
print(f'  validation: 09:30 replay − file gross, mean {st.mean(chk):+.3f} pts (|mean| must be ≤ 0.5), n {len(chk)}')
for e in ('E0', 'E1', 'E2', 'E3'):
    fill = '' if e == 'E0' else f'  (filled on {100 * st.mean(x["f1" if e in ("E1", "E3") else "f2"] for x in rows):.0f} % of days)'
    print(f'  {e}: ' + era_line(rows, e) + fill)
t1 = {}
for e in ('E1', 'E2', 'E3'):
    per = {g: st.mean(x[e] - x['E0'] for x in rows if lo <= x['d'] <= hi) for g, lo, hi in ERAS}
    dd = np.array([x[e] - x['E0'] for x in rows if x['d'] >= 20190101])
    boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)]); p = float((boot <= 0).mean())
    ok = per['2019-22'] > 0 and per['2023-26'] > 0 and p <= 0.0167
    print(f'  {e} − E0 by era: ' + '  '.join(f'{g} {v:+.2f}' for g, v in per.items()) + f'  | 2019-26 bootstrap p {p:.4f} → {"PASS" if ok else "FAIL"}')

# ── T2 ──
print('\n=== T2 WEAK-DAY LONG × SIZE on the Lucid Flex 50K (50 % add-on, DLL on, fee $90.20; both phases)')
import final_audit_accounts as FA, account_per_strategy as A
FA.FEE = 90.20
PER2 = (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20250731, 126, 5))
for keep in (0.5, 0.0):
    for g, lo, hi, H, step in PER2:
        print(f'  edge {int(keep * 100)} % {g}:')
        for n in (1, 2, 3, 4, 6, 8, 10, 20):
            fn = A.day_fn('weak', n)
            starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H <= len(A.CAL)]
            res = [A.account(i0, i0 + H, keep, fn, fn) for i0 in starts]
            firsts = [f for _, f in res]; nets = [sum(a for _, a in ev) for ev, _ in res]
            le = lambda mo: 100 * st.mean(f is not None and f <= 21 * mo for f in firsts)
            print(f'    {n:2d} MNQ{" (2 NQ)" if n == 20 else ""}: paid ≤3 mo {le(3):3.0f}%  ≤6 mo {le(6):3.0f}%  never {100 * st.mean(f is None for f in firsts):3.0f}%  '
                  f'median net ${st.median(nets):+6.0f}  buys/start {st.mean(sum(1 for _, a in ev if a < 0) for ev, _ in res):.1f}')

# ── T3 ──
print('\n=== T3 EUROPEAN-OPEN DRIFT: long 1 hour, pts per contract after cost')
def hour_rows(D, ATR):
    out = {}
    for (d, s), a in D.items():
        if s not in ('ASIA', 'LONDON') or d < 20100701 or d not in ATR: continue
        for k0 in range(0, len(a['o']) - 59, 60):
            if np.isnan(a['o'][k0]) or np.isnan(a['c'][k0 + 59]): continue
            hr = (18 + k0 // 60) % 24 if s == 'ASIA' else 2 + k0 // 60
            out.setdefault(hr, []).append(dict(d=d, r=a['c'][k0 + 59] - a['o'][k0] - COST))
    return out
for sym, D, ATR in (('NQ', NQ, ATRN), ('ES', ES, ATRE)):
    HR = hour_rows(D, ATR); print(f'  {sym}:')
    for hr in sorted(HR, key=lambda x: (x - 18) % 24):
        print(f'    {hr:02d}:00  ' + era_line(HR[hr]) + ('   ← the NY Fed window' if hr == 2 else ''))
    if sym == 'NQ':
        t3 = HR[2]; others = [x for hr, v in HR.items() if hr != 2 for x in v]
        ok = all(st.mean([x['r'] for x in t3 if lo <= x['d'] <= hi]) > max(0.0, st.mean([x['r'] for x in others if lo <= x['d'] <= hi])) for _, lo, hi in ERAS) \
             and tstat([x['r'] for x in t3]) >= 3
    else:
        es = [x['r'] for x in HR[2] if x['d'] >= 20190101]; ok3 = ok and st.mean(es) > 0
print(f'  T3 → {"PASS" if ok3 else "FAIL"}')

# ── T4 ──
print('\n=== T4 OVERNIGHT-MIDPOINT FIRST TOUCH (R per trade, real cost)')
def cut(a, n=X + 1): return {f: a[f][:n] for f in 'ohlc'}
def t4(D, ATR, twins):
    T = []
    days = sorted(d for d in ATR if d >= 20100701)
    by_y = {}
    for d in days: by_y.setdefault(d // 10000, []).append(d)
    for d in days:
        a = rth(D, d); A1, L1 = D.get((d, 'ASIA')), D.get((d, 'LONDON'))
        if a is None or A1 is None or L1 is None: continue
        oh = max(np.nanmax(A1['h']), np.nanmax(L1['h'])); ol = min(np.nanmin(A1['l']), np.nanmin(L1['l'])); mid = (oh + ol) / 2; e = a['o'][0]
        if mid < e < oh: di, tgt, stop = 1, oh, mid - TICK
        elif ol < e < mid: di, tgt, stop = -1, ol, mid + TICK
        else: continue
        sp = abs(e - stop)
        if sp < TICK: continue
        x, why = G.sim(cut(a), 0, di, stop, tgt)
        T.append(dict(d=d, di=di, sp=sp, tp=abs(tgt - e), r=((x - e) * di - COST - (SLIP if why == 'stop' else 0.0)) / sp, why=why))
    tw = None
    if twins:
        tw = np.zeros((200, len(T)))
        for j, t in enumerate(T):
            pool = [x for x in by_y[t['d'] // 10000] if x != t['d'] and rth(D, x) is not None]
            for z in range(200):
                x = pool[rng.integers(len(pool))]; a = rth(D, x); e = a['o'][0]
                sp = t['sp'] / ATR[t['d']] * ATR[x]; tpd = t['tp'] / ATR[t['d']] * ATR[x]
                xp, why = G.sim(cut(a), 0, t['di'], e - t['di'] * sp, e + t['di'] * tpd)
                tw[z, j] = ((xp - e) * t['di'] - COST - (SLIP if why == 'stop' else 0.0)) / sp
    return T, tw
T, tw = t4(NQ, ATRN, True); TE, _ = t4(ES, ATRE, False)
print(f'  NQ {len(T)} trades: {sum(t["why"] == "target" for t in T)} targets / {sum(t["why"] == "stop" for t in T)} stops / {sum(t["why"] == "time" for t in T)} 15:55')
print('  NQ ' + era_line(T))
twm = tw.mean(axis=1); rm = st.mean(t['r'] for t in T); p = float((twm >= rm).mean())
print(f'  pooled {rm:+.3f} R (t {tstat([t["r"] for t in T]):+.1f}) vs random twins {twm.mean():+.3f} → rule − twin {rm - twm.mean():+.3f}, p {p:.4f}')
print('  ES ' + era_line(TE))
ok4 = all(st.mean([t['r'] for t in T if lo <= t['d'] <= hi]) > 0 for _, lo, hi in ERAS) and tstat([t['r'] for t in T]) >= 3 \
      and rm - twm.mean() >= 0.10 and p <= 0.01 and st.mean([t['r'] for t in TE if t['d'] >= 20190101]) > 0
print(f'  T4 → {"PASS" if ok4 else "FAIL"}')
