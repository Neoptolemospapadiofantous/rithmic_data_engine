#!/usr/bin/env python3
"""fx_confirm.py — research/preregistered/2026-11-03_fx_confirm.md. Read-only."""
import sys, glob, io, zipfile, datetime as dt, collections, statistics as st, math, csv
H = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/oilfx/data'
ROOT = '/home/theone/Desktop/rithmic_engine'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
def load(ins):
    days = collections.defaultdict(dict)
    for f in sorted(glob.glob(f'{H}/{ins}_*.zip')):
        with zipfile.ZipFile(f) as z:
            for nm in z.namelist():
                if not nm.endswith('.csv'): continue
                for ln in io.TextIOWrapper(z.open(nm)):
                    a = ln.strip().split(';')
                    if len(a) < 5: continue
                    t = dt.datetime.strptime(a[0], '%Y%m%d %H%M%S')
                    days[int(t.strftime('%Y%m%d'))][t.hour * 60 + t.minute] = (float(a[1]), float(a[2]), float(a[3]), float(a[4]))
    return days
def feat(days, m0, m1):
    rng = {}; out = {}
    for d in sorted(days):
        b = [v for m, v in days[d].items() if 180 <= m <= 960]
        if len(b) > 300: rng[d] = max(x[1] for x in b) - min(x[2] for x in b)
    dk = sorted(rng)
    for i, d in enumerate(dk):
        if i < 14: continue
        atr = st.mean(rng[x] for x in dk[i - 14:i]); D = days[d]
        o = [D[m] for m in range(m0, m0 + 5) if m in D]; c = [D[m] for m in range(m1, m1 - 5, -1) if m in D]
        if o and c and atr > 0: out[d] = (c[0][3] - o[0][0]) / atr
    return out
JP = load('usdjpy'); EU = load('eurusd')
F10 = {'USDJPY': feat(JP, 480, 599), 'EURUSD(neg)': {d: -v for d, v in feat(EU, 480, 599).items()}}
F0930 = {'USDJPY': feat(JP, 480, 569), 'EURUSD(neg)': {d: -v for d, v in feat(EU, 480, 569).items()}}
def wf(path, one_r):
    out = []
    for r in csv.DictReader(open(path)):
        sp = float(r['stop_pts']); net = float(r['net_pts']); mfe = float(r['mfe'])
        if one_r: net = sp - 1.0 if mfe >= sp else net
        out.append((int(r['date']), int(r['dir']), net / sp))
    return out
def t2(a, b): return (st.mean(a) - st.mean(b)) / math.sqrt(st.variance(a) / len(a) + st.variance(b) / len(b)) if len(a) > 2 and len(b) > 2 else float('nan')
for lab, path, one_r, F in (('pdm_mom @10:00', f'{FULL}/pdm_mom__full.wf_trades.csv', True, F10), ('pdm_gap @10:00', f'{FULL}/pdm_gap__full.wf_trades.csv', True, F10),
                            ('gap_or_retest (09:29 feature)', f'{ROOT}/data/readiness/reports/gap_or_retest__full.wf_trades.csv', False, F0930)):
    T = wf(path, one_r)
    for fx, f in F.items():
        for pl, lo, hi in (('2011-24', 20110101, 20241231), ('2025-26', 20250101, 20271231)):
            A = [x for d, s, x in T if lo <= d <= hi and d in f and abs(f[d]) >= 0.1 and s * f[d] > 0]
            D = [x for d, s, x in T if lo <= d <= hi and d in f and abs(f[d]) >= 0.1 and s * f[d] < 0]
            Q = [x for d, s, x in T if lo <= d <= hi and d in f and abs(f[d]) < 0.1]
            g = lambda v: f'{st.mean(v):+.3f} (n {len(v):3})' if v else '—'
            print(f'{lab:30} {fx:12} {pl}: agree {g(A)}  disagree {g(D)}  flat {g(Q)}  diff {st.mean(A) - st.mean(D) if A and D else float("nan"):+.3f} t {t2(A, D):+.2f}')
