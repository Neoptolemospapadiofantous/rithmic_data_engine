#!/usr/bin/env python3
"""gap_retest_untouched.py — 2026-10-31, research/preregistered/2026-10-31_gap_retest_untouched_markets.md (amendment 1).
The live gap-retest rule, frozen, on HistData index-CFD 1-minute bars (histdata_download.sh output). Read-only.
usage: gap_retest_untouched.py DATADIR"""
import sys, os, glob, lzma, struct, math, random, datetime as dt, statistics as st, collections
from zoneinfo import ZoneInfo
D = sys.argv[1]
MK = {  # HistData pair: (label, tz, open (h,m), close fn(date), counted)  — amendment 1
    'grxeur': ('DAX',            'Europe/Berlin',    (9, 0),  lambda d: (17, 30), True),
    'ukxgbp': ('FTSE 100',       'Europe/London',    (8, 0),  lambda d: (16, 30), True),
    'jpxjpy': ('Nikkei 225',     'Asia/Tokyo',       (9, 0),  lambda d: (15, 30) if d >= dt.date(2024, 11, 5) else (15, 0), True),
    'etxeur': ('Euro Stoxx 50',  'Europe/Berlin',    (9, 0),  lambda d: (17, 30), True),
    'frxeur': ('CAC 40',         'Europe/Paris',     (9, 0),  lambda d: (17, 30), True),
    'auxaud': ('ASX 200',        'Australia/Sydney', (10, 0), lambda d: (16, 0), True),
    'hkxhkd': ('Hang Seng',      'Asia/Hong_Kong',   (9, 30), lambda d: (16, 0), True),
    'spxusd': ('S&P (calibration)',    'America/New_York', (9, 30), lambda d: (16, 0), False),
    'nsxusd': ('Nasdaq (calibration)', 'America/New_York', (9, 30), lambda d: (16, 0), False),
}
UTC = dt.timezone.utc
NY = ZoneInfo('America/New_York')
import zipfile, io

def load(ins, tzname):
    """HistData zips → {local date: sorted [(local minute-of-day, o, h, l, c)]}. Timestamps are New York local time WITH DST (amendment 2)."""
    tz = ZoneInfo(tzname); days = collections.defaultdict(list)
    for f in sorted(glob.glob(f'{D}/{ins}_*.zip')):
        with zipfile.ZipFile(f) as z:
            for nm in z.namelist():
                if not nm.endswith('.csv'): continue
                for ln in io.TextIOWrapper(z.open(nm)):
                    a = ln.strip().split(';')
                    if len(a) < 5: continue
                    t = dt.datetime.strptime(a[0], '%Y%m%d %H%M%S').replace(tzinfo=NY).astimezone(tz)   # file clock = New York local (amendment 2)
                    days[t.date()].append((t.hour * 60 + t.minute, float(a[1]), float(a[2]), float(a[3]), float(a[4])))
    for d in days: days[d].sort()
    return days

def sessions(days, op, clf):
    """Complete cash sessions: dict date → list of bars within [open, close)."""
    out = {}
    for d in sorted(days):
        o = op[0] * 60 + op[1]; ch, cm = clf(d); c = ch * 60 + cm
        bars = [b for b in days[d] if o <= b[0] < c]
        if len(bars) >= 0.8 * (c - o) and bars[0][0] <= o + 2: out[d] = (bars, o, c)
    return out

