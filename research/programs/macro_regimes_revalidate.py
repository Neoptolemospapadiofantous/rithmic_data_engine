#!/usr/bin/env python3
"""macro_regimes_revalidate.py — research/preregistered/2026-11-26_macro_regimes_revalidate.md. Read-only research. → out/macro_regimes_revalidate.txt
Daily macro regimes known before the day (VIX, yields, curve, dollar, VVIX, SKEW re-validated; real yield, net liquidity, credit spread new)
as kept-vs-rest reads on the 10:00 hold, the cascade, the deployed flags and the weak-day long. SMOKE=1: counts only."""
import os, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; PO = f'{ROOT}/research/programs/out'; OUT = f'{PO}/macro_regimes_revalidate.txt'
DB = '/media/theone/381C48C51C48803C/databento_20261110'; C = f'{DB}/edge_lab_filled'; FR = f'{ROOT}/data/regime/fred_20261126'
SMOKE = os.environ.get('SMOKE') == '1'; L = []
def say(s=''): L.append(s); print(s, flush=True)
def ymd(dt): return (dt.dt.year * 10000 + dt.dt.month * 100 + dt.dt.day).astype(int)
def fred(name):
    v = pd.read_csv(f'{FR}/{name}.csv', na_values='.'); v.columns = ['date', 'x']; v['date'] = pd.to_datetime(v.date); return v.dropna().set_index('date').x.astype(float)
# ---------- NQ days ----------
B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = ymd(t); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m <= 955) & (t.dt.weekday < 5)]
g = B.groupby('d'); DF = pd.DataFrame({'n': g.size(), 'o': g.o.first(), 'hi': g.h.max(), 'lo': g.l.min(), 'c': g.c.last()}); DF = DF[DF.n >= 350]
DF['atr'] = (DF.hi - DF.lo).rolling(14).mean().shift(1); DF['rth'] = (DF.c - DF.o) / DF.atr; DF['cc'] = (DF.c - DF.c.shift(1)) / DF.atr
DF['dt'] = pd.to_datetime(DF.index.astype(str), format='%Y%m%d')
# ---------- regimes: value of the last observation usable before the day ----------
def asof(feature, lag_days=1):
    """feature: Series indexed by observation date → for each trading day the last value whose date ≤ day − lag_days"""
    f = feature.dropna().sort_index(); pos = f.index.searchsorted(DF.dt.values - np.timedelta64(lag_days, 'D'), side='right') - 1
    out = np.where(pos >= 0, f.values[np.clip(pos, 0, len(f) - 1)], np.nan)
    stale = np.where(pos >= 0, (DF.dt.values - f.index.values[np.clip(pos, 0, len(f) - 1)]) / np.timedelta64(1, 'D'), np.inf); out[stale > 21] = np.nan; return out
vx = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); VIX = pd.Series(vx.CLOSE.values, index=pd.to_datetime(vx.DATE, format='%m/%d/%Y')).astype(float)
mc = pd.read_csv(f'{C}/cache/macro.csv', header=None, names=['d', 'y10', 'y2', 'usd', 'vvix', 'skew']); mc.index = pd.to_datetime(mc.d.astype(str), format='%Y%m%d')
y10, y2, usd, ry, baa = fred('DGS10'), fred('DGS2'), fred('DTWEXBGS'), fred('DFII10'), fred('BAA10Y')
wal, tga, rrp = fred('WALCL'), fred('WTREGEN'), fred('RRPONTSYD')
nl = (wal - tga.reindex(wal.index, method='ffill') - 1000.0 * rrp.reindex(wal.index, method='ffill').fillna(0.0)).dropna()
vv, sk = mc['vvix'].dropna(), mc['skew'].dropna(); curve = (y10 - y2).dropna()
DF['R1'] = asof(VIX) >= 20; DF['R2'] = asof(VIX.diff()) > 0; d_y10 = asof(y10.diff(20)); d_cv = asof(curve.diff(20)); d_usd = asof(usd.diff(20))
d_vv = asof(vv - vv.rolling(252).median()); d_sk = asof(sk - sk.rolling(252).median()); d_ry = asof(ry.diff(20)); d_ry1 = asof(ry.diff()); d_nl = asof(nl.diff(4), lag_days=2); d_cr = asof(baa.diff(5))
RAW = {'R1 VIX >= 20': asof(VIX) - 20, 'R2 VIX rose the day before': asof(VIX.diff()), 'R3 10y yield up, 20 sessions': d_y10, 'R4 curve steeper, 20 sessions': d_cv,
       'R5 dollar up, 20 sessions': d_usd, 'R6 VVIX above 1-yr median': d_vv, 'R7 SKEW above 1-yr median': d_sk, 'N1 real yield up, 20 sessions': d_ry,
       'N2 real yield up the day before': d_ry1, 'N3 net liquidity up, 4 weeks': d_nl, 'N4 credit spread wider, 5 sessions': d_cr}
