#!/usr/bin/env python3
"""quant_tier_legs.py — Test F (2026-11-09, founder: "what else can we get from these models and implement into our strategy — flags, cascade, gaps").
Legs (1 NQ, gross points − 0.25): A arm F flags · K cascade (portfolio_abc / prop25k_multi spec, rebuilt) · G gap_or_retest (readiness wf trades) ·
B ORB 15 gap side. Three uses of the tier-list models, all with information known before the trade:
 1. direction filters — keep a trade when a Test A model's walk-forward score agrees with its side (2015-26; vs random skips at the same rate);
 2. volatility regime — no-fit rule: ratio = yesterday's RTH realized variance / its trailing-250-session median (prior days only);
    skip-low / skip-high terciles and size-with-vol (w = clip(√ratio, 0.5, 2), rescaled to mean 1 so exposure is equal) — 2010-14 is unseen;
 3. cascade levels from the HAR forecast instead of ATR (Test B: ATR is the worst volatility forecaster) — same rules, ATR → k·σ_HAR,
    k = median ATR/σ_HAR on earlier years.  Read-only. Output out/quant_tier_legs.txt."""
import math, sys, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; C = 0.25; PV = 20.0
sys.path.insert(0, f'{ROOT}/research/programs'); from bias_features import load
NQ = load('NQ'); M = NQ['M']; c, o, h, l = M['c'], M['o'], M['h'], M['l']; dates = NQ['dates']; di = {d: i for i, d in enumerate(dates)}
lr1 = np.diff(np.log(c), axis=1); RV = pd.Series((lr1 ** 2).sum(1), index=dates)
ratio = (RV.shift(1) / RV.rolling(250, min_periods=150).median().shift(1))          # known at today's open
VOL = pd.read_csv(f'{OUT}/quant_tier_vol.csv').set_index('date'); har = VOL['f_HAR_linreg'].shift(1)   # forecast for today, made yesterday
# ---------- legs ----------
legs = {}
F = pd.read_csv(f'{OUT}/flags_armF_k2.0_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd', 'reason']
legs['A flags'] = pd.DataFrame({'date': F.date, 'off': F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int) - 570,
                                'dir': np.where(F.side == 'LONG', 1, -1), 'pts': F.pts - C})
G = pd.read_csv(f'{ROOT}/data/readiness/all/reports/gap_or_retest__full.wf_trades.csv')
em = pd.to_datetime(G.entry_epoch, unit='s'); legs['G gap retest'] = pd.DataFrame({'date': G.date, 'off': em.dt.hour * 60 + em.dt.minute - 570, 'dir': G.dir, 'pts': G.gross_pts - C})
O = pd.read_csv(f'{OUT}/orb_new_15_hold1555.csv')
legs['B ORB15 gap'] = pd.DataFrame({'date': O.date.astype(int), 'off': O.entry_m.astype(int) - 570, 'dir': np.sign(O.d).astype(int), 'pts': O.pts - C})
# cascade rebuilt on the minute matrix: Wilder ATR14 of RTH bars, prior days only (portfolio_abc)
hi = h.max(1); lo = l.min(1); cl = c[:, -1]; atr = np.full(len(dates), np.nan); a = None
for i in range(len(dates)):
    atr[i] = a if a is not None else np.nan
    tr = hi[i] - lo[i] if i == 0 else max(hi[i] - lo[i], abs(hi[i] - cl[i - 1]), abs(lo[i] - cl[i - 1])); a = tr if a is None else a + (tr - a) / 14
def cascade(unit):
    rows = []
    for i in range(1, len(dates)):
        U = unit[i]
        if not np.isfinite(U): continue
        o0 = o[i, 0]; side = 0
        for at, kk in ((590, 0.2), (630, 0.35), (660, 0.35), (690, 0.35)):
            px = c[i, at - 1 - 570]
            if abs(px - o0) > kk * U: side = 1 if px > o0 else -1; E = px; e = at - 570; break
        if not side: continue
        st = E - side * 0.25 * U; tg = E + side * 0.75 * U; res = None
        for j in range(e, 385):
            if (side > 0 and l[i, j] <= st) or (side < 0 and h[i, j] >= st): res = -0.25 * U; break
            if (side > 0 and h[i, j] >= tg) or (side < 0 and l[i, j] <= tg): res = 0.75 * U; break
        if res is None: res = side * (o[i, 385] - E)
        rows.append((dates[i], e, side, res - C))
    return pd.DataFrame(rows, columns=['date', 'off', 'dir', 'pts'])