def trades(S, stopk=0.35, costk=0.005):
    ds = sorted(S); res = []
    for i, d in enumerate(ds):
        if i < 15: continue
        prev = [S[x][0] for x in ds[i - 14:i]]
        atr = st.mean(max(b[2] for b in p) - min(b[3] for b in p) for p in prev)
        pc = S[ds[i - 1]][0][-1][4]
        if (d - ds[i - 1]).days > 7 or atr <= 0: continue          # data hole: no honest prior close
        bars, o, c = S[d]; op_ = bars[0][1]; gap = op_ - pc
        side = 1 if gap >= 0.1 * atr else -1 if gap <= -0.1 * atr else 0
        if not side: continue
        orb = [b for b in bars if b[0] < o + 15]
        if len(orb) < 10: continue
        orh, orl = max(b[2] for b in orb), min(b[3] for b in orb)
        by = {b[0]: b for b in bars}
        entry_min = None
        for end in range(o + 20, o + 271, 5):                       # 5-min bar [end-5, end) completed at `end`
            blk = [by[m] for m in range(end - 5, end) if m in by]
            if not blk: continue
            lo, hi, cl = min(b[3] for b in blk), max(b[2] for b in blk), blk[-1][4]
            if (side > 0 and lo <= orh and cl > orh) or (side < 0 and hi >= orl and cl < orl): entry_min = end; break
        if entry_min is None: continue
        rest = [b for b in bars if b[0] >= entry_min]
        if not rest: continue
        e = rest[0][1]; sd = stopk * atr; stp = e - side * sd; tg = e + side * 2 * sd; pnl = None
        for b in rest:
            if b[0] >= c - 5: pnl = side * (b[1] - e); break
            if side > 0 and b[3] <= stp or side < 0 and b[2] >= stp: pnl = -sd; break
            if side > 0 and b[2] >= tg or side < 0 and b[3] <= tg: pnl = 2 * sd; break
        if pnl is None: pnl = side * (rest[-1][4] - e)
        res.append((d, side, (pnl - costk * atr) / sd, (-side * pnl - costk * atr) / sd))   # R, and R had the side been flipped
    return res

def tstat(x): return st.mean(x) / (st.pstdev(x) / math.sqrt(len(x))) if len(x) > 2 and st.pstdev(x) > 0 else float('nan')
rnd = random.Random(20261031); pooled = []; npass = 0
print(f"{'market':24} {'span':21} {'n':>5} {'win%':>5} {'PF':>5} {'mean R':>7} {'t':>5} {'>rand':>6} {'25-26 n/meanR':>14} {'stop.25 R':>9}  verdict")
for ins, (lab, tz, op, clf, counted) in MK.items():
    if not glob.glob(f'{D}/{ins}_*.zip'): print(f'{lab:24} no data'); continue
    S = sessions(load(ins, tz), op, clf); T = trades(S)
    if len(T) < 3: print(f'{lab:24} too few trades ({len(T)})'); continue
    R = [t[2] for t in T]; F = [t[3] for t in T]
    w = sum(r for r in R if r > 0); l = -sum(r for r in R if r < 0)
    beat = sum(sum(R) > sum(f if rnd.random() < 0.5 else r for r, f in zip(R, F)) for _ in range(1000)) / 1000
    late = [t[2] for t in T if t[0].year >= 2025]; t25 = [t[2] for t in trades(S, 0.25)]
    ok = len(R) >= 100 and st.mean(R) > 0 and tstat(R) >= 2 and beat >= 0.95
    if counted: pooled += R; npass += ok
    span = f'{min(S)}..{max(S)}'
    print(f"{lab:24} {span:21} {len(R):5} {100*sum(r>0 for r in R)/len(R):5.0f} {w/l if l else 0:5.2f} {st.mean(R):+7.3f} {tstat(R):5.2f} {beat:6.3f} "
          f"{len(late):5}/{(st.mean(late) if late else float('nan')):+7.3f} {st.mean(t25):+9.3f}  {'PASS' if ok else 'fail'}{'' if counted else ' (calibration)'}")
    yrs = collections.defaultdict(list)
    for t in T: yrs[t[0].year].append(t[2])
    print('      by year: ' + ' '.join(f"{y}:{st.mean(v):+.2f}({len(v)})" for y, v in sorted(yrs.items())))
print(f"\nuntouched markets passing: {npass}; pooled untouched trades n {len(pooled)}, mean R {st.mean(pooled) if pooled else float('nan'):+.3f}, t {tstat(pooled) if pooled else float('nan'):.2f}")
print('OVERALL:', 'CONFIRMED' if npass >= 3 and tstat(pooled) >= 3 else 'weak support' if npass >= 1 else 'NOT confirmed')