for k, v in RAW.items(): DF[k] = v                         # > 0 (or ≥ 0 for R1) = the regime is on; NaN = unknown
BIAS = {'S3 with falling 10y yield': -d_y10, 'S5 with falling dollar': -d_usd, 'SN1 with falling real yield': -d_ry, 'SN3 with rising liquidity': d_nl, 'SN4 with tightening credit': -d_cr}
for k, v in BIAS.items(): DF[k] = v                        # > 0 = bias long, < 0 = bias short
# ---------- trade lists ----------
def wf(path):
    T = pd.read_csv(path); T = T[T.stop_pts > 0]; return pd.DataFrame({'d': T.date.astype(int), 's': T.dir.astype(int), 'R': (T.gross_pts - 0.25) / T.stop_pts})
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
LISTS = {'HOLD': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'CASC': wf(f'{C}/out_filled/reports/so_cascade__full.wf_trades.csv'),
         'FLAGS': pd.DataFrame({'d': F.date.astype(int), 's': np.where(F.side == 'LONG', 1, -1), 'R': (F.pts - 0.25) / (F.entry - F.stop).abs()}),
         'WEAK': None}
_w = pd.read_csv(f'{C}/out_filled/reports/weak_day_long__full.wf_trades.csv'); _w = _w[_w.atr > 0]            # no stop on this trade: results in ATR
LISTS['WEAK'] = pd.DataFrame({'d': _w.date.astype(int), 's': _w.dir.astype(int), 'R': (_w.gross_pts - 0.25) / _w.atr})
rng = np.random.default_rng(20261126)
def pdrop(R, k):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
say(__doc__.strip().splitlines()[0]); say(f'series end: real yield {ry.index[-1].date()} · net liquidity {nl.index[-1].date()} · Baa spread {baa.index[-1].date()} · VVIX/SKEW {vv.index[-1].date()}')
ncand = 0; nread = 0; cands = []
for name, T in LISTS.items():
    X = T[T.d.isin(DF.index)].reset_index(drop=True).join(DF, on='d'); Rv = X.R.values
    P1 = (X.d <= 20191231).values; P2 = (X.d >= 20200101).values; L2 = (X.d >= 20241106).values
    reads = [(k, (X[k] >= 0).values if k.startswith('R1') else (X[k] > 0).values, X[k].notna().values) for k in RAW]
    if name != 'WEAK': reads += [(k, (np.sign(X[k]) == X.s).values, (X[k].notna() & (X[k] != 0)).values) for k in BIAS]
    say(); say(f'=== {name}: {len(X)} trades · all {Rv[P1].mean():+.3f} R (P1 {P1.sum()}) · {Rv[P2].mean():+.3f} R (P2 {P2.sum()}) · {Rv[L2].mean():+.3f} R (L2 {L2.sum()})')
    if SMOKE:
        for nm, k, u in reads: print(f'  {nm:<36} kept P1 {int((k & u & P1).sum()):>4} / rest {int((~k & u & P1).sum()):>4} · P2 {int((k & u & P2).sum()):>4} / {int((~k & u & P2).sum()):>4} · unknown {int((~u).sum())}')
        continue
    res = []
    for nm, k, u in reads:
        def cell(per):
            q = u & per; kk = k[q]; r = Rv[q]; return int(kk.sum()), int((~kk).sum()), (r[kk].mean() if kk.any() else np.nan), (r[~kk].mean() if (~kk).any() else np.nan), r, kk
        n1, m1, k1, r1, ra, ka = cell(P1); n2, m2, k2, r2, rb, kb = cell(P2); n3, m3, k3, r3, _, _ = cell(L2)
        res.append(dict(nm=nm, n1=n1, m1=m1, k1=k1, r1=r1, n2=n2, m2=m2, k2=k2, r2=r2, n3=n3, k3=k3, r3=r3, p1=pdrop(ra, ka), p2=pdrop(rb, kb)))
    run = 0.0
    for rank, j in enumerate(np.argsort([r['p1'] for r in res])): run = max(run, min(1.0, (len(res) - rank) * res[j]['p1'])); res[j]['holm'] = run
    say('read                                 | P1 kept n  R   rest n  R    p (Holm)   | P2 kept n  R   rest n  R    p     | L2 kept n  R  rest R | verdict')
    for r in res:
        d1, d2, d3 = r['k1'] - r['r1'], r['k2'] - r['r2'], r['k3'] - r['r3']; same = bool(np.isfinite([d1, d2, d3]).all() and (np.sign(d1) == np.sign(d2) == np.sign(d3)) and d1 != 0)
        ok = bool(min(r['n1'], r['m1'], r['n2'], r['m2']) >= 30 and same and r['holm'] <= 0.05 and r['p2'] <= 0.10); nread += 1
        if ok: ncand += 1; cands.append(f"{name} {r['nm']} ({'take only' if d1 > 0 else 'skip'})")
        say(f"{r['nm']:<36} | {r['n1']:>4} {r['k1']:+.3f} {r['m1']:>5} {r['r1']:+.3f}  {r['p1']:.3f} ({r['holm']:.2f}) | {r['n2']:>4} {r['k2']:+.3f} {r['m2']:>5} {r['r2']:+.3f}  {r['p2']:.3f} | "
            f"{r['n3']:>3} {r['k3']:+.3f} {r['r3']:+.3f} | {'CANDIDATE ' + ('take only' if d1 > 0 else 'skip') if ok else 'FAIL'}")
