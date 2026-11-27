#!/usr/bin/env python3
"""hole_recheck_edge_lab.py — research/preregistered/2026-11-11_hole_recheck_edge_lab.md. Read-only.
Compares edge_lab reports of the same specs on the cache as is and on the hole-filled copy (2026-03-20 → 09-18)."""
import json, glob, os, sys, numpy as np, pandas as pd
F = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
A, B = sys.argv[1] if len(sys.argv) > 1 else f'{F}/out_asis/reports', sys.argv[2] if len(sys.argv) > 2 else f'{F}/out_filled/reports'
OUT = sys.argv[3] if len(sys.argv) > 3 else '/home/theone/Desktop/rithmic_engine/research/programs/out/hole_recheck_edge_lab.txt'
L = [__doc__.strip().splitlines()[0], '']
def t_(x): return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
def load(d, i):
    j = json.load(open(f'{d}/{i}.json')); gates = {g['gate']: g['pass'] for g in j['gates']}
    tr = pd.read_csv(f'{d}/{i}.trades.csv') if os.path.exists(f'{d}/{i}.trades.csv') else pd.DataFrame(columns=['date', 'net_pts'])
    return j, gates, tr
rows = []; pool = []
ids = sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{A}/*.json') if os.path.exists(f'{B}/{os.path.basename(f)}'))
L.append(f'{len(ids)} setups with a report on both data sets. Net pts/trade at the spec\'s own cost; walk-forward (out-of-sample) trades.')
L.append(f'{"setup":28s} | verdict as is → filled | WF n, pts, t as is → filled | 2025-26 n, pts as is → filled | hole months n, pts, t | result')
for i in ids:
    ja, ga, ta = load(A, i); jb, gb, tb = load(B, i)
    va, vb = all(ga.values()), all(gb.values())
    def p(tr, lo, hi):
        x = tr[(tr.date >= lo) & (tr.date <= hi)].net_pts.values.astype(float); return len(x), (x.mean() if len(x) else float('nan')), x
    na, ma, _ = p(ta, 20250101, 20261231); nb, mb, _ = p(tb, 20250101, 20261231); nh, mh, xh = p(tb, 20260320, 20260918)
    moved = [g for g in ga if ga[g] != gb.get(g)]
    sign_ok = (np.isnan(ma) and np.isnan(mb)) or (not np.isnan(ma) and not np.isnan(mb) and np.sign(ma) == np.sign(mb))
    res = 'HOLDS' if (va == vb and sign_ok) else 'CHANGED (' + ', '.join(moved or ['2025-26 sign']) + ')'
    oa, ob = ja.get('oos', {}), jb.get('oos', {})
    L.append(f'{i.replace("__full", ""):28s} | {"PASS" if va else "FAIL"} → {"PASS" if vb else "FAIL"} | {oa.get("n", 0):5d} {oa.get("avg_pts", float("nan")):+6.2f} t {oa.get("t", float("nan")):+5.2f} → {ob.get("n", 0):5d} {ob.get("avg_pts", float("nan")):+6.2f} t {ob.get("t", float("nan")):+5.2f}'
             f' | {na:4d} {ma:+7.2f} → {nb:4d} {mb:+7.2f} | {nh:4d} {mh:+7.2f} t {t_(xh):+5.2f} | {res}')
    rows.append((i, va, vb, res.startswith('HOLDS')))
    if vb and jb.get('data', {}).get('symbol', 'NQ') == 'NQ': pool.append(xh)
h = sum(r[3] for r in rows); L.append('')
L.append(f'HOLDS: {h} of {len(rows)}. Verdict PASS as is {sum(r[1] for r in rows)}, PASS filled {sum(r[2] for r in rows)}; PASS → FAIL: {[r[0].replace("__full", "") for r in rows if r[1] and not r[2]]}; FAIL → PASS: {[r[0].replace("__full", "") for r in rows if not r[1] and r[2]]}')
if pool:
    x = np.concatenate(pool) if sum(len(q) for q in pool) else np.array([])
    if len(x): L.append(f'Hole months, pooled over the NQ setups that pass all gates on filled data: {len(x)} trades, {x.mean():+.2f} pts/trade (t {t_(x):+.2f}) — descriptive (setups share days)')
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
