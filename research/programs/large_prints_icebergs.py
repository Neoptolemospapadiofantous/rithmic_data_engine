#!/usr/bin/env python3
"""large_prints_icebergs.py — research/preregistered/2026-11-10_large_prints_icebergs.md. Read-only.
Reads the compact per-month scans of lp_ice_scan.cpp (NQ MBO 2023-03 → 2026-03) and the 1m bar cache; tests H1 large prints and
H2 icebergs (hold, break-run) against their controls. Usage: large_prints_icebergs.py <scan dir>"""
import sys, os, gzip, glob
import numpy as np, pandas as pd

R = '/home/theone/Desktop/rithmic_engine'
OUT = f'{R}/research/programs/out/large_prints_icebergs.txt'
SCAN = sys.argv[1]
COST = 0.25
DISC_END = pd.Timestamp('2024-07-01', tz='America/New_York')
rng = np.random.default_rng(11)

# ── 1m bars (NY wall-clock epochs of the bar start), 2023-02 onward
b = pd.read_csv(f'{R}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 4], names=['t', 'o', 'c'])
b = b[b.t >= 1675209600]   # 2023-02-01 wall
close = dict(zip(b.t.values, b.c.values)); opn = dict(zip(b.t.values, b.o.values))
def px_at(wall_s):  # close of the 1m bar containing wall_s (fall back to the previous minute if missing, up to 5)
    m = int(wall_s // 60 * 60)
    for k in range(6):
        v = close.get(m - 60 * k)
        if v is not None: return v
    return np.nan

def to_wall(ts_us):  # UTC µs → NY wall-clock seconds
    t = pd.to_datetime(np.asarray(ts_us, dtype='int64'), unit='us', utc=True).tz_convert('America/New_York')
    wall = (t.tz_localize(None) - pd.Timestamp('1970-01-01')) // pd.Timedelta('1s')
    return np.asarray(wall, dtype='int64'), t

# ── read scans
L, I, S = [], [], {}
for f in sorted(glob.glob(f'{SCAN}/*.csv.gz')):
    with gzip.open(f, 'rt') as fh:
        for ln in fh:
            p = ln.rstrip().split(',')
            if p[0] == 'L': L.append((int(p[1]), int(p[2]), int(p[3]), float(p[4])))
            elif p[0] == 'I': I.append((p[1] == 'ICE', int(p[2]), int(p[3]), float(p[4]), int(p[5]), int(p[6]), int(p[7]), int(p[8])))
            elif p[0] == 'S':
                mon = os.path.basename(f)[:7]; S.setdefault(mon, {})[int(p[1])] = S.setdefault(mon, {}).get(int(p[1]), 0) + int(p[2])
lines = [__doc__.strip().splitlines()[0], '']
L = pd.DataFrame(L, columns=['ts', 'side', 'size', 'px']).drop_duplicates(['ts', 'side', 'size', 'px'])   # 2026-03 comes as two overlapping files
I = pd.DataFrame(I, columns=['ice', 'det', 'side', 'P', 'D', 'V', 'tau', 'brk']).drop_duplicates(['ice', 'det', 'side', 'P'])
lines.append(f'rows: {len(L):,} aggressor events ≥ 10 contracts, {I.ice.sum():,} iceberg episodes, {(~I.ice).sum():,} control levels, months {len(S)}')

# ── thresholds on DISCOVERY (months < 2024-07)
disc = {}
for mon, h in S.items():
    if mon < '2024-07':
        for k, v in h.items(): disc[k] = disc.get(k, 0) + v
sz = np.array(sorted(disc)); cnt = np.array([disc[k] for k in sz]); cdf = np.cumsum(cnt) / cnt.sum()
N995 = int(sz[np.searchsorted(cdf, 0.995)]); N999 = int(sz[np.searchsorted(cdf, 0.999)])
lines.append(f'aggressor-event size on DISCOVERY: median {int(sz[np.searchsorted(cdf, 0.5)])}, 99.5th {N995}, 99.9th {N999} contracts '
             f'({cnt.sum():,} RTH events)')

def clustered_t(r, day):
    r = np.asarray(r, float); day = np.asarray(day)
    if len(r) < 10: return np.nan
    e = r - r.mean(); g = pd.Series(e).groupby(day).sum().values
    se = np.sqrt((g ** 2).sum()) / len(r)
    return r.mean() / se if se > 0 else np.nan

# ── H1
wall, tny = to_wall(L.ts.values); L['wall'] = wall; L['day'] = tny.date; L['disc'] = tny < DISC_END
def fwd(df, h, sign):
    ex = np.array([px_at(w + h * 60) for w in df.wall.values])
    return sign * (ex - df.px.values) - COST
lines += ['', '== H1 large prints (net pts per event in the aggressor direction, day-clustered t)',
          f'{"cell":24s} {"h":>3s} | {"disc n":>7s} {"net":>7s} {"t":>6s} | {"judge n":>7s} {"net":>7s} {"t":>6s} | {"mom net":>7s} {"diff":>7s} {"t diff":>6s} | verdict']
ev = {}
for N, tag in ((N995, f'single ≥{N995}'), (N999, f'single ≥{N999}')):
    ev[tag] = L[L['size'] >= N].copy()
# clusters: ≥ 3 large (≥ N995) same side within 60 s, fire at the third, then reset
big = L[L['size'] >= N995].sort_values('ts')
cl = []
for side in (1, -1):
    x = big[big.side == side]; ts = x.ts.values; buf = []
    for i, t in enumerate(ts):
        buf = [u for u in buf if t - ts[u] <= 60_000_000] + [i]
        if len(buf) >= 3: cl.append(x.index[i]); buf = []
ev[f'cluster 3×≥{N995}/60s'] = L.loc[sorted(cl)].copy()
passes = []
for tag, df in ev.items():
    pre = np.array([px_at(w - 5 * 60) for w in df.wall.values]); mom = np.sign(df.px.values - pre)
    for h in (1, 5, 15, 30):
        r = fwd(df, h, df.side.values); rm = fwd(df, h, mom)
        ok = ~np.isnan(r) & ~np.isnan(rm) & (mom != 0)
        out = []
        for m in (df.disc.values & ok, ~df.disc.values & ok):
            out.append((m.sum(), r[m].mean() if m.sum() else np.nan, clustered_t(r[m], df.day.values[m])))
        jm = ~df.disc.values & ok
        d = r[jm] - rm[jm]; td = clustered_t(d, df.day.values[jm])
        v = 'PASS' if (out[1][1] > 0 and out[1][2] >= 3 and out[0][1] > 0 and d.mean() > 0 and td >= 2) else 'fail'
        if v == 'PASS': passes.append((tag, h))
        lines.append(f'{tag:24s} {h:3d} | {out[0][0]:7d} {out[0][1]:+7.3f} {out[0][2]:+6.2f} | {out[1][0]:7d} {out[1][1]:+7.3f} {out[1][2]:+6.2f} | '
                     f'{rm[jm].mean():+7.3f} {d.mean():+7.3f} {td:+6.2f} | {v}')
# controls / checks on the single ≥ N995 cell, h = 15
df = ev[f'single ≥{N995}']
rs = fwd(df, 15, rng.choice([-1, 1], len(df))); lines.append(f'check: shuffled side, single ≥{N995}, 15 min: net {np.nanmean(rs):+.3f} (expect ≈ −{COST})')
sh = df.copy(); sh['wall'] = sh.wall + 86400; rsh = fwd(sh, 15, sh.side.values)
lines.append(f'check: prices shifted +1 day: net {np.nanmean(rsh):+.3f} (expect ≈ −{COST} ± noise)')
# random-time control: same count, matched 30-min bucket, random day in the same period, random side
mins = (df.wall.values % 86400) // 1800
days = np.array(sorted(set(L.wall.values // 86400)))
rw = days[rng.integers(0, len(days), len(df))] * 86400 + mins * 1800 + rng.integers(0, 1800, len(df))
rp = np.array([px_at(w) for w in rw]); rx = np.array([px_at(w + 900) for w in rw]); rsg = rng.choice([-1, 1], len(df))
lines.append(f'control: random matched times, random side, 15 min: net {np.nanmean(rsg * (rx - rp) - COST):+.3f}')
lines.append(f'H1 verdict: {"PASS " + str(passes) if passes else "FAIL — no cell passes"}')

# ── H2
w2, t2 = to_wall(I.det.values); I['wall'] = w2; I['day'] = t2.date; I['disc'] = t2 < DISC_END
dt = np.where(I.brk.values > 0, (I.brk.values - I.det.values) / 6e7, np.inf)   # minutes to the break
I['h15'] = dt > 15; I['h30'] = dt > 30
def boot_diff(a, b, col):
    da = a.groupby('day')[col].agg(['sum', 'count']); db = b.groupby('day')[col].agg(['sum', 'count'])
    days = sorted(set(da.index) | set(db.index)); da = da.reindex(days, fill_value=0); db = db.reindex(days, fill_value=0)
    A = da.values; B = db.values; n = len(days); res = []
    for _ in range(1000):
        k = rng.integers(0, n, n); sa = A[k].sum(0); sb = B[k].sum(0)
        if sa[1] and sb[1]: res.append(sa[0] / sa[1] - sb[0] / sb[1])
    return np.percentile(res, 2.5), np.percentile(res, 97.5)
lines += ['', '== H2a icebergs HOLD (P not traded through within 15 / 30 min of detection)',
          f'{"set":26s} {"period":6s} {"n ice":>9s} {"n ctl":>8s} | {"hold15 ice":>10s} {"ctl":>6s} {"diff":>7s} {"CI":>17s} | {"hold30 ice":>10s} {"ctl":>6s} {"diff":>7s} {"CI":>17s}']
h2a = {}
for name, sel in (('all icebergs', np.ones(len(I), bool)), ('icebergs tau ≥ 1 s', (I.tau >= 1000).values),
                  ('V ≥ 10 D (description)', (I.V >= 10 * I.D).values)):
    for per, pm in (('disc', I.disc.values), ('judge', ~I.disc.values)):
        a = I[I.ice.values & sel & pm]; c = I[~I.ice.values & pm]
        row = f'{name:26s} {per:6s} {len(a):9,d} {len(c):8,d}'
        for col in ('h15', 'h30'):
            lo, hi = boot_diff(a, c, col); dd = a[col].mean() - c[col].mean(); h2a[(name, per, col)] = (dd, lo, hi)
            row += f' | {a[col].mean():10.3f} {c[col].mean():6.3f} {dd:+7.3f} [{lo:+.3f},{hi:+.3f}]'
        lines.append(row)
ok_a = all(h2a[('all icebergs', p, c)][0] >= 0.05 and h2a[('all icebergs', p, c)][1] > 0 for p in ('disc', 'judge') for c in ('h15',)) or \
       all(h2a[('all icebergs', p, c)][0] >= 0.05 and h2a[('all icebergs', p, c)][1] > 0 for p in ('disc', 'judge') for c in ('h30',))
lines.append(f'H2a verdict: {"PASS" if ok_a else "FAIL"} (needs ≥ +5 pp with CI > 0 in DISCOVERY and JUDGE, 15 or 30 min)')

lines += ['', '== H2b BREAK-RUN (trade the break from P ∓ 1 tick to the 1m close at break + 15 min, net pts)']
brk = I[(I.brk.values > 0) & (dt <= 60)].copy()
bw, bt = to_wall(brk.brk.values); brk['bwall'] = bw; brk['bday'] = bt.date
ent = brk.P.values - brk.side.values * 0.25          # bid broken → short below P; ask broken → long above P
ex = np.array([px_at(w + 900) for w in bw])
brk['r'] = (-brk.side.values) * (ex - ent) - COST
res_b = {}
for name, m in (('iceberg breaks', brk.ice.values), ('control breaks', ~brk.ice.values)):
    for per, pm in (('disc', brk.disc.values), ('judge', ~brk.disc.values)):
        x = brk[m & pm]; x = x[~np.isnan(x.r)]
        res_b[(name, per)] = (len(x), x.r.mean(), clustered_t(x.r.values, x.bday.values))
        lines.append(f'{name:16s} {per:6s} n {len(x):9,d}  net {x.r.mean():+7.3f}  t {res_b[(name, per)][2]:+6.2f}')
ok_b = (res_b[('iceberg breaks', 'judge')][1] > 0 and res_b[('iceberg breaks', 'judge')][2] >= 3 and res_b[('iceberg breaks', 'disc')][1] > 0
        and res_b[('iceberg breaks', 'judge')][1] > res_b[('control breaks', 'judge')][1])
lines.append(f'H2b verdict: {"PASS" if ok_b else "FAIL"}')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