if SMOKE: raise SystemExit
say(); say('NQ\'s own day by regime (description; mean in ATR, t; regime on vs off; P1 2010-19 · P2 2020-26)'); D = DF[DF.atr.notna()]
def tt(x): x = x[np.isfinite(x)]; return f'{x.mean():+.3f} (t {x.mean() / x.std(ddof=1) * np.sqrt(len(x)):+.2f}, n {len(x)})' if len(x) > 2 else 'n/a'
for k in ('N1 real yield up, 20 sessions', 'N2 real yield up the day before', 'N3 net liquidity up, 4 weeks', 'N4 credit spread wider, 5 sessions', 'R3 10y yield up, 20 sessions', 'R5 dollar up, 20 sessions'):
    for lab, col in (('09:30 → 15:55', 'rth'), ('close → close', 'cc')):
        parts = []
        for per in ((D.index <= 20191231), (D.index >= 20200101)):
            on = per & (D[k] > 0).values; off = per & (D[k] <= 0).values; parts.append(f'on {tt(D[col].values[on])} · off {tt(D[col].values[off])}')
        say(f'  {k:<36} {lab}: P1 {parts[0]} | P2 {parts[1]}')
say(); say(f'VERDICT: {"PASS" if ncand else "FAIL"} — {ncand} of {nread} reads are candidates' + (': ' + '; '.join(cands) if cands else '; no daily macro regime (re-validated or new) separates the trades of the hold, the cascade, the flags or the weak-day long in both periods'))
open(OUT, 'w').write('\n'.join(L) + '\n')
