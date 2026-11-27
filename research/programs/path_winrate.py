#!/usr/bin/env python3
"""path_winrate.py — research/preregistered/2026-11-24_path_winrate.md. Read-only research. → out/path_winrate.txt
Signed path efficiency into the entry (since the open, last 45 min, last 15 min) vs WIN RATE on the hold, flags, gap retest, cascade."""
import calendar, math, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/path_winrate.txt'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache'
REP = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/out_filled/reports'
PV = [('2010-19', 20100101, 20191231), ('2020-24', 20200101, 20241231), ('2025-26', 20250101, 20261231)]
L = []
def say(s=''): L.append(s); print(s, flush=True)
B = pd.read_csv(f'{CACHE}/NQ.csv', header=None, usecols=[0, 4], names=['t', 'c']); T = B.t.values.astype(np.int64); C = B.c.values.astype(float)
def ep(date, minute):
    d = int(date); return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + 60 * minute
def eff(a, b, side):
    """signed efficiency of the closes of bars with a <= t < b"""
    i, j = np.searchsorted(T, a), np.searchsorted(T, b)
    if j - i < 10 or T[j - 1] - T[i] > (b - a) + 60: return np.nan
    c = C[i:j]; p = np.abs(np.diff(c)).sum()
    return (c[-1] - c[0]) * side / p if p > 0 else np.nan
def leg(name):
    t = pd.read_csv(f'{REP}/{name}__full.wf_trades.csv'); t = t[t.stop_pts > 0]
    return pd.DataFrame({'date': t.date.astype(int).values, 'R': (t.net_pts / t.stop_pts).values, 'side': t.dir.astype(int).values, 'emin': ((t.entry_epoch.astype(np.int64) % 86400) // 60).values})
h = pd.read_csv(f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'); h = h[h.stop_pts > 0]
fl = pd.read_csv(f'{ROOT}/research/programs/inputs_20261122/flags_filled.csv', header=None).iloc[:, :12]
fl.columns = ['date', 'why', 'sd', 'hhmm', 'e', 's', 'tgt', 'u', 'x', 'pts', 'usd', 'reason']; fl['risk'] = (fl.e - fl.s).abs(); fl = fl[fl.risk > 0]
BOOKS = {'HOLD': pd.DataFrame({'date': h.date.astype(int).values, 'R': (h.net_pts / h.stop_pts).values, 'side': h.dir.astype(int).values, 'emin': 600}),
         'FLAGS': pd.DataFrame({'date': fl.date.values, 'R': ((fl.pts - 0.25) / fl.risk).values, 'side': np.where(fl.sd == 'LONG', 1, -1), 'emin': [int(x[:2]) * 60 + int(x[3:]) for x in fl.hhmm]}),
         'GOR': leg('gap_or_retest'), 'CASC': leg('so_cascade')}
NAMES = {'P1': 'P1 path since 09:30', 'P2': 'P2 path last 45 min', 'P3': 'P3 path last 15 min'}
say('Path into the entry vs WIN RATE — research/preregistered/2026-11-24_path_winrate.md'); say('win % and mean R per group, counts in brackets; HIGH = straightest with the trade'); say()
CELLS = []; DESC = {}
for bk, t in BOOKS.items():
    E = [ep(d, m) for d, m in zip(t.date, t.emin)]
    t['P1'] = [eff(ep(d, 570), e, s) if m >= 585 else np.nan for d, m, e, s in zip(t.date, t.emin, E, t.side)]
    t['P2'] = [eff(e - 2700, e, s) for e, s in zip(E, t.side)]; t['P3'] = [eff(e - 900, e, s) for e, s in zip(E, t.side)]; t['win'] = (t.R > 0).astype(float)
    say(f'== {bk}: {len(t)} trades — win % ' + ', '.join(f'{lab} {100 * t.win[(t.date >= a) & (t.date <= z)].mean():.0f}' for lab, a, z in PV) + ' · mean R ' + ', '.join(f'{t.R[(t.date >= a) & (t.date <= z)].mean():+.2f}' for lab, a, z in PV))
    DESC[bk] = t
    for k in ('P1', 'P2', 'P3'):
        x = t[k]; fit = x[t.date <= 20191231].dropna(); q1, q2 = fit.quantile(1 / 3), fit.quantile(2 / 3); hi, lo = x >= q2, x <= q1
        ok = True; up = dn = True; parts = []
        for (lab, a, z), nd in zip(PV, (20, 20, 10)):
            p = (t.date >= a) & (t.date <= z); A, Bq = t[p & hi], t[p & lo]
            if len(A) < nd or len(Bq) < nd: ok = False; parts.append(f'{lab} too few ({len(A)}/{len(Bq)})'); continue
            dw = 100 * (A.win.mean() - Bq.win.mean()); dr = A.R.mean() - Bq.R.mean()
            up = up and dw >= 5 and dr >= 0; dn = dn and dw <= -5 and dr <= 0
            parts.append(f'{lab} {100 * A.win.mean():3.0f}% {A.R.mean():+.2f}R ({len(A)}) vs {100 * Bq.win.mean():3.0f}% {Bq.R.mean():+.2f}R ({len(Bq)}) Δwin {dw:+5.1f}')
        p2 = t.date >= 20200101; A, Bq = t.win[p2 & hi], t.win[p2 & lo]; z = 0.0
        if len(A) > 5 and len(Bq) > 5:
            pp = (A.sum() + Bq.sum()) / (len(A) + len(Bq)); se = math.sqrt(pp * (1 - pp) * (1 / len(A) + 1 / len(Bq))); z = (A.mean() - Bq.mean()) / se if se > 0 else 0.0
        CELLS.append([f'{bk} {k}', ok, up, dn, z, f'  {NAMES[k]:22s} cuts {q1:+.2f} / {q2:+.2f} | ' + ' | '.join(parts) + f' | z(2020-26) {z:+.2f}'])
    say()
ps = [math.erfc(abs(c[4]) / math.sqrt(2)) for c in CELLS]; order = np.argsort(ps); adj = [1.0] * len(ps); run = 0.0
for rank, i in enumerate(order): run = max(run, min(1.0, ps[i] * (len(ps) - rank))); adj[i] = run
say(f'== {len(CELLS)} cells (HIGH third vs LOW third)'); res = []
for c, pa in zip(CELLS, adj):
    sig = abs(c[4]) >= 2 and pa < 0.05; v = 'PASS' if c[1] and c[2] and sig else 'PASS-REVERSED' if c[1] and c[3] and sig else 'FAIL'
    if v != 'FAIL': res.append(f'{c[0]} {v}')
    say(f'{c[0]:9s}' + c[5] + f' | Holm p {pa:.2f} → {v}')
say(); say('== Description — win % / mean R by fifth of P1 (path since 09:30), all years, lowest fifth first')
for bk, t in DESC.items():
    x = t.dropna(subset=['P1'])
    if len(x) < 50: say(f'  {bk}: too few trades with P1'); continue
    q = pd.qcut(x.P1, 5, labels=False, duplicates='drop'); g = x.groupby(q)
    say(f'  {bk:6s} ' + ' | '.join(f'{100 * a.win.mean():3.0f}% {a.R.mean():+.2f}R (n {len(a)}, P1 ≥ {a.P1.min():+.2f})' for _, a in g))
say(); say('VERDICT: ' + (' · '.join(res) if res else 'no path read raises the win rate of any current setup under the rule (0 of 12)'))
open(OUT, 'w').write('\n'.join(L) + '\n')
