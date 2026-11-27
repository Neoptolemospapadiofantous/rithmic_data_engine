#!/usr/bin/env python3
"""flag_clusters.py — research/preregistered/2026-11-04_flag_clusters.md. Read-only.
Which wick flags carry the edge? Single-feature terciles and every feature pair (3 × 3) on DISCOVERY 2010-2022, the top 5 cells by t
read once on CONFIRMATION 2023-2026. Input: out/wick_flag_replay_A_feat.csv (wick_flag_replay.cpp with FEAT=1)."""
import csv, itertools, math, statistics as st
NAMES = ['tf', 'minute', 'pole_bars', 'flag_bars', 'pole_x_bar', 'pullback', 'flag_range', 'wick', 'close_pos', 'pole_up', 'straight',
         'vwap_dist', 'risk_x_bar']
T = []
for a in csv.reader(open('/home/theone/Desktop/rithmic_engine/research/programs/out/wick_flag_replay_A_feat.csv')):
    stop = abs(float(a[4]) - float(a[5])); g = float(a[9]) / stop
    net = g - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / 20.8
    T.append(dict(date=int(a[0]), net=net, f=[float(x) for x in a[12:25]]))
DISC = [t for t in T if t['date'] < 20230101]; CONF = [t for t in T if t['date'] >= 20230101]
def tstat(x): return st.mean(x) / (st.stdev(x) / math.sqrt(len(x))) if len(x) > 2 and st.stdev(x) > 0 else float('nan')
def cuts(i):
    v = sorted(t['f'][i] for t in DISC); return (v[len(v) // 3], v[2 * len(v) // 3])
CUT = {i: cuts(i) for i in range(len(NAMES)) if NAMES[i] != 'tf'}
def cell(t, i):
    if NAMES[i] == 'tf': return int(t['f'][i])
    lo, hi = CUT[i]; x = t['f'][i]; return 0 if x < lo else 1 if x < hi else 2
LBL = ['low', 'mid', 'high']
def lab(i, c):
    if NAMES[i] == 'tf': return f'tf={c}m'
    lo, hi = CUT[i]; rng = f'<{lo:.2f}' if c == 0 else f'{lo:.2f}-{hi:.2f}' if c == 1 else f'≥{hi:.2f}'
    return f'{NAMES[i]} {LBL[c]} ({rng})'
print(f'trades: discovery 2010-22 {len(DISC)} (mean {st.mean(t["net"] for t in DISC):+.3f} R), confirmation 2023-26 {len(CONF)} '
      f'(mean {st.mean(t["net"] for t in CONF):+.3f} R); net R at today\'s cost\n')
print('SINGLE FEATURES (discovery mean R · n · t per cell)')
for i, nm in enumerate(NAMES):
    cs = sorted({cell(t, i) for t in DISC})
    row = []
    for c in cs:
        x = [t['net'] for t in DISC if cell(t, i) == c]
        row.append(f'{lab(i, c)}: {st.mean(x):+.3f} n{len(x)} t{tstat(x):+.1f}')
    print(f'  {nm:11} ' + ' | '.join(row))
looks = []
for i in range(len(NAMES)):
    for c in sorted({cell(t, i) for t in DISC}): looks.append(((i, c),))
for i, j in itertools.combinations(range(len(NAMES)), 2):
    for ci in sorted({cell(t, i) for t in DISC}):
        for cj in sorted({cell(t, j) for t in DISC}): looks.append(((i, ci), (j, cj)))
def members(S, key): return [t for t in S if all(cell(t, i) == c for i, c in key)]
scored = []
for key in looks:
    x = [t['net'] for t in members(DISC, key)]
    if len(x) >= 60: scored.append((tstat(x), st.mean(x), len(x), key))
scored.sort(reverse=True)
print(f'\n{len(looks)} cells looked at, {len(scored)} with ≥ 60 discovery trades. Discovery t distribution: '
      f'{sum(s[0] >= 3 for s in scored)} cells t ≥ 3, {sum(s[0] >= 2 for s in scored)} t ≥ 2, {sum(s[0] <= -2 for s in scored)} t ≤ −2')
print('\nTOP 10 DISCOVERY CELLS (2010-22) — the first 5 are the pre-registered candidates')
for k, (tt, m, n, key) in enumerate(scored[:10]):
    print(f'  {k + 1:2}. {" & ".join(lab(i, c) for i, c in key):70} {m:+.3f} R  n{n:4d}  t{tt:+.1f}')
print('\nCONFIRMATION 2023-26 (read once) — candidate vs the rest of the flags, same years')
for k, (tt, m, n, key) in enumerate(scored[:5]):
    inn = [t['net'] for t in members(CONF, key)]; out = [t['net'] for t in CONF if t not in members(CONF, key)]
    ok = len(inn) >= 40 and st.mean(inn) > 0 and tstat(inn) >= 2 and st.mean(inn) - st.mean(out) >= 0.1
    print(f'  {k + 1}. {" & ".join(lab(i, c) for i, c in key):70} in {st.mean(inn) if inn else float("nan"):+.3f} R n{len(inn):3d} '
          f't{tstat(inn):+.1f} | rest {st.mean(out):+.3f} R n{len(out)} → {"PASS" if ok else "FAIL"}')
print('\nfor reference: the BOTTOM 5 discovery cells on confirmation (do the worst stay bad?)')
for tt, m, n, key in scored[-5:]:
    inn = [t['net'] for t in members(CONF, key)]
    print(f'  {" & ".join(lab(i, c) for i, c in key):70} disc {m:+.3f} t{tt:+.1f} | conf {st.mean(inn) if inn else float("nan"):+.3f} n{len(inn)}')
