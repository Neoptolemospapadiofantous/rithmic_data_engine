#!/usr/bin/env python3
"""dealer_gamma_trades.py — research/preregistered/2026-11-28_dealer_gamma_trades.md. Read-only research. → out/dealer_gamma_trades.txt
Dealer gamma (NQ.OPT quarterly options, known at 09:00 ET) as kept-vs-rest reads on the 10:00 hold, the cascade, the flags and the weak-day long. SMOKE=1: counts only."""
import os, glob, io, subprocess, calendar, datetime as dtm, numpy as np, pandas as pd
from scipy.special import ndtr
ROOT = '/home/theone/Desktop/rithmic_engine'; PO = f'{ROOT}/research/programs/out'; OUT = f'{PO}/dealer_gamma_trades.txt'
DB = '/media/theone/381C48C51C48803C/databento_20261110'; C = f'{DB}/edge_lab_filled'
SMOKE = os.environ.get('SMOKE') == '1'; L = []
def say(s=''): L.append(s); print(s, flush=True)
def ymd(dt): return (dt.dt.year * 10000 + dt.dt.month * 100 + dt.dt.day).astype(int)
# ---------- NQ days ----------
B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = ymd(t); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m <= 959) & (t.dt.weekday < 5)]
g = B.groupby('d'); DF = pd.DataFrame({'n': g.size(), 'o': g.o.first(), 'hi': g.h.max(), 'lo': g.l.min(), 'c': g.c.last()}); DF = DF[DF.n >= 350]
DF['atr'] = (DF.hi - DF.lo).rolling(14).mean().shift(1); DF['pc'] = DF.c.shift(1); DF['rng'] = (DF.hi - DF.lo) / DF.atr; DF['absrth'] = (DF.c - DF.o).abs() / DF.atr
DF['dt'] = pd.to_datetime(DF.index.astype(str), format='%Y%m%d')
# ---------- option table ----------
def third_friday(y, m):
    c = calendar.monthcalendar(y, m); f = [w[4] for w in c if w[4]]; return dtm.date(y, m, f[2])
def front_code(day):
    y, m = day.year, day.month
    while True:
        if m in (3, 6, 9, 12) and third_friday(y, m) >= day: return 'NQ' + {3: 'H', 6: 'M', 9: 'U', 12: 'Z'}[m] + str(y % 10)
        m += 1
        if m > 12: m = 1; y += 1
def b76(F, K, T, s, call):
    v = s * np.sqrt(T); d1 = np.log(F / K) / v + v / 2; d2 = d1 - v
    return np.where(call, F * ndtr(d1) - K * ndtr(d2), K * ndtr(-d2) - F * ndtr(-d1))
def implied(F, K, T, price, call):
    lo = np.full(len(K), 0.01); hi = np.full(len(K), 3.0)
    ok = (price >= np.where(call, np.maximum(F - K, 0), np.maximum(K - F, 0)) + 0.25) & (b76(F, K, T, lo, call) <= price) & (b76(F, K, T, hi, call) >= price)
    for _ in range(50):
        mid = (lo + hi) / 2; up = b76(F, K, T, mid, call) < price; lo = np.where(up, mid, lo); hi = np.where(up, hi, mid)
    return np.where(ok, (lo + hi) / 2, np.nan)
rows = []
for f in sorted(glob.glob(f'{DB}/opt_daily/*.csv.zst')):
    raw = subprocess.run(['zstd', '-dc', f], capture_output=True, check=True).stdout
    x = pd.read_csv(io.BytesIO(raw), dtype={'und': str}); x = x[(x.oi > 0) & (x.settle > 0) & (x.strike > 0)]
    rows.append(x[['K', 'cls', 'strike', 'exp', 'und', 'oi', 'settle']])
