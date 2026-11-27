#!/usr/bin/env python3
"""earnings_night.py — research/preregistered/2026-11-06_earnings_night.md. Read-only.
Mega-cap earnings nights (EDGAR filings 16:00-16:59 ET): does the 16:00-17:00 after-hours move continue overnight (18:00 → 09:29) or into
the next session (09:30 → 15:55)? vs control nights with no filing; replication on the 15-company list; NQ and ES."""
import bisect, csv, datetime as dt, math, statistics as st, sys, time
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; COST = 1.36; rng = np.random.default_rng(20261106)
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
def tstat(v): return st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if len(v) > 2 and st.stdev(v) > 0 else float('nan')
def filings(path):
    out = {}
    for line in open(path):
        if line.startswith('#') or not line.strip(): continue
        d = int(line[0:4] + line[5:7] + line[8:10]); hm = int(line[11:13]) * 60 + int(line[14:16]); out.setdefault(d, []).append(hm)
    return out
MEGA = filings(f'{ROOT}/research/programs/inputs_earnings/megacap_earnings_edgar.txt')
L15 = filings(f'{ROOT}/research/programs/inputs_earnings/nq_large15_earnings_edgar.txt')
def evening(F, d): return any(960 <= hm < 1020 for hm in F.get(d, []))
def any_filing(F, d, nxt):   # any filing from d 09:30 to the next session 09:30
    return any(hm >= 570 for hm in F.get(d, [])) or any(hm < 570 for hm in F.get(nxt, []))

def run(sym):
    ep, op, cl = [], [], []
    for line in open(f'{ROOT}/data/edge_lab/cache/{sym}.csv'):
        p = line.split(','); ep.append(int(p[0])); op.append(float(p[1])); cl.append(float(p[4]))
    ep = np.array(ep); op = np.array(op); cl = np.array(cl)
    D = G.load(sym); ATR = G.atr_series(D); days = sorted(d for d in ATR if d >= 20100701)
    def at(d, minute, kind, after=True):   # bar at / after ET wall-clock minute of calendar date d
        e = int(dt.datetime(d // 10000, d // 100 % 100, d % 100, tzinfo=dt.timezone.utc).timestamp()) + minute * 60
        i = bisect.bisect_left(ep, e)
        if i >= len(ep): return None, None
        if not after and ep[i] != e: return None, None
        return (op if kind == 'o' else cl)[i], ep[i]
    rows = []
    for i in range(len(days) - 1):
        d, n = days[i], days[i + 1]; atr = ATR[n]
        c1559, e1 = at(d, 959, 'c', after=False); c1659, e2 = at(d, 1019, 'c', after=False)
        if c1559 is None or c1659 is None: continue
        ro, e3 = at(d, 1080, 'o')                                   # first bar from 18:00 on (Sunday for a Friday)
        c0929, e4 = at(n, 569, 'c', after=False); o0930, _ = at(n, 570, 'o', after=False); c1554, _ = at(n, 954, 'c', after=False)
        if ro is None or c0929 is None or o0930 is None or c1554 is None or e3 >= e4: continue
        rows.append(dict(d=d, ah=(c1659 - c1559) / atr, on_pts=c0929 - ro, nx_pts=c1554 - o0930, atr=atr,
                         mega=evening(MEGA, d), l15=evening(L15, d) and not evening(MEGA, d),
                         ctrl=not any_filing(MEGA, d, n) and not any_filing(L15, d, n)))
    return rows

for sym in ('NQ', 'ES'):
    R = run(sym); M = [r for r in R if r['mega']]; C = [r for r in R if r['ctrl']]; X = [r for r in R if r['l15']]
    print(f'##### {sym}: {len(M)} mega-cap earnings nights, {len(X)} 15-list-only nights, {len(C)} control nights')
    am = [abs(r['ah']) for r in M]; ac = [abs(r['ah']) for r in C]
    print(f'  |AH| (16:00-17:00 move ÷ ATR): earnings median {st.median(am):.3f} p90 {np.percentile(am, 90):.3f} | control median {st.median(ac):.3f} p90 {np.percentile(ac, 90):.3f}')
    for g, lo, hi in ERAS:
        sub = [r for r in M if lo <= r['d'] <= hi]
        if len(sub) > 10:
            print(f'  {g}: corr(AH, overnight) {np.corrcoef([r["ah"] for r in sub], [r["on_pts"] / r["atr"] for r in sub])[0, 1]:+.3f}  '
                  f'corr(AH, next session) {np.corrcoef([r["ah"] for r in sub], [r["nx_pts"] / r["atr"] for r in sub])[0, 1]:+.3f}  (n {len(sub)})')
    for key, nm in (('on_pts', 'E1 OVERNIGHT 18:00 → 09:29'), ('nx_pts', 'E2 NEXT SESSION 09:30 → 15:55')):
        def trade(rs): return [np.sign(r['ah']) * r[key] - COST for r in rs if abs(r['ah']) >= 0.10]
        line = f'  {nm}: with the AH move, net pts/trade  '
        for g, lo, hi in ERAS:
            v = trade([r for r in M if lo <= r['d'] <= hi]); c = trade([r for r in C if lo <= r['d'] <= hi])
            line += f'{g} earnings {st.mean(v) if v else float("nan"):+.1f} (n {len(v)}) control {st.mean(c) if c else float("nan"):+.1f} (n {len(c)})  '
        print(line)
        v = trade(M); c = trade(C); x = trade([r for r in X if r['d'] >= 20190101])
        if sym == 'NQ':
            ys = sorted({r['d'] // 10000 for r in M + C}); pool = [r for r in M + C if abs(r['ah']) >= 0.10]
            lab = np.array([r['mega'] for r in pool]); val = np.array([np.sign(r['ah']) * r[key] - COST for r in pool]); yr = np.array([r['d'] // 10000 for r in pool])
            obs = val[lab].mean() - val[~lab].mean(); null = []
            for _ in range(5000):
                l2 = lab.copy()
                for y in ys: idx = np.nonzero(yr == y)[0]; l2[idx] = rng.permutation(lab[idx])
                null.append(val[l2].mean() - val[~l2].mean())
            p = float((np.abs(np.array(null)) >= abs(obs)).mean())
            eras_same = len({np.sign(st.mean(trade([r for r in M if lo <= r['d'] <= hi]))) for _, lo, hi in ERAS}) == 1
            ok = eras_same and abs(tstat(v)) >= 2.5 and p <= 0.0125 and x and np.sign(st.mean(x)) == np.sign(st.mean(v))
            print(f'      pooled earnings {st.mean(v):+.1f} pts (t {tstat(v):+.2f}, n {len(v)}) vs control {st.mean(c):+.1f} (t {tstat(c):+.2f}); '
                  f'earnings − control {obs:+.1f}, p {p:.4f}; 15-list 2019-26 {st.mean(x) if x else float("nan"):+.1f} (n {len(x)}) → {"PASS" if ok else "FAIL"}')
        else:
            print(f'      pooled earnings {st.mean(v):+.1f} pts (t {tstat(v):+.2f}, n {len(v)}) vs control {st.mean(c):+.1f}')
