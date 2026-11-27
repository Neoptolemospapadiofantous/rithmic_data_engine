#!/usr/bin/env python3
"""flags_outside_info.py — research/preregistered/2026-11-22_flags_outside_info.md. Read-only. → out/flags_outside_info.txt
Usage: python3 flags_outside_info.py <dir with flags_filled.csv> [parity]   (parity = print only the F4 base re-simulation check)"""
import sys, glob, numpy as np, pandas as pd
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; SC = sys.argv[1]; PARITY = len(sys.argv) > 2; DB = '/media/theone/381C48C51C48803C/databento_20261110'; COST = 0.25
L = []
def say(s=''): L.append(s); print(s, flush=True)
def et(ts):
    t = pd.to_datetime(ts, utc=True).dt.tz_convert('America/New_York'); return (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(int), (t.dt.hour * 60 + t.dt.minute).astype(int)
B = pd.read_csv(f'{DB}/edge_lab_filled/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
DAY = {d: g[['m', 'o', 'h', 'l', 'c']].values for d, g in B.groupby('d') if len(g) >= 350}
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F = pd.read_csv(f'{SC}/flags_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1); F = F[F.date.isin(DAY)].reset_index(drop=True)
F['R'] = (F.pts - COST) / (F.entry - F.stop).abs(); F['m'] = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:].astype(int); F['s'] = np.where(F.side == 'LONG', 1, -1); F['key'] = F.date * 1000 + F.m - 1
P3 = lambda d: 0 if d < 20200101 else 1 if d < 20250101 else 2; PN3 = ['2010-19', '2020-24', '2025-26']; PNM = ['2018-19', '2020-24', '2025-26']; F['p'] = F.date.map(P3); MINN = [40, 40, 20]; V = {}
# ---------- F4: entry price ----------
def run(g, i, s, e, S, Tg):
    for k in range(i, len(g)):
        if g[k, 0] >= 955: return s * (g[k, 1] - e)
        if (s > 0 and g[k, 3] <= S) or (s < 0 and g[k, 2] >= S): return s * (S - e)
        if (s > 0 and g[k, 2] >= Tg) or (s < 0 and g[k, 3] <= Tg): return s * (Tg - e)
    return s * (g[-1, 4] - e)
base = []; var = []; taken = []
for d, m, s, e, S, Tg in zip(F.date, F.m, F.s, F.entry, F.stop, F.tgt):
    g = DAY[d]; i = int(np.searchsorted(g[:, 0], m));
    if i >= len(g): base.append(np.nan); var.append(np.nan); taken.append(False); continue
    base.append(run(g, i, s, e, S, Tg)); R = abs(e - S); Lm = e - s * 0.5 * R; v = None
    if (s > 0 and g[i, 3] <= S) or (s < 0 and g[i, 2] >= S): v = s * (S - Lm)
    else:
        for k in range(i + 1, min(i + 11, len(g))):
            if g[k, 0] >= 955: break
            if (s > 0 and g[k, 2] >= Tg) or (s < 0 and g[k, 3] <= Tg): break
            if (s > 0 and g[k, 3] <= Lm) or (s < 0 and g[k, 2] >= Lm):
                v = s * (S - Lm) if ((s > 0 and g[k, 3] <= S) or (s < 0 and g[k, 2] >= S)) else (run(g, k + 1, s, Lm, S, Tg) if k + 1 < len(g) else s * (g[k, 4] - Lm)); break
    var.append(v if v is not None else 0.0); taken.append(v is not None)
F['base'] = base; F['var'] = var; F['tk'] = taken
say(__doc__.strip().splitlines()[0]); say(f'{len(F)} arm F flags · cost 0.25 pt'); say()
ok = F.base.notna(); say(f'F4 parity — base re-simulated on 1-minute bars vs the replay: within 0.5 pt {100*np.mean((F.base[ok]-F.pts[ok]).abs()<=0.5):.1f} % · mean {F.base[ok].mean():+.2f} vs replay {F.pts[ok].mean():+.2f} pt')
if PARITY: sys.exit(0)
def groups(X, col, names, tag, PN):
    res = []
    for k, nm in names:
        x = X[X[col] == k]; o = X[X[col] != k]; per = [x[x.p == p].R.mean() for p in range(3)]; oth = [o[o.p == p].R.mean() for p in range(3)]; n = [int((x.p == p).sum()) for p in range(3)]
        en = all(a >= b for a, b in zip(n, MINN)); v = 'FILTER' if en and all(q < 0 for q in per) else 'SIZE HINT' if en and all(a <= b - 0.15 for a, b in zip(per, oth)) else 'read only' if en else 'too few'; res.append(v)
        say(f'   {nm:30s} ' + ' | '.join(f'{a:+.2f} ({b})' for a, b in zip(per, n)) + ' · the other flags ' + ' | '.join(f'{a:+.2f}' for a in oth) + f'   → {v}')
    V[tag] = 'PASS' if any(v in ('FILTER', 'SIZE HINT') for v in res) else 'FAIL'
# ---------- megacaps ----------
M = pd.read_csv(glob.glob(f'{DB}/mega_1m/*.zst')[0], usecols=['ts_event', 'open', 'high', 'low', 'close', 'volume', 'symbol']); M['d'], M['m'] = et(M.ts_event); M = M[(M.m >= 570) & (M.m < 960)].sort_values(['symbol', 'd', 'm']).reset_index(drop=True)
M['pv'] = (M.high + M.low + M.close) / 3 * M.volume; g = M.groupby(['symbol', 'd']); M['vwap'] = g.pv.cumsum() / g.volume.cumsum(); M['o0'] = g.open.transform('first'); M['c15'] = g.close.shift(15); M['key'] = M.d * 1000 + M.m
SY = sorted(M.symbol.unique()); Fs = F.sort_values('key'); cnt = {k: np.zeros(len(F)) for k in 'abc'}; av = {k: np.zeros(len(F)) for k in 'abc'}
for sy in SY:
    X = M[M.symbol == sy][['key', 'close', 'vwap', 'o0', 'c15']].sort_values('key'); J = pd.merge_asof(Fs[['key', 's']].reset_index(), X, on='key', direction='backward', tolerance=5).set_index('index')
    for k, ref in (('a', 'vwap'), ('b', 'o0'), ('c', 'c15')):
        d_ = (J.close - J[ref]) * J.s; okk = d_.notna(); av[k][J.index[okk]] += 1; cnt[k][J.index[okk & (d_ > 0)]] += 1
FM = F[F.date >= 20180501].copy(); FM['p'] = FM.date.map(P3); say(); say(f'F1. MEGACAP LEADERSHIP at the minute before entry ({len(FM)} flags from 2018-05; periods ' + ' | '.join(PNM) + '; STRONG = ≥ 75 % of the stocks with data on the flag\'s side, WEAK = ≤ 37.5 %; 7 stocks before META\'s 2022 ticker change)')
for k, nm in (('a', 'vs own VWAP'), ('b', 'vs own 09:30 open'), ('c', '15-minute change')):
    sh = pd.Series(np.where(av[k] >= 6, cnt[k] / np.maximum(av[k], 1), np.nan), index=F.index); FM['g'] = sh[FM.index].map(lambda x: -1 if np.isnan(x) else 2 if x >= 0.75 else 0 if x <= 0.375 else 1); say(f'  ({k}) {nm}:')
    groups(FM[FM.g >= 0], 'g', [(2, 'STRONG'), (1, 'MIDDLE'), (0, 'WEAK')], f'F1{k} megacaps {nm}', PNM)
# ---------- ZN ----------
Z = pd.read_csv(glob.glob(f'{DB}/zn_1m/*.zst')[0], usecols=['ts_event', 'open', 'close']); Z['d'], Z['m'] = et(Z.ts_event); Z = Z[(Z.m >= 570) & (Z.m < 960)].sort_values(['d', 'm']).reset_index(drop=True); Z['o0'] = Z.groupby('d').open.transform('first'); Z['key'] = Z.d * 1000 + Z.m
J = pd.merge_asof(Fs[['key', 's']].reset_index(), Z[['key', 'close', 'o0']], on='key', direction='backward', tolerance=5).set_index('index'); Z2 = Z[['key', 'close']].rename(columns={'close': 'c30'}); K = Fs[['key']].reset_index(); K['key'] = K.key - 30
J2 = pd.merge_asof(K.sort_values('key'), Z2, on='key', direction='backward', tolerance=5).set_index('index')
say(); say('F2. THE 10-YEAR NOTE (ZN) at the minute before entry — WITH = ZN price moved the way the flag points')
for nm, chg in (('(a) last 30 minutes', (J.close - J2.c30.reindex(J.index))), ('(b) since 09:30', (J.close - J.o0))):
    x = (chg * J.s).reindex(F.index); F['g'] = x.map(lambda v: -9 if np.isnan(v) else 0 if abs(v) < 1 / 64 else 1 if v > 0 else -1); say(f'  {nm}:')
    groups(F[F.g > -9], 'g', [(1, 'ZN WITH the flag'), (-1, 'ZN AGAINST the flag'), (0, 'ZN flat')], f'F2 ZN {nm}', PN3)
# ---------- F3 ----------
E = pd.read_csv(f'{DB}/edge_lab_filled/cache/ES.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c']); t = pd.to_datetime(E.t, unit='s'); E['d'] = t.dt.strftime('%Y%m%d').astype(int); E['m'] = t.dt.hour * 60 + t.dt.minute; E = E[(E.m >= 570) & (E.m < 960)]
EO = E.groupby('d').o.first(); EC = {T: E[E.m <= T - 1].groupby('d').c.last() for T in (600, 630)}; MO = {T: M[M.m <= T - 1].groupby(['d', 'symbol']).agg(c=('close', 'last'), o=('o0', 'first')) for T in (600, 630)}
rng = []; lab = {}; atr = {}
for d in sorted(DAY):
    g = DAY[d]; A = np.mean(rng[-14:]) if len(rng) >= 14 else None; r = g[:, 2].max() - g[:, 3].min(); rng.append(r)
    if not A: continue
    net = g[-1, 4] - g[0, 1]; cl = (g[-1, 4] - g[:, 3].min()) / r if r > 0 else .5; lab[d] = abs(net) >= 0.6 * r and ((net > 0 and cl >= 0.8) or (net < 0 and cl <= 0.2)); atr[d] = A
say(); say('F3. A TREND-DAY READ FROM OTHER MARKETS (AGREE = NQ moved ≥ 0.25 ATR14 from its open, ≥ 75 % of the megacaps and ES on the same side of their opens)')
for T in (600, 630):
    agree = {}
    for d in atr:
        if d < 20180501: continue
        g = DAY[d]; i = int(np.searchsorted(g[:, 0], T)) - 1
        if i < 5 or d not in EO.index or d not in EC[T].index: continue
        net = g[i, 4] - g[0, 1]; s = np.sign(net)
        try: mm_ = MO[T].loc[d]
        except KeyError: continue
        sh = np.mean((mm_.c - mm_.o) * s > 0) if len(mm_) >= 6 else 0
        agree[d] = bool(abs(net) >= 0.25 * atr[d] and sh >= 0.75 and (EC[T][d] - EO[d]) * s > 0)
    A_ = pd.Series(agree); Lb = pd.Series(lab).reindex(A_.index); pp = A_.index.map(P3)
    say(f'  at {T//60}:{T%60:02d}: AGREE on ' + ' | '.join(f'{100*A_[pp==p].mean():.0f} % of days' for p in range(3)) + ' · ends as a TREND day: AGREE ' + ' | '.join(f'{100*Lb[(pp==p)&A_.values].mean():.0f} %' for p in range(3)) + ' vs all days ' + ' | '.join(f'{100*Lb[pp==p].mean():.0f} %' for p in range(3)))
    X = F[(F.m >= T) & F.date.isin(A_.index)].copy(); X['g'] = X.date.map(A_).astype(int); groups(X, 'g', [(1, f'flags ≥ {T//60}:{T%60:02d} on AGREE days'), (0, 'on the other days')], f'F3 trend read at {T//60}:{T%60:02d}', PNM)
# ---------- F4 report ----------
say(); say('F4. LIMIT ENTRY HALF-WAY BACK (E − 0.5 R, 10 minutes) vs the stop entry — net points per ORIGINAL flag (missed = 0)')
X = F[F.base.notna()]; bn = X.base - COST; vn = np.where(X.tk, X['var'] - COST, 0.0); res = []
for p in range(3):
    mk = (X.p == p).values; tk = X.tk.values & mk; res.append(vn[mk].mean() > bn[mk].mean())
    say(f'   {PN3[p]}: stop entry {bn[mk].mean():+.2f} pt/flag · limit entry {vn[mk].mean():+.2f} pt/flag · filled {100*tk.sum()/mk.sum():.0f} % · per filled trade {vn[tk].mean():+.2f} pt, {np.mean((X["var"].values[tk]-COST)/(0.5*(X.entry-X.stop).abs().values[tk])):+.2f} R on half the risk · flags that never came back earned {bn[mk & ~X.tk.values].mean():+.2f} pt on the stop entry (n {int((mk & ~X.tk.values).sum())})')
V['F4 limit entry'] = 'PASS' if all(res) else 'FAIL'; say(f'   → {V["F4 limit entry"]}')
say(); say('VERDICT: ' + ' · '.join(f'{k} {v}' for k, v in V.items()) + ' → ' + ('PASS' if 'PASS' in V.values() else 'FAIL'))
open(f'{ROOTP}/out/flags_outside_info.txt', 'w').write('\n'.join(L) + '\n')