O = pd.concat(rows, ignore_index=True); O['Kd'] = pd.to_datetime(O.K); O['exp'] = pd.to_datetime(O.exp.str.slice(0, 19))
O = O.sort_values('Kd').drop_duplicates(['K', 'cls', 'strike', 'exp', 'und'], keep='last')
recs = {}
for Kd, x in O.groupby('Kd'):
    d = int(Kd.strftime('%Y%m%d'))
    if d not in DF.index: continue
    F = DF.at[d, 'pc']
    if not (F > 0): continue
    x = x[(x.und == front_code(Kd.date())) & (x.exp > Kd + pd.Timedelta(hours=9.5))]
    if len(x) < 20: continue
    call = (x.cls.values == 'C'); K_ = x.strike.values.astype(float); oi = x.oi.values.astype(float)
    T = np.maximum((x.exp - (Kd + pd.Timedelta(hours=9))).dt.total_seconds().values / 86400, 0.5) / 365
    iv = implied(F, K_, T, x.settle.values.astype(float), call); gd = ~np.isnan(iv)
    if gd.sum() < 20: continue
    v = iv[gd] * np.sqrt(T[gd]); d1 = np.log(F / K_[gd]) / v + v / 2; gam = np.exp(-d1 ** 2 / 2) / np.sqrt(2 * np.pi) / (F * v) * oi[gd]
    cg, pg = gam[call[gd]].sum(), gam[~call[gd]].sum()
    if cg + pg <= 0: continue
    near = ((x.exp <= Kd + pd.Timedelta(days=35)).values)[gd]; n35 = int(near.sum()); net35 = np.nan
    if n35 >= 20:
        c35, p35 = gam[call[gd] & near].sum(), gam[(~call[gd]) & near].sum(); net35 = (c35 - p35) / (c35 + p35) if c35 + p35 > 0 else np.nan
    recs[Kd] = dict(net=(cg - pg) / (cg + pg), size=(cg + pg) * F * F, nopt=int(gd.sum()), net35=net35)
