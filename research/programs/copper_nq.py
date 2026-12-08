#!/usr/bin/env python3
"""copper_nq.py — research/preregistered/2026-12-07_copper_nq.md. Read-only research.
Copper (HG.v.0, 1-minute, 2020-26) against NQ: plain correlation, lead at minutes, overnight day signal, agreement on the flags.
→ out/copper_nq.txt"""
import numpy as np, pandas as pd
from scipy import stats

ROOT = '/home/theone/Desktop/rithmic_engine'
DB = '/media/theone/381C48C51C48803C/databento_20261110'
LIVE = f'{DB}/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/copper_nq.txt'
COST = 0.25
L = []
def say(s=''):
    print(s, flush=True); L.append(s)

# ── bars ──
N = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=[0, 1, 4], names=['ep', 'o', 'c'])
N = N[N.ep >= pd.Timestamp('2019-12-30').timestamp()]
ts = pd.to_datetime(N.ep, unit='s')                              # ET wall-clock epochs
N['date'] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).values; N['min'] = (ts.dt.hour * 60 + ts.dt.minute).values
N = N[(N['min'] >= 570) & (N['min'] < 960)]
H = pd.read_csv(f'{DB}/hg_1m/glbx-mdp3-HG.v.0-ohlcv-1m-20200101-20261204.csv.zst', usecols=['ts_event', 'instrument_id', 'close'])
te = pd.to_datetime(H.ts_event, utc=True).dt.tz_convert('America/New_York')
H['date'] = (te.dt.year * 10000 + te.dt.month * 100 + te.dt.day).values; H['min'] = (te.dt.hour * 60 + te.dt.minute).values
H['dow'] = te.dt.dayofweek.values

NQo, NQc, HG, HGid, HGon = {}, {}, {}, {}, {}
for d, g in N.groupby('date'):
    if len(g) < 350: continue                                    # full sessions only
    o = np.full(390, np.nan); c = np.full(390, np.nan); i = g['min'].values - 570; o[i] = g.o.values; c[i] = g.c.values
    NQo[d] = o; NQc[d] = pd.Series(c).ffill().values
Hr = H[(H['min'] >= 570) & (H['min'] < 960)]
for d, g in Hr.groupby('date'):
    if d not in NQc or len(g) < 200: continue
    c = np.full(390, np.nan); idv = np.full(390, np.nan); i = g['min'].values - 570; c[i] = g.close.values; idv[i] = g.instrument_id.values
    HG[d] = pd.Series(c).ffill().values; HGid[d] = pd.Series(idv).ffill().values
days = np.array(sorted(HG)); per_of = lambda d: 0 if d < 20230101 else 1; PN = ('2020-22', '2023-26')
# copper's last print before 09:30 today and at/before 15:59 on the previous session (same contract)
Hs = H.sort_values('ts_event')
pre = Hs[Hs['min'] < 570].groupby('date').tail(1).set_index('date')
for k in range(1, len(days)):
    d, p = days[k], days[k - 1]
    if d in pre.index and not np.isnan(HG[p][389]) and pre.loc[d, 'instrument_id'] == HGid[p][389]:
        HGon[d] = float(pre.loc[d, 'close']) / HG[p][389] - 1
say('# Copper against NQ at one minute — research/preregistered/2026-12-07_copper_nq.md')
say(f'\n{len(days)} sessions with both markets, {days[0]} → {days[-1]}; {len(HGon)} with a copper overnight move.\n')


def rets(a, step):
    x = a[step - 1::step]; return np.diff(np.log(x))


def same_id(d, step):
    x = HGid[d][step - 1::step]; return x[1:] == x[:-1]


# ── printed: plain correlation ──
say('## Printed, not judged — do copper and NQ move together? (correlation of returns, day session)')
rows = {}
for d in days:
    y = d // 10000
    for step in (1, 5, 30):
        a, b, k = rets(NQc[d], step), rets(HG[d], step), same_id(d, step); ok = k & ~np.isnan(a) & ~np.isnan(b)
        rows.setdefault((y, step), []).append((a[ok], b[ok]))
    if not np.isnan(HG[d][0]) and HGid[d][0] == HGid[d][389]:
        rows.setdefault((y, 'day'), []).append((np.array([np.log(NQc[d][389] / NQo[d][0])]), np.array([np.log(HG[d][389] / HG[d][0])])))
