#!/usr/bin/env python3
"""noise_band_validate.py — 2026-10-31, validation of research/preregistered/2026-10-31_noise_band_momentum.md. Read-only."""
import numpy as np, collections, statistics as st, math, random, sys, glob, io, zipfile, datetime as dt
from zoneinfo import ZoneInfo
def strat(days, bars, pcl, cost_fn, L=14, step=30, delay=1, first=None, last=None):
    """days: sorted keys; bars[d] = dict minute→(o,h,l,c,v) for the cash session; minute grid relative (0 = open). Returns {d: (pnl, long_pnl, short_pnl, n)}."""
    res = {}
    mv = {d: {m: abs(b[3] / bars[d][0][0] - 1) for m, b in bars[d].items()} for d in days if 0 in bars[d]}
    for k in range(L + 1, len(days)):
        d = days[k]; p = days[k - 1]; hist = days[k - L:k]
        if d not in mv or (d - p) > 7 or p not in pcl: continue
        B = bars[d]; o = B[0][0]; pc = pcl[p]; cost = cost_fn(d)
        pv = vv = 0.0; vw = {}
        for m in range(0, last + 1):
            if m in B:
                tp = (B[m][1] + B[m][2] + B[m][3]) / 3; v = max(B[m][4], 1); pv += tp * v; vv += v
            vw[m] = pv / vv if vv else o
        pos = 0; ent = 0.0; pl = ps = 0.0; n = 0
        def fill(m):
            for q in range(m + delay, m + delay + 4):
                if q in B: return B[q][0]
            return None
        for m in range(first, last - 29, step):
            if m not in B: continue
            sg = [mv[h][m] for h in hist if m in mv[h]]
            if len(sg) < L // 2: continue
            s_ = sum(sg) / len(sg); ub = max(o, pc) * (1 + s_); lb = min(o, pc) * (1 - s_); px = B[m][3]
            want = pos
            if pos == 0: want = 1 if px > ub else -1 if px < lb else 0
            elif pos > 0 and px < max(ub, vw[m]): want = -1 if px < lb else 0
            elif pos < 0 and px > min(lb, vw[m]): want = 1 if px > ub else 0
            if want != pos:
                f = fill(m)
                if f is None: continue
                if pos: r = pos * (f - ent) - cost; pl += r if pos > 0 else 0; ps += r if pos < 0 else 0
                if want: ent = f; n += 1
                pos = want
        if pos:
            lm = max(m for m in B if m <= last); r = pos * (B[lm][3] - ent) - cost
            pl += r if pos > 0 else 0; ps += r if pos < 0 else 0
        res[d] = (pl + ps, pl, ps, n)
    return res