G = pd.DataFrame.from_dict(recs, orient='index').sort_index()
pos = G.index.searchsorted(DF.dt.values, side='right') - 1; okp = pos >= 0; pc_ = np.clip(pos, 0, len(G) - 1)
stale = np.where(okp, (DF.dt.values - G.index.values[pc_]) / np.timedelta64(1, 'D'), np.inf); use = okp & (stale <= 5)
for col in ('net', 'size', 'nopt'): DF[col] = np.where(use, G[col].values[pc_], np.nan)
DF['net35'] = np.where(okp & (stale == 0), G['net35'].values[pc_], np.nan)
q33 = DF.net.rolling(250, min_periods=120).quantile(1 / 3).shift(1); med = DF['size'].rolling(250, min_periods=120).median().shift(1)
q33b = DF.net35.rolling(250, min_periods=60).quantile(1 / 3).shift(1)
RAW = {'G1 short gamma (NET in low third)': q33 - DF.net, 'G2 gamma falling, 5 sessions': -(DF.net - DF.net.shift(5)), 'G3 small gamma (below median)': med - DF['size']}
for k, v in RAW.items(): DF[k] = v                          # ≥ 0 (G1) / > 0 = the regime is on; NaN = unknown
DF['G1n 35-day set only'] = q33b - DF.net35
say(__doc__.strip().splitlines()[0]); say(f'option table: {len(G)} sessions with NET, {G.index[0].date()} → {G.index[-1].date()}')
say('coverage per year: sessions | with NET | median options in the set | median NET | with the 35-day set')
for y, x in DF.groupby(DF.index // 10000): say(f'  {y}: {len(x):>3} | {x.net.notna().mean():>4.0%} | {x.nopt.median():>5.0f} | {x.net.median():+.2f} | {x.net35.notna().mean():>4.0%}')
# ---------- trade lists ----------
def wf(path):
    T = pd.read_csv(path); T = T[T.stop_pts > 0]; return pd.DataFrame({'d': T.date.astype(int), 's': T.dir.astype(int), 'R': (T.gross_pts - 0.25) / T.stop_pts})
Fl = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; Fl.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
_w = pd.read_csv(f'{C}/out_filled/reports/weak_day_long__full.wf_trades.csv'); _w = _w[_w.atr > 0]
LISTS = {'HOLD': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'CASC': wf(f'{C}/out_filled/reports/so_cascade__full.wf_trades.csv'),
         'FLAGS': pd.DataFrame({'d': Fl.date.astype(int), 's': np.where(Fl.side == 'LONG', 1, -1), 'R': (Fl.pts - 0.25) / (Fl.entry - Fl.stop).abs()}),
         'WEAK': pd.DataFrame({'d': _w.date.astype(int), 's': _w.dir.astype(int), 'R': (_w.gross_pts - 0.25) / _w.atr})}
rng = np.random.default_rng(20261128)
def pdrop(R, k):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
ncand = 0; nread = 0; cands = []; extra = []
for name, T in LISTS.items():
    X = T[T.d.isin(DF.index)].reset_index(drop=True).join(DF, on='d'); Rv = X.R.values
    P1 = (X.d <= 20191231).values; P2 = (X.d >= 20200101).values; L2 = (X.d >= 20241106).values
    reads = [(k, (X[k] >= 0).values if k.startswith('G1') else (X[k] > 0).values, X[k].notna().values) for k in RAW]
    say(); say(f'=== {name}: {len(X)} trades · all {Rv[P1].mean():+.3f} R (P1 {P1.sum()}) · {Rv[P2].mean():+.3f} R (P2 {P2.sum()}) · {Rv[L2].mean():+.3f} R (L2 {L2.sum()})')
    if SMOKE:
        for nm, k, u in reads: print(f'  {nm:<36} kept P1 {int((k & u & P1).sum()):>4} / rest {int((~k & u & P1).sum()):>4} · P2 {int((k & u & P2).sum()):>4} / {int((~k & u & P2).sum()):>4} · unknown {int((~u).sum())}')
        continue
    def cell(k, u, per):
        q = u & per; kk = k[q]; r = Rv[q]; return int(kk.sum()), int((~kk).sum()), (r[kk].mean() if kk.any() else np.nan), (r[~kk].mean() if (~kk).any() else np.nan), r, kk
    res = []
    for nm, k, u in reads:
        n1, m1, k1, r1, ra, ka = cell(k, u, P1); n2, m2, k2, r2, rb, kb = cell(k, u, P2); n3, m3, k3, r3, _, _ = cell(k, u, L2)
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
    k = (X['G1n 35-day set only'] >= 0).values; u = X['G1n 35-day set only'].notna().values
    a = cell(k, u, P1); b = cell(k, u, P2)
    extra.append(f'  {name:<5} P1 kept {a[0]:>4} {a[2]:+.3f} / rest {a[1]:>4} {a[3]:+.3f} | P2 kept {b[0]:>4} {b[2]:+.3f} / rest {b[1]:>4} {b[3]:+.3f}')
if SMOKE: raise SystemExit
say(); say('G1 on the 35-day set only (near-dated options; sessions where that set exists) — no verdict'); [say(e) for e in extra]
say(); say('NQ\'s own day by regime (description; mean ÷ ATR, n; on vs off; P1 2010-19 · P2 2020-26)'); D = DF[DF.atr.notna()]
def mm(x): x = x[np.isfinite(x)]; return f'{x.mean():.3f} (n {len(x)})' if len(x) else 'n/a'
for k in ('G1 short gamma (NET in low third)', 'G3 small gamma (below median)'):
    for lab, col in (('RTH range', 'rng'), ('|09:30 → 15:55|', 'absrth')):
        parts = []
        for per in ((D.index <= 20191231), (D.index >= 20200101)):
            on = per & ((D[k] >= 0) if k.startswith('G1') else (D[k] > 0)).values; off = per & ((D[k] < 0) if k.startswith('G1') else (D[k] <= 0)).values
            parts.append(f'on {mm(D[col].values[on])} · off {mm(D[col].values[off])}')
        say(f'  {k:<36} {lab}: P1 {parts[0]} | P2 {parts[1]}')
say(); say(f'VERDICT: {"PASS" if ncand else "FAIL"} — {ncand} of {nread} reads are candidates' + (': ' + '; '.join(cands) if cands else '; dealer gamma from the quarterly NQ options does not separate the trades of the hold, the cascade, the flags or the weak-day long in both periods'))
open(OUT, 'w').write('\n'.join(L) + '\n')
