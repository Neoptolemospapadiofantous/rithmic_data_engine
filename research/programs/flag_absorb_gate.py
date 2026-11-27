#!/usr/bin/env python3
"""flag_absorb_gate.py — research/preregistered/2026-11-08_flag_absorb_gate.md. Read-only.
Gate: skip arm-D flags in the BOTTOM tercile of flag_absorb (and separately flag_imb_drift; cuts from discovery only).
Judged per session over the MBO window vs all 232 trades."""
import csv, math, statistics as st, sys
import numpy as np
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ET = ZoneInfo('America/New_York')
NQ = G.load('NQ'); ATR = G.atr_series(NQ); NOW = ATR[max(ATR)]
SESS = [d for d in sorted(ATR) if 20230301 <= d <= 20260319]
FEATS = ('pole_delta', 'pole_eff', 'pole_exh', 'pole_pull', 'flag_delta', 'flag_absorb', 'flag_cancel', 'flag_imb_drift',
         'flag_touch', 'flag_speed')
outc = {}
for a in csv.reader(open('/tmp/nq_feat.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5]))
    if d not in ATR or R <= 0: continue
    et = datetime(d // 10000, d // 100 % 100, d % 100, int(a[3][:2]), int(a[3][3:]), tzinfo=ET)
    c = 1.36 + (0.5 if a[11] == 'stop' else 0.0)
    outc[(d, a[2], int(et.timestamp()) * 1_000_000)] = float(a[9]) / R - c / (R * NOW / ATR[d])
rows = []
for a in csv.reader(open(f'{G.ROOT}/research/programs/out/flag_lob_form/features.csv')):
    if a[3] != '1': continue
    k = (int(a[0]), 'LONG' if int(a[1]) == 1 else 'SHORT', int(a[2]))
    if k not in outc: continue
    rows.append(dict(d=int(a[0]), r=outc[k], f=dict(zip(FEATS, [float(x) for x in a[4:]]))))
def per_sess(rs):
    s = dict.fromkeys(SESS, 0.0)
    for r in rs: s[r['d']] = s.get(r['d'], 0.0) + r['r']
    return s
BASE = per_sess(rows)
tot_all = sum(r['r'] for r in rows)
DIS_CUT = 20240930
rng = np.random.default_rng(20261108)
res = []
for gate in ('flag_absorb', 'flag_imb_drift'):
    cut = sorted(r['f'][gate] for r in rows if r['d'] <= DIS_CUT)
    thr = cut[len(cut) // 3]
    kept = [r for r in rows if r['f'][gate] > thr]
    K = per_sess(kept)
    halves = [(lo, hi) for lo, hi in ((20230301, 20240930), (20241001, 20260319))]
    e = [st.mean([K[d] - BASE[d] for d in SESS if lo <= d <= hi]) for lo, hi in halves]
    dd = np.array([K[d] - BASE[d] for d in SESS])
    boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)]); p = float((boot <= 0).mean())
    tot_k = sum(r['r'] for r in kept)
    res.append(dict(gate=gate, thr=thr, nk=len(kept), e=e, p=p, tot=tot_k))
    print(f'{gate:16} cut {thr:+.3f} | kept {len(kept)}/{len(rows)} trades, total R {tot_k:+.1f} of {tot_all:+.1f} '
          f'({100*tot_k/tot_all:.0f} %) | vs base/session disc {e[0]:+.4f} conf {e[1]:+.4f} | p {p:.4f}')
order = sorted(range(len(res)), key=lambda i: res[i]['p']); crit = set()
for rank, i in enumerate(order, 1):
    if res[i]['p'] <= rank / len(res) * 0.05: crit.add(i)
print('\nverdicts (PASS = both halves up AND ≥ 90 % of total R kept AND FDR)')
for i, r in enumerate(res):
    ok = r['e'][0] > 0 and r['e'][1] > 0 and r['tot'] >= 0.9 * tot_all and i in crit
    print(f'  {r["gate"]:16} {"PASS" if ok else "FAIL"}')
