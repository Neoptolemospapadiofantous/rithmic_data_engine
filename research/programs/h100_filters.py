#!/usr/bin/env python3
"""h100_filters.py — research/preregistered/2026-11-03_h100_filters_earnings.md. Read-only.
Pasted hypotheses 91-99 as take/skip filters on the surviving legs' frozen walk-forward trades, the 2-month-window check (100),
and the free earnings-impulse proxy (NQ's own overnight move on big-tech 8-K 2.02 reaction sessions)."""
import csv, math, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; C = f'{ROOT}/data/edge_lab/cache'
ATR_NOW, COST = 307.0, 1.5
rng = np.random.default_rng(20261103)

def load_bars(sym):
    a = pd.read_csv(f'{C}/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4]).to_numpy(float)
    return a[:, 0].astype(np.int64), a[:, 1:]

# ---------------- NQ sessions ----------------
t, P = load_bars('NQ'); day = t // 86400; mod = (t % 86400) // 60
rth = (mod >= 570) & (mod < 960)
idx = collections.defaultdict(list)
for i in np.nonzero(rth)[0]: idx[int(day[i])].append(i)
pre = {}  # close of the 09:24 bar per day
m924 = np.nonzero(mod == 564)[0]
for i in m924: pre[int(day[i])] = P[i, 3]
S = []
for dd in sorted(idx):
    ii = np.array(idx[dd])
    if len(ii) < 350: continue
    ii = ii[np.argsort(mod[ii])]; mm = mod[ii]
    d = dt.date(1970, 1, 1) + dt.timedelta(days=int(dd)); ymd = int(d.strftime('%Y%m%d'))
    o = P[ii[0], 0]; hi = P[ii, 1].max(); lo = P[ii, 2].min(); c = P[ii[-1], 3]
    def rng_(a, b):
        s = (mm >= a) & (mm < b)
        return P[ii[s], 1].max() - P[ii[s], 2].min() if s.any() else np.nan
    r30, r60 = rng_(570, 600), rng_(570, 630)
    c5 = P[ii[mm % 5 == 4], 3]
    rv = np.std(np.diff(np.log(c5)), ddof=1) * math.sqrt(78 * 252) * 100 if len(c5) > 60 else np.nan
    def at_open(m):
        s = np.nonzero(mm == m)[0]; return P[ii[s[0]], 0] if len(s) else np.nan
    def at_close(m):
        s = np.nonzero(mm <= m)[0]; return P[ii[s[-1]], 3]
    S.append(dict(ymd=ymd, o=o, hi=hi, lo=lo, c=c, r30=r30, r60=r60, rv=rv, o1000=at_open(600), c1554=at_close(954),
                  pre=pre.get(int(dd), np.nan)))
D = pd.DataFrame(S)
D['rng'] = D.hi - D.lo
D['adr20'] = D.rng.shift(1).rolling(20).mean()
D['atr14'] = D.rng.shift(1).rolling(14).mean()
D['R30'] = D.r30 / D.adr20; D['R60'] = D.r60 / D.adr20
D['R30_med'] = D.R30.shift(1).rolling(252, min_periods=120).median()
D['R60_med'] = D.R60.shift(1).rolling(252, min_periods=120).median()
D['ph'] = D.hi.shift(1); D['pl'] = D.lo.shift(1); D['pc'] = D.c.shift(1); D['prv'] = D.rv.shift(1)
D['outside'] = (D.o > D.ph) | (D.o < D.pl)
D['gapup'] = D.o > D.pc
# VIX prior close
vx = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv')
vx['ymd'] = pd.to_datetime(vx.DATE, format='%m/%d/%Y').dt.strftime('%Y%m%d').astype(int)
vx = vx[['ymd', 'CLOSE']].sort_values('ymd')
pos = np.searchsorted(vx.ymd.to_numpy(), D.ymd.to_numpy(), side='left') - 1
D['vix'] = np.where(pos >= 0, vx.CLOSE.to_numpy()[np.clip(pos, 0, None)], np.nan)
D['rviv'] = D.prv / D.vix
D['rviv_q33'] = D.rviv.shift(1).rolling(252, min_periods=120).quantile(1 / 3)
D['rich'] = D.rviv < D.rviv_q33
# 10-year: last daily change known before the day (bp)
mac = pd.read_csv(f'{C}/macro.csv', header=None, usecols=[0, 1], names=['ymd', 'y10']).dropna().sort_values('ymd')
my, mv = mac.ymd.to_numpy(), mac.y10.to_numpy()
pos = np.searchsorted(my, D.ymd.to_numpy(), side='left') - 1
D['y10c'] = np.where(pos >= 1, (mv[np.clip(pos, 1, None)] - mv[np.clip(pos - 1, 0, None)]) * 100, np.nan)
# calendar
rel = collections.defaultdict(set)
for r in csv.reader(open(f'{C}/releases.csv')): rel[r[1]].add(int(r[0]))
fomc = {int(x.strip().replace('-', '')) for x in open(f'{C}/fomc.txt') if x.strip()}
earn = {int(r[0]) for r in csv.reader(open(f'{C}/events.csv')) if len(r) > 1 and r[1] == 'earn'}
D['tier1'] = D.ymd.isin(rel['cpi'] | rel['nfp'] | fomc); D['tier1p'] = D.tier1 | D.ymd.isin(rel['ppi'])
D['earn'] = D.ymd.isin(earn)
F = D.set_index('ymd')
print(f'sessions {len(D)} {D.ymd.iloc[0]} → {D.ymd.iloc[-1]}; full-sample median R30/ATR14 = {np.nanmedian(D.r30 / D.atr14):.4f} '
      f'(w for the edge_lab F91 specs); median R30/ADR20 {np.nanmedian(D.R30):.3f}, R60/ADR20 {np.nanmedian(D.R60):.3f}')

# ES minute closes for F97
te, Pe = load_bars('ES'); ce = Pe[:, 3]
def es_close_at_or_before(ep):
    k = np.searchsorted(te, ep, side='right') - 1
    return np.where(k >= 0, ce[np.clip(k, 0, None)], np.nan)

LEGS = ['so_cascade', 'gap_or_retest', 'hw_gap_or_retest_rr075_s1', 'pdm_gap', 'pdm_mom', 'weak_day_long']
MOM = set(LEGS) - {'weak_day_long'}
def load(sid):
    T = pd.read_csv(f'{A}/{sid}__full.wf_trades.csv')
    T = T[T.date.isin(F.index)].copy()
    T['pts'] = T.gross_pts * ATR_NOW / T.atr - COST; T['raw'] = T.net_pts
    T['year'] = T.date // 10000; T['emin'] = (T.entry_epoch % 86400) // 60
    e1 = es_close_at_or_before(T.entry_epoch.to_numpy() - 60); e0 = es_close_at_or_before(T.entry_epoch.to_numpy() - 360)
    T['es_ok'] = np.sign(e1 - e0) == T.dir
    for c in ('R30', 'R30_med', 'R60', 'R60_med', 'vix', 'rich', 'outside', 'gapup', 'y10c', 'tier1', 'tier1p', 'earn'):
        T[c] = F.loc[T.date, c].to_numpy()
    return T

def rand_skip_pct(T, keep, n=2000):
    """share of random same-count-per-year skips whose kept mean is below the filter's kept mean"""
    real = T.pts[keep].mean(); tot = np.zeros(n); cnt = 0
    for y, g in T.groupby('year'):
        k = int(keep[g.index].sum()); v = g.pts.to_numpy()
        if k == 0: continue
        r = rng.random((n, len(v))); sel = np.argsort(r, axis=1)[:, :k]
        tot += v[sel].sum(axis=1); cnt += k
    return (tot / cnt < real).mean()

def era(T, lo, hi): return (T.date >= lo * 10000) & (T.date <= hi * 10000 + 1231)
def judge(T, keep, label, out, applicable=None):
    if applicable is None: applicable = pd.Series(True, index=T.index)
    Tf = T[era(T, 2011, 2024) & applicable]; kf = keep[Tf.index]
    if kf.sum() < 20 or (~kf).sum() < 20:
        out.append(f'  {label:34} n/a (kept {int(kf.sum())}, skipped {int((~kf).sum())})'); return
    base, k, s = Tf.pts.mean(), Tf.pts[kf].mean(), Tf.pts[~kf].mean()
    pr = rand_skip_pct(Tf, kf)
    d = {}
    for nm, lo, hi in (('e1', 2011, 2018), ('e2', 2019, 2024), ('ho', 2025, 2026)):
        Te = T[era(T, lo, hi) & applicable]; ke = keep[Te.index]
        d[nm] = (Te.pts[ke].mean() - Te.pts[~ke].mean()) if ke.sum() and (~ke).sum() else np.nan
        d[nm + 'n'] = int(ke.sum())
    rawk, raws = Tf.raw[kf].mean(), Tf.raw[~kf].mean()
    share = kf.mean()
    ok = [k > base > s, pr >= 0.99, d['e1'] > 0 and d['e2'] > 0, d['ho'] > 0, share >= 0.30, k > 0]
    verdict = 'PASS' if all(ok) else ('candidate' if ok[0] and pr >= 0.95 and ok[2] and ok[3] else 'fail')
    out.append(f'  {label:34} kept {int(kf.sum()):4d} ({100*share:3.0f}%) {k:+7.2f} | base {base:+7.2f} | compl {int((~kf).sum()):4d} {s:+7.2f}'
               f' | rand-skip {100*pr:5.1f}% | k−c 11-18 {d["e1"]:+7.2f} 19-24 {d["e2"]:+7.2f} hold {d["ho"]:+7.2f} (kept {d["hon"]})'
               f' | raw@1.0 {rawk:+6.2f}/{raws:+6.2f} | {verdict}')
    RES.append((label.split()[0], T.attrs['sid'], k - s, verdict))

RES = []
out = ['metric: pts/trade at today size (gross × 307 / ATR) − 1.5 pt; kept vs complement; 2011-24 unless marked; raw@1.0 = edge_lab net kept/compl']
for sid in LEGS:
    T = load(sid); T.attrs['sid'] = sid
    out.append(f'\n=== {sid}: {len(T)} trades (2011-24 {int(era(T, 2011, 2024).sum())}, 2025-26 {int(era(T, 2025, 2026).sum())}); '
               f'base 2011-24 {T.pts[era(T, 2011, 2024)].mean():+.2f}, 2025-26 {T.pts[era(T, 2025, 2026)].mean():+.2f}')
    mom = sid in MOM
    if mom:
        app = (T.emin >= 600) & T.R30_med.notna()
        judge(T, (T.R30 > T.R30_med).fillna(False), 'F91 wide 30-min opening (≥10:00)', out, app)
        app = (T.emin >= 630) & T.R60_med.notna()
        judge(T, (T.R60 > T.R60_med).fillna(False), 'F91b wide first hour (≥10:30)', out, app)
    # F92 description
    b = pd.cut(T.vix, [0, 15, 20, 30, 999], right=False, labels=['<15', '15-20', '20-30', '≥30'])
    rows = []
    for lab in ['<15', '15-20', '20-30', '≥30']:
        cells = []
        for lo, hi in ((2011, 2018), (2019, 2024), (2025, 2026)):
            x = T.pts[(b == lab) & era(T, lo, hi)]
            cells.append(f'{x.mean():+6.1f} ({len(x):3d})' if len(x) else '    — (  0)')
        neg = all(float(c.split()[0]) < 0 for c in cells[:2] if c.strip()[0] != '—') and not any(c.strip()[0] == '—' for c in cells[:2])
        rows.append(f'{lab}: ' + ' / '.join(cells) + (' SKIP-RULE' if neg else ''))
    out.append('  F92 VIX bucket 11-18 / 19-24 / 25-26:  ' + ' | '.join(rows))
    rich = T.rich.astype('boolean').fillna(False).astype(bool)
    judge(T, (~rich) if mom else rich, f'F93 rv/iv {"not rich" if mom else "rich (MR)"}', out)
    judge(T, T.outside.astype(bool), 'F94 open outside prior range', out)
    g4 = []
    for gu in (True, False):
        for ou in (True, False):
            x = T.pts[era(T, 2011, 2024) & (T.gapup == gu) & (T.outside == ou)]
            g4.append(f'{"up" if gu else "dn"}-{"out" if ou else "in"} {x.mean():+6.1f} ({len(x)})')
    out.append('  F94 4-way 2011-24: ' + ' | '.join(g4))
    judge(T, T.es_ok.astype(bool), 'F97 ES confirms in 5 min', out)
    judge(T, ~(T.y10c.abs() >= 7), 'F98d skip |y10c| ≥ 7 bp', out)
    judge(T, ~T.tier1.astype(bool), 'F99 skip CPI/NFP/FOMC', out)
    judge(T, ~T.tier1p.astype(bool), 'F99b skip CPI/NFP/FOMC/PPI', out)

# ---------------- F100: 2-month OOS windows ----------------
out.append('\n=== F100 share of 2-month OOS blocks net > 0 (edge_lab raw net, blocks with trades) | 1-month share from the readiness json')
import json
for sid in LEGS:
    T = pd.read_csv(f'{A}/{sid}__full.wf_trades.csv'); T['blk'] = (T.date // 10000) * 10 + ((T.date // 100) % 100 - 1) // 2
    g = T.groupby('blk').net_pts.sum(); y = g.index // 10
    a, b2 = g[(y >= 2011) & (y <= 2024)], g[y >= 2019]
    j = json.load(open(f'{A}/{sid}__full.json'))['oos']
    out.append(f'  {sid:28} 2011-24 {100*(a > 0).mean():5.1f}% of {len(a)} | 2019-26 {100*(b2 > 0).mean():5.1f}% of {len(b2)} | '
               f'trades/blk {len(T)/len(g):4.1f} | monthly {100*j["months_positive_pct"]:.1f}% (2019+ {100*j.get("months_positive_pct_2019", 0):.1f}%)'
               f' → 70 % rule {"KEEP" if (a > 0).mean() >= 0.70 else "DROP"}')

# ---------------- earnings proxy ----------------
out.append('\n=== Earnings proxy: NQ overnight move (prior 15:59 close → 09:24 close) on big-tech 8-K 2.02 reaction sessions vs other days')
E = D[D.pre.notna() & D.pc.notna() & D.atr14.notna() & (D.ymd >= 20110101)].copy()
E['on'] = E.pre - E.pc; E['sg'] = np.sign(E.on); E['k'] = ATR_NOW / E.atr14; E['year'] = E.ymd // 10000
E['e1'] = E.sg * (E.c1554 - E.o) * E.k - COST; E['e2'] = E.sg * (E.o1000 - E.o) * E.k - COST
E['big'] = E.on.abs() >= 0.25 * E.atr14
out.append(f'  sessions {len(E)}, earn {int(E.earn.sum())}; |ON|/ATR median earn {np.median((E.on.abs()/E.atr14)[E.earn]):.3f} vs other '
           f'{np.median((E.on.abs()/E.atr14)[~E.earn]):.3f}')
def perm(x, lab, yr, n=5000):
    real = x[lab].mean() - x[~lab].mean(); c = 0
    lab = lab.to_numpy(); xv = x.to_numpy(); yv = yr.to_numpy(); groups = [np.nonzero(yv == y)[0] for y in np.unique(yv)]
    for _ in range(n):
        p = lab.copy()
        for gi in groups: p[gi] = rng.permutation(p[gi])
        c += (xv[p].mean() - xv[~p].mean()) >= real
    return real, c / n
for col, nm in (('e1', 'E1 09:30→15:55 with ON'), ('e2', 'E2 09:30→10:00 with ON')):
    for big in (False, True):
        sub = E[E.big] if big else E
        fit = sub[sub.ymd <= 20241231]; ho = sub[sub.ymd >= 20250101]
        r, p = perm(fit[col], fit.earn.astype(bool), fit.year)
        he, hn = ho[col][ho.earn].mean(), ho[col][~ho.earn].mean()
        hit = lambda s: 100 * ((s + COST) > 0).mean()
        ok = r > 0 and p <= 0.05 and he - hn > 0 and fit[col][fit.earn].mean() > 0
        out.append(f'  {nm}{" |ON|≥0.25ATR" if big else "":14} earn {int(fit.earn.sum()):3d} {fit[col][fit.earn].mean():+7.2f} (hit {hit(fit[col][fit.earn]):4.1f}%)'
                   f' vs other {int((~fit.earn).sum()):4d} {fit[col][~fit.earn].mean():+7.2f} (hit {hit(fit[col][~fit.earn]):4.1f}%) | diff {r:+6.2f} p {p:.3f}'
                   f' | 2025-26 earn {int(ho.earn.sum())} {he:+7.2f} vs {hn:+7.2f} | {"PASS" if ok else "fail"}')
txt = '\n'.join(out); print(txt)
open(f'{ROOT}/research/programs/out/h100_filters.txt', 'w').write(txt + '\n')
