#!/usr/bin/env python3
"""flag_node_density.py — research/preregistered/2026-12-06_flag_node_density.md. Read-only research.
Volume traded at a flag's entry price and in its path to the target (today's developing profile, yesterday's profile) on the
current arm F list. → out/flag_node_density.txt"""
import numpy as np, pandas as pd
from scipy import stats

ROOT = '/home/theone/Desktop/rithmic_engine'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/flag_node_density.txt'
SHIFTS = (-1.0, -0.5, 0.5, 1.0)
L = []
def say(s=''):
    print(s, flush=True); L.append(s)

F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['dir'] = np.where(F.side == 'LONG', 1, -1)
F['risk'] = (F.entry - F.stop).abs()
F['R'] = (F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop')) / F.risk
F['emin'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int)

B = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 2, 3, 5], names=['ep', 'h', 'l', 'v'])
ts = pd.to_datetime(B.ep, unit='s')                     # ET wall-clock epochs
B['date'] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).values
B['min'] = (ts.dt.hour * 60 + ts.dt.minute).values
B = B[(B['min'] >= 570) & (B['min'] < 960)]
DAYS = {d: (g['min'].values, g.h.values, g.l.values, g.v.values.astype(float)) for d, g in B.groupby('date')}
dates = np.array(sorted(DAYS))
rng_ = pd.Series({d: DAYS[d][1].max() - DAYS[d][2].min() for d in dates})
ATR = rng_.rolling(14).mean().shift(1)


def profile(day, upto, binw):
    """{bin index: volume} over the day's bars with minute < upto."""
    m, h, l, v = DAYS[day]; k = m < upto
    if not k.any(): return None
    lo = np.floor(l[k] / binw).astype(int); hi = np.floor(h[k] / binw).astype(int)
    base = lo.min(); arr = np.zeros(hi.max() - base + 1)
    for a, b, vol in zip(lo, hi, v[k]):
        arr[a - base:b - base + 1] += vol / (b - a + 1)
    return base, arr


def dens(p, binw, price):
    base, arr = p; i = int(np.floor(price / binw)) - base
    return arr[i] / arr.max() if 0 <= i < len(arr) else 0.0


def path(p, binw, a, b):
    base, arr = p; i, j = sorted((int(np.floor(a / binw)) - base, int(np.floor(b / binw)) - base))
    n = j - i + 1; i2, j2 = max(i, 0), min(j, len(arr) - 1)
    s = arr[i2:j2 + 1].sum() if j2 >= i2 else 0.0
    return s / n / arr.max()


rows = []
for t in F.itertuples():
    k = np.searchsorted(dates, t.date)
    if k == 0 or k >= len(dates) or dates[k] != t.date or not ATR.get(t.date, np.nan) > 0: continue
    atr = ATR[t.date]; binw = max(1.0, atr / 50); prev = dates[k - 1]
    end = t.entry + t.dir * min(abs(t.tgt - t.entry), 3 * t.risk)
    pt = profile(t.date, t.emin, binw) if t.emin - 570 >= 15 else None
    py = profile(prev, 960, binw)
    r = {'date': t.date, 'R': t.R, 'per': 0 if t.date < 20200101 else 1}
    for sh in (0.0,) + SHIFTS:
        off = sh * atr
        r[f'et{sh}'] = dens(pt, binw, t.entry + off) if pt else np.nan
        r[f'pt{sh}'] = path(pt, binw, t.entry + off, end + off) if pt else np.nan
        r[f'ey{sh}'] = dens(py, binw, t.entry + off)
        r[f'py{sh}'] = path(py, binw, t.entry + off, end + off)
    rows.append(r)
D = pd.DataFrame(rows)
say('# Fat and thin volume-profile zones on the evaluation\'s flags — research/preregistered/2026-12-06_flag_node_density.md')
say(f'\n{len(D)} flags with a profile, {int(D.date.min())} → {int(D.date.max())}. All flags: 2010-19 {D[D.per == 0].R.mean():+.3f} R (n {(D.per == 0).sum()}), '
    f'2020-26 {D[D.per == 1].R.mean():+.3f} R (n {(D.per == 1).sum()}). Win rate {100 * (D.R > 0).mean():.0f} %.\n')

READS = [('ENTRY density, today', 'et', 0.70, 0.30), ('PATH density, today', 'pt', 0.50, 0.15),
         ('ENTRY density, yesterday', 'ey', 0.70, 0.30), ('PATH density, yesterday', 'py', 0.50, 0.15)]


def diff(col, fat, thin, d):
    a, b = d[d[col] <= thin].R, d[d[col] >= fat].R
    if len(a) < 3 or len(b) < 3: return np.nan, np.nan, len(a), len(b), np.nan, np.nan
    tt = stats.ttest_ind(a, b, equal_var=False)
    p = tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2
    return a.mean() - b.mean(), p, len(a), len(b), a.mean(), b.mean()


res = []
for nm, c, fat, thin in READS:
    col = f'{c}0.0'; d = D.dropna(subset=[col])
    per = [diff(col, fat, thin, d[d.per == k]) for k in (0, 1)]
    pool = diff(col, fat, thin, d)
    sh = [diff(f'{c}{s}', fat, thin, D.dropna(subset=[f'{c}{s}']))[0] for s in SHIFTS]
    skip = [d[(d.per == k) & (d[col] >= fat)].R.sum() for k in (0, 1)]
    res.append((nm, per, pool, sh, skip))
ps = sorted(range(4), key=lambda i: res[i][2][1] if res[i][2][1] == res[i][2][1] else 1)
holm = {}
for rank, i in enumerate(ps): holm[i] = (res[i][2][1] if res[i][2][1] == res[i][2][1] else 1) <= 0.05 / (4 - rank)
npass = 0
for i, (nm, per, pool, sh, skip) in enumerate(res):
    ch = [all(p[2] >= 100 and p[3] >= 100 for p in per),
          all(p[0] > 0 and p[1] < 0.05 for p in per) and holm[i],
          all(pool[0] > s for s in sh),
          all(s <= 0 for s in skip)]
    ok = all(bool(x) for x in ch); npass += ok
    say(f'## {nm} — {"PASS" if ok else "FAIL"} [{"".join("Y" if x else "n" for x in ch)}]')
    for k, p in zip(('2010-19', '2020-26'), per):
        say(f'  {k}: THIN {p[4]:+.3f} R (n {p[2]})  FAT {p[5]:+.3f} R (n {p[3]})  difference {p[0]:+.3f}, p {p[1]:.3f}')
    say(f'  pooled difference {pool[0]:+.3f} R (p {pool[1]:.3f}); with the profile moved −1.0 / −0.5 / +0.5 / +1.0 ranges: ' + ' / '.join(f'{s:+.3f}' for s in sh))
    say(f'  total R of the FAT flags a skip would drop: 2010-19 {skip[0]:+.1f}, 2020-26 {skip[1]:+.1f}\n')
say(f'VERDICT: {"PASS" if npass else "FAIL"} {npass} of 4 — fat / thin volume-profile zones at the entry and in the path of the arm F flags')
open(OUT, 'w').write('\n'.join(L) + '\n')
