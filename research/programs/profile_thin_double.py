#!/usr/bin/env python3
"""profile_thin_double.py — research/preregistered/2026-11-24_profile_thin_double.md. Read-only research. → out/profile_thin_double.txt
Thin / fat (value-area width ÷ range) and double-distribution NY volume profiles, yesterday's and the developing one, on the current trades.
SMOKE=1: shape frequencies only (no trade results, nothing written)."""
import calendar, math, os, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/profile_thin_double.txt'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
PV = [('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)]; NB = 30
L = []
def say(s=''): L.append(s); print(s, flush=True)

B = pd.read_csv(f'{CACHE}/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
T = B.t.values.astype(np.int64); H = B.h.values; Lo = B.l.values; Cl = B.c.values; Op = B.o.values; V = B.v.values.astype(float)
def ep(date, minute):
    d = int(date); return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + 60 * minute

def shape(a, b):
    """(WIDTH, DOUBLE) of the volume profile over bars with a <= t < b; (nan, nan) when the window is too small"""
    i, j = np.searchsorted(T, a), np.searchsorted(T, b)
    if j - i < 25: return np.nan, np.nan
    h, l, v = H[i:j], Lo[i:j], V[i:j]; lo, hi = l.min(), h.max()
    if hi <= lo or v.sum() <= 0: return np.nan, np.nan
    w = (hi - lo) / NB; a0 = np.clip(((l - lo) / w).astype(int), 0, NB - 1); b0 = np.clip(((h - lo) / w).astype(int), 0, NB - 1)
    per = v / (b0 - a0 + 1); d = np.zeros(NB + 1); np.add.at(d, a0, per); np.subtract.at(d, b0 + 1, per); p = np.cumsum(d)[:NB]
    k = int(np.argmax(p)); lo_i = hi_i = k; acc = p[k]; tot = p.sum()
    while acc < 0.70 * tot and (lo_i > 0 or hi_i < NB - 1):
        dn = p[lo_i - 1] if lo_i > 0 else -1.0; up = p[hi_i + 1] if hi_i < NB - 1 else -1.0
        if up >= dn: hi_i += 1; acc += up
        else: lo_i -= 1; acc += dn
    width = (hi_i - lo_i + 1) / NB
    s = np.convolve(p, np.ones(3) / 3, mode='same'); top = s.max(); dbl = 0.0
    pk = [x for x in range(NB) if s[x] >= 0.60 * top and (x == 0 or s[x] >= s[x - 1]) and (x == NB - 1 or s[x] >= s[x + 1])]
    for x in pk:
        for y in pk:
            if y - x >= 8 and s[x + 1:y].min() <= 0.50 * min(s[x], s[y]): dbl = 1.0
    return width, dbl

# ---- day table
mod = (T % 86400) // 60; dk = pd.to_datetime(T // 86400, unit='D'); key = (dk.year * 10000 + dk.month * 100 + dk.day).values
m = (mod >= 570) & (mod < 960) & (dk.weekday.values < 5)
R = pd.DataFrame({'d': key[m], 'h': H[m], 'l': Lo[m], 'c': Cl[m], 'o': Op[m], 'mod': mod[m]}); g = R.groupby('d')
DAY = pd.DataFrame({'n': g.size(), 'rng': g.h.max() - g.l.min(), 'close': g.c.last(), 'open': g.o.first(), 'm0': g['mod'].first()})
DAY = DAY[(DAY.n >= 350) & (DAY.m0 == 570)].copy(); DAY['atr'] = DAY.rng.rolling(14).mean().shift(1)
full = [shape(ep(d, 570), ep(d, 960)) for d in DAY.index]; first = [shape(ep(d, 570), ep(d, 600)) for d in DAY.index]
DAY['W'] = [x[0] for x in full]; DAY['D'] = [x[1] for x in full]; DAY['W30'] = [x[0] for x in first]; DAY['D30'] = [x[1] for x in first]
DAY['A1'] = DAY.W.shift(1); DAY['A2'] = DAY.D.shift(1); DAY['rel'] = DAY.rng / DAY.atr; DAY['oneway'] = (DAY.close - DAY.open).abs() / DAY.rng
DAY = DAY[DAY.atr > 0].copy()

if os.environ.get('SMOKE'):
    for lab, a, z in PV:
        s = DAY[(DAY.index >= a) & (DAY.index <= z)]
        print(f'{lab}: days {len(s)} · full-day WIDTH thirds {s.W.quantile(1 / 3):.3f} / {s.W.quantile(2 / 3):.3f} median {s.W.median():.3f} · DOUBLE {100 * s.D.mean():.1f} % ·'
              f' first half hour WIDTH median {s.W30.median():.3f} DOUBLE {100 * s.D30.mean():.1f} %')
    raise SystemExit

def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3: return 0.0
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); return (a.mean() - b.mean()) / se if se > 0 else 0.0

def leg(path):
    t = pd.read_csv(path); t = t[t.stop_pts > 0].copy(); t['R'] = t.net_pts / t.stop_pts; t['date'] = t.date.astype(int)
    t['emin'] = (t.entry_epoch.astype(np.int64) % 86400) // 60; return t[['date', 'R', 'emin']]
fl = pd.read_csv(f'{ROOT}/research/programs/inputs_20261122/flags_filled.csv', header=None).iloc[:, :12]
fl.columns = ['date', 'why', 'sd', 'hhmm', 'entry_px', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
fl['risk'] = (fl.entry_px - fl.stop).abs(); fl = fl[fl.risk > 0].copy(); fl['R'] = (fl.pts - 0.25) / fl.risk; fl['emin'] = [int(h[:2]) * 60 + int(h[3:]) for h in fl.hhmm]
BOOKS = {'HOLD': leg(f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'FLAGS': fl[['date', 'R', 'emin']],
         'GOR': leg(f'{ROOT}/data/readiness/reports/gap_or_retest__full.wf_trades.csv'), 'CASC': leg(f'{ROOT}/data/readiness/reports/so_cascade__full.wf_trades.csv')}
NAMES = {'A1': 'A1 yesterday WIDTH (thin − fat)', 'A2': 'A2 yesterday DOUBLE', 'B1': 'B1 developing WIDTH (thin − fat)', 'B2': 'B2 developing DOUBLE'}
say('Thin / double NY volume profiles on the current setups — research/preregistered/2026-11-24_profile_thin_double.md')
say('WIDTH = value-area (70 %) width ÷ range; mean R per trade, counts in brackets.'); say()
CELLS = []
for bk, t0 in BOOKS.items():
    t = t0[t0.date.isin(DAY.index)].join(DAY[['A1', 'A2']], on='date').reset_index(drop=True)
    dv = [shape(ep(d, 570), ep(d, int(e))) if e >= 600 else (np.nan, np.nan) for d, e in zip(t.date, t.emin)]
    t['B1'] = [x[0] for x in dv]; t['B2'] = [x[1] for x in dv]
    say(f'== {bk}: {len(t)} trades, {int((t.emin >= 600).sum())} entered at 10:00 or later — R/trade ' + ', '.join(f'{lab} {t.R[(t.date >= a) & (t.date <= z)].mean():+.3f}' for lab, a, z in PV))
    for k in ['A1', 'A2', 'B1', 'B2']:
        x = t[k]
        if k in ('A2', 'B2'): hi, lo = x == 1, x == 0; tag = 'YES − NO'
        else:
            fit = x[t.date <= 20191231].dropna(); q1, q2 = fit.quantile(1 / 3), fit.quantile(2 / 3); hi, lo = x >= q2, x <= q1; tag = f'cuts {q1:.3f} / {q2:.3f} HIGH − LOW'
        ok = True; parts = []; signs = []
        for (lab, a, z), nd in zip(PV, (20, 20, 10)):
            p = (t.date >= a) & (t.date <= z); A, Bq = t.R[p & hi], t.R[p & lo]
            if len(A) < nd or len(Bq) < nd: ok = False
            dlt = (A.mean() - Bq.mean()) if len(A) and len(Bq) else 0.0; signs.append(np.sign(dlt))
            parts.append(f'{lab} {A.mean() if len(A) else 0:+.3f} ({len(A)}) vs {Bq.mean() if len(Bq) else 0:+.3f} ({len(Bq)}) Δ {dlt:+.3f}')
        p2 = t.date >= 20200101; tv = welch(t.R[p2 & hi], t.R[p2 & lo]); same = abs(sum(signs)) == 3
        CELLS.append([f'{bk} {k}', ok, same, tv, f'  {NAMES[k]:32s} {tag:30s} | ' + ' | '.join(parts) + f' | t {tv:+.2f}'])
say()
ps = [math.erfc(abs(c[3]) / math.sqrt(2)) for c in CELLS]; order = np.argsort(ps); adj = [1.0] * len(ps); run = 0.0
for rank, i in enumerate(order): run = max(run, min(1.0, ps[i] * (len(ps) - rank))); adj[i] = run
say(f'== {len(CELLS)} cells'); passed = []
for c, pa in zip(CELLS, adj):
    good = c[1] and c[2] and abs(c[3]) >= 2 and pa < 0.05
    if good: passed.append(c[0])
    say(f'{c[0]:9s}' + c[4] + f' | Holm p {pa:.2f} | {"too few" if not c[1] else ("same sign" if c[2] else "sign flips")} → {"PASS (candidate)" if good else "FAIL"}')

say(); say('== Description — NY days: share of days · today range ÷ ATR14 · |close − open| ÷ range (how one-way the day was)')
fit = DAY[DAY.index <= 20191231]; a1, a2 = fit.A1.quantile(1 / 3), fit.A1.quantile(2 / 3); w1, w2 = fit.W30.quantile(1 / 3), fit.W30.quantile(2 / 3)
GR = {'all days': pd.Series(True, index=DAY.index), f'yesterday FAT (WIDTH ≤ {a1:.2f})': DAY.A1 <= a1, f'yesterday THIN (WIDTH ≥ {a2:.2f})': DAY.A1 >= a2, 'yesterday DOUBLE': DAY.A2 == 1,
      f'09:30-09:59 FAT (WIDTH ≤ {w1:.2f})': DAY.W30 <= w1, f'09:30-09:59 THIN (WIDTH ≥ {w2:.2f})': DAY.W30 >= w2, '09:30-09:59 DOUBLE': DAY.D30 == 1}
for nm, msk in GR.items():
    parts = []
    for lab, a, z in PV:
        al = DAY[(DAY.index >= a) & (DAY.index <= z)]; s = al[msk[al.index]]
        parts.append(f'{lab} {100 * len(s) / max(len(al), 1):3.0f} % range {s.rel.mean():.2f} one-way {s.oneway.mean():.2f}')
    say(f'  {nm:32s} ' + ' | '.join(parts))
say()
say(f'VERDICT: {len(passed)} of {len(CELLS)} cells PASS' + (' — ' + ' · '.join(passed) if passed else ' — neither a thin / fat nor a double-distribution NY profile (yesterday\'s or the developing one) sorts the current setups') + ' · description printed')
open(OUT, 'w').write('\n'.join(L) + '\n')
