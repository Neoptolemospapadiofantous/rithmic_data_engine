#!/usr/bin/env python3
"""flags_wide_day_score.py — research/preregistered/2026-11-28_flags_wide_day_score.md. Read-only research. → out/flags_wide_day_score.txt
One wide-day score (yesterday's RV, 5-day RV, VIX9D, −dealer gamma; rolling percentiles, nothing fitted) as a kept-vs-rest read on the flags."""
import os, glob, io, subprocess, calendar, datetime as dtm, numpy as np, pandas as pd
from scipy.special import ndtr
ROOT = '/home/theone/Desktop/rithmic_engine'; PO = f'{ROOT}/research/programs/out'; OUT = f'{PO}/flags_wide_day_score.txt'
DB = '/media/theone/381C48C51C48803C/databento_20261110'; C = f'{DB}/edge_lab_filled'; L = []
def say(s=''): L.append(s); print(s, flush=True)
def ymd(dt): return (dt.dt.year * 10000 + dt.dt.month * 100 + dt.dt.day).astype(int)
B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = ymd(t); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m <= 959) & (t.dt.weekday < 5)]
B['lr'] = np.log(B.c / B.c.shift(1)); B.loc[B.d != B.d.shift(1), 'lr'] = np.nan
g = B.groupby('d'); DF = pd.DataFrame({'n': g.size(), 'o': g.o.first(), 'hi': g.h.max(), 'lo': g.l.min(), 'c': g.c.last(), 'rv': g.lr.apply(lambda x: np.sqrt(np.nansum(x ** 2)))}); DF = DF[DF.n >= 350]
DF['pc'] = DF.c.shift(1); DF['dt'] = pd.to_datetime(DF.index.astype(str), format='%Y%m%d')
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

def pct(s, mn=120):   # percentile of today's value among the prior 250 values (mid-rank for ties)
    v = s.values; out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if not np.isfinite(v[i]): continue
        w = v[max(0, i - 250):i]; w = w[np.isfinite(w)]
        if len(w) < mn: continue
        out[i] = ((w < v[i]).sum() + 0.5 * (w == v[i]).sum()) / len(w)
    return pd.Series(out, index=s.index)
vx = pd.read_csv(f'{ROOT}/data/regime/VIX9D_History.csv'); V9 = pd.Series(vx.CLOSE.values, index=pd.to_datetime(vx.DATE, format='%m/%d/%Y')).astype(float).sort_index()
p9 = V9.index.searchsorted(DF.dt.values, side='left') - 1          # last close strictly before D
ok9 = p9 >= 0; age = np.where(ok9, (DF.dt.values - V9.index.values[np.clip(p9, 0, None)]) / np.timedelta64(1, 'D'), np.inf)
DF['v9'] = np.where(ok9 & (age <= 5), V9.values[np.clip(p9, 0, None)], np.nan)
DF['a'] = DF.rv.shift(1); DF['b'] = DF.rv.shift(1).rolling(5).mean(); DF['c9'] = DF.v9; DF['dg'] = -DF.net
INP = {'a yesterday RV': 'a', 'b 5-day RV': 'b', 'c VIX9D': 'c9', 'd short gamma (-NET)': 'dg'}
P = pd.DataFrame({k: pct(DF[c]) for k, c in INP.items()}, index=DF.index)
DF['score'] = np.where(P.notna().sum(1) >= 3, P.mean(1), np.nan)
def top3(s):   # today's value in the top third of its own prior 250 values
    q = s.rolling(250, min_periods=120).quantile(2 / 3).shift(1); return np.where(s.notna() & q.notna(), (s > q).astype(float), np.nan)
def low3(s):
    q = s.rolling(250, min_periods=120).quantile(1 / 3).shift(1); return np.where(s.notna() & q.notna(), (s <= q).astype(float), np.nan)
