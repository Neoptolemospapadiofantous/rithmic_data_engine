#!/usr/bin/env python3
"""flag_param_grid.py — 2026-11-19, research/preregistered/2026-11-19_param_grid_faster_trigger.md part B. Read-only. Output out/flag_param_grid.txt.
argv[1] = a scratch directory for the per-cell configs and replay CSVs (not kept in the repo)."""
import itertools, json, os, subprocess, sys, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'; COST = 0.25; S = sys.argv[1]; os.makedirs(S, exist_ok=True)
BIN = f'{ROOT}/data/flags_forward/wick_flag_replay'; CFG = json.load(open(f'{ROOT}/config/abk_flags_config.json'))
POLE = [2.0, 2.5, 3.0, 4.0]; WICK = [0.2, 0.3, 0.4]; PULL = [0.5, 0.7, 0.9]; TGT = [1.5, 2.0, 3.0]; TO = [90, 120]
B = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 2, 3, 4, 5], names=['t', 'h', 'l', 'c', 'v'])
dt = pd.to_datetime(B.t, unit='s'); B['m'] = dt.dt.hour * 60 + dt.dt.minute; ny = B[(B.m >= 570) & (B.m < 960)].copy(); ny['k'] = dt[ny.index].dt.strftime('%Y%m%d').astype(int)
tp = (ny.h + ny.l + ny.c) / 3; ny['pv'] = tp * ny.v; ny['p2v'] = tp * tp * ny.v; gk = ny.groupby('k'); cv = gk.v.cumsum().clip(lower=1)
ny['vw'] = gk.pv.cumsum() / cv; ny['sd'] = np.sqrt((gk.p2v.cumsum() / cv - ny.vw ** 2).clip(lower=0)); ny['z'] = np.where(ny.sd > 0, (ny.c - ny.vw) / ny.sd.replace(0, np.nan), 0.0)
zmap = dict(zip(zip(ny.k.values, ny.m.values), ny.z.values)); del B
cells = []; data = {}
for pole, wick, pull, tgt, to in itertools.product(POLE, WICK, PULL, TGT, TO):
    tag = f'p{pole}_w{wick}_u{pull}_t{tgt}_e{to}'; csv = f'{S}/{tag}.csv'
    if not os.path.exists(csv) or os.path.getsize(csv) == 0:
        c = dict(CFG); c.update(wf_pole_x=pole, wf_wick=wick, wf_pull_hi=pull, wf_tgt_k=tgt, wf_to=to); json.dump(c, open(f'{S}/{tag}.json', 'w'))
        with open(csv + '.tmp', 'w') as f: subprocess.run([BIN, f'{S}/{tag}.json', f'{ROOT}/data/edge_lab/cache', '20100101', '20261231'], stdout=f, stderr=subprocess.DEVNULL, cwd=ROOT, check=True)
        os.replace(csv + '.tmp', csv)
    F = pd.read_csv(csv, header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    R = (F.entry - F.stop).abs(); F = F[R > 0]; R = R[R > 0]
    em = F.hhmm.str[:2].astype(int) * 60 + F.hhmm.str[3:5].astype(int); d = np.where(F.side == 'LONG', 1, -1)
    z = np.array([zmap.get((dd, mm - 1), 0.0) for dd, mm in zip(F.date.values, em.values)]) * d
    for skip in (False, True):
        keep = (z <= 2) if skip else np.ones(len(F), bool)
        cells.append((pole, wick, pull, tgt, to, skip)); data[cells[-1]] = (F.date.values[keep] // 10000, ((F.pts.values - COST) / R.values)[keep])
name = lambda c: f'pole ≥ {c[0]} · wick ≥ {c[1]} · pullback ≤ {c[2]} · target {c[3]}× · to {"11:00" if c[4] == 90 else "11:30"} · 2SD skip {"on" if c[5] else "off"}'
base = (3.0, 0.3, 0.7, 2.0, 120, False); P = {'2010-19': (2010, 2019), '2020-24': (2020, 2024), '2025-26': (2025, 2026)}
yrs = lambda lo, hi: hi - lo + 1 - (0.15 if hi == 2026 else 0) - (0.5 if lo == 2010 else 0)
def sel(c, lo, hi): y, r = data[c]; return r[(y >= lo) & (y <= hi)]
def desc(r, lo, hi): return f'{r.mean() if len(r) else float("nan"):+.3f} R/trade · {len(r) / yrs(lo, hi):.0f}/yr · {r.sum() / yrs(lo, hi):+.1f} R/yr'
wf = {}; picks = []
for Y in range(2015, 2027):
    best = max(cells, key=lambda c: sel(c, 2010, Y - 1).sum() if len(sel(c, 2010, Y - 1)) >= 200 else -1e9); wf[Y] = sel(best, Y, Y); picks.append((Y, name(best)))
wfp = lambda lo, hi: np.concatenate([wf[y] for y in range(lo, hi + 1)])
L = [__doc__.strip().splitlines()[0], f'{len(cells)} cells ({len(cells) // 2} replays); net R at {COST} pt', '']
L.append('BASE (today\'s rule)   ' + ' | '.join(f'{p}: {desc(sel(base, *r), *r)}' for p, r in P.items()))
L.append('WALK-FORWARD          ' + ' | '.join(f'{p}: {desc(wfp(*r), *r)}' for p, r in list(P.items())[1:]))
ok = all(wfp(*P[p]).sum() >= 1.1 * sel(base, *P[p]).sum() and wfp(*P[p]).mean() > 0 for p in ('2020-24', '2025-26'))
L.append(f'VERDICT: {"PASS" if ok else "FAIL"} (walk-forward total R/yr vs base: ' + '; '.join(f'{p} {wfp(*P[p]).sum() / yrs(*P[p]):+.1f} vs {sel(base, *P[p]).sum() / yrs(*P[p]):+.1f}' for p in ('2020-24', '2025-26')) + ')')
L += ['', 'cell picked for each year (best total R on all earlier years):'] + [f'  {y}: {nm}' for y, nm in picks]
L += ['', 'what each parameter value does — average over all cells with that value: total net R per year (2010-19 / 2020-24 / 2025-26), R/trade and trades/yr 2020-26:']
for label, idx, vals in (('pole ≥ × bar', 0, POLE), ('wick ≥', 1, WICK), ('pullback ≤', 2, PULL), ('target × pole', 3, TGT), ('window to', 4, TO), ('2 SD skip', 5, [False, True])):
    for v in vals:
        cs = [c for c in cells if c[idx] == v]; late = [sel(c, 2020, 2026) for c in cs]
        L.append(f'  {label:14s} {str(v):>6s}: ' + ' / '.join(f'{np.mean([sel(c, *r).sum() / yrs(*r) for c in cs]):+6.1f}' for r in P.values())
                 + f'   R/trade {np.mean([x.mean() for x in late]):+.3f}   trades/yr {np.mean([len(x) for x in late]) / yrs(2020, 2026):.0f}')
t1 = pd.Series([sel(c, 2010, 2019).sum() for c in cells]); t2 = pd.Series([sel(c, 2020, 2026).sum() for c in cells]); bi = int(t1.idxmax()); bj = int(t2.idxmax())
L += ['', f'does the ranking carry forward? Spearman of cell totals 2010-19 vs 2020-26: {t1.corr(t2, method="spearman"):+.2f}; cells beating the base on total R in 2020-26: {int((t2 > sel(base, 2020, 2026).sum()).sum())} of {len(cells)}',
      f'in-sample best 2010-19 (selection-biased): {name(cells[bi])} → ' + ' | '.join(f'{p}: {desc(sel(cells[bi], *r), *r)}' for p, r in P.items()),
      f'hindsight best 2020-26 (NOT usable, shown for scale): {name(cells[bj])} → ' + ' | '.join(f'{p}: {desc(sel(cells[bj], *r), *r)}' for p, r in P.items())]
open(f'{OUT}/flag_param_grid.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
