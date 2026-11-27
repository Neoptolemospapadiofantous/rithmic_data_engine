#!/usr/bin/env python3
"""leads_confirm_es.py — research/preregistered/2026-11-26_leads_confirm_es.md. Read-only research. → out/leads_confirm_es.txt
The three NQ leads of 2026-11-26 on ES: cascade after credit widened, flags in VIX backwardation, flags in option-expiry week."""
import calendar, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; PO = f'{ROOT}/research/programs/out'; OUT = f'{PO}/leads_confirm_es.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; L = []
def say(s=''): L.append(s); print(s, flush=True)
T = pd.read_csv(f'{C}/out_filled/reports/es_cascade__full.wf_trades.csv'); T = T[T.stop_pts > 0]; CAS = pd.DataFrame({'d': T.date.astype(int).values, 'R': ((T.gross_pts - 0.10) / T.stop_pts).values})
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_ES.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
FL = pd.DataFrame({'d': F.date.astype(int).values, 'R': ((F.pts - 0.10) / (F.entry - F.stop).abs()).values})
def dts(d): return pd.to_datetime(pd.Series(d).astype(str), format='%Y%m%d').values
v = pd.read_csv(f'{ROOT}/data/regime/fred_20261126/BAA10Y.csv', na_values='.'); v.columns = ['date', 'x']; v['date'] = pd.to_datetime(v.date); baa = v.dropna().set_index('date').x.diff(5).dropna()
pos = baa.index.searchsorted(dts(CAS.d) - np.timedelta64(2, 'D'), side='right') - 1; CAS['k'] = baa.values[np.clip(pos, 0, len(baa) - 1)] > 0; CAS = CAS[pos >= 0]
def vix(name):
    x = pd.read_csv(f'{ROOT}/data/regime/{name}_History.csv'); return pd.Series(x.CLOSE.values, index=pd.to_datetime(x.DATE, format='%m/%d/%Y')).astype(float).sort_index()
VX, V3 = vix('VIX'), vix('VIX3M'); ratio = (VX / V3.reindex(VX.index)).dropna(); pos = ratio.index.searchsorted(dts(FL.d), side='left') - 1; FL['bw'] = ratio.values[np.clip(pos, 0, len(ratio) - 1)] >= 1
def opx_week(d):
    y, m, dd = d // 10000, d // 100 % 100, d % 100; fr = [x for x in range(1, calendar.monthrange(y, m)[1] + 1) if calendar.weekday(y, m, x) == 4][2]; return fr - 4 <= dd <= fr
FL['ow'] = FL.d.map(opx_week)
rng = np.random.default_rng(20261126)
def p_one(R, k, sign):
    n = int(k.sum()); obs = sign * (R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(5000)
    for q in range(5000): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = sign * (s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
LEADS = [('L1 ES cascade after credit widened (take only)', CAS, 'k', +1), ('L2 ES flags in VIX backwardation (better)', FL, 'bw', +1), ('L3 ES flags in expiry week (worse)', FL, 'ow', -1)]
say(__doc__.strip().splitlines()[0]); res = []
for nm, X, col, sg in LEADS:
    k = X[col].values; R = X.R.values; P1 = (X.d <= 20191231).values; P2 = (X.d >= 20200101).values
    c = [(int((k & p).sum()), R[k & p].mean(), int((~k & p).sum()), R[~k & p].mean()) for p in (P1, P2)]; res.append((nm, c, p_one(R, k, sg), sg))
ps = sorted((r[2], i) for i, r in enumerate(res)); holm = {}; run = 0.0
for rank, (p, i) in enumerate(ps): run = max(run, min(1.0, (3 - rank) * p)); holm[i] = run
nok = 0; say(); say('lead                                            | 2010-19 kept n  R   rest n  R   | 2020-26 kept n  R   rest n  R   | pooled p (Holm) | verdict')
for i, (nm, c, p, sg) in enumerate(res):
    ok = all(min(a[0], a[2]) >= 30 for a in c) and all(sg * (a[1] - a[3]) > 0 for a in c) and holm[i] <= 0.05; nok += ok
    say(f'{nm:<47} | {c[0][0]:>4} {c[0][1]:+.3f} {c[0][2]:>5} {c[0][3]:+.3f} | {c[1][0]:>4} {c[1][1]:+.3f} {c[1][2]:>5} {c[1][3]:+.3f} | {p:.3f} ({holm[i]:.3f}) | {"CONFIRMED" if ok else "DROPPED"}')
say(); say(f'VERDICT: {"PASS" if nok else "FAIL"} — {nok} of 3 leads confirmed on ES')
open(OUT, 'w').write('\n'.join(L) + '\n')
