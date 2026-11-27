#!/usr/bin/env python3
"""cloud_plan_new_parts.py — research/preregistered/2026-11-26_cloud_plan_new_parts.md. Read-only research. → out/cloud_plan_new_parts.txt
The cloud session's plan, only what the ledger has not run: open type / opening volume (first 20 min), VIX curve, option expiry, month-end,
ISM days, ZN and megacap agreement — as kept-vs-rest reads on the 10:00 hold, the cascade and the deployed flags. SMOKE=1: counts only."""
import calendar, glob, os, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; PO = f'{ROOT}/research/programs/out'; OUT = f'{PO}/cloud_plan_new_parts.txt'
DB = '/media/theone/381C48C51C48803C/databento_20261110'; C = f'{DB}/edge_lab_filled'
SMOKE = os.environ.get('SMOKE') == '1'; L = []
def say(s=''): L.append(s); print(s, flush=True)
def et(ts):
    t = pd.to_datetime(ts, utc=True).dt.tz_convert('America/New_York'); return (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(int), (t.dt.hour * 60 + t.dt.minute).astype(int)

# ---------- NQ day features ----------
B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=range(6), names=['t', 'o', 'h', 'l', 'c', 'v'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute
B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
DAY = {d: g[['m', 'o', 'h', 'l', 'c', 'v']].values for d, g in B.groupby('d') if len(g) >= 350 and g.m.iloc[0] == 570}; DL = sorted(DAY)
def window(g, n):                                            # the first n minutes: dir, drive, range, volume, close
    w = g[g[:, 0] < 570 + n]; O = w[0, 1]; hi = w[:, 2].max(); lo = w[:, 3].min(); cl = w[-1, 4]; rg = hi - lo
    if rg <= 0: return 0, False, 0.0, w[:, 5].sum(), cl
    pos = (cl - lo) / rg; dr = 1 if cl > O else -1 if cl < O else 0
    tail = w[w[:, 0] >= 570 + n - 10]; back = bool(((tail[:, 3] <= O) & (tail[:, 2] >= O)).any())
    return dr, bool(dr != 0 and ((pos >= 0.75) if dr > 0 else (pos <= 0.25)) and not back), rg, w[:, 5].sum(), cl
rows = []
for d in DL:
    g = DAY[d]; hi = g[:, 2].max(); lo = g[:, 3].min(); O = g[0, 1]; cl = g[-1, 4]; e = g[g[:, 0] <= 955]; c1555 = e[-1, 4]
    r = {'d': d, 'rng': hi - lo, 'trend': abs(cl - O) >= 0.6 * (hi - lo), 'c1555': c1555}
    for n in (15, 20, 30): r[f'dir{n}'], r[f'drv{n}'], r[f'rg{n}'], r[f'vol{n}'], r[f'cl{n}'] = window(g, n)
    rows.append(r)
DF = pd.DataFrame(rows).set_index('d'); DF['atr'] = DF.rng.rolling(14).mean().shift(1); DF['volr'] = DF.vol20 / DF.vol20.rolling(20).mean().shift(1); DF['rgr'] = DF.rg20 / DF.atr
# ---------- VIX curve at the prior close ----------
def vixser(name):
    v = pd.read_csv(f'{ROOT}/data/regime/{name}_History.csv'); dt = pd.to_datetime(v.DATE, format='%m/%d/%Y'); return pd.Series(v.CLOSE.values, index=(dt.dt.year * 10000 + dt.dt.month * 100 + dt.dt.day).values).sort_index()
VX, V3, V9 = vixser('VIX'), vixser('VIX3M'), vixser('VIX9D')
def prior(s, d):
    i = s.index.searchsorted(d) - 1; return s.iloc[i] if i >= 0 and d - s.index[i] < 10000 else np.nan
DF['vts'] = [prior(VX, d) / prior(V3, d) for d in DF.index]; DF['v9'] = [prior(V9, d) / prior(VX, d) for d in DF.index]
# ---------- calendar ----------
ix = {d: i for i, d in enumerate(DL)}; mon = pd.Series(DL).groupby(pd.Series(DL) // 100)
first, third, last2 = set(), set(), set()
for _, s in mon:
    v = list(s); first.add(v[0]); last2.update(v[-2:])
    if len(v) >= 3: third.add(v[2])
opx_f, opx_wk = set(), set()
for ym in sorted(set(d // 100 for d in DL)):
    y, m_ = ym // 100, ym % 100; fr = [dd for dd in range(1, 32) if dd <= calendar.monthrange(y, m_)[1] and calendar.weekday(y, m_, dd) == 4]; f3 = y * 10000 + m_ * 100 + fr[2]
    wk = [d for d in DL if d // 100 == ym and fr[2] - 4 <= d % 100 <= fr[2]]; opx_wk.update(wk)
    if wk: e = max(wk); opx_f.add(e); (opx_f.add(DL[ix[e] + 1]) if ix[e] + 1 < len(DL) else None)
DF['c1'] = DF.index.isin(opx_f); DF['c2'] = DF.index.isin(opx_wk); DF['c3'] = DF.index.isin(last2 | first); DF['c4'] = DF.index.isin(first | third)
# ---------- trade lists ----------
def wf(path):
    T = pd.read_csv(path); T = T[T.stop_pts > 0]; return pd.DataFrame({'d': T.date.astype(int), 'm': ((T.entry_epoch % 86400) // 60).astype(int), 's': T.dir.astype(int), 'R': (T.gross_pts - 0.25) / T.stop_pts})
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
LISTS = {'HOLD': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'CASC': wf(f'{C}/out_filled/reports/so_cascade__full.wf_trades.csv'),
         'FLAGS': pd.DataFrame({'d': F.date.astype(int), 'm': F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int), 's': np.where(F.side == 'LONG', 1, -1), 'R': (F.pts - 0.25) / (F.entry - F.stop).abs()})}
# ---------- other markets at the minute before entry ----------
Z = pd.read_csv(glob.glob(f'{DB}/zn_1m/*.zst')[0], usecols=['ts_event', 'open', 'close']); Z['d'], Z['m'] = et(Z.ts_event); Z = Z[(Z.m >= 570) & (Z.m < 960)].sort_values(['d', 'm']).reset_index(drop=True)
Z['o0'] = Z.groupby('d').open.transform('first'); Z['key'] = Z.d * 1000 + Z.m; Z = Z[['key', 'close', 'o0']]
M = pd.read_csv(glob.glob(f'{DB}/mega_1m/*.zst')[0], usecols=['ts_event', 'open', 'close', 'symbol']); M['d'], M['m'] = et(M.ts_event); M = M[(M.m >= 570) & (M.m < 960)].sort_values(['symbol', 'd', 'm']).reset_index(drop=True)
M['o0'] = M.groupby(['symbol', 'd']).open.transform('first'); M['key'] = M.d * 1000 + M.m; SY = sorted(M.symbol.unique()); MS = {sy: M[M.symbol == sy][['key', 'close', 'o0']].sort_values('key') for sy in SY}
def cross(T):
    T = T.copy(); T['key'] = T.d * 1000 + T.m - 1; Ts = T.sort_values('key')
    J = pd.merge_asof(Ts[['key', 's']].reset_index(), Z, on='key', direction='backward', tolerance=5).set_index('index'); T['zn'] = ((J.close - J.o0) * J.s).reindex(T.index)
    cnt = np.zeros(len(T)); av = np.zeros(len(T)); pos = {i: k for k, i in enumerate(T.index)}
    for sy in SY:
        J = pd.merge_asof(Ts[['key', 's']].reset_index(), MS[sy], on='key', direction='backward', tolerance=5).set_index('index'); dd = (J.close - J.o0) * J.s; ok = dd.notna()
        for i in J.index[ok]: av[pos[i]] += 1
        for i in J.index[ok & (dd > 0)]: cnt[pos[i]] += 1
    T['mega'] = np.where(av >= 6, cnt / np.maximum(av, 1), np.nan); return T
# ---------- reads ----------
rng = np.random.default_rng(20261126)
def pdrop(R, k):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
say(__doc__.strip().splitlines()[0]); ncand = 0; nread = 0; cands = []
for name, T in LISTS.items():
    T = T[T.d.isin(DF.index) & DF.atr.reindex(T.d).notna().values].reset_index(drop=True); T = cross(T) if name != 'FLAGS' else T
    X = T.join(DF, on='d'); late = (X.m >= 590).values; P1 = (X.d <= 20191231).values; P2 = (X.d >= 20200101).values; L2 = (X.d >= 20241106).values
    c3v = np.nanpercentile(X.volr[P1 & late], 66.7); c3r = np.nanpercentile(X.rgr[P1 & late], 66.7)
    reads = [('O1 open DRIVE with the trade', (X.drv20 & (X.dir20 == X.s)).values, late), ('O2 open DRIVE against the trade', (X.drv20 & (X.dir20 == -X.s)).values, late),
             ('O3 opening volume high', (X.volr >= c3v).values, late & X.volr.notna().values), ('O4 opening range wide', (X.rgr >= c3r).values, late),
             ('V1 VIX/VIX3M >= 1', (X.vts >= 1).values, X.vts.notna().values), ('V2 VIX9D/VIX >= 1', (X.v9 >= 1).values, X.v9.notna().values),
             ('C1 expiry Friday + next session', X.c1.values, np.ones(len(X), bool)), ('C2 expiry week', X.c2.values, np.ones(len(X), bool)),
             ('C3 month-end window', X.c3.values, np.ones(len(X), bool)), ('C4 ISM days (1st, 3rd session)', X.c4.values, np.ones(len(X), bool))]
    if name != 'FLAGS':
        zok = X.zn.notna().values; mok = X.mega.notna().values
        reads += [('X1 ZN with the trade', (X.zn >= 1 / 64).values, zok), ('X2 ZN against the trade', (X.zn <= -1 / 64).values, zok),
                  ('X3 megacaps STRONG (2018-05 →)', (X.mega >= 0.75).values, mok), ('X4 megacaps WEAK (2018-05 →)', (X.mega <= 0.375).values, mok)]
    Rv = X.R.values
    say(); say(f'=== {name}: {len(X)} trades · all {Rv[P1].mean():+.3f} R (P1 {P1.sum()}) · {Rv[P2].mean():+.3f} R (P2 {P2.sum()}) · {Rv[L2].mean():+.3f} R (L2 {L2.sum()})')
    if SMOKE:
        for nm, k, u in reads:
            a, b = (P1, P2) if nm[0] != 'X' or nm[1] in '12' else ((X.d <= 20221231).values, (X.d >= 20230101).values)
            print(f'  {nm:<34} kept P1 {int((k & u & a).sum()):>4} / rest {int((~k & u & a).sum()):>4} · P2 {int((k & u & b).sum()):>4} / {int((~k & u & b).sum()):>4}')
        continue
    res = []
    for nm, k, u in reads:
        a, b = (P1, P2) if nm[:2] not in ('X3', 'X4') else ((X.d <= 20221231).values, (X.d >= 20230101).values)
        def cell(per):
            q = u & per; kk = k[q]; r = Rv[q]; return int(kk.sum()), int((~kk).sum()), (r[kk].mean() if kk.any() else np.nan), (r[~kk].mean() if (~kk).any() else np.nan), r, kk
        n1, m1, k1, r1, ra, ka = cell(a); n2, m2, k2, r2, rb, kb = cell(b); n3, m3, k3, r3, _, _ = cell(L2)
        res.append(dict(nm=nm, n1=n1, m1=m1, k1=k1, r1=r1, n2=n2, m2=m2, k2=k2, r2=r2, n3=n3, k3=k3, r3=r3, p1=pdrop(ra, ka), p2=pdrop(rb, kb)))
    run = 0.0
    for rank, j in enumerate(np.argsort([r['p1'] for r in res])): run = max(run, min(1.0, (len(res) - rank) * res[j]['p1'])); res[j]['holm'] = run
    say('read                               | P1 kept n  R   rest n  R    p (Holm)   | P2 kept n  R   rest n  R    p     | L2 kept n  R  rest R | verdict')
    for r in res:
        d1, d2, d3 = r['k1'] - r['r1'], r['k2'] - r['r2'], r['k3'] - r['r3']; same = np.isfinite([d1, d2, d3]).all() and (np.sign(d1) == np.sign(d2) == np.sign(d3)) and d1 != 0
        ok = bool(min(r['n1'], r['m1'], r['n2'], r['m2']) >= 30 and same and r['holm'] <= 0.05 and r['p2'] <= 0.10); nread += 1
        if ok: ncand += 1; cands.append(f"{name} {r['nm']} ({'take only' if d1 > 0 else 'skip'})")
        say(f"{r['nm']:<34} | {r['n1']:>4} {r['k1']:+.3f} {r['m1']:>5} {r['r1']:+.3f}  {r['p1']:.3f} ({r['holm']:.2f}) | {r['n2']:>4} {r['k2']:+.3f} {r['m2']:>5} {r['r2']:+.3f}  {r['p2']:.3f} | "
            f"{r['n3']:>3} {r['k3']:+.3f} {r['r3']:+.3f} | {'CANDIDATE ' + ('take only' if d1 > 0 else 'skip') if ok else 'FAIL'}")
if SMOKE: raise SystemExit
# ---------- description: the first 15 / 20 / 30 minutes, day level ----------
say(); say('first minutes of the day, no setup (description; P1 2010-19 · P2 2020-26)'); D = DF[DF.atr.notna()]; A = (D.index <= 20191231); Bp = (D.index >= 20200101)
def tt(x): x = x[np.isfinite(x)]; return (x.mean(), x.mean() / x.std(ddof=1) * np.sqrt(len(x)), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))
for n in (15, 20, 30):
    drv = D[f'drv{n}'].values; fol = (D.c1555 - D[f'cl{n}']).values * D[f'dir{n}'].values - 0.25; wide = (D[f'rg{n}'] / D.atr).values; wcut = np.nanpercentile(wide[A], 66.7); parts = []
    for per in (A, Bp):
        a1 = tt(fol[per & drv]); a2 = tt(fol[per & (D[f'dir{n}'].values != 0)])
        parts.append(f'drive days {100 * drv[per].mean():.0f} % · trend day on drive {100 * D.trend.values[per & drv].mean():.0f} % vs other {100 * D.trend.values[per & ~drv].mean():.0f} % · '
                     f'day range/ATR wide open {(D.rng / D.atr).values[per & (wide >= wcut)].mean():.2f} vs other {(D.rng / D.atr).values[per & (wide < wcut)].mean():.2f} · '
                     f'follow to 15:55: drive {a1[0]:+.1f} pt (t {a1[1]:+.2f}, n {a1[2]}), all days {a2[0]:+.1f} pt (t {a2[1]:+.2f})')
    say(f'  first {n} min — P1: {parts[0]}'); say(f'  {"":12}   P2: {parts[1]}')
say(); say(f'VERDICT: {"PASS" if ncand else "FAIL"} — {ncand} of {nread} reads are filter candidates' + (': ' + '; '.join(cands) if cands else '; none of the cloud plan\'s untested filters separates the trades of the 10:00 hold, the cascade or the flags in both periods'))
open(OUT, 'w').write('\n'.join(L) + '\n')