DF['kept'] = top3(DF.score); DF['lowt'] = low3(DF.score)
for k in INP: DF['k_' + k] = top3(P[k])
say(__doc__.strip().splitlines()[0])
say('inputs known per year (share of sessions): ' + ' '.join(f"{y}:{x.score.notna().mean():.0%}" for y, x in DF.groupby(DF.index // 10000)))
Fl = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; Fl.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
T = pd.DataFrame({'d': Fl.date.astype(int), 'R': (Fl.pts - 0.25) / (Fl.entry - Fl.stop).abs()}); T = T[np.isfinite(T.R)]
X = T[T.d.isin(DF.index)].reset_index(drop=True).join(DF, on='d'); Rv = X.R.values
PER = {'2010-19': (X.d <= 20191231).values, '2020-26': (X.d >= 20200101).values, 'last 2 yrs': (X.d >= 20241106).values}
rng = np.random.default_rng(20261128)
def pdrop(R, k):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
def read(col, label, verdict=False):
    u = X[col].notna().values; k = (X[col] == 1).values; out = []; diffs = []; ps = []; ns = []
    for nm, per in PER.items():
        q = u & per; r = Rv[q]; kk = k[q]; diffs.append(r[kk].mean() - r[~kk].mean()); ns.append((int(kk.sum()), int((~kk).sum())))
        p = pdrop(r, kk) if nm != 'last 2 yrs' else np.nan; ps.append(p)
        out.append(f"{nm} kept {kk.sum():>4} {r[kk].mean():+.3f} / rest {(~kk).sum():>4} {r[~kk].mean():+.3f}" + (f" p {p:.3f}" if p == p else ''))
    say(f'  {label:<26} ' + ' | '.join(out))
    if verdict:
        ok = min(ns[0] + ns[1]) >= 30 and all(d > 0 for d in diffs) and ps[0] <= 0.05 and ps[1] <= 0.10
        return ok, diffs, ps
say(f'\nflags: {len(X)} trades · all ' + ' · '.join(f'{nm} {Rv[per].mean():+.3f} R (n {per.sum()})' for nm, per in PER.items()))
say('\n== PRIMARY: score in its top third vs the rest')
ok, diffs, ps = read('kept', 'combined score', verdict=True)
say('\n== each input alone, top third vs rest (no verdict)')
for k in INP: read('k_' + k, k)
say('\n== terciles of the score (no verdict): trades, R, win %')
u = X.kept.notna() & X.lowt.notna()
X['ter'] = np.where(~u, 'unknown', np.where(X.kept == 1, 'high', np.where(X.lowt == 1, 'low', 'middle')))
for nm, per in PER.items():
    say(f'  {nm}: ' + ' | '.join(f"{t_} n {int(((X.ter == t_).values & per).sum())} {Rv[(X.ter == t_).values & per].mean():+.3f} R win {(Rv[(X.ter == t_).values & per] > 0).mean():.0%}" for t_ in ('low', 'middle', 'high')))
say('\n== skip the bottom third (no verdict): R a year and worst drawdown in R, all flags vs skip-low')
for nm, per in PER.items():
    yrs = max(1e-9, (X.d[per].max() - X.d[per].min()) / 10000)
    for lbl, m in (('all flags', per), ('skip low third', per & (X.ter != 'low').values)):
        r = Rv[m]; cum = np.cumsum(r); dd = (np.maximum.accumulate(cum) - cum).max() if len(r) else 0
        say(f'  {nm:<10} {lbl:<15} {len(r):>5} trades · {r.sum() / yrs:+6.1f} R a year · worst drawdown {dd:5.1f} R')
say()
say(f"VERDICT: {'PASS' if ok else 'FAIL'} — combined wide-day score, top third vs rest: kept − rest {diffs[0]:+.3f} / {diffs[1]:+.3f} / {diffs[2]:+.3f} R (2010-19 / 2020-26 / last 2 yrs), p {ps[0]:.3f} / {ps[1]:.3f}")
open(OUT, 'w').write('\n'.join(L) + '\n')
