#!/usr/bin/env python3
"""gap_build.py — research/preregistered/2026-11-24_gap_build.md. Read-only research. → out/gap_build.txt
How the gap was built (overnight volume distribution, overnight / pre-market / opening aggressor flow) as splits of the current trades.
SMOKE=1: print feature coverage only (no trade results, nothing written)."""
import calendar, math, os, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/gap_build.txt'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
PV = [('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)]
PO = [('2023-24', 20230101, 20241231), ('2025-26', 20250101, 20261231)]
L = []
def say(s=''): L.append(s); print(s, flush=True)

B = pd.read_csv(f'{CACHE}/NQ.csv', header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'])
T = B.t.values.astype(np.int64); H = B.h.values; Lo = B.l.values; Cl = B.c.values; Op = B.o.values
V = B.v.values.astype(float); BV = B.bv.values.astype(float); TP = (H + Lo + Cl) / 3.0

def ep(date, minute):
    d = int(date); return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + 60 * minute
def sl(a, b): return np.searchsorted(T, a), np.searchsorted(T, b)

def delta_share(i, j):
    """aggressor delta / volume over bars i..j, NaN when the window has no aggressor data"""
    v, bv = V[i:j].sum(), BV[i:j].sum()
    return (2 * bv - v) / v if v > 0 and bv > 0.3 * v else np.nan

# ---- day table: RTH days, ATR14, gap
mod = (T % 86400) // 60; dk = pd.to_datetime(T // 86400, unit='D'); key = (dk.year * 10000 + dk.month * 100 + dk.day).values
m = (mod >= 570) & (mod < 960) & (dk.weekday.values < 5)
R = pd.DataFrame({'d': key[m], 'h': H[m], 'l': Lo[m], 'c': Cl[m], 'o': Op[m], 'mod': mod[m]}); g = R.groupby('d')
DAY = pd.DataFrame({'n': g.size(), 'rng': g.h.max() - g.l.min(), 'close': g.c.last(), 'open': g.o.first(), 'm0': g['mod'].first()})
DAY = DAY[(DAY.n >= 350) & (DAY.m0 == 570)].copy()
DAY['atr'] = DAY.rng.rolling(14).mean().shift(1); DAY['pclose'] = DAY.close.shift(1); DAY = DAY[(DAY.atr > 0) & (DAY.pclose > 0)].copy()
DAY['gap'] = (DAY.open - DAY.pclose) / DAY.atr

rows = []
for d, D in DAY.iterrows():
    f = dict(d=d, V1=np.nan, V2=np.nan, pm=np.nan, V4=np.nan, O1=np.nan, O2=np.nan, O3=np.nan, fill=np.nan, side_close=np.nan, drift=np.nan)
    sg = np.sign(D.gap); gp = D.open - D.pclose; d0 = ep(d, 0)
    i, j = sl(d0 - 6 * 3600, ep(d, 570))
    if j - i >= 200:
        v = V[i:j]; p = TP[i:j]; tot = v.sum()
        k, _ = sl(ep(d, 480), ep(d, 570)); f['pm'] = V[k:j].sum()
        if abs(D.gap) >= 0.10 and tot > 0:
            f['V1'] = v[sg * (p - (D.pclose + D.open) / 2) > 0].sum() / tot
            w = D.atr / 40; b = np.floor(p / w).astype(np.int64); u, inv = np.unique(b, return_inverse=True)
            poc = (u[np.argmax(np.bincount(inv, weights=v))] + 0.5) * w; f['V2'] = (poc - D.pclose) / gp
            if k > i and ep(d, 480) - T[k - 1] <= 600: f['V4'] = (D.open - Cl[k - 1]) / gp
            x = delta_share(i, j); f['O1'] = float(x * sg > 0) if not np.isnan(x) else np.nan
            f['O2'] = sg * delta_share(k, j)
            a, z = sl(ep(d, 570), ep(d, 575)); f['O3'] = sg * delta_share(a, z)
            a, z = sl(ep(d, 570), ep(d, 960))
            f['fill'] = float(((Lo[a:z] <= D.pclose) if sg > 0 else (H[a:z] >= D.pclose)).any())
            f['side_close'] = float((D.close - D.open) * sg > 0); f['drift'] = (D.close - D.open) * sg / D.atr
    rows.append(f)
F = pd.DataFrame(rows).set_index('d'); F['V3'] = F.pm / F.pm.rolling(20, min_periods=20).mean().shift(1)
F.loc[F.V1.isna(), 'V3'] = np.nan; DAY = DAY.join(F)

if os.environ.get('SMOKE'):
    print(f'days {len(DAY)}, gap days (|gap| >= 0.10) {(DAY.gap.abs() >= 0.10).sum()}')
    for c in ['V1', 'V2', 'V3', 'V4', 'O1', 'O2', 'O3']:
        s = DAY[c].dropna(); print(f'  {c}: n {len(s)}  first {s.index.min()} last {s.index.max()}  quantiles ' + ' '.join(f'{q:.3f}' for q in s.quantile([.05, 1 / 3, .5, 2 / 3, .95])))
    raise SystemExit

def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3: return 0.0
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); return (a.mean() - b.mean()) / se if se > 0 else 0.0

# ---- trades (with the gap, on gap days)
def leg(path):
    t = pd.read_csv(path); t = t[t.stop_pts > 0].copy(); t['R'] = t.net_pts / t.stop_pts; t['date'] = t.date.astype(int); t['side'] = t.dir.astype(int)
    t['emin'] = (t.entry_epoch.astype(np.int64) % 86400) // 60; return t[['date', 'side', 'R', 'emin']]
fl = pd.read_csv(f'{ROOT}/research/programs/inputs_20261122/flags_filled.csv', header=None).iloc[:, :12]
fl.columns = ['date', 'why', 'sd', 'hhmm', 'entry_px', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
fl['risk'] = (fl.entry_px - fl.stop).abs(); fl = fl[fl.risk > 0].copy(); fl['R'] = (fl.pts - 0.25) / fl.risk; fl['side'] = np.where(fl.sd == 'LONG', 1, -1)
fl['emin'] = [int(h[:2]) * 60 + int(h[3:]) for h in fl.hhmm]
BOOKS = {'HOLD': leg(f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'FLAGS': fl[['date', 'side', 'R', 'emin']],
         'GOR': leg(f'{ROOT}/data/readiness/reports/gap_or_retest__full.wf_trades.csv'), 'CASC': leg(f'{ROOT}/data/readiness/reports/so_cascade__full.wf_trades.csv')}
NAMES = {'V1': 'V1 gap acceptance (ON volume)', 'V2': 'V2 overnight POC place', 'V3': 'V3 pre-market relative volume', 'V4': 'V4 late gap (after 08:00)',
         'O1': 'O1 overnight delta agrees', 'O2': 'O2 pre-market delta with gap', 'O3': 'O3 opening 5-min delta with gap'}
say('How the gap was built, on the current trades — research/preregistered/2026-11-24_gap_build.md')
say('Only trades WITH the gap on days with |gap| ≥ 0.10 ATR14. Mean R per trade, counts in brackets.'); say()
CELLS = []
for bk, t0 in BOOKS.items():
    t = t0.join(DAY[['gap', 'V1', 'V2', 'V3', 'V4', 'O1', 'O2', 'O3']], on='date'); n0 = len(t)
    t = t[(t.gap.abs() >= 0.10) & (np.sign(t.gap) == t.side)].reset_index(drop=True)
    say(f'== {bk}: {len(t)} of {n0} trades are with a gap ≥ 0.10 ATR — R/trade ' + ', '.join(f'{lab} {t.R[(t.date >= a) & (t.date <= z)].mean():+.3f}' for lab, a, z in PV)
        + f' | with aggressor data: {int(t.O2.notna().sum())}')
    for k in ['V1', 'V2', 'V3', 'V4', 'O1', 'O2', 'O3']:
        per = PV if k[0] == 'V' else PO; tt_ = t[t.emin >= 575] if k == 'O3' else t; x = tt_[k]; need = (20, 20, 10) if k[0] == 'V' else (15, 15)
        if k == 'O1': hi, lo = x == 1, x == 0; tag = 'YES − NO'
        else:
            fit = x[(tt_.date >= per[0][1]) & (tt_.date <= per[0][2])].dropna()
            q1, q2 = (fit.quantile(1 / 3), fit.quantile(2 / 3)) if len(fit) >= 6 else (np.nan, np.nan); hi, lo = x >= q2, x <= q1; tag = f'cuts {q1:+.3f} / {q2:+.3f} HIGH − LOW'
        ok = True; parts = []; signs = []
        for (lab, a, z), nd in zip(per, need):
            p = (tt_.date >= a) & (tt_.date <= z); A, Bq = tt_.R[p & hi], tt_.R[p & lo]
            if len(A) < nd or len(Bq) < nd: ok = False
            dlt = (A.mean() - Bq.mean()) if len(A) and len(Bq) else 0.0; signs.append(np.sign(dlt))
            parts.append(f'{lab} {A.mean() if len(A) else 0:+.3f} ({len(A)}) vs {Bq.mean() if len(Bq) else 0:+.3f} ({len(Bq)}) Δ {dlt:+.3f}')
        p2 = tt_.date >= (20200101 if k[0] == 'V' else 20230101); tv = welch(tt_.R[p2 & hi], tt_.R[p2 & lo]); same = abs(sum(signs)) == len(per)
        CELLS.append([f'{bk} {k}', ok, same, tv, f'  {NAMES[k]:32s} {tag:34s} | ' + ' | '.join(parts) + f' | t {tv:+.2f}'])
    say()
ps = [math.erfc(abs(c[3]) / math.sqrt(2)) for c in CELLS]; order = np.argsort(ps); adj = [1.0] * len(ps); run = 0.0
for rank, i in enumerate(order): run = max(run, min(1.0, ps[i] * (len(ps) - rank))); adj[i] = run
say(f'== {len(CELLS)} cells'); passed = []
for c, pa in zip(CELLS, adj):
    good = c[1] and c[2] and abs(c[3]) >= 2 and pa < 0.05
    if good: passed.append(c[0])
    say(f'{c[0]:9s}' + c[4] + f' | Holm p {pa:.2f} | {"too few" if not c[1] else ("same sign" if c[2] else "sign flips")} → {"PASS (candidate)" if good else "FAIL"}')

# ---- description
say(); say('== Description — gap days (|gap| ≥ 0.10 ATR): gap filled by 16:00 / closes beyond the open on the gap side / mean (close − open) × gap sign ÷ ATR')
G = DAY[DAY.gap.abs() >= 0.10]; f1 = G[G.index <= 20191231].V1.dropna(); c1, c2 = f1.quantile(1 / 3), f1.quantile(2 / 3)
GR = {'all gap days': pd.Series(True, index=G.index), f'V1 low third (≤ {c1:.2f}) — volume near the prior close': G.V1 <= c1, f'V1 high third (≥ {c2:.2f}) — volume out in the gap': G.V1 >= c2,
      'O1 overnight delta WITH the gap': G.O1 == 1, 'O1 overnight delta AGAINST the gap': G.O1 == 0}
for nm, msk in GR.items():
    parts = []
    for lab, a, z in PV:
        s = G[(G.index >= a) & (G.index <= z) & msk]
        parts.append(f'{lab} n {len(s):4d} fill {100 * s.fill.mean():3.0f} % side {100 * s.side_close.mean():3.0f} % drift {s.drift.mean():+.3f}' if len(s) else f'{lab} n    0')
    say(f'  {nm:58s} ' + ' | '.join(parts))
say()
say(f'VERDICT: {len(passed)} of {len(CELLS)} cells PASS' + (' — ' + ' · '.join(passed) if passed else ' — no gap-build read (overnight volume distribution, overnight / pre-market / opening order flow) sorts the current trades') + ' · description printed')
open(OUT, 'w').write('\n'.join(L) + '\n')
