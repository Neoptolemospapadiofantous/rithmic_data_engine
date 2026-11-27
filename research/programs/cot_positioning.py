#!/usr/bin/env python3
"""cot_positioning.py — 2026-11-03, research/preregistered/2026-11-03_cot_positioning.md. Read-only.
CFTC TFF (E-mini NASDAQ-100, code 209742) leveraged-fund / asset-manager net positioning extremes as a weekly NQ bias.
Input: JSON from publicreporting.cftc.gov (dataset gpe5-46if), path as argv[1]."""
import sys, json, math, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
COST, TODAY_ATR = 1.5, 400.0
rep = json.load(open(sys.argv[1]))
R = []
for r in rep:
    d = dt.date.fromisoformat(r['report_date_as_yyyy_mm_dd'][:10]); oi = float(r['open_interest_all'])
    lf = (float(r['lev_money_positions_long']) - float(r['lev_money_positions_short'])) / oi
    am = (float(r['asset_mgr_positions_long']) - float(r['asset_mgr_positions_short'])) / oi
    R.append((d, lf, am))
R.sort()
# signal per report: percentile within the trailing 156 reports (incl. this one), active Monday after publication .. Friday
sig = {}   # monday date -> {'LF': pct, 'AM': pct}
for k in range(155, len(R)):
    d = R[k][0]; mon = d + dt.timedelta(days=(7 - d.weekday()) % 7 or 7)   # next Monday after Tuesday report (published Fri)
    if mon - d < dt.timedelta(days=4): mon += dt.timedelta(days=7)
    out = {}
    for j, nm in ((1, 'LF'), (2, 'AM')):
        w = np.array([x[j] for x in R[k - 155:k + 1]]); out[nm] = (w < R[k][j]).mean()
    sig[mon] = out

a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4]).to_numpy(dtype=float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
sess = {}; hist = []
for dd in np.unique(day):
    pass
order = np.argsort(t)
rows = collections.defaultdict(list)
m = (mod >= 570) & (mod <= 955)
for i in np.nonzero(m)[0]: rows[int(day[i])].append(i)
for dd in sorted(rows):
    ii = np.array(rows[dd]); ii = ii[np.argsort(mod[ii])]
    if len(ii) < 350: continue
    o = a[ii[0], 1]; c = a[ii[-1], 4]; rg = a[ii, 2].max() - a[ii, 3].min()
    date = dt.date(1970, 1, 1) + dt.timedelta(days=int(dd))
    atr = float(np.mean(hist[-14:])) if len(hist) >= 14 else np.nan
    sess[date] = (o, c, atr); hist.append(rg)
dates = sorted(sess)

def week_of(d):   # Monday of that week
    return d - dt.timedelta(days=d.weekday())

weeks = collections.defaultdict(list)
for d in dates: weeks[week_of(d)].append(d)

def shape_ret(mon, shape):
    ds = weeks.get(mon, [])
    if len(ds) < 3: return None
    if shape == 'DAY':
        return [(sess[d][1] - sess[d][0], sess[d][2]) for d in ds]
    return [(sess[ds[-1]][1] - sess[ds[0]][0], sess[ds[0]][2])]

for shape in ('DAY', 'WEEK'):
    # unconditional per-week long gross (sum over the week's units), fit period
    base = [sum(g for g, _ in shape_ret(w, shape)) for w in weeks if shape_ret(w, shape) and 2011 <= w.year <= 2024]
    mb = np.mean(base)
    print(f'\n{shape}: unconditional long per week 2011-24 {mb:+.2f} pts gross over {len(base)} weeks')
    for nm in ('LF', 'AM'):
        for sgn, sname in ((1, 'contrarian'), (-1, 'with crowd')):
            res = []
            for mon, s in sig.items():
                p = s[nm]
                if p <= 0.10: side = 1 * sgn
                elif p >= 0.90: side = -1 * sgn
                else: continue
                rr = shape_ret(mon, shape)
                if not rr: continue
                g = sum(side * x for x, _ in rr); cr = COST * len(rr); cv = sum(COST * (at / TODAY_ATR) for _, at in rr)
                res.append((mon, side, g - cr, g - cv, side * (sum(x for x, _ in rr) - mb)))
            fit = [r for r in res if 2011 <= r[0].year <= 2024]; ho = [r for r in res if r[0].year >= 2025]
            if len(fit) < 10: print(f'  {nm} {sname}: too few {len(fit)}'); continue
            x = np.array([r[2] for r in fit]); xv = np.array([r[3] for r in fit]); ex = np.array([r[4] for r in fit])
            t1 = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))); te = ex.mean() / (ex.std(ddof=1) / math.sqrt(len(ex)))
            e1 = np.mean([r[2] for r in fit if r[0].year <= 2018] or [np.nan]); e2 = np.mean([r[2] for r in fit if r[0].year >= 2019] or [np.nan])
            nl = sum(1 for r in fit if r[1] > 0); hm = np.mean([r[2] for r in ho]) if ho else float('nan')
            ok = t1 >= 3 and e1 > 0 and e2 > 0 and len(fit) / 14 >= 6 and hm > 0 and te >= 2
            print(f'  {nm} {sname:10} weeks/yr {len(fit)/14:4.1f} (long {nl}/{len(fit)}) net/week {x.mean():+7.2f} (v2 {xv.mean():+7.2f}) '
                  f't {t1:+5.2f} | excess vs drift {ex.mean():+7.2f} t {te:+5.2f} | 11-18 {e1:+7.2f} 19-24 {e2:+7.2f} | hold {hm:+7.2f} n {len(ho)}  '
                  f'{"CANDIDATE" if ok else "fail"}')
print('\nlatest reports:', [(str(r[0]), round(r[1], 3), round(r[2], 3)) for r in R[-3:]])