say('year   1 min   5 min  30 min  session')
for y in sorted({k[0] for k in rows}):
    cs = []
    for step in (1, 5, 30, 'day'):
        a = np.concatenate([r[0] for r in rows[(y, step)]]); b = np.concatenate([r[1] for r in rows[(y, step)]])
        cs.append(np.corrcoef(a, b)[0, 1])
    say(f'{y}  {cs[0]:+.2f}   {cs[1]:+.2f}   {cs[2]:+.2f}   {cs[3]:+.2f}')
say('\n## Printed, not judged — does copper\'s last k minutes predict NQ\'s next k minutes? (slope, t)')
for k in (1, 5, 15):
    line = f'k = {k:2d} min: '
    for p in (0, 1):
        xs, ys = [], []
        for d in days:
            if per_of(d) != p: continue
            a, b, s = rets(NQc[d], k), rets(HG[d], k), same_id(d, k); ok = s[:-1] & ~np.isnan(b[:-1]) & ~np.isnan(a[1:])
            xs.append(b[:-1][ok]); ys.append(a[1:][ok])
        x, y = np.concatenate(xs), np.concatenate(ys); r = stats.linregress(x, y)
        line += f'{PN[p]} slope {r.slope:+.4f} t {r.slope / r.stderr:+.1f} (n {len(x)})   '
    say(line)
say()


