#!/usr/bin/env python3
"""energy_battery.py — research/preregistered/2026-11-24_energy_battery.md. Read-only research. → out/energy_battery.txt
Energy / compression / session reads as single pre-fixed splits on the 10:00 hold and the arm F flags, + two descriptions."""
import calendar, math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/energy_battery.txt'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
PH = [('2011-19', 20110101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)]
PF = [('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)]
L = []
def say(s=''): L.append(s); print(s, flush=True)

NQ = pd.read_csv(f'{CACHE}/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
ES = pd.read_csv(f'{CACHE}/ES.csv', header=None, usecols=[0, 4], names=['t', 'c'])
T = NQ.t.values.astype(np.int64); H = NQ.h.values; Lo = NQ.l.values; Cl = NQ.c.values; Op = NQ.o.values
TE = ES.t.values.astype(np.int64); CE = ES.c.values

def ep(date, minute):                                   # ET wall-clock epoch of a date + minute of day
    d = int(date); return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + 60 * minute

def rng(a, b):                                          # high − low over bars with a <= t < b (NaN if < 5 bars)
    i, j = np.searchsorted(T, a), np.searchsorted(T, b)
    return float(H[i:j].max() - Lo[i:j].min()) if j - i >= 5 else np.nan

def last_close(t, c, at, tol=180):                      # close of the last bar with time < at, at most tol seconds older
    i = np.searchsorted(t, at) - 1
    return float(c[i]) if i >= 0 and at - t[i] <= tol + 60 else np.nan

# ---- day table (RTH days with >= 350 bars)
mod = (T % 86400) // 60; dk = pd.to_datetime(T // 86400, unit='D'); key = (dk.year * 10000 + dk.month * 100 + dk.day).values
wd = dk.weekday.values; m = (mod >= 570) & (mod < 960) & (wd < 5)
R = pd.DataFrame({'d': key[m], 'h': H[m], 'l': Lo[m], 'c': Cl[m], 'o': Op[m], 'mod': mod[m]})
g = R.groupby('d'); DAY = pd.DataFrame({'n': g.size(), 'rng': g.h.max() - g.l.min(), 'close': g.c.last(), 'open': g.o.first(), 'm0': g['mod'].first()})
DAY = DAY[(DAY.n >= 350) & (DAY.m0 == 570)].copy()
DAY['atr'] = DAY.rng.rolling(14).mean().shift(1); DAY['prng'] = DAY.rng.shift(1); DAY['pclose'] = DAY.close.shift(1)
DAY['nr7'] = DAY.prng <= DAY.rng.shift(1).rolling(7).min()
DAY = DAY[DAY.atr > 0]

def feats(date, entry, side):
    """reads for one trade entered at epoch `entry` (bars before the entry minute only)"""
    if date not in DAY.index: return None
    D = DAY.loc[date]; A = D.atr; d0 = ep(date, 0)
    nq1, nq0 = last_close(T, Cl, entry), last_close(T, Cl, entry - 1800); es1, es0 = last_close(TE, CE, entry), last_close(TE, CE, entry - 1800)
    ldn1, ldn0 = last_close(T, Cl, ep(date, 480)), last_close(T, Cl, ep(date, 180))
    lead = (nq1 / nq0 - es1 / es0) * side if min(nq0, es0) > 0 else np.nan
    return dict(E1=rng(ep(date, 570), entry) / A, E1b=rng(d0 - 6 * 3600, entry) / A, E2=rng(d0 - 6 * 3600, ep(date, 570)) / A,
                E3a=D.prng / A, E3b=float(bool(D.nr7)), E6=float((ldn1 - ldn0) * side > 0) if not np.isnan(ldn1 - ldn0) else np.nan,
                E7=float(lead > 0) if not np.isnan(lead) else np.nan)

def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3: return 0.0
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); return (a.mean() - b.mean()) / se if se > 0 else 0.0

CELLS = []                                              # (label, same sign + counts ok, t on 2020-26, line)
def cell(book, t, per, name, col, kind):
    x = t[col]; ok = True; parts = []; signs = []
    if kind == 'terc':
        fit = x[(t.date >= per[0][1]) & (t.date <= per[0][2])].dropna(); q1, q2 = fit.quantile(1 / 3), fit.quantile(2 / 3)
        hi, lo = x >= q2, x <= q1; tag = f'cuts {q1:.3f} / {q2:.3f}  HIGH − LOW'
    else:
        hi, lo = x == 1, x == 0; tag = 'YES − NO'
    for i, (lab, a, z) in enumerate(per):
        p = (t.date >= a) & (t.date <= z); A, B = t.R[p & hi], t.R[p & lo]; need = 10 if i == 2 else 20
        if len(A) < need or len(B) < need: ok = False
        d = (A.mean() - B.mean()) if len(A) and len(B) else 0.0; signs.append(np.sign(d))
        parts.append(f'{lab} {A.mean() if len(A) else 0:+.3f} ({len(A)}) vs {B.mean() if len(B) else 0:+.3f} ({len(B)}) Δ {d:+.3f}')
    p2 = t.date >= 20200101; tt = welch(t.R[p2 & hi], t.R[p2 & lo]); same = ok and abs(sum(signs)) == 3
    line = f'  {book:5s} {name:34s} {tag:32s} | ' + ' | '.join(parts) + f' | t(2020-26) {tt:+.2f}'
    CELLS.append([f'{book} {name}', same, tt, line])

# ---- trades
hold = pd.read_csv(f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv')
hold = hold[hold.stop_pts > 0].copy(); hold['R'] = hold.net_pts / hold.stop_pts; hold['date'] = hold.date.astype(int)
hold['entry'] = [ep(d, 600) for d in hold.date]; hold['side'] = hold.dir.astype(int)
cols = ['date', 'why', 'sd', 'hhmm', 'entry_px', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
fl = pd.read_csv(f'{ROOT}/research/programs/inputs_20261122/flags_filled.csv', header=None).iloc[:, :12].set_axis(cols, axis=1)
fl['risk'] = (fl.entry_px - fl.stop).abs(); fl = fl[fl.risk > 0].copy(); fl['R'] = (fl.pts - 0.25) / fl.risk
fl['side'] = np.where(fl.sd == 'LONG', 1, -1); fl['entry'] = [ep(d, int(h[:2]) * 60 + int(h[3:])) for d, h in zip(fl.date, fl.hhmm)]

def attach(t):
    F = [feats(int(d), int(e), int(s)) for d, e, s in zip(t.date, t.entry, t.side)]
    keep = [f is not None for f in F]; t = t[keep].reset_index(drop=True)
    return pd.concat([t, pd.DataFrame([f for f in F if f is not None])], axis=1)
hold = attach(hold); fl = attach(fl)

say('Energy / compression / session reads on the two hand trades — research/preregistered/2026-11-24_energy_battery.md')
say(f'HOLD {len(hold)} trades, R/trade ' + ', '.join(f'{lab} {hold.R[(hold.date >= a) & (hold.date <= z)].mean():+.3f}' for lab, a, z in PH))
say(f'FLAGS {len(fl)} trades, R/trade ' + ', '.join(f'{lab} {fl.R[(fl.date >= a) & (fl.date <= z)].mean():+.3f}' for lab, a, z in PF)); say()
NAMES = {'E1': 'E1 range used RTH / ATR', 'E1b': 'E1b range used since 18:00 / ATR', 'E2': 'E2 overnight range / ATR', 'E3a': 'E3a prior-day range / ATR',
         'E3b': 'E3b NR7 yesterday', 'E6': 'E6 London agrees', 'E7': 'E7 NQ leads ES (30 min)'}
for k in ['E1', 'E1b', 'E2', 'E3a', 'E3b', 'E6', 'E7']: cell('HOLD', hold, PH, NAMES[k], k, 'terc' if k in ('E1', 'E1b', 'E2', 'E3a') else 'yn')
for k in ['E1', 'E1b', 'E3a', 'E3b', 'E7']: cell('FLAGS', fl, PF, NAMES[k], k, 'terc' if k in ('E1', 'E1b', 'E3a') else 'yn')
# Holm over all cells on the two-sided normal p of the 2020-26 t
ps = [math.erfc(abs(c[2]) / math.sqrt(2)) for c in CELLS]; order = np.argsort(ps); adj = [1.0] * len(ps); run = 0.0
for rank, i in enumerate(order): run = max(run, min(1.0, ps[i] * (len(ps) - rank))); adj[i] = run
say(f'== {len(CELLS)} cells (mean R per trade; counts in brackets)'); verdicts = []
for c, pa in zip(CELLS, adj):
    ok = c[1] and abs(c[2]) >= 2 and pa < 0.05; verdicts.append((c[0], ok))
    say(c[3] + f' | Holm p {pa:.2f} | same sign {"yes" if c[1] else "no"} → {"PASS (candidate)" if ok else "FAIL"}')

# ---- D1 compression → expansion (description)
say(); say('== D1 does compression release? NQ RTH days — today range / ATR14 (mean, median) and 10:00-16:00 range / ATR14 (mean)')
X = DAY.copy(); X['rel'] = X.rng / X.atr
X['on'] = [rng(ep(d, 0) - 6 * 3600, ep(d, 570)) / a for d, a in zip(X.index, X.atr)]
X['or30'] = [rng(ep(d, 570), ep(d, 600)) / a for d, a in zip(X.index, X.atr)]
X['rest'] = [rng(ep(d, 600), ep(d, 960)) / a for d, a in zip(X.index, X.atr)]; X['prel'] = X.prng / X.atr
fitd = X[X.index <= 20191231]; G = {'all days': pd.Series(True, index=X.index), 'after NR7': X.nr7,
     'prior range low third': X.prel <= fitd.prel.quantile(1 / 3), 'overnight range low third': X.on <= fitd.on.quantile(1 / 3),
     'overnight range high third': X.on >= fitd.on.quantile(2 / 3), '09:30-09:59 range low third': X.or30 <= fitd.or30.quantile(1 / 3),
     '09:30-09:59 range high third': X.or30 >= fitd.or30.quantile(2 / 3)}
for nm, msk in G.items():
    parts = []
    for lab, a, z in PF:
        s = X[(X.index >= a) & (X.index <= z) & msk]
        parts.append(f'{lab} n {len(s):4d} day {s.rel.mean():.2f} / {s.rel.median():.2f}  rest {s.rest.mean():.2f}')
    say(f'  {nm:30s} ' + ' | '.join(parts))

# ---- D2 gap-fill odds by time (description)
say(); say('== D2 gap-fill odds by time — |gap| ≥ 0.10 ATR14, 09:30 open vs prior RTH close; filled = price trades back to the prior close')
rows = []
for d, D in DAY.iterrows():
    if not D.pclose > 0: continue
    gap = (D.open - D.pclose) / D.atr
    if abs(gap) < 0.10: continue
    i, j = np.searchsorted(T, ep(d, 570)), np.searchsorted(T, ep(d, 960)); mm = (T[i:j] % 86400) // 60
    hit = (Lo[i:j] <= D.pclose) if gap > 0 else (H[i:j] >= D.pclose); f = int(mm[hit][0]) if hit.any() else 9999
    rows.append((d, abs(gap), f))
Gp = pd.DataFrame(rows, columns=['d', 'gap', 'fill'])
for lab, a, z in PF:
    say(f'  {lab}')
    for bl, lo_, hi_ in (('0.10-0.25 ATR', 0.10, 0.25), ('0.25-0.50 ATR', 0.25, 0.50), ('> 0.50 ATR', 0.50, 99)):
        s = Gp[(Gp.d >= a) & (Gp.d <= z) & (Gp.gap >= lo_) & (Gp.gap < hi_)]
        if not len(s): continue
        o10, o12 = s[s.fill >= 600], s[s.fill >= 720]
        say(f'    {bl:14s} n {len(s):4d} | filled by 10:00 {100 * (s.fill < 600).mean():3.0f} %  12:00 {100 * (s.fill < 720).mean():3.0f} %  16:00 {100 * (s.fill < 960).mean():3.0f} %'
            f' | still open at 10:00 → filled by 16:00 {100 * (o10.fill < 960).mean() if len(o10) else 0:3.0f} % (n {len(o10)}) | open at 12:00 → {100 * (o12.fill < 960).mean() if len(o12) else 0:3.0f} % (n {len(o12)})')
say()
npass = sum(1 for _, ok in verdicts if ok)
say(f'VERDICT: {npass} of {len(verdicts)} cells PASS' + (' — ' + ' · '.join(n for n, ok in verdicts if ok) if npass else ' — every energy / compression / session read FAILS on the hold and the flags') + ' · D1, D2 description')
open(OUT, 'w').write('\n'.join(L) + '\n')
