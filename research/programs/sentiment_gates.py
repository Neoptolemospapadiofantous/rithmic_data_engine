#!/usr/bin/env python3
"""sentiment_gates.py — 2026-11-02, research/preregistered/2026-11-02_sentiment_gates.md. Read-only.
usage: sentiment_gates.py DL_DIR FINRA_DIR RANK_REPORTS_DIR   (DL_DIR holds vix9d.csv, VIX.csv, equitypc.csv, sentiment.xls, pylib/)"""
import sys, csv, math, bisect, glob, collections, statistics as st, datetime as dt, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; DL, FIN, RK = sys.argv[1:4]; sys.path.insert(0, f'{DL}/pylib')
# ---- NQ day session (open, 15:55 close)
try:
    import pandas as pd
    a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 4]).to_numpy(dtype=float)
except ImportError:
    a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 4))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
O, C, N = {}, {}, collections.Counter()
for i in np.nonzero((mod >= 570) & (mod < 960))[0]:
    d = ymd(int(day[i])); N[d] += 1
    if mod[i] == 570: O[d] = a[i, 1]
    if mod[i] == 954: C[d] = a[i, 2]
DAY = {d: (C[d] - O[d]) - 1.0 for d in O if d in C and N[d] >= 350}      # long every day, pts after cost
SES = sorted(DAY)
def prior(series_sorted_keys, s):
    i = bisect.bisect_left(series_sorted_keys, s); return series_sorted_keys[i - 1] if i else None
def read_cboe(path):
    out = {}
    for r in csv.reader(open(path)):
        if len(r) >= 5 and '/' in r[0]:
            try: m, d_, y = r[0].strip().split('/'); out[int(f'{y}{m}{d_}')] = float(r[4])
            except ValueError: pass
    return out
VIX = read_cboe(f'{DL}/VIX.csv'); V9 = read_cboe(f'{DL}/vix9d.csv')
PC = {}
for r in csv.reader(open(f'{DL}/equitypc.csv')):
    if len(r) >= 5 and '/' in r[0]:
        try: m, d_, y = r[0].strip().split('/'); PC[int(f'{y}{m}{d_}')] = float(r[4])
        except ValueError: pass
import xlrd
wb = xlrd.open_workbook(f'{DL}/sentiment.xls'); sh = wb.sheet_by_index(0); AA = {}
for i in range(sh.nrows):
    row = sh.row_values(i)
    try:
        dte = xlrd.xldate_as_datetime(row[0], wb.datemode); b, s_ = float(row[1]), float(row[3])
        if 0 <= b <= 1 and 0 <= s_ <= 1: AA[int(dte.strftime('%Y%m%d'))] = b - s_
    except Exception: pass
SV = {}
for f in sorted(glob.glob(f'{FIN}/CNMSshvol*.txt')):
    for r in csv.reader(open(f), delimiter='|'):
        if r and r[0].isdigit() and r[1] == 'QQQ' and float(r[4]) > 0: SV[int(r[0])] = float(r[2]) / float(r[4])
print(f'sessions {SES[0]} → {SES[-1]} ({len(SES)}); VIX9D {len(V9)} ({min(V9)}→{max(V9)}), equity P/C {len(PC)} ({min(PC)}→{max(PC)}), AAII {len(AA)} ({min(AA)}→{max(AA)}), FINRA QQQ {len(SV)}' + (f' ({min(SV)}→{max(SV)})' if SV else ' (none)'))
TR = [(int(r['date']), int(r['dir']), float(r['net_pts']) / float(r['stop_pts'])) for r in csv.DictReader(open(f'{RK}/gap_retest.wf_trades.csv')) if int(r['date']) >= 20110101]
def quint(series, s, window):
    """rolling quintile (1..5) of the latest value published before session s over the prior `window` values."""
    ks = sorted(series); k = prior(ks, s)
    if k is None: return None
    i = ks.index(k); hist = [series[x] for x in ks[max(0, i - window):i]]
    if len(hist) < window // 2: return None
    v = series[k]; rank = sum(1 for h in hist if h <= v) / len(hist)
    return 'bottom' if rank < 0.2 else ('top' if rank >= 0.8 else 'middle')
def gate_v9(s):
    k = prior(sorted(V9), s); kv = prior(sorted(VIX), s)
    if k is None or kv is None or k != kv: return None
    r = V9[k] / VIX[kv]; return 'bottom' if r < 0.9 else ('top' if r >= 1.1 else 'middle')
GATES = {'G1 VIX9D/VIX (bottom <0.9, top >=1.1)': gate_v9, 'G2 equity put/call quintile (to 2019-10)': lambda s: quint(PC, s, 250),
         'G3 AAII bull-bear quintile (52 w)': lambda s: quint(AA, s, 52), 'G4 FINRA QQQ short-volume quintile': lambda s: quint(SV, s, 250)}
def welch(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return (x.mean() - y.mean()) / math.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)) if len(x) > 2 and len(y) > 2 else float('nan')
cell = lambda v: f'n{len(v):4d} {st.mean(v) if v else float("nan"):+7.3f}'
for name, g in GATES.items():
    print(f'\n{name}')
    for obj, rows in (('gap retest (R)', [(d, r) for d, _, r in TR]), ('day long 09:30→15:55 (pts)', [(d, p) for d, p in DAY.items() if d >= 20110101])):
        for per, sel in (('2011-24', lambda d: d <= 20241231), ('2025-26', lambda d: d > 20241231)):
            cells = {L: [v for d, v in rows if sel(d) and g(d) == L] for L in ('bottom', 'middle', 'top')}
            tt = welch(cells['top'], cells['bottom'])
            print(f'  {obj:28} {per}: ' + '  '.join(f'{L:>6} {cell(v)}' for L, v in cells.items()) + f'   Welch t (top−bottom) {tt:+.2f}')
