#!/usr/bin/env python3
"""flag_on_level.py — research/preregistered/2026-11-25_flag_on_level.md. Read-only research. → out/flag_on_level.txt
The level BEHIND the entry on the arm F flags: the flag rests on a level (ON-LEVEL), the session's FIRST BREAK of it or already RE-CROSSED.
SMOKE=1: trade and class counts only (nothing written, no results)."""
import calendar, os, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/flag_on_level.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
SMOKE = os.environ.get('SMOKE') == '1'; L = []
def say(s=''): L.append(s); print(s, flush=True)

B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
T = B.t.values.astype(np.int64); O = B.o.values; H = B.h.values; Lo = B.l.values; Cl = B.c.values; V = B.v.values.astype(float)
MOD = ((T % 86400) // 60).astype(int)
def ep(d, minute): return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + 60 * minute
def profile(i, j):                                           # POC, VAH, VAL — same as level_skip_trail.py
    h, l, v = H[i:j], Lo[i:j], V[i:j]; lo, hi = l.min(), h.max()
    if hi <= lo or v.sum() <= 0: return np.nan, np.nan, np.nan
    bn = max(0.25, round(Cl[j - 1] * 0.00005 / 0.25) * 0.25); nb = int((hi - lo) / bn) + 1
    a0 = np.clip(((l - lo) / bn).astype(int), 0, nb - 1); b0 = np.clip(((h - lo) / bn).astype(int), 0, nb - 1)
    per = v / (b0 - a0 + 1); d = np.zeros(nb + 1); np.add.at(d, a0, per); np.subtract.at(d, b0 + 1, per); p = np.cumsum(d)[:nb]
    k = int(np.argmax(p)); li = hi_i = k; acc = p[k]; tot = p.sum()
    while acc < 0.70 * tot and (li > 0 or hi_i < nb - 1):
        dn = p[li - 1] if li > 0 else -1.0; up = p[hi_i + 1] if hi_i < nb - 1 else -1.0
        if up >= dn: hi_i += 1; acc += up
        else: li -= 1; acc += dn
    return lo + (k + 0.5) * bn, lo + (hi_i + 1) * bn, lo + li * bn

dk = pd.to_datetime(T // 86400, unit='D'); KEY = (dk.year * 10000 + dk.month * 100 + dk.day).values
m = (MOD >= 570) & (MOD < 960) & (dk.weekday.values < 5)
R0 = pd.DataFrame({'d': KEY[m], 'h': H[m], 'l': Lo[m], 'c': Cl[m], 'mod': MOD[m]}); g = R0.groupby('d')
DAY = pd.DataFrame({'n': g.size(), 'hi': g.h.max(), 'lo': g.l.min(), 'close': g.c.last(), 'm0': g['mod'].first()}); DAY = DAY[(DAY.n >= 350) & (DAY.m0 == 570)].copy()
iso = pd.to_datetime(DAY.index.astype(str), format='%Y%m%d').isocalendar(); DAY['wk'] = iso.year.values * 100 + iso.week.values
DAY['atr'] = (DAY.hi - DAY.lo).rolling(14).mean().shift(1)
WK = DAY.groupby('wk').agg(hi=('hi', 'max'), lo=('lo', 'min')); WKS = list(WK.index); DL = list(DAY.index); POS = {d: i for i, d in enumerate(DL)}
FAMS = ['PD', 'PV', 'ON', 'PW', 'OR', 'VW', 'RN']; STRUCT = ['PD', 'PV', 'ON', 'PW']; DC = {}
def day_levels(d):                                           # the families fixed before 09:30
    if d in DC: return DC[d]
    out = None
    if d in POS and POS[d] > 0 and np.isfinite(DAY.atr.iloc[POS[d]]):
        i = POS[d]; p = DL[i - 1]; p0, p1 = np.searchsorted(T, ep(p, 570)), np.searchsorted(T, ep(p, 960)); poc, vah, val = profile(p0, p1)
        i0 = np.searchsorted(T, ep(d, 570)); n0 = np.searchsorted(T, ep(d, 570) - 930 * 60)
        on = [H[n0:i0].max(), Lo[n0:i0].min()] if i0 - n0 >= 200 else []
        wi = WKS.index(DAY.wk.iloc[i]); pw = [WK.hi.iloc[wi - 1], WK.lo.iloc[wi - 1]] if wi > 0 else []
        out = {'PD': [DAY.hi.iloc[i - 1], DAY.lo.iloc[i - 1], DAY.close.iloc[i - 1]], 'PV': [x for x in (poc, vah, val) if np.isfinite(x)], 'ON': on, 'PW': pw,
               'i0': i0, 'atr': float(DAY.atr.iloc[i])}
    DC[d] = out; return out

F = pd.read_csv(f'{ROOT}/research/programs/out/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
SHIFTS = [0.0] + [s * k for k in (0.25, 0.5, 0.75, 1.0) for s in (1, -1)]      # × ATR14; index 0 = the real levels
rows = []; inside = 0; skipped = 0
for r in F.itertuples():
    d = int(r.date); em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]); dr = 1 if r.side == 'LONG' else -1; R = abs(r.entry - r.stop); dl = day_levels(d)
    i = np.searchsorted(T, ep(d, em))
    if dl is None or R <= 0 or i >= len(T) or T[i] != ep(d, em) or i - dl['i0'] < 1: skipped += 1; continue
    inside += Lo[i] - 1e-9 <= r.entry <= H[i] + 1e-9
    i0 = dl['i0']; fam = {k: list(dl[k]) for k in STRUCT}
    fam['OR'] = [O[i0]] + ([H[i0:i0 + 15].max(), Lo[i0:i0 + 15].min()] if em >= 585 else [])
    vv = np.maximum(V[i0:i], 1.0); fam['VW'] = [float(((H[i0:i] + Lo[i0:i] + Cl[i0:i]) / 3 * vv).sum() / vv.sum())]
    j = max(i - 30, i0); ext = (H[i0:j].max() if dr > 0 else Lo[i0:j].min()) if j > i0 else (-np.inf if dr > 0 else np.inf)   # RTH extreme in the trade's direction up to 30 min before the entry
    rec = {'d': d, 'R': (r.pts - 0.25) / R, 'win': r.pts > 0.25}
    for si, sh in enumerate(SHIFTS):
        off = sh * dl['atr']; sS = sB = False
        for k in FAMS:
            if k == 'RN': b = np.floor((r.entry - off) / 100) * 100 + off; lv = np.array([b - 100, b, b + 100, b + 200])
            else: lv = np.array(fam[k], dtype=float) + off
            x = dr * (r.entry - lv) / R if len(lv) else np.array([])           # > 0: the level is behind the entry
            S = (x >= 0) & (x <= 1.25); Bk = S & (dr * (lv - ext) >= 0) if len(lv) else S              # FIRST BREAK: the session had not traded beyond the level before
            rec[f'S_{k}_{si}'] = bool(S.any()); rec[f'B_{k}_{si}'] = bool(Bk.any())
            if si == 0: rec[f'A_{k}'] = bool(((x < 0) & (x >= -1.25)).any())
            if k in STRUCT:
                sS |= bool(S.any()); sB |= bool(Bk.any())
                if si == 0: rec['near'] = min(rec.get('near', np.inf), float(x[x >= 0].min()) if (x >= 0).any() else np.inf)
        rec[f'S_STRUCT_{si}'] = sS; rec[f'B_STRUCT_{si}'] = sB; rec[f'N_STRUCT_{si}'] = sS and not sB
        rec[f'S_ANY_{si}'] = any(rec[f'S_{k}_{si}'] for k in FAMS)
    rows.append(rec)
X = pd.DataFrame(rows)
P1 = (X.d <= 20191231).values; P2 = (X.d >= 20200101).values; L2 = (X.d >= 20241106).values
READS = [(f'{k} on-level', f'S_{k}') for k in FAMS] + [('STRUCT on-level', 'S_STRUCT'), ('STRUCT first break', 'B_STRUCT'), ('STRUCT re-crossed', 'N_STRUCT'), ('ANY on-level', 'S_ANY')]
say(__doc__.strip().splitlines()[0])
say(f'{len(X)} of {len(F)} list trades used ({skipped} without a prior day / ATR / matching bar); list entry inside the cache entry bar: {100 * inside / max(len(X), 1):.1f} %')
say(f'P1 2010-19 {P1.sum()} · P2 2020-26 {P2.sum()} · L2 2024-11-06 → {L2.sum()}')
if SMOKE:
    for nm, c in READS: k = X[c + '_0'].values; print(f'  {nm:<18} P1 {int((k & P1).sum()):>5}  P2 {int((k & P2).sum()):>5}  L2 {int((k & L2).sum()):>4}')
    raise SystemExit
rng = np.random.default_rng(20261125); Rv = X.R.values
def dropp(k, per):
    a = Rv[per]; n = int((k & per).sum())
    if n == 0 or n == len(a): return 1.0
    obs = Rv[k & per].mean(); sims = np.array([a[rng.choice(len(a), n, replace=False)].mean() for _ in range(5000)]); return float((sims >= obs).mean())
res = []
for nm, c in READS:
    k = X[c + '_0'].values; p1 = dropp(k, P1); p2 = dropp(k, P2)
    sh = [Rv[X[f'{c}_{si}'].values].mean() if X[f'{c}_{si}'].any() else np.nan for si in range(1, 9)]
    res.append(dict(nm=nm, k=k, p1=p1, p2=p2, sh=sh))
order = np.argsort([r['p1'] for r in res]); run = 0.0
for rank, j in enumerate(order): run = max(run, min(1.0, (len(res) - rank) * res[j]['p1'])); res[j]['holm'] = run
def mr(mask): return Rv[mask].mean() if mask.any() else np.nan
say(); say(f'all trades: P1 {mr(P1):+.3f} R · P2 {mr(P2):+.3f} R · L2 {mr(L2):+.3f} R (net, $5 a contract)'); say()
say('read                 | P1 kept n / R  vs rest R  p(Holm) | P2 kept n / R  vs rest R  p     | L2 kept n / R (all)  | real vs 8 shifted | verdict')
npass = 0
for r in res:
    k = r['k']; n1, n2 = int((k & P1).sum()), int((k & P2).sum()); real = mr(k); above = int(np.nansum(real > np.array(r['sh'])))
    ok = (n1 >= 80 and n2 >= 80 and mr(k & P1) > mr(~k & P1) and r['holm'] <= 0.05 and mr(k & P2) > mr(~k & P2) and r['p2'] <= 0.05
          and mr(k & L2) >= mr(L2) and above >= 7)
    npass += ok
    say(f"{r['nm']:<20} | {n1:>4} {mr(k & P1):+.3f}  {mr(~k & P1):+.3f}  {r['p1']:.3f} ({r['holm']:.2f}) | {n2:>4} {mr(k & P2):+.3f}  {mr(~k & P2):+.3f}  {r['p2']:.3f} | "
        f"{int((k & L2).sum()):>3} {mr(k & L2):+.3f} ({mr(L2):+.3f}) | {real:+.3f} > {above}/8 (shifted mean {np.nanmean(r['sh']):+.3f}) | {'PASS' if ok else 'FAIL'}")
yrs = (X.d.max() // 10000 - X.d.min() // 10000) + 1
say(); say('kept set, 2010-26: trades a year · win rate · total R (all trades: ' f'{len(X) / yrs:.0f} a year, win {100 * X.win.mean():.0f} %, total {Rv.sum():+.0f} R)')
for r in res: k = r['k']; say(f"  {r['nm']:<20} {k.sum() / yrs:>5.0f} a year · win {100 * X.win.values[k].mean() if k.any() else 0:.0f} % · total {Rv[k].sum():+.0f} R")
say(); say('mirror class — level 0-1.25 R AHEAD of the entry (kept n / R, P1 · P2):')
for k_ in FAMS: a = X[f'A_{k_}'].values; say(f'  {k_}: {int((a & P1).sum())} {mr(a & P1):+.3f} · {int((a & P2).sum())} {mr(a & P2):+.3f}')
say(); say('net R by distance of the nearest STRUCT level behind the entry (n / R, P1 · P2):')
for lo_, hi_ in ((0, 0.5), (0.5, 1.25), (1.25, 3), (3, 6), (6, 1e9)):
    b = ((X.near >= lo_) & (X.near < hi_)).values; say(f'  {lo_:>4} – {hi_ if hi_ < 1e9 else "more":<4} R: {int((b & P1).sum())} {mr(b & P1):+.3f} · {int((b & P2).sum())} {mr(b & P2):+.3f}')
b = np.isinf(X.near.values); say(f'  none behind : {int((b & P1).sum())} {mr(b & P1):+.3f} · {int((b & P2).sum())} {mr(b & P2):+.3f}')
say(); say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of {len(res)} reads pass all five checks'
           + ('' if npass else '; a level under the flag (resting on it, first retest of a broken level, or a re-crossed one) does not separate better arm F flags'))
open(OUT, 'w').write('\n'.join(L) + '\n')
