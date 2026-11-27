#!/usr/bin/env python3
"""open_interest.py — research/preregistered/2026-11-03_open_interest.md. Read-only."""
import json, csv, math, bisect, datetime as dt, collections, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
rep = json.load(open('/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/cot/api.json'))
OI = sorted((dt.date.fromisoformat(r['report_date_as_yyyy_mm_dd'][:10]), float(r['open_interest_all'])) for r in rep)
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 4]).to_numpy(float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
rows = collections.defaultdict(list)
for i in np.nonzero((mod >= 570) & (mod < 960))[0]: rows[int(day[i])].append(i)
SESS = {}
for dd, ii in rows.items():
    if len(ii) < 350: continue
    ii = sorted(ii, key=lambda k: mod[k]); d = dt.date(1970, 1, 1) + dt.timedelta(days=int(dd))
    SESS[d] = (a[ii[0], 1], a[ii[-1], 2])
sd = sorted(SESS)
def close_on(d):
    j = bisect.bisect_right(sd, d) - 1
    return SESS[sd[j]][1] if j >= 0 else None
def third_friday(y, m):
    d = dt.date(y, m, 15); return d + dt.timedelta(days=(4 - d.weekday()) % 7)
rolls = [third_friday(y, m) for y in range(2006, 2027) for m in (3, 6, 9, 12)]
bias = {}   # monday -> +1/-1
for k in range(1, len(OI)):
    d0, oi0 = OI[k - 1]; d1, oi1 = OI[k]
    if any(abs((d1 - r).days) <= 10 or abs((d0 - r).days) <= 10 for r in rolls): continue
    p0, p1 = close_on(d0), close_on(d1)
    if p0 is None or p1 is None: continue
    dp, doi = p1 - p0, oi1 - oi0
    b = (1 if doi > 0 else -1) if dp > 0 else (-1 if doi > 0 else 1)
    mon = d1 + dt.timedelta(days=6)
    bias[mon] = b
def week_bias(d):
    mon = d - dt.timedelta(days=d.weekday()); return bias.get(mon, 0)
print(f'{len(bias)} weeks with a bias ({sum(1 for v in bias.values() if v > 0)} long / {sum(1 for v in bias.values() if v < 0)} short)')
def load(path):
    out = []
    for r in csv.DictReader(open(path)):
        d = dt.datetime.strptime(r['date'], '%Y%m%d').date(); k = 307.0 / float(r['atr']); g = float(r['gross_pts']); sp = float(r['stop_pts'])
        out.append((d, int(r['dir']), (g - 1.36 - (0.5 if g <= -0.98 * sp else 0)) * k))
    return out
def ms(x): x = np.asarray(x); return (x.mean(), x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 else (float('nan'), float('nan'))
print('\n1. filter on the opening trades: agree vs disagree with the week bias (pts per MNQ trade at today size, real cost)')
passes = 0
for name, path in (('pdm_mom', f'{A}/pdm_mom__full.wf_trades.csv'), ('pdm_gap', f'{A}/pdm_gap__full.wf_trades.csv'),
                   ('gap_or_retest', f'{A}/gap_or_retest__full.wf_trades.csv'), ('so_cascade', f'{RR}/so_cascade__full.wf_trades.csv')):
    T = [(d, dr, n) for d, dr, n in load(path) if week_bias(d) != 0]
    res = {}
    for per, lo, hi in (('fit', 2011, 2024), ('ho', 2025, 2026)):
        ag = [n for d, dr, n in T if lo <= d.year <= hi and dr == week_bias(d)]; di = [n for d, dr, n in T if lo <= d.year <= hi and dr != week_bias(d)]
        res[per] = (ag, di)
    (ag, di) = res['fit']; ma, sa = ms(ag); md, sdd = ms(di); diff = ma - md; se = math.sqrt(sa ** 2 + sdd ** 2)
    hag, hdi = res['ho']; hd = (np.mean(hag) if hag else float('nan')) - (np.mean(hdi) if hdi else float('nan'))
    ok = diff >= 2 * se and hd > 0; passes += ok
    print(f'  {name:14} agree {len(ag):4d} {ma:+7.2f} | disagree {len(di):4d} {md:+7.2f} | diff {diff:+6.2f} ± {se:5.2f} | holdout diff {hd:+7.2f} ({len(hag)}/{len(hdi)}) {"pass" if ok else "fail"}')
print(f'  → {passes} of 4 legs pass (need ≥ 3): {"PASS" if passes >= 3 else "FAIL"}')
print('\n2. weekly bias as a day trade, every RTH session 09:30 → 15:55 in the bias direction')
allw = []
for d in sd:
    if d.year < 2011: continue
    o, c = SESS[d]; allw.append((d, c - o))
drift = np.mean([g for d, g in allw if d.year <= 2024])
rowsb = []
for d in sd:
    b = week_bias(d)
    if b == 0 or d.year < 2011: continue
    o, c = SESS[d]; g = b * (c - o); rowsb.append((d, g - 1.36, b * ((c - o) - drift)))
for per, lo, hi in (('2011-18', 2011, 2018), ('2019-24', 2019, 2024), ('holdout 2025-26', 2025, 2026), ('2011-24', 2011, 2024)):
    x = [r[1] for r in rowsb if lo <= r[0].year <= hi]; ex = [r[2] for r in rowsb if lo <= r[0].year <= hi]
    m, s = ms(x); me, se = ms(ex)
    print(f'  {per:16} sessions {len(x):5d} net {m:+6.2f} pts (raw points, real cost) | excess over drift {me:+6.2f} ± {se:5.2f}')
