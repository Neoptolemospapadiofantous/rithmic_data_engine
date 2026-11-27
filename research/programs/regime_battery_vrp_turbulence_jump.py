#!/usr/bin/env python3
"""regime_battery_vrp_turbulence_jump.py — research/preregistered/2026-11-27_regime_battery_vrp_turbulence_jump.md. Variance risk premium, turbulence /
absorption and a statistical jump model as regime reads on the current trade lists. SMOKE=1 prints counts only."""
import os, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/regime_battery_vrp_turbulence_jump.txt'; SMOKE = os.environ.get('SMOKE') == '1'
L = []
def say(s=''): print(s); L.append(s)
def load(sym):
    B = pd.read_csv(f'{C}/cache/{sym}.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
    B['d'] = pd.to_datetime(B.t, unit='s').dt.strftime('%Y%m%d').astype(int); B['m'] = (B.t % 86400) // 60
    return B[(B.m >= 570) & (B.m < 960)]
N = load('NQ'); g = N.groupby('d'); DAY = pd.DataFrame({'open': g.o.first(), 'close': g.c.last(), 'high': g.h.max(), 'low': g.l.min(), 'n': g.c.size()}); DAY = DAY[DAY.n >= 200]
E = load('ES'); E = E[E.d.isin(DAY.index)]; ge = E.groupby('d'); ES = pd.DataFrame({'open': ge.o.first(), 'close': ge.c.last()}).reindex(DAY.index)
E5 = E[E.m % 5 == 4].copy(); E5['lr'] = np.log(E5.c).groupby(E5.d).diff(); rv_in = (E5.lr ** 2).groupby(E5.d).sum().reindex(DAY.index)
rv = rv_in + np.log(ES.open / ES.close.shift(1)) ** 2
idx = pd.to_datetime(DAY.index.astype(str), format='%Y%m%d')
vx = pd.read_csv(f'{ROOT}/data/regime/VIX_History.csv'); VIX = pd.Series(vx.CLOSE.values, index=pd.to_datetime(vx.DATE, format='%m/%d/%Y')).astype(float)
def fred(n): v = pd.read_csv(f'{ROOT}/data/regime/fred_20261126/{n}.csv', na_values='.'); v.columns = ['date', 'x']; return pd.Series(v.x.values, index=pd.to_datetime(v.date)).dropna().astype(float)
al = lambda s: pd.Series(s.reindex(s.index.union(idx)).ffill().reindex(idx).values, index=DAY.index)   # value of the session's own date (latest ≤ it)
vix = al(VIX); y10 = al(fred('DGS10')); y2 = al(fred('DGS2'))
REG = pd.DataFrame(index=DAY.index)
# ---- A: variance risk premium (values at the close of the session; shifted one session below)
vrp = vix ** 2 - rv.rolling(22).sum() * 252 / 22 * 10000
A = pd.DataFrame({'V1': vrp - vrp.rolling(252).median(), 'V2': -vrp, 'V3': vrp - vrp.shift(5)})
# ---- B: turbulence / absorption
Y = pd.DataFrame({'nq': np.log(DAY.close).diff(), 'es': np.log(ES.close).diff(), 'vix': np.log(vix).diff(), 'y10': y10.diff(), 'y2': y2.diff()})
Yv = Y.values; n = len(Y); TI = np.full(n, np.nan); AR = np.full(n, np.nan)
for i in range(254, n):
    w = Yv[i - 252:i]                               # the 252 sessions before session i
    if np.isnan(w).any() or np.isnan(Yv[i]).any(): continue
    dlt = Yv[i] - w.mean(0); TI[i] = float(dlt @ np.linalg.pinv(np.cov(w.T)) @ dlt)
    w2 = Yv[i - 249:i + 1]                          # 250 sessions ending at session i
    if not np.isnan(w2).any(): ev = np.linalg.eigvalsh(np.corrcoef(w2.T)); AR[i] = ev[-1] / ev.sum()
TI = pd.Series(TI, index=DAY.index); AR = pd.Series(AR, index=DAY.index)
ti5 = TI.rolling(5).mean()
Bm = pd.DataFrame({'T1': TI - TI.shift(1).rolling(252).quantile(0.80), 'T2': ti5 - ti5.rolling(252).median(), 'A1': (AR.rolling(15).mean() - AR.rolling(250).mean()) / AR.rolling(250).std() - 1.0})
# ---- C: statistical jump model
r = np.log(DAY.close).diff(); neg2 = r.clip(upper=0) ** 2
feat = {'ldd10': np.log(np.sqrt(neg2.ewm(halflife=10).mean()))}
for hl in (20, 60, 120): feat[f's{hl}'] = r.ewm(halflife=hl).mean() / np.sqrt(neg2.ewm(halflife=hl).mean())
FX = pd.DataFrame(feat).replace([np.inf, -np.inf], np.nan); LAM = 50.0; rng0 = np.random.default_rng(20261127)
def path(Z, mu, lam):
    cost = ((Z[:, None, :] - mu[None, :, :]) ** 2).sum(2); T = len(Z); V = cost[0].copy(); bp = np.zeros((T, 2), dtype=np.int8)
    for t in range(1, T):
        a0 = (V[0], V[1] + lam); a1 = (V[0] + lam, V[1]); b0 = 0 if a0[0] <= a0[1] else 1; b1 = 0 if a1[0] < a1[1] else 1
        bp[t, 0] = b0; bp[t, 1] = b1; V = np.array([cost[t, 0] + a0[b0], cost[t, 1] + a1[b1]])
    s = np.zeros(T, dtype=np.int8); s[-1] = int(V[1] < V[0]); obj = float(V.min())
    for t in range(T - 1, 0, -1): s[t - 1] = bp[t, s[t]]
    return s, obj
def fit(Z):
    best = None
    for _ in range(3):
        mu = Z[rng0.choice(len(Z), 2, replace=False)].copy(); s = None
        for _ in range(20):
            s2, obj = path(Z, mu, LAM)
            if s is not None and (s2 == s).all(): break
            s = s2
            for k in (0, 1):
                if (s == k).any(): mu[k] = Z[s == k].mean(0)
        if best is None or obj < best[0]: best = (obj, mu.copy(), s.copy())
    return best
ok = FX.dropna().index; pos = {d: i for i, d in enumerate(ok)}; Fv = FX.loc[ok].values; rr = r.loc[ok].values; JM = {}
mu = None
for i in range(750, len(ok)):                       # state for session ok[i] from data up to ok[i-1]
    if mu is None or (i - 750) % 20 == 0:
        m_, s_ = Fv[:i].mean(0), Fv[:i].std(0); Z = (Fv[:i] - m_) / s_; _, mu, st = fit(Z)
        bear = 0 if rr[:i][st == 0].mean() < (rr[:i][st == 1].mean() if (st == 1).any() else np.inf) else 1
        if not (st == 0).any() or not (st == 1).any(): bear = -1
    Zl = (Fv[max(0, i - 500):i] - m_) / s_; s_last = path(Zl, mu, LAM)[0][-1]
    JM[int(ok[i])] = 1.0 if s_last != bear else -1.0            # +1 BULL, −1 BEAR
JMs = pd.Series(JM)
# ---- regimes for trading day t = values of t−1
for k in A: REG[k] = A[k].shift(1)
for k in Bm: REG[k] = Bm[k].shift(1)
REG['J1'] = JMs.reindex(DAY.index)                  # already built from data up to t−1
say(__doc__.strip().splitlines()[0])
P1d = REG.index <= 20191231
say(f'sessions {len(DAY)} ({DAY.index[0]} → {DAY.index[-1]}) · regime ON share P1 / P2: ' + ' · '.join(f'{k} {100*(REG[k][P1d] > 0).sum()/REG[k][P1d].notna().sum():.0f}/{100*(REG[k][~P1d] > 0).sum()/REG[k][~P1d].notna().sum():.0f}%' for k in REG.columns)
    + f' · jump-model switches {int((JMs.diff().abs() > 0).sum())} ({(JMs.diff().abs() > 0).sum() / (len(JMs) / 252):.1f} a year), from {JMs.index[0]}')
def wf(path_, atr=False):
    T = pd.read_csv(path_); T = T[T.atr > 0] if atr else T[T.stop_pts > 0]
    return pd.DataFrame({'d': T.date.astype(int), 's': T.dir.astype(int), 'R': (T.gross_pts - 0.25) / (T.atr if atr else T.stop_pts)})
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
RP = f'{C}/out_filled/reports'
LISTS = {'HOLD': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'CASC': wf(f'{RP}/so_cascade__full.wf_trades.csv'),
         'FLAGS': pd.DataFrame({'d': F.date.astype(int), 's': np.where(F.side == 'LONG', 1, -1), 'R': (F.pts - 0.25) / (F.entry - F.stop).abs()}),
         'GAPR': wf(f'{RP}/gap_or_retest__full.wf_trades.csv'), 'WEAK': wf(f'{RP}/weak_day_long__full.wf_trades.csv', atr=True)}
rng = np.random.default_rng(20261127)
def pdrop(R, k):
    n_ = int(k.sum())
    if n_ == 0 or n_ == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N_ = len(R); sims = np.empty(3000)
    for q in range(3000): s_ = R[rng.choice(N_, n_, replace=False)].sum(); sims[q] = abs(s_ / n_ - (tot - s_) / (N_ - n_))
    return float((sims >= obs).mean())
NAMES = {'V1': 'V1 premium above its 1-yr median', 'V2': 'V2 premium negative', 'V3': 'V3 premium rising', 'T1': 'T1 turbulence top fifth', 'T2': 'T2 turbulence 5-day high', 'A1': 'A1 absorption shift > 1', 'J1': 'J1 jump model BULL',
         'SV1': 'SV1 side by the premium', 'SJ1': 'SJ1 side by the jump model'}
ncand = 0; nread = 0; cands = []
for name, T in LISTS.items():
    X = T[T.d.isin(REG.index)].reset_index(drop=True).join(REG, on='d'); say(); say(f'{name} — {len(X)} trades'); rows = []
    reads = [(k, k, None) for k in REG.columns] + ([] if name == 'WEAK' else [('SV1', 'V1', 1), ('SJ1', 'J1', 1)])
    for lab, col, signed in reads:
        Yl = X[X[col].notna()]; Rv = Yl.R.values; on = (Yl[col] > 0).values; k = on if signed is None else (np.where(on, 1, -1) == Yl.s.values)
        P1 = (Yl.d <= 20191231).values; P2 = (Yl.d >= 20200101).values; L2 = (Yl.d >= 20241106).values
        nn = (int((k & P1).sum()), int((~k & P1).sum()), int((k & P2).sum()), int((~k & P2).sum()))
        if SMOKE: say(f'  {NAMES[lab]:<34} kept/rest P1 {nn[0]}/{nn[1]} · P2 {nn[2]}/{nn[3]}'); continue
        d = lambda M: (Rv[k & M].mean() - Rv[~k & M].mean()) if (k & M).sum() and (~k & M).sum() else float('nan')
        mm = lambda M: Rv[M].mean() if M.sum() else float('nan')
        rows.append(dict(lab=lab, n=nn, d=(d(P1), d(P2), d(L2)), m=(mm(k & P1), mm(~k & P1), mm(k & P2), mm(~k & P2)), p1=pdrop(Rv[P1], k[P1]), p2=pdrop(Rv[P2], k[P2])))
    if SMOKE: continue
    order = sorted(range(len(rows)), key=lambda i: rows[i]['p1']); run = 0.0
    for rank, i in enumerate(order): run = max(run, min(1.0, rows[i]['p1'] * (len(rows) - rank))); rows[i]['p1h'] = run
    for q in rows:
        nread += 1; c1 = min(q['n']) >= 30; c2 = all(np.isfinite(q['d'])) and (all(x > 0 for x in q['d']) or all(x < 0 for x in q['d'])); c3 = q['p1h'] <= 0.05; c4 = q['p2'] <= 0.10
        good = c1 and c2 and c3 and c4; ncand += good
        if good: cands.append(f'{name} {NAMES[q["lab"]]} ({"kept better" if q["d"][0] > 0 else "kept WORSE"})')
        say(f'  {NAMES[q["lab"]]:<34} kept/rest P1 {q["n"][0]}/{q["n"][1]} {q["m"][0]:+.2f}/{q["m"][1]:+.2f} R · P2 {q["n"][2]}/{q["n"][3]} {q["m"][2]:+.2f}/{q["m"][3]:+.2f} R · kept−rest {q["d"][0]:+.2f} / {q["d"][1]:+.2f} / L2 {q["d"][2]:+.2f} · p1 {q["p1"]:.3f} (Holm {q["p1h"]:.3f}) · p2 {q["p2"]:.3f} · {"CANDIDATE" if good else "FAIL"} [{"n" if not c1 else ""}{"s" if not c2 else ""}{"1" if not c3 else ""}{"2" if not c4 else ""}]')
if SMOKE: open(OUT + '.smoke', 'w').write('\n'.join(L) + '\n'); raise SystemExit
say(); say('NQ own session 09:30 → 16:00 by regime (no verdict; ATR units: mean ON / OFF, t of the difference; and the range ÷ ATR ON / OFF):')
pc = DAY.close.shift(1); tr = np.maximum(DAY.high - DAY.low, np.maximum((DAY.high - pc).abs(), (DAY.low - pc).abs())); atr = tr.rolling(14).mean().shift(1)
oc = (DAY.close - DAY.open) / atr; rg = (DAY.high - DAY.low) / atr
for k in REG.columns:
    parts = []
    for lab, M in (('P1', P1d), ('P2', ~P1d)):
        on = (REG[k] > 0) & M & REG[k].notna() & oc.notna(); off = (REG[k] <= 0) & M & REG[k].notna() & oc.notna(); a, b = oc[on], oc[off]
        t = (a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b)) if len(a) > 5 and len(b) > 5 else float('nan')
        parts.append(f'{lab} move {a.mean():+.3f} / {b.mean():+.3f} (t {t:+.1f}) range {rg[on].mean():.2f} / {rg[off].mean():.2f}')
    say(f'  {NAMES[k]:<34} ' + ' · '.join(parts))
say(); say(f'VERDICT: {"PASS" if ncand else "FAIL"} — {ncand} of {nread} reads are candidates' + (' (' + '; '.join(cands) + ')' if cands else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
