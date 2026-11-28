#!/usr/bin/env python3
"""path45_es_confirm.py — research/preregistered/2026-11-27_path45_es_confirm.md. Read-only. → out/path45_es_confirm.txt
Path of the last 45 minutes into the entry (signed efficiency, with the trade) vs win rate: ES confirmation for gap retest and cascade, NQ cuts unchanged."""
import math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/path45_es_confirm.txt'
F = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'; L = []
def say(s=''): L.append(s); print(s, flush=True)
BARS = {}
def bars(sym):
    if sym not in BARS: B = pd.read_csv(f'{F}/cache/{sym}.csv', header=None, usecols=[0, 4], names=['t', 'c']); BARS[sym] = (B.t.values.astype(np.int64), B.c.values.astype(float))
    return BARS[sym]
def eff(sym, a, b, side):
    T, C = bars(sym); i, j = np.searchsorted(T, a), np.searchsorted(T, b)
    if j - i < 10 or T[j - 1] - T[i] > (b - a) + 60: return np.nan
    c = C[i:j]; p = np.abs(np.diff(c)).sum(); return (c[-1] - c[0]) * side / p if p > 0 else np.nan
def load(path, sym):
    t = pd.read_csv(path); t = t[t.stop_pts > 0]
    X = pd.DataFrame({'date': t.date.astype(int).values, 'R': (t.net_pts / t.stop_pts).values, 'side': t.dir.astype(int).values, 'e': t.entry_epoch.astype(np.int64).values})
    X['P'] = [eff(sym, e - 2700, e, s) for e, s in zip(X.e, X.side)]; X['win'] = (X.R > 0).astype(float); return X.dropna(subset=['P'])
PV = [('2010-19', 20100101, 20191231), ('2020-26', 20200101, 20261231)]
def table(lab, X, lo, hi):
    A, Bq, K = X[X.P >= hi], X[X.P <= lo], X[X.P > lo]; ok1 = ok2 = True; say(f'-- {lab}: {len(X)} trades · cuts choppy ≤ {lo:+.2f}, straight ≥ {hi:+.2f}')
    for nm, a, z in PV:
        p = lambda D_: D_[(D_.date >= a) & (D_.date <= z)]; a_, b_, k_, x_ = p(A), p(Bq), p(K), p(X)
        if not len(a_) or not len(b_): say(f'   {nm}: no trades'); ok1 = ok2 = False; continue
        dw = 100 * (a_.win.mean() - b_.win.mean()); ok1 &= dw >= 5 and a_.R.mean() >= b_.R.mean(); ok2 &= b_.R.mean() <= 0 and k_.R.mean() > x_.R.mean()
        say(f'   {nm}: straight {100 * a_.win.mean():3.0f}% {a_.R.mean():+.2f}R ({len(a_)}) · choppy {100 * b_.win.mean():3.0f}% {b_.R.mean():+.2f}R ({len(b_)}) · Δwin {dw:+5.1f} | all {100 * x_.win.mean():3.0f}% {x_.R.mean():+.2f}R total {x_.R.sum():+.0f}R ({len(x_)}) → skip choppy: {100 * k_.win.mean():3.0f}% {k_.R.mean():+.2f}R total {k_.R.sum():+.0f}R ({len(k_)})')
    pp = (A.win.sum() + Bq.win.sum()) / max(1, len(A) + len(Bq)); se = math.sqrt(pp * (1 - pp) * (1 / max(1, len(A)) + 1 / max(1, len(Bq)))); z = (A.win.mean() - Bq.win.mean()) / se if se > 0 else 0.0
    enough = len(A) >= 100 and len(Bq) >= 100; v = 'NOT ENOUGH DATA' if not enough else 'CONFIRMED' if ok1 and ok2 and z >= 2 else 'NOT CONFIRMED'
    say(f'   z (all years) {z:+.2f} · check 1 {"ok" if ok1 and z >= 2 else "NO"} · check 2 (skip rule) {"ok" if ok2 else "NO"} → {v}'); return v
say(__doc__.strip().splitlines()[0]); say(); R = f'{F}/out_filled/reports'; CUTS = {'gap retest': (0.14, 0.26), 'cascade': (0.20, 0.32)}
say('=== ES (the confirmation)'); V = {}
V['gap retest'] = table('ES gap retest', load(f'{R}/es_gap_or_retest__full.wf_trades.csv', 'ES'), *CUTS['gap retest'])
V['cascade'] = table('ES cascade', load(f'{R}/es_cascade__full.wf_trades.csv', 'ES'), *CUTS['cascade'])
say(); say('=== NQ (seen on 2026-11-24, for reference)')
table('NQ gap retest', load(f'{R}/gap_or_retest__full.wf_trades.csv', 'NQ'), *CUTS['gap retest']); table('NQ cascade', load(f'{R}/so_cascade__full.wf_trades.csv', 'NQ'), *CUTS['cascade'])
say(); say('=== NQ trades after 2026-11-05 (live lists; path needs bars the frozen cache does not hold → counted only)')
for nm, f in (('gap retest', 'gap_or_retest__full'), ('cascade', 'so_cascade__full')):
    t = pd.read_csv(f'{LIVE}/reports/{f}.wf_trades.csv'); t = t[t.date > 20261105]; say(f'   {nm}: {len(t)} trades, net {t.net_pts.sum():+.1f} pts')
say(); say(f'VERDICT: gap retest {V["gap retest"]} · cascade {V["cascade"]} — the last-45-minute path filter on ES, NQ cuts unchanged')
open(OUT, 'w').write('\n'.join(L) + '\n')
