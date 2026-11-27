#!/usr/bin/env python3
"""quant_r3_daily.py — research/preregistered/2026-11-10_quant_models_round3.md T1 (weak-day long filters), T3 (vol sizing for prop
survival), T6 (daily strategy selection by regime). Read-only. Output out/quant_r3_daily.txt."""
import math, sys, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from hmmlearn.hmm import GaussianHMM
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; PV = 20
sys.path.insert(0, f'{ROOT}/research/programs'); from bias_features import load
src = open(f'{ROOT}/research/programs/quant_tier_legs.py').read().split('# ---------- model scores')[0]
ns = {'__doc__': ''}; exec(compile(src, 'legs', 'exec'), ns)
legs, dates, c, o, h, l, ratio = ns['legs'], ns['dates'], ns['c'], ns['o'], ns['h'], ns['l'], ns['ratio']
yr = dates // 10000; idx = pd.Index(dates)
# ---- W weak-day long ----
V = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); V['date'] = pd.to_datetime(V.DATE).dt.strftime('%Y%m%d').astype(int); vix = V.set_index('date').CLOSE.sort_index()
hi, lo, cl = h.max(1), l.min(1), c[:, -1]
W = []
for i in range(1, len(dates)):
    if not (0 < (pd.Timestamp(str(dates[i])) - pd.Timestamp(str(dates[i - 1]))).days <= 5): continue
    ibs = (cl[i - 1] - lo[i - 1]) / max(hi[i - 1] - lo[i - 1], 1e-9); j = vix.index.searchsorted(dates[i]) - 1
    if ibs <= 0.3 and j >= 0 and vix.iloc[j] >= 20: W.append((dates[i], 0, 1, c[i, 384] - o[i, 0] - 0.25))