def tstat(x):
    x = np.asarray(x, float); return (x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 else np.nan


def welch_gt(a, b):
    if len(a) < 3 or len(b) < 3: return 1.0
    t = stats.ttest_ind(a, b, equal_var=False); return t.pvalue / 2 if t.statistic > 0 else 1 - t.pvalue / 2


res = []   # (name, per-period lines, pass-without-holm, pooled p)
# ── A: copper leads ──
sd = {}
r5 = {d: np.where(same_id(d, 5), rets(HG[d], 5), np.nan) for d in days}
for k in range(20, len(days)):
    x = np.concatenate([r5[days[j]] for j in range(k - 20, k)]); sd[days[k]] = np.nanstd(x)


def lead_trades(hold, twin):
    out = []
    for k in range(21, len(days)):
        d = days[k]; src = days[k - 1] if twin else d; s = sd.get(src if twin else d)
        if not s or not s > 0: continue
        hg, ids, o, c = HG[src], HGid[src], NQo[d], NQc[d]; m = 5
        while m <= 355:                                          # signal uses copper minutes [m-5, m); NQ entry at minute m's open (09:35 … 15:25)
            if ids[m - 1] == ids[m - 6] and not np.isnan(hg[m - 1]) and not np.isnan(hg[m - 6]):
                r = np.log(hg[m - 1] / hg[m - 6])
                if abs(r) >= 2 * s and not np.isnan(o[m]) and m + hold - 1 < 390:
                    side = 1 if r > 0 else -1
                    out.append((d, side * (c[m + hold - 1] - o[m]) - COST)); m += hold; continue
            m += 1
    return pd.DataFrame(out, columns=['date', 'pts'])


for hold in (15, 30):
    T, W = lead_trades(hold, False), lead_trades(hold, True); T['per'] = T.date.map(per_of)
    per = [(T[T.per == p].pts.mean(), tstat(T[T.per == p].pts), (T.per == p).sum()) for p in (0, 1)]
    pw = welch_gt(T.pts, W.pts); ok = all(m > 0 and t >= 2 for m, t, _ in per) and T.pts.mean() > W.pts.mean() and pw < 0.05
    pp = stats.ttest_1samp(T.pts, 0); pool_p = pp.pvalue / 2 if pp.statistic > 0 else 1 - pp.pvalue / 2
    res.append((f'A{hold} — copper leads, NQ held {hold} minutes',
                [f'  {PN[p]}: {per[p][0]:+.2f} pts a trade net (t {per[p][1]:+.1f}, n {per[p][2]})' for p in (0, 1)]
                + [f'  twin (previous session\'s copper signal): {W.pts.mean():+.2f} pts a trade (n {len(W)}); trade above twin p {pw:.3f}'], ok, pool_p))

# ── B: copper overnight as a day signal ──
B = []
for k in range(1, len(days)):
    d, p = days[k], days[k - 1]
    if d not in HGon or np.isnan(NQo[d][0]): continue
    B.append((d, HGon[d], NQo[d][0] / NQc[p][389] - 1, NQc[d][384] - NQo[d][0], NQo[d][0]))
B = pd.DataFrame(B, columns=['date', 'hg_on', 'nq_on', 'day_pts', 'open']); B['per'] = B.date.map(per_of); B = B[B.hg_on != 0]
B['pts'] = np.sign(B.hg_on) * B.day_pts - COST; B['day_ret'] = B.day_pts / B.open
per, reg = [], []
for p in (0, 1):
    g = B[B.per == p]; per.append((g.pts.mean(), tstat(g.pts), len(g)))
    X = np.column_stack([np.ones(len(g)), g.hg_on, g.nq_on]); beta, *_ = np.linalg.lstsq(X, g.day_ret.values, rcond=None)
    e = g.day_ret.values - X @ beta; cov = np.linalg.inv(X.T @ X) * (e @ e / (len(g) - 3)); reg.append((beta[1], beta[1] / np.sqrt(cov[1, 1])))
ok = all(m > 0 and t >= 2 for m, t, _ in per) and all(abs(t) >= 2 for _, t in reg) and reg[0][0] * reg[1][0] > 0
pp = stats.ttest_1samp(B.pts, 0); pool_p = pp.pvalue / 2 if pp.statistic > 0 else 1 - pp.pvalue / 2
res.append(('B — copper\'s overnight move as NQ\'s day direction (09:30 → 15:55)',
            [f'  {PN[p]}: {per[p][0]:+.1f} pts a day net (t {per[p][1]:+.1f}, n {per[p][2]}); copper\'s slope next to NQ\'s own overnight move {reg[p][0]:+.3f} (t {reg[p][1]:+.1f})'
             for p in (0, 1)], ok, pool_p))

# ── C: copper on the flags ──
F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['dir'] = np.where(F.side == 'LONG', 1, -1); F['risk'] = (F.entry - F.stop).abs()
F['R'] = (F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop')) / F.risk
F['m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int) - 570
didx = {d: i for i, d in enumerate(days)}; rows = []
for t in F.itertuples():
    i = didx.get(t.date)
    if i is None or i == 0 or t.m < 15: continue
    v = []
    for src in (days[i], days[i - 1]):
        hg, ids = HG[src], HGid[src]
        v.append(np.sign(hg[t.m - 1] - hg[0]) if not np.isnan(hg[0]) and not np.isnan(hg[t.m - 1]) and ids[0] == ids[t.m - 1] else np.nan)
    rows.append((t.date, t.R, t.dir * v[0], t.dir * v[1]))
C = pd.DataFrame(rows, columns=['date', 'R', 'ag', 'ag_tw']); C['per'] = C.date.map(per_of)
per = []
for p in (0, 1):
    g = C[C.per == p]; a, b = g[g.ag > 0].R, g[g.ag < 0].R; per.append((a.mean(), len(a), b.mean(), len(b), welch_gt(a, b), b.sum()))
a, b = C[C.ag > 0].R, C[C.ag < 0].R; at, bt = C[C.ag_tw > 0].R, C[C.ag_tw < 0].R
pool, twd, pool_p = a.mean() - b.mean(), at.mean() - bt.mean(), welch_gt(a, b)
ok = all(x[1] >= 100 and x[3] >= 100 and x[0] - x[2] > 0 and x[4] < 0.05 and x[5] <= 0 for x in per) and pool > twd
res.append(('C — flags on copper\'s side against flags on the other side',
            [f'  {PN[p]}: AGREE {per[p][0]:+.3f} R (n {per[p][1]})  DISAGREE {per[p][2]:+.3f} R (n {per[p][3]})  p {per[p][4]:.3f}; total R a skip of DISAGREE drops {per[p][5]:+.1f}'
             for p in (0, 1)] + [f'  pooled difference {pool:+.3f} R (p {pool_p:.3f}); twin with the previous session\'s copper {twd:+.3f} R'], ok, pool_p))

order = sorted(range(4), key=lambda i: res[i][3]); holm = {}
for rank, i in enumerate(order): holm[i] = res[i][3] <= 0.05 / (4 - rank)
npass = 0
say('## Judged')
for i, (nm, lines, ok, p) in enumerate(res):
    good = ok and holm[i]; npass += good
    say(f'### {nm} — {"PASS" if good else "FAIL"} (pooled p {p:.3f}{"" if holm[i] else ", fails Holm"})')
    for s in lines: say(s)
    say()
say(f'VERDICT: {"PASS" if npass else "FAIL"} {npass} of 4 — copper against NQ at one minute (lead, overnight day signal, agreement on the flags)')
open(OUT, 'w').write('\n'.join(L) + '\n')