legs['K cascade'] = cascade(atr)
# ---------- model scores at the last 15-min decision ≤ entry ----------
A = np.load(f'{OUT}/quant_tier_a_preds.npz'); S = pd.DataFrame({'date': dates[A['day']], 'k': A['k']})
MODELS = [k[2:] for k in A.files if k.startswith('P_')]
for m in MODELS: S[m] = A['P_' + m]
S['mv_open'] = A['mv']
rng = np.random.default_rng(11); L = [__doc__.strip().splitlines()[0], '']
def per(x, yrs, a, b): m = (yrs >= a) & (yrs <= b); return x[m].mean() * PV if m.any() else np.nan
for name, T in legs.items():
    T = T[T.off >= 0].copy(); T['yr'] = T.date // 10000; T['ratio'] = T.date.map(ratio); T['k'] = np.minimum((T.off // 15) * 15, 330)
    T = T.merge(S, on=['date', 'k'], how='left')
    L += [f'================ {name}: {len(T)} trades {T.date.min()}–{T.date.max()}, all years ${T.pts.mean() * PV:.1f}/trade ================']
    # 1. direction filters (2015-26, entries at ≥ 09:45)
    X = T[(T.yr >= 2015) & (T.k >= 15) & T.linreg.notna()]; x = X.pts.values; yrs = X.yr.values
    if len(X) > 100:
        b0 = (per(x, yrs, 2015, 2019), per(x, yrs, 2020, 2026))
        L.append(f'  1) direction filters, {len(X)} trades 2015-26 (≥09:45): all ${x.mean() * PV:.1f}/tr (15-19 {b0[0]:.1f}, 20-26 {b0[1]:.1f})')
        for m in ['mv_open'] + MODELS:
            keep = np.sign(X[m].values) == X.dir.values; kr = keep.mean()
            r95 = np.quantile([x[rng.random(len(x)) < kr].mean() for _ in range(2000)], 0.95) * PV
            p = (per(x[keep], yrs[keep], 2015, 2019), per(x[keep], yrs[keep], 2020, 2026))
            ok = p[0] > b0[0] and p[1] > b0[1] and x[keep].mean() * PV > r95
            L.append(f'     agree {m:12s} kept {keep.sum():5d} ${x[keep].mean() * PV:7.1f}  15-19 {p[0]:7.1f}  20-26 {p[1]:7.1f}  rand95 {r95:6.1f}  {"PASS" if ok else ""}')
    # 2. volatility regime (no-fit ratio), terciles from the trade's own earlier years (expanding)
    T = T[T.ratio.notna()].copy(); q1 = np.full(len(T), np.nan); q2 = np.full(len(T), np.nan)
    allr = ratio.dropna()
    for y in T.yr.unique():
        prior = allr[allr.index // 10000 < y]
        if len(prior) > 250: q1[T.yr.values == y], q2[T.yr.values == y] = np.quantile(prior, [1/3, 2/3])
    T['reg'] = np.where(T.ratio < q1, 'low', np.where(T.ratio > q2, 'high', 'mid')); T = T[~np.isnan(q1)]
    L.append(f'  2) volatility regime (yesterday RV / its 250-day median, terciles from earlier years): $/trade (n)')
    L.append(f'     {"period":8s} {"low":>13s} {"mid":>13s} {"high":>13s}')
    for a_, b_ in ((2010, 2014), (2015, 2019), (2020, 2026)):
        m = (T.yr >= a_) & (T.yr <= b_); s = ''
        for rg in ('low', 'mid', 'high'):
            mm = m & (T.reg == rg); s += f' {T.pts[mm].mean() * PV:8.1f} ({mm.sum():3d})'
        L.append(f'     {a_}-{b_ % 100:02d} {s}')
    # 3. size with vol: w = clip(√ratio, .5, 2) normalised to mean 1 on the trades of each period; and the inverse
    L.append(f'  3) sizing: daily $ over traded days — flat vs size-with-vol vs size-against-vol (same average size)')
    for a_, b_ in ((2010, 2014), (2015, 2019), (2020, 2026)):
        m = ((T.yr >= a_) & (T.yr <= b_)).values; Z = T[m]
        out = []
        for lab, w in (('flat', np.ones(m.sum())), ('with', np.clip(np.sqrt(Z.ratio.values), 0.5, 2)), ('against', np.clip(1 / np.sqrt(Z.ratio.values), 0.5, 2))):
            w = w / w.mean(); d = pd.Series(Z.pts.values * w * PV).groupby(Z.date.values).sum()
            eq = d.cumsum(); dd = (eq.cummax() - eq).max()
            out.append(f'{lab} Sh {d.mean() / d.std() * math.sqrt(252):5.2f} ${d.sum() / ((b_ - a_ + 1)):7.0f}/yr DD {dd:6.0f}')
        L.append(f'     {a_}-{b_ % 100:02d}: ' + ' | '.join(out))
    L.append('')
# ---------- cascade on HAR levels ----------
Hs = har.reindex(dates).values; sig = c[:, 0] * np.sqrt(Hs)                     # σ of the coming session in points, at the open (HAR from prior close)
kfac = np.full(len(dates), np.nan); yrs = dates // 10000
for y in range(2016, 2027):
    m = (yrs < y) & (yrs >= 2015) & np.isfinite(sig) & np.isfinite(atr)
    if m.sum() > 100: kfac[yrs == y] = np.median(atr[m] / sig[m])
Kh = cascade(sig * kfac); Ka = legs['K cascade']; Ka = Ka[Ka.date // 10000 >= 2016]; Kh = Kh[Kh.date // 10000 >= 2016]
L += ['================ cascade levels: ATR vs HAR-forecast σ (trigger 0.2/0.35, stop 0.25, target 0.75 units), 2016-26 ================']
for lab, K in (('ATR14 (live)', Ka), ('HAR σ × k', Kh)):
    y = K.date // 10000; d = K.groupby('date').pts.sum() * PV; eq = d.cumsum()
    L.append(f'  {lab:14s} trades {len(K):4d}  ${K.pts.mean() * PV:6.1f}/tr  16-19 {K.pts[y <= 2019].mean() * PV:6.1f}  20-26 {K.pts[y >= 2020].mean() * PV:6.1f}  '
             f'$/yr {d.sum() / 10.85:7.0f}  DD {(eq.cummax() - eq).max():6.0f}  Sharpe(traded days) {d.mean() / d.std() * math.sqrt(252):.2f}')
open(f'{OUT}/quant_tier_legs.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