def load_nq(sym):
    a = np.loadtxt(f'data/edge_lab/cache/{sym}.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
    t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
    bars = collections.defaultdict(dict); pcl = {}
    for i in np.where((mod >= 570) & (mod < 960))[0]:
        d = int(day[i]); bars[d][int(mod[i]) - 570] = tuple(a[i, 1:6])
    days = [d for d in sorted(bars) if 0 in bars[d] and 389 in bars[d] and len(bars[d]) >= 380]
    for d in days: pcl[d] = bars[d][389][3]
    return days, bars, pcl
def year(d): return int(str(np.datetime64(d, 'D'))[:4])
def per(d): y = year(d); return '2011-18' if y <= 2018 else '2019-24' if y <= 2024 else '2025-26'
def summ(res, lo=2011, hi=2024):
    x = [v[0] for d, v in res.items() if lo <= year(d) <= hi]
    return st.mean(x), st.mean(x) / (st.pstdev(x) / math.sqrt(len(x))), x
days, bars, pcl = load_nq('NQ')
base = strat(days, bars, pcl, lambda d: 1.0, first=30, last=389)
print('V1 per year (NQ pts/day):', ' '.join(f"{y}:{st.mean([v[0] for d, v in base.items() if year(d) == y]):+.1f}" for y in range(2011, 2027)))
pos_years = sum(st.mean([v[0] for d, v in base.items() if year(d) == y]) > 0 for y in range(2011, 2027)); print(f'   positive years {pos_years}/16')
rnd = random.Random(7)
for lo, hi in ((2011, 2024), (2019, 2026)):
    ds = sorted(d for d in base if lo <= year(d) <= hi); x = [base[d][0] for d in ds]; B = []
    for _ in range(4000):
        s = [];
        while len(s) < len(x): i = rnd.randrange(len(x) - 20); s += x[i:i + 20]
        B.append(sum(s[:len(x)]) / len(x))
    B.sort(); print(f'V2 bootstrap {lo}-{hi}: mean {st.mean(x):+.2f} pts/day, 95% CI [{B[100]:+.2f}, {B[3900]:+.2f}]')
for lo, hi, lab in ((2011, 2024, '2011-24'), (2025, 2026, '2025-26')):
    L_ = [v[1] for d, v in base.items() if lo <= year(d) <= hi]; S_ = [v[2] for d, v in base.items() if lo <= year(d) <= hi]
    print(f'V3 {lab}: longs {st.mean(L_):+.2f} pts/day, shorts {st.mean(S_):+.2f} pts/day')
for k in (1.5, 2.0):
    m_, t_, _ = summ(strat(days, bars, pcl, lambda d, k=k: k, first=30, last=389)); print(f'V4 cost ×{k}: 2011-24 {m_:+.2f} pts/day t {t_:.2f}')
m_, t_, _ = summ(strat(days, bars, pcl, lambda d: 1.0, delay=2, first=30, last=389)); print(f'V5 one minute late: 2011-24 {m_:+.2f} pts/day t {t_:.2f}')
for L in (10, 20):
    m_, t_, _ = summ(strat(days, bars, pcl, lambda d: 1.0, L=L, first=30, last=389)); m2, t2, _ = summ(strat(days, bars, pcl, lambda d: 1.0, L=L, first=30, last=389), 2025, 2026)
    print(f'V6 lookback {L}: 2011-24 {m_:+.2f} (t {t_:.2f}) · 2025-26 {m2:+.2f}')
for stp in (15, 60):
    r_ = strat(days, bars, pcl, lambda d: 1.0, step=stp, first=30, last=389); m_, t_, _ = summ(r_); m2, _, _ = summ(r_, 2025, 2026)
    print(f'V6 check every {stp} min: 2011-24 {m_:+.2f} (t {t_:.2f}) · 2025-26 {m2:+.2f}')
# V7 untouched markets
H = sys.argv[1]; NY = ZoneInfo('America/New_York')
MK = {'grxeur': ('DAX', 'Europe/Berlin', 540, 1050, True), 'ukxgbp': ('FTSE', 'Europe/London', 480, 990, True),
      'jpxjpy': ('Nikkei', 'Asia/Tokyo', 540, 900, True), 'etxeur': ('EuroStoxx', 'Europe/Berlin', 540, 1050, True),
      'frxeur': ('CAC', 'Europe/Paris', 540, 1050, True), 'auxaud': ('ASX', 'Australia/Sydney', 600, 960, True),
      'hkxhkd': ('HangSeng', 'Asia/Hong_Kong', 570, 960, True), 'spxusd': ('S&P cal', 'America/New_York', 570, 960, False),
      'nsxusd': ('Nasdaq cal', 'America/New_York', 570, 960, False)}
pooled = []; npos = 0
for ins, (lab, tzn, op, cl, counted) in MK.items():
    tz = ZoneInfo(tzn); raw = collections.defaultdict(dict)
    for f in sorted(glob.glob(f'{H}/{ins}_*.zip')):
        with zipfile.ZipFile(f) as z:
            for nm in z.namelist():
                if not nm.endswith('.csv'): continue
                for ln in io.TextIOWrapper(z.open(nm)):
                    a_ = ln.strip().split(';')
                    if len(a_) < 5: continue
                    tt = dt.datetime.strptime(a_[0], '%Y%m%d %H%M%S').replace(tzinfo=NY).astimezone(tz); mm = tt.hour * 60 + tt.minute
                    if op <= mm < cl: raw[(tt.date() - dt.date(1970, 1, 1)).days][mm - op] = (float(a_[1]), float(a_[2]), float(a_[3]), float(a_[4]), 1.0)
    last = cl - op - 1
    ds = [d for d in sorted(raw) if 0 in raw[d] and len(raw[d]) >= 0.8 * (cl - op)]
    pc = {d: raw[d][max(raw[d])][3] for d in ds}; rngd = {d: max(b[1] for b in raw[d].values()) - min(b[2] for b in raw[d].values()) for d in ds}
    prevr = {ds[i]: rngd[ds[i - 1]] for i in range(1, len(ds))}
    r_ = strat(ds, raw, pc, lambda d: 0.003 * prevr.get(d, 0), first=30, last=last)
    x = [v[0] / max(prevr.get(d, 1), 1e-9) for d, v in r_.items() if 2011 <= year(d) <= 2026]   # in units of the prior day's range
    late = [v[0] / max(prevr.get(d, 1), 1e-9) for d, v in r_.items() if year(d) >= 2025]
    tt = st.mean(x) / (st.pstdev(x) / math.sqrt(len(x))) if len(x) > 2 else float('nan')
    print(f"V7 {lab:11} days {len(x):5}  mean {1000*st.mean(x):+6.2f} ‰ of prior range/day  t {tt:5.2f}  2025-26 {1000*st.mean(late) if late else float('nan'):+6.2f} ‰{'' if counted else '  (calibration)'}")
    if counted: pooled += x; npos += st.mean(x) > 0
print(f"V7 untouched positive: {npos}/7; pooled mean {1000*st.mean(pooled):+.2f} ‰, t {st.mean(pooled)/(st.pstdev(pooled)/math.sqrt(len(pooled))):.2f}")
