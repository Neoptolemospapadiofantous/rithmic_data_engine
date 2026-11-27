#!/usr/bin/env python3
"""flag_lob_form_score.py — research/preregistered/2026-11-07_flag_lob_formation.md. Read-only.
Scores out/flag_lob_form/features.csv against the replay's outcomes: discovery 2023-03 → 2024-09, confirmation 2024-10 →
2026-03; tercile cuts on discovery, top − bottom R/trade (Welch), BH-FDR q 0.05 across the 10 features."""
import csv, math, statistics as st, sys
import numpy as np
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ET = ZoneInfo('America/New_York')
NQ = G.load('NQ'); ATR = G.atr_series(NQ); NOW = ATR[max(ATR)]
FEATS = ('pole_delta', 'pole_eff', 'pole_exh', 'pole_pull', 'flag_delta', 'flag_absorb', 'flag_cancel', 'flag_imb_drift',
         'flag_touch', 'flag_speed')
outc = {}
for a in csv.reader(open('/tmp/nq_feat.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if d not in ATR or R <= 0: continue
    hh, mi = int(a[3][:2]), int(a[3][3:])
    et = datetime(d // 10000, d // 100 % 100, d % 100, hh, mi, tzinfo=ET)
    c = 1.36 + (0.5 if a[11] == 'stop' else 0.0)
    outc[(d, a[2], int(et.timestamp()) * 1_000_000)] = dict(r=float(a[9]) / R - c / (R * NOW / ATR[d]), why=a[11])
rows, miss = [], 0
for a in csv.reader(open('/home/theone/Desktop/rithmic_engine/research/programs/out/flag_lob_form/features.csv')):
    d, dirn, fe, ok = int(a[0]), int(a[1]), int(a[2]), a[3] == '1'
    if not ok: continue
    k = (d, 'LONG' if dirn == 1 else 'SHORT', fe)
    if k not in outc: miss += 1; continue
    v = [float(x) for x in a[4:]]
    rows.append(dict(d=d, r=outc[k]['r'], why=outc[k]['why'], f=dict(zip(FEATS, v))))
print(f'{len(rows)} scored trades ({miss} without an outcome row), today ATR {NOW:.0f}')
DIS = [r for r in rows if r['d'] <= 20240930]; CON = [r for r in rows if r['d'] >= 20241001]
print(f'discovery {len(DIS)} trades {st.mean([r["r"] for r in DIS]):+.3f} R/trade target {100*sum(r["why"]=="target" for r in DIS)/len(DIS):.0f} % | '
      f'confirmation {len(CON)} {st.mean([r["r"] for r in CON]):+.3f} target {100*sum(r["why"]=="target" for r in CON)/len(CON):.0f} %')
def welch(a, b):
    if len(a) < 5 or len(b) < 5: return float('nan')
    t = (st.mean(a) - st.mean(b)) / math.sqrt(st.variance(a) / len(a) + st.variance(b) / len(b))
    return 2 * (1 - 0.5 * (1 + math.erf(abs(t) / math.sqrt(2)))) if not math.isnan(t) else float('nan')
res = []
for f in FEATS:
    v = sorted((r['f'][f], r['r']) for r in DIS if not math.isnan(r['f'][f]))
    if len(v) < 30: res.append((f, float('nan'), 0, 0, 0, 0)); continue
    k = len(v) // 3
    lo = [x[1] for x in v[:k]]; hi = [x[1] for x in v[-k:]]
    res.append((f, st.mean(hi) - st.mean(lo), welch(hi, lo), len(v), st.mean([x[0] for x in v[:k]]), st.mean([x[0] for x in v[-k:]])))
order = sorted(range(len(res)), key=lambda i: res[i][2] if not math.isnan(res[i][2]) else 1)
crit = set()
for rank, i in enumerate(order, 1):
    p = res[i][2]
    if not math.isnan(p) and p <= rank / len(res) * 0.05: crit.add(i)
print('\nfeature        discovery top−bottom R (p) [lo→hi median]   | confirmation top−bottom (p) | verdict')
tot_all = sum(r['r'] for r in CON)
for i, (f, diff, p, n, mlo, mhi) in enumerate(res):
    vc = sorted((r['f'][f], r['r']) for r in CON if not math.isnan(r['f'][f]))
    if len(vc) < 30: print(f'  {f:15} {diff:+.3f} (p {p:.4f}) n {n} | confirmation too small'); continue
    k = len(vc) // 3
    lo = [x[1] for x in vc[:k]]; hi = [x[1] for x in vc[-k:]]
    cdiff, cp = st.mean(hi) - st.mean(lo), welch(hi, lo)
    tot_top = sum(x[1] for x in vc[-k:])
    v = 'PASS' if (i in crit and math.copysign(1, cdiff) == math.copysign(1, diff) and cp <= 0.05 and tot_top >= 0.9 * tot_all / 3) else \
        ('FDR in disc only' if i in crit else '—')
    print(f'  {f:15} {diff:+.3f} (p {p:.4f}) [{mlo:.3f} → {mhi:.3f}] | {cdiff:+.3f} (p {cp:.4f}) | {v}')
print('\nmedians by outcome (target hit vs stopped):')
for f in FEATS:
    a = [r['f'][f] for r in rows if r['why'] == 'target' and not math.isnan(r['f'][f])]
    b = [r['f'][f] for r in rows if r['why'] == 'stop' and not math.isnan(r['f'][f])]
    if a and b: print(f'  {f:15} target {st.median(a):+.3f}  stop {st.median(b):+.3f}')