legs['W weak-day'] = pd.DataFrame(W, columns=['date', 'off', 'dir', 'pts'])
# ---- regimes known at the open ----
ret = pd.Series(np.r_[np.nan, np.log(cl[1:] / cl[:-1])], index=idx)
vt = pd.Series(np.nan, index=idx)                     # vol tercile 0/1/2, quantiles from earlier years
allr = ratio.dropna()
for Y in np.unique(yr):
    prior = allr[allr.index // 10000 < Y]
    if len(prior) < 250: continue
    q = np.quantile(prior, [1/3, 2/3]); m = yr == Y; r = ratio.reindex(idx).values[m]
    vt[m] = np.where(np.isnan(r), np.nan, np.digitize(r, q))
hmm_st = pd.Series(np.nan, index=idx)
def filt(mdl, x):
    A = mdl.transmat_; mu = mdl.means_[:, 0]; sd = np.sqrt(mdl.covars_[:, 0, 0]); p = mdl.startprob_.copy(); out = []
    for t, xv in enumerate(x):
        lik = np.exp(-0.5 * ((xv - mu) / sd) ** 2) / sd; p = (p @ A if t else p) * lik; p /= p.sum(); out.append(p.copy())
    return np.array(out)
rr = ret.fillna(0).values * 100
for Y in range(2012, 2027):
    trm = (yr < Y) & ~np.isnan(ret.values)
    mdl = GaussianHMM(2, covariance_type='full', n_iter=100, random_state=0).fit(rr[trm].reshape(-1, 1))
    hv = int(np.argmax(mdl.covars_[:, 0, 0])); pf = filt(mdl, rr)
    st = (pf[:, hv] > 0.5).astype(float)               # 1 = high-vol state, as of the close of day t
    m = yr == Y; hmm_st[m] = np.r_[np.nan, st[:-1]][m]  # known at the next open
sgn = np.sign(ret.values); mk = pd.Series(np.r_[np.nan, np.nan, (sgn[1:-1] > 0) * 2 + (sgn[:-2] > 0)], index=idx)  # last two closes' signs
VOL = pd.read_csv(f'{OUT}/quant_tier_vol.csv').set_index('date'); har = VOL['f_HAR_linreg'].shift(1).reindex(idx)
ht = pd.Series(np.nan, index=idx)
for Y in range(2016, 2027):
    prior = har[(idx // 10000 < Y)].dropna()
    if len(prior) > 200: q = np.quantile(prior, [1/3, 2/3]); m = yr == Y; ht[m] = np.where(har[m].isna(), np.nan, np.digitize(har[m], q))
REG = {'vol tercile': vt, 'HMM state': hmm_st, 'Markov 2-day': mk, 'HAR tercile': ht}
L = [__doc__.strip().splitlines()[0], '']
# ================= T1 =================
Wt = legs['W weak-day'].copy(); Wt['yr'] = Wt.date // 10000; Wt['usd'] = Wt.pts * PV
L += [f'=== T1 weak-day long: {len(Wt)} trades, ${Wt.usd.mean():.0f}/trade (1 NQ, $5) ===']
P3 = ((2010, 2014), (2015, 2019), (2020, 2026))
L.append('  raw $/trade by state (n):')
for nm, R in REG.items():
    Wt['s'] = Wt.date.map(R)
    for a, b in P3:
        g = Wt[(Wt.yr >= a) & (Wt.yr <= b)]
        L.append(f'    {nm:13s} {a}-{b % 100:02d}: ' + '  '.join(f'{int(s)}: {g.usd[g.s == s].mean():6.0f} ({(g.s == s).sum():3d})' for s in sorted(Wt.s.dropna().unique())))
L.append('  walk-forward filter (keep a state only if W\'s mean there over EARLIER years > 0), PASS = kept > all every period and removed ≤ 0 in ≥ 2 periods:')
for nm, R in REG.items():
    Wt['s'] = Wt.date.map(R); keep = np.ones(len(Wt), bool); known = np.zeros(len(Wt), bool)
    for i, r in enumerate(Wt.itertuples()):
        if np.isnan(r.s): continue
        past = Wt[(Wt.yr < r.yr) & (Wt.s == r.s)]
        if len(past) >= 10: keep[i] = past.usd.mean() > 0; known[i] = True
    out = []; okk = True; rem_neg = 0
    for a, b in P3:
        m = ((Wt.yr >= a) & (Wt.yr <= b)).values & known
        if m.sum() == 0: out.append(f'{a}-{b % 100:02d} n/a'); continue
        al, kp, rm = Wt.usd[m].mean(), Wt.usd[m & keep].mean(), Wt.usd[m & ~keep].mean()
        okk &= (kp > al) if (m & ~keep).any() else False; rem_neg += (rm <= 0) if (m & ~keep).any() else 0
        out.append(f'{a}-{b % 100:02d} all {al:5.0f} kept {kp:5.0f} ({(m & keep).sum()}) removed {rm:6.0f} ({(m & ~keep).sum()})')
    L.append(f'    {nm:13s} ' + ' | '.join(out) + f'  {"PASS" if okk and rem_neg >= 2 else "fail"}')
# ---- daily leg series ($, 1 NQ) ----
D = pd.DataFrame(index=idx)
for nm, T in legs.items(): D[nm] = (T.groupby('date').pts.sum() * PV).reindex(idx).fillna(0)
# ================= T3 =================
gross = lambda nm: (legs[nm].groupby('date').pts.sum() + 0.25 * legs[nm].groupby('date').size()).reindex(idx).fillna(0)
ntr = lambda nm: legs[nm].groupby('date').size().reindex(idx).fillna(0)
abk = D['A flags'] + 2 * (2 * gross('W weak-day') - 5 * ntr('W weak-day')) + (2 * gross('K cascade') - 5 * ntr('K cascade'))
w = np.clip(1 / np.sqrt(ratio.reindex(idx)), 0.5, 1.5).fillna(1.0)
def evals(daily, a, b):
    x = daily.values; ds = np.where((yr >= a) & (yr <= b))[0]; res = []
    for s in ds[::5]:
        eq = hwm = 0.0; out = 'time'; n = 0
        for t in range(s, min(s + 60, len(x))):
            eq += max(x[t], -1000); hwm = max(hwm, eq); n += 1
            if eq >= 3000: out = 'pass'; break
            if eq <= hwm - 2000: out = 'blow'; break
        res.append((out, n))
    r = pd.DataFrame(res, columns=['o', 'n']); return (r.o == 'pass').mean(), (r.o == 'blow').mean(), r.n[r.o == 'pass'].median(), len(r)
L += ['', '=== T3 vol sizing for prop survival — ABK book (flags 1 NQ + weak-day 2 MNQ + cascade 1 MNQ), eval +$3k / $2k EOD trail / −$1k day cap / 60 days ===',
      f'  vol size w = clip(1/√ratio, .5, 1.5), mean {w[yr >= 2010].mean():.3f}; flat is scaled to the same mean']
for a, b in P3:
    m = (yr >= a) & (yr <= b); flat = abk * w[m].mean() if False else abk * w[(yr >= a) & (yr <= b)].mean()
    for lab, s in (('flat', flat), ('vol-sized', abk * w)):
        p, bl, md, n = evals(s, a, b)
        L.append(f'  {a}-{b % 100:02d} {lab:9s}: pass {p:5.1%}  blow {bl:5.1%}  median days to pass {md}  (starts {n})')
# ================= T6 =================
L += ['', '=== T6 daily strategy selection by regime (1 NQ each leg; a leg runs in a state only if its mean there over earlier years > 0) ===']
def met(s):
    eq = s.cumsum(); return s.mean() / s.std() * math.sqrt(252), (eq.cummax() - eq).max(), s.sum() / (len(s) / 252)
allon = D.sum(1)
for nm in ('vol tercile', 'HMM state'):
    R = REG[nm]; sel = pd.Series(0.0, index=idx); on_log = []
    for Y in range(2015, 2027):
        m = yr == Y
        for leg in D.columns:
            for st in R.dropna().unique():
                past = (yr < Y) & (R.values == st); cur = m & (R.values == st)
                if D[leg][past].mean() > 0: sel[cur] += D[leg][cur]
                else: on_log.append((Y, leg, st))
    L.append(f'  regime = {nm}: switched off (year, leg, state) {len(on_log)} times: ' + ', '.join(f'{y % 100}/{lg.split()[0]}/{int(s)}' for y, lg, s in on_log[:20]) + (' …' if len(on_log) > 20 else ''))
    for a, b in ((2015, 2019), (2020, 2026)):
        m = (yr >= a) & (yr <= b); s1 = met(allon[m]); s2 = met(sel[m])
        L.append(f'    {a}-{b % 100:02d}: all legs Sharpe {s1[0]:.2f} DD {s1[1]:7.0f} $/yr {s1[2]:7.0f} | selected Sharpe {s2[0]:.2f} DD {s2[1]:7.0f} $/yr {s2[2]:7.0f}'
                 f'  {"better" if s2[0] > s1[0] and s2[1] < s1[1] else "not better"}')
L.append('  leg mean $/day by vol tercile 2010-26 (0 low · 1 mid · 2 high):')
for leg in D.columns:
    L.append(f'    {leg:14s} ' + '  '.join(f'{int(s)}: {D[leg][vt.values == s].mean():6.1f}' for s in (0, 1, 2)))
open(f'{OUT}/quant_r3_daily.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
