#!/usr/bin/env python3
"""credit_sizing.py — research/preregistered/2026-11-26_credit_sizing.md. Read-only research. → out/credit_sizing.txt
Size by credit stress at equal average size: S1 1.5 / 0.5 units after the Baa spread widened / tightened (5 sessions), S2 half size
when credit tightened and the real yield fell. NQ lists judged, ES twins confirm."""
import numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; PO = f'{ROOT}/research/programs/out'; OUT = f'{PO}/credit_sizing.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/out_filled/reports'; FR = f'{ROOT}/data/regime/fred_20261126'; L = []
def say(s=''): L.append(s); print(s, flush=True)
def fred(n):
    v = pd.read_csv(f'{FR}/{n}.csv', na_values='.'); v.columns = ['date', 'x']; v['date'] = pd.to_datetime(v.date); return v.dropna().set_index('date').x.astype(float)
CR = fred('BAA10Y').diff(5).dropna(); RY = fred('DFII10').diff(20).dropna()
def asof(f, d):
    dt = pd.to_datetime(pd.Series(d).astype(str), format='%Y%m%d').values; pos = f.index.searchsorted(dt - np.timedelta64(2, 'D'), side='right') - 1
    v = np.where(pos >= 0, f.values[np.clip(pos, 0, len(f) - 1)], np.nan); stale = (dt - f.index.values[np.clip(pos, 0, len(f) - 1)]) / np.timedelta64(1, 'D'); v[(pos < 0) | (stale > 21)] = np.nan; return v
def wf(name, cost, atr=False):
    T = pd.read_csv(f'{C}/{name}__full.wf_trades.csv'); T = T[(T.atr > 0) if atr else (T.stop_pts > 0)].sort_values('entry_epoch')
    return pd.DataFrame({'d': T.date.astype(int).values, 'R': ((T.gross_pts - cost) / (T.atr if atr else T.stop_pts)).values})
def flags(path, cost):
    F = pd.read_csv(path, header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    return pd.DataFrame({'d': F.date.astype(int).values, 'R': ((F.pts - cost) / (F.entry - F.stop).abs()).values})
NQ = {'FLAGS': flags(f'{PO}/flags_abkcfg_trades_filled.csv', 0.25), 'CASCADE': wf('so_cascade', 0.25), 'WEAK-DAY': wf('weak_day_long', 0.25, True)}
ES = {'FLAGS': flags(f'{PO}/flags_abkcfg_trades_ES.csv', 0.10), 'CASCADE': wf('es_cascade', 0.10), 'WEAK-DAY': wf('es_weak_day', 0.10, True)}
HOLD = pd.read_csv(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'); HOLD = pd.DataFrame({'d': HOLD.date.astype(int).values, 'R': ((HOLD.gross_pts - 0.25) / HOLD.stop_pts).values})
def sizes(X, rule):
    cr = asof(CR, X.d.values); ry = asof(RY, X.d.values)
    if rule == 'S1': return np.where(cr > 0, 1.5, np.where(cr < 0, 0.5, 1.0))
    return np.where((cr < 0) & (ry < 0), 0.5, 1.0)
def gain(R, w): return (w * R).sum() / w.sum() - R.mean() if len(R) else np.nan
def dd(x): c = np.cumsum(x); return float((np.maximum.accumulate(np.maximum(c, 0)) - c).max()) if len(x) else 0.0
rng = np.random.default_rng(20261126)
def pshuf(R, w):
    g = gain(R, w); s = np.array([gain(R, rng.permutation(w)) for _ in range(5000)]); return float((s >= g).mean())
PER = {'P1': lambda d: d <= 20191231, 'P2': lambda d: d >= 20200101, 'L2': lambda d: d >= 20241106}
CELLS = [('S1', 'FLAGS'), ('S1', 'CASCADE'), ('S1', 'WEAK-DAY'), ('S2', 'FLAGS')]; res = []
say(__doc__.strip().splitlines()[0])
for rule, name in CELLS:
    X = NQ[name]; w = sizes(X, rule); R = X.R.values; E = ES[name]; we = sizes(E, rule); Re = E.R.values; r = dict(rule=rule, name=name)
    for k, f in PER.items():
        m = f(X.d.values); r[k] = (gain(R[m], w[m]), R[m].mean(), dd(R[m]), dd(R[m] * w[m] / w[m].mean()), int(m.sum())); me = f(E.d.values); r['e' + k] = gain(Re[me], we[me])
    r['p'] = pshuf(R, w); r['pe'] = pshuf(Re, we); r['share'] = {v: float((w == v).mean()) for v in np.unique(w)}
    yrs = X.d.values // 10000; r['yb'] = sum(gain(R[yrs == y], w[yrs == y]) > 0 for y in np.unique(yrs)); r['yn'] = len(np.unique(yrs))
    r['tot'] = (R.sum(), (R * w / w.mean()).sum()); res.append(r)
run = 0.0
for rank, j in enumerate(np.argsort([r['p'] for r in res])): run = max(run, min(1.0, (len(res) - rank) * res[j]['p'])); res[j]['holm'] = run
npass = 0
for r in res:
    u = 'ATR' if r['name'] == 'WEAK-DAY' else 'R'; c1 = r['P1'][0] > 0 and r['P2'][0] > 0 and r['L2'][0] >= 0; c2 = r['holm'] <= 0.05
    c3 = all(r[k][3] <= 1.10 * r[k][2] for k in ('P1', 'P2')); c4 = r['eP1'] > 0 and r['eP2'] > 0 and r['pe'] <= 0.10; ok = c1 and c2 and c3 and c4; npass += ok
    say(); say(f"=== {r['rule']} on {r['name']} — {'PASS' if ok else 'FAIL'}   (sizes: " + ', '.join(f'{k:g}× {100 * v:.0f} %' for k, v in r['share'].items()) + ')')
    for k, lab in (('P1', '2010-19'), ('P2', '2020-26'), ('L2', 'last 2 yrs')):
        g, m, d0, d1, n = r[k]; say(f"  {lab:<10} {n:>4} trades · flat {m:+.3f} {u} → sized {m + g:+.3f} (gain {g:+.3f}) · drawdown flat {d0:.1f} → sized {d1:.1f} {u}")
    say(f"  2010-26 total {r['tot'][0]:+.0f} → {r['tot'][1]:+.0f} {u} · better in {r['yb']} of {r['yn']} years · shuffle p {r['p']:.3f} (Holm {r['holm']:.3f})")
    say(f"  ES twin: gain {r['eP1']:+.3f} / {r['eP2']:+.3f} (2010-19 / 2020-26), shuffle p {r['pe']:.3f}")
    say(f"  checks: gain in every period {'ok' if c1 else 'FAIL'} · beats shuffled sizes {'ok' if c2 else 'FAIL'} · drawdown {'ok' if c3 else 'FAIL'} · ES confirms {'ok' if c4 else 'FAIL'}")
w = sizes(HOLD, 'S1'); R = HOLD.R.values; say(); say('10:00 hold under S1 (no verdict): ' + ' · '.join(f"{lab} gain {gain(R[f(HOLD.d.values)], w[f(HOLD.d.values)]):+.3f} R" for lab, f in (('2010-19', PER['P1']), ('2020-26', PER['P2']), ('last 2 yrs', PER['L2']))))
say(); say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of {len(res)} sizing cells pass all four checks')
open(OUT, 'w').write('\n'.join(L) + '\n')
