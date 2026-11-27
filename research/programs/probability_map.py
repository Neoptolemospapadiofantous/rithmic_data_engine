#!/usr/bin/env python3
"""probability_map.py — research/preregistered/2026-11-03_probability_map.md. Read-only.
Per-day state → walk-forward expectancy per setup → take only the best setup each day."""
import sys, csv, math, bisect, datetime as dt, collections, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'
SETUPS = ['pdm_mom', 'pdm_gap', 'm1_10am_all', 'gap_or_retest', 'so_cascade', 'weak_day_long', 'eu_close_cont', 'fc5_gap', 'cascade_noon',
          'monday_long', 'strong_open', 'orbx15_gap', 'mom_scan_3_pb', 'fr_vwd', 'ib_narrow']
rng = np.random.default_rng(20261103)
# ---- day facts from the NQ 1m cache (ET wall-clock epochs)
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4]).to_numpy(float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
rth = (mod >= 570) & (mod < 960)
D = {}
for dd in np.unique(day[rth]):
    pass
idx = collections.defaultdict(list)
for i in np.nonzero(rth)[0]: idx[int(day[i])].append(i)
facts = {}; prev = None; rngs = []
for dd in sorted(idx):
    ii = np.array(idx[dd])
    if len(ii) < 350: continue
    ii = ii[np.argsort(mod[ii])]
    o = a[ii[0], 1]; c = a[ii[-1], 4]; hi = a[ii, 2].max(); lo = a[ii, 3].min()
    ymd = int((dt.date(1970, 1, 1) + dt.timedelta(days=int(dd))).strftime('%Y%m%d'))
    if prev is not None and len(rngs) >= 14:
        atr = float(np.mean(rngs[-14:]))
        facts[ymd] = dict(gap=(o - prev['c']) / atr, prange=(prev['hi'] - prev['lo']) / atr)
    prev = dict(c=c, hi=hi, lo=lo); rngs.append(hi - lo)
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    VIX[int(dt.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y%m%d'))] = float(r['CLOSE'])
vd = sorted(VIX)
def vix_fell(d):
    i = bisect.bisect_left(vd, d) - 1
    return int(i >= 1 and VIX[vd[i]] < VIX[vd[i - 1]])
g15 = sorted(abs(f['gap']) for d, f in facts.items() if d < 20160101)
G1, G2 = g15[len(g15) // 3], g15[2 * len(g15) // 3]
def state(d, dr):
    f = facts.get(d)
    if f is None: return None
    gb = 0 if abs(f['gap']) < G1 else 1 if abs(f['gap']) < G2 else 2
    agree = int(np.sign(f['gap']) == dr and f['gap'] != 0)
    pr = 0 if f['prange'] < 0.8 else 2 if f['prange'] > 1.2 else 1
    return (gb, agree, pr, vix_fell(d))
# ---- trades
def load(sid, cost):
    out = {}
    for r in csv.DictReader(open(f'{A}/{sid}__full.wf_trades.csv')):
        d = int(r['date']); e = int(float(r['entry_epoch']))
        if d in out and out[d][0] <= e: continue
        k = 307.0 / float(r['atr']); g = float(r['gross_pts']); sp = float(r['stop_pts']); dr = int(r['dir'])
        net = g * k - cost - (0.5 if g <= -0.98 * sp else 0)
        out[d] = (e, net, dr)
    return out
def pf(x):
    x = np.asarray(x, float); l = -x[x < 0].sum(); return x[x > 0].sum() / l if l > 0 else float('inf')
def mdd(x):
    c = np.cumsum(np.asarray(x, float) * 2.0)
    return float((np.maximum.accumulate(np.concatenate([[0.0], c]))[1:] - c).max()) if len(c) else 0.0
def summary(name, rows):
    x = [r[1] for r in rows]; yrs = 10.8
    per = lambda lo, hi: np.mean([r[1] for r in rows if lo <= r[0] // 10000 <= hi] or [float('nan')])
    print(f'  {name:34} n {len(x):5d} ({len(x)/yrs:5.1f}/yr) win {100*np.mean(np.array(x) > 0):4.1f}% PF {pf(x):4.2f} mean {np.mean(x):+6.2f} '
          f'| 16-20 {per(2016,2020):+6.2f} 21-24 {per(2021,2024):+6.2f} 25-26 {per(2025,2026):+6.2f} | maxDD 1 MNQ ${mdd(x):6.0f}', flush=True)
    return np.mean(x)

K, THR, NMIN = 20.0, 2.0, 15
TOPN = None   # Amendment 1: restrict each year's candidates to the top-N setups by past PF
if len(sys.argv) > 1: TOPN = int(sys.argv[1])
def run_map(T, statef, scored_days):
    """T: {sid: {d: (e, net, dr)}}. Returns chosen rows [(d, net, sid)] and the days traded with their firing sets."""
    chosen = []; fired = []
    for Y in range(2016, 2027):
        # stats from all years before Y
        st = collections.defaultdict(list); sm = {}
        for sid, tr in T.items():
            past = [(d, v) for d, v in tr.items() if d // 10000 < Y]
            sm[sid] = np.mean([v[1] for d, v in past]) if past else 0.0
            for d, v in past:
                s = statef(sid, d, v[2])
                if s is not None: st[(sid, s)].append(v[1])
        allowed = set(T) if TOPN is None else set(sorted(T, key=lambda s: -pf([v[1] for d, v in T[s].items() if d // 10000 < Y]))[:TOPN])
        for d in [d for d in scored_days if d // 10000 == Y]:
            cands = []
            for sid, tr in T.items():
                if sid not in allowed: continue
                if d not in tr: continue
                s = statef(sid, d, tr[d][2]); xs = st.get((sid, s), [])
                n = len(xs); est = (n * (np.mean(xs) if n else 0) + K * sm[sid]) / (n + K)
                cands.append((est, n, sid))
            if not cands: continue
            fire = [c[2] for c in cands]
            best = max(cands)
            if best[0] > THR and best[1] >= NMIN:
                chosen.append((d, T[best[2]][d][1], best[2])); fired.append((d, fire))
    return chosen, fired

for cname, cost in (('measured 1.36', 1.36), ('model 4.43', 4.43)):
    T = {s: load(s, cost) for s in SETUPS}
    days = sorted({d for tr in T.values() for d in tr if d >= 20160101})
    print(f'\n===== cost {cname} pts per MNQ round trip (+0.5 on stops); scored 2016-01 → 2026-10')
    # (a) first signal of the day
    first = []
    for d in days:
        c = [(tr[d][0], tr[d][1]) for tr in T.values() if d in tr]
        first.append((d, min(c)[1]))
    summary('(a) every day, first signal', first)
    # (b) best single setup re-chosen each year by past PF
    bs = []
    for Y in range(2016, 2027):
        b = max(SETUPS, key=lambda s: pf([v[1] for d, v in T[s].items() if d // 10000 < Y]))
        bs += [(d, v[1]) for d, v in T[b].items() if d // 10000 == Y]
    summary('(b) best single setup (walk-forward)', sorted(bs))
    statef = lambda sid, d, dr: state(d, dr)
    chosen, fired = run_map(T, statef, days)
    m = summary('MAP (best setup when est > +2 pts)', chosen)
    print('    setups chosen:', collections.Counter(c[2] for c in chosen).most_common(8))
    # (c) random selector on the same days
    rm = []
    for _ in range(400):
        rm.append(np.mean([T[sids[rng.integers(len(sids))]][d][1] for d, sids in fired]))
    print(f'  (c) random selector on the same days: mean {np.mean(rm):+.2f}; map beats {100*np.mean(np.array(rm) < m):.0f} %')
    # (d) shuffled-state control
    sh = []
    for k in range(100):
        perm = {}
        for Y in range(2011, 2027):
            ds = [d for d in facts if d // 10000 == Y]; sh_ds = list(rng.permutation(ds)); perm.update(zip(ds, sh_ds))
        sf = lambda sid, d, dr, perm=perm: state(perm.get(d, d), dr)
        ch, _ = run_map(T, sf, days)
        sh.append(np.mean([c[1] for c in ch]) if ch else 0.0)
    print(f'  (d) shuffled-state map: mean {np.mean(sh):+.2f} (sd {np.std(sh):.2f}); map beats {100*np.mean(np.array(sh) < m):.0f} %', flush=True)
