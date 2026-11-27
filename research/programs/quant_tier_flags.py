#!/usr/bin/env python3
"""quant_tier_flags.py — Test E of research/preregistered/2026-11-09_quant_tier_list.md (added on founder's ask: "what can we utilize on the flags").
Arm F 1m flag trades (out/flags_armF_k2.0_trades.csv). Each tier-list model used as (a) a direction filter: keep the flag only when the model's
walk-forward score (last 15-min decision at or before the entry minute; bars before it only) agrees with the flag side; (b) a volatility sizer/skip
(Test B forecasts, made at the prior close); (c) Bachelier as the random-walk yardstick: P(target before stop) = stop/(stop+target).
PASS for a filter: net $/trade above the unfiltered flags in 2015-19 AND 2020-26, and above 95 % of random skips at the same keep rate. Read-only."""
import numpy as np, pandas as pd, math
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
T = pd.read_csv(f'{OUT}/flags_armF_k2.0_trades.csv', header=None, names=['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason'])
T['dir'] = np.where(T.side == 'LONG', 1, -1); T['off'] = T.hhmm.str[:2].astype(int) * 60 + T.hhmm.str[3:].astype(int) - 570
T['yr'] = T.date // 10000; T['risk'] = (T.entry - T.stop).abs(); T['rew'] = (T.tgt - T.entry).abs()
A = np.load(f'{OUT}/quant_tier_a_preds.npz'); import sys
sys.path.insert(0, f'{ROOT}/research/programs'); from bias_features import load
dates = load('NQ')['dates']
G = pd.DataFrame({'date': dates[A['day']], 'k': A['k']})
models = [k[2:] for k in A.files if k.startswith('P_')]
for m in models: G[m] = A['P_' + m]
G['mv_open'] = A['mv']
# last decision k ≤ entry offset (score uses bars < k ≤ entry minute)
T['k'] = (T.off // 15) * 15; T.loc[T.k > 330, 'k'] = 330
T = T.merge(G, on=['date', 'k'], how='left')
VOL = pd.read_csv(f'{OUT}/quant_tier_vol.csv')
for c in [c for c in VOL.columns if c.startswith('f_')]: VOL[c] = VOL[c].shift(1)     # forecast made at the prior close → today's row
T = T.merge(VOL.drop(columns='rv_next'), on='date', how='left')
S = T[(T.yr >= 2015) & T.k.ge(15) & T.linreg.notna()].copy()
rng = np.random.default_rng(7)
def stats(x, mask):
    out = [mask.sum(), x[mask].mean()]
    for a, b in ((2015, 2019), (2020, 2026)): mm = mask & (S.yr >= a) & (S.yr <= b); out.append(x[mm].mean())
    return out
L = [f'Test E — tier-list models as filters on arm F 1m flags. Trades 2015-2026 with a model score (entry ≥ 09:45): {len(S)} of {len(T)} total.', '']
usd = S.usd.values; allm = np.ones(len(S), bool); base = stats(usd, allm)
L.append(f'{"filter":34s} {"kept":>5s} {"$/tr":>7s} {"15-19":>7s} {"20-26":>7s} {"rand95":>7s} {"total $":>9s}  PASS')
L.append(f'{"ALL FLAGS (no filter)":34s} {base[0]:5d} {base[1]:7.1f} {base[2]:7.1f} {base[3]:7.1f} {"":>7s} {usd.sum():9.0f}')
def row(name, mask):
    st = stats(usd, mask); kr = mask.mean()
    rnd = [usd[rng.random(len(S)) < kr].mean() for _ in range(2000)]; r95 = np.quantile(rnd, 0.95)
    ps = st[2] > base[2] and st[3] > base[3] and st[1] > r95
    L.append(f'{name:34s} {st[0]:5d} {st[1]:7.1f} {st[2]:7.1f} {st[3]:7.1f} {r95:7.1f} {usd[mask].sum():9.0f}  {"PASS" if ps else "fail"}')
for m in ['mv_open'] + models:
    sc = S[m].values; row(f'agree: {m}', np.sign(sc) == S.dir.values)
L += ['', 'Volatility models (forecast session variance, prior close): skip the flag when the forecast is in the top / bottom third of EARLIER years']
for f in [c for c in S.columns if c.startswith('f_') and not c.startswith('f_naive')] + ['f_naive_RV']:
    v = S[f].values; hi = np.zeros(len(S), bool); lo = np.zeros(len(S), bool)
    for Y in range(2015, 2027):
        prior = VOL.loc[(VOL.date // 10000 < Y) & (VOL.date // 10000 >= 2015 if Y > 2015 else VOL.date // 10000 < 2015), f].dropna()
        if len(prior) < 100: prior = T.loc[T.yr < Y, f].dropna()
        if len(prior) < 50: continue
        q1, q2 = np.quantile(prior, [1/3, 2/3]); my = (S.yr == Y).values
        hi[my] = v[my] > q2; lo[my] = v[my] < q1
    row(f'skip high vol: {f[2:]}', ~hi & ~np.isnan(v)); row(f'skip low vol:  {f[2:]}', ~lo & ~np.isnan(v))
L += ['', 'Volatility sizing (contracts ∝ 1/σ forecast, mean 1): daily $ Sharpe vs flat size']
dd0 = S.groupby('date').usd.sum(); L.append(f'  flat 1 NQ: daily Sharpe {dd0.mean() / dd0.std() * math.sqrt(252):.2f}, $/day {dd0.mean():.1f}')
for f in ['f_HAR_linreg', 'f_GARCH', 'f_Kalman', 'f_Heston_CIR', 'f_VIX_implied']:
    w = 1 / np.sqrt(S[f]); w = w / w.mean(); x = (S.usd * w).groupby(S.date).sum()
    L.append(f'  {f[2:]:12s}: daily Sharpe {x.mean() / x.std() * math.sqrt(252):.2f}, $/day {x.mean():.1f}')
L += ['', 'Bachelier yardstick — a driftless random walk hits the target before the stop with P = stop/(stop+target):']
B = T[T.reason.isin(['target', 'stop'])].copy(); B['p_bm'] = B.risk / (B.risk + B.rew)
for a, b in ((2010, 2014), (2015, 2019), (2020, 2026)):
    m = (B.yr >= a) & (B.yr <= b)
    L.append(f'  {a}-{b}: {m.sum()} target/stop exits; random-walk P(target) {B.p_bm[m].mean():.3f}, actual {(B.reason[m] == "target").mean():.3f}, '
             f'gap {(B.reason[m] == "target").mean() - B.p_bm[m].mean():+.3f}')
L.append(f'  exits by reason (all years): {T.reason.value_counts().to_dict()}')
open(f'{OUT}/quant_tier_flags.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

# ---- robustness of the passes: per-year delta vs all flags, and the low-vol skip on 2010-14 with a rule fixed from 2010-14 only? no — use a
# rule that needs no fitting: skip when yesterday's RV is below its own trailing 250-session 1/3 quantile (data before the day only).
L += ['', 'Per-year $/trade: all flags vs the passing filters']
hmm_ag = np.sign(S.hmm.values) == S.dir.values
VOL['q33'] = VOL['f_naive_RV'].rolling(250, min_periods=150).quantile(1/3).shift(1)
VOL['f_naive_RV_raw'] = VOL['f_naive_RV']
rv = load('NQ'); import numpy as _np
lr1 = _np.diff(_np.log(rv['M']['c']), axis=1); RVd = pd.Series((lr1 ** 2).sum(1), index=rv['dates'])
prevRV = RVd.shift(1); q33 = RVd.rolling(250, min_periods=150).quantile(1/3).shift(1)
T['lowvol'] = (T.date.map(prevRV) < T.date.map(q33)).values; S['lowvol'] = S.date.map(prevRV).values < S.date.map(q33).values
L.append(f'{"year":>6s} {"n":>4s} {"all":>7s} {"hmm agree":>10s} {"skip lowvol":>12s}')
for y in range(2015, 2027):
    m = (S.yr == y).values
    if m.sum() == 0: continue
    L.append(f'{y:6d} {m.sum():4d} {usd[m].mean():7.1f} {usd[m & hmm_ag].mean():10.1f} {usd[m & ~S.lowvol.values].mean():12.1f}')
W = T[(T.yr < 2015)]; lv = W.lowvol.values
L.append(f'Unseen 2010-14 (rule: skip if yesterday\'s RV < its trailing-250 33rd pct; no fit): all {W.usd.mean():.1f} $/tr n={len(W)}, '
         f'kept {W.usd[~lv].mean():.1f} n={(~lv).sum()}, skipped {W.usd[lv].mean():.1f} n={lv.sum()}')
L.append(f'Same rule 2015-26 (all entries): kept {T.usd[(T.yr >= 2015) & ~T.lowvol].mean():.1f}, skipped {T.usd[(T.yr >= 2015) & T.lowvol].mean():.1f}')
L.append('NOTE: arm F exits on a 0.5 R trail, so "stop" exits include trailed profits — the Bachelier yardstick (static stop/target) does not')
L.append('describe this exit and is shown for completeness only.')
open(f'{OUT}/quant_tier_flags.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[-20:]))
