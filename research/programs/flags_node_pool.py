#!/usr/bin/env python3
"""flags_node_pool.py — research/preregistered/2026-12-14_flags_node_pool.md. Read-only research. → out/flags_node_pool.txt
Gap-side 1-minute flags against 32 level families × 8 positions (level behind / ahead of the entry), with a placebo null."""
import contextlib, datetime as dtm, io, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/flags_node_pool.txt'; CSV = OUT.replace('.txt', '_cells.csv')
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def head(name, cut):
    src = open(f'{ROOT}/research/programs/{name}').read().split(cut)[0]; ns = {'__file__': f'{ROOT}/research/programs/{name}'}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, name, 'exec'), ns)
    return ns
VP = head('vp_node_touches.py', 'def touch('); GM = head('gamma_strike_entries.py', 'def touch(')
EP, O, H, L, C, V, TOD = (VP[k] for k in ('EP', 'O', 'H', 'L', 'C', 'V', 'TOD')); S = VP['S']; nodes = VP['nodes']; GL = GM['LV']
def prof(idx, b):                           # POC, VAL, VAH of the bars in idx
    lo, hi, v = L[idx], H[idx], V[idx]
    if len(idx) < 15 or v.sum() <= 0: return None
    base = lo.min(); a = np.floor((lo - base) / b).astype(np.int64); z = np.floor((hi - base) / b).astype(np.int64); n = int(z.max()) + 1
    d = np.zeros(n + 1); per = v / (z - a + 1); np.add.at(d, a, per); np.add.at(d, z + 1, -per); h = np.cumsum(d)[:n]
    p = int(h.argmax()); l = q = p; got = h[p]; need = 0.70 * h.sum()
    while got < need and (l > 0 or q < n - 1):
        left = h[l - 1] if l > 0 else -1.0; right = h[q + 1] if q < n - 1 else -1.0
        if right > left: q += 1; got += right
        else: l -= 1; got += left
    return base + (p + 0.5) * b, base + l * b, base + (q + 1) * b
for s in S: s['hi'] = float(H[s['i0']:s['i1']].max()); s['lo'] = float(L[s['i0']:s['i1']].min())
def week(d): t = dtm.date(d // 10000, d // 100 % 100, d % 100).isocalendar(); return t[0] * 100 + t[1]
WK = {}
for s in S:
    w = week(s['d']); a = WK.get(w); WK[w] = (max(a[0], s['hi']), min(a[1], s['lo'])) if a else (s['hi'], s['lo'])
WKS = sorted(WK)
rng = np.random.default_rng(20261214); NPL = 20
for j, s in enumerate(S):
    if 'lv' not in s or j < 11: continue
    atr = s['atr']; b = max(0.25, 0.02 * atr); p = S[j - 1]; lv = s['lv']; D = {k: [lv[k]] for k in ('POC', 'VAH', 'VAL', 'HVN', 'LVN', 'ONPOC') if k in lv}
    D['PDH'], D['PDL'], D['PDC'], D['PDM'] = [p['hi']], [p['lo']], [p['close']], [(p['hi'] + p['lo']) / 2]
    o0 = int(np.searchsorted(EP, EP[s['i0']] - 55800))
    if s['i0'] - o0 >= 30:
        D['ONH'], D['ONL'] = [float(H[o0:s['i0']].max())], [float(L[o0:s['i0']].min())]
        on = nodes(o0, s['i0'], b, p['close'])
        if on: D['ONVAH'], D['ONVAL'] = [on['VAH']], [on['VAL']]
    w = week(s['d']); k = WKS.index(w)
    if k > 0: D['PWH'], D['PWL'] = [WK[WKS[k - 1]][0]], [WK[WKS[k - 1]][1]]
    c5 = prof(np.concatenate([np.arange(S[q]['i0'], S[q]['i1']) for q in range(j - 5, j)]), b)
    if c5: D['C5POC'], D['C5VAL'], D['C5VAH'] = [c5[0]], [c5[1]], [c5[2]]
    npoc = []
    for q in range(j - 10, j):
        pq = S[q].get('ownpoc')
        if pq is None:
            r = prof(np.arange(S[q]['i0'], S[q]['i1']), b); pq = S[q]['ownpoc'] = r[0] if r else float('nan')
        if pq == pq and not any(S[m]['lo'] <= pq <= S[m]['hi'] for m in range(q + 1, j)): npoc.append(pq)
    if npoc: D['NPOC'] = npoc
    g = GL.get(s['d'])
    if g: D['GKING'] = [g['king']]; s['gw'] = (g['putw'], g['callw'])
    s['PL'] = [p['close'] + rng.uniform(-1, 1) * atr for _ in range(NPL)]
    s['D'] = D
def skipset(p): return {int(x[:10].replace('-', '')) for x in open(f'{ROOT}/{p}') if x[:1].isdigit()}
SKIP = skipset('config/skip_days/fomc.txt') | skipset('config/skip_days/opex_week.txt')
BY = {s['d']: s for s in S if 'D' in s}
FAMS = ['POC', 'VAH', 'VAL', 'HVN', 'LVN', 'ONPOC', 'PDH', 'PDL', 'PDC', 'PDM', 'ONH', 'ONL', 'ONVAH', 'ONVAL', 'PWH', 'PWL', 'C5POC', 'C5VAH', 'C5VAL',
        'NPOC', 'R100', 'GKING', 'GWALL', 'OPEN', 'OR5H', 'OR5L', 'OR15H', 'OR15L', 'VWAP', 'DPOC', 'HOD', 'LOD'] + [f'PL{i:02d}' for i in range(NPL)]
BANDS = (0.05, 0.10, 0.15, 0.25); R_, Y_ = [], []; FLAG = {(f, pos, b): [] for f in FAMS for pos in ('BEHIND', 'AHEAD') for b in BANDS}
for ln in open(f'{LIVE}/flags_abkcfg_trades.csv'):
    c = ln.strip().split(',')
    if len(c) < 12 or not c[0].isdigit(): continue
    y = int(c[0]); m = int(c[3][:2]) * 60 + int(c[3][3:]); e, st = float(c[4]), float(c[5]); sd = abs(e - st)
    if y < 20110701 or m >= 660 or sd > 40 or sd <= 0 or y in SKIP or y not in BY: continue
    s = BY[y]; atr = s['atr']; sg = 1 if c[2] == 'LONG' else -1; i0 = s['i0']; ie = i0 + int(np.searchsorted(TOD[i0:s['i1']], m * 60))
    D = dict(s['D']); D['R100'] = [math.floor(e / 100) * 100.0, math.ceil(e / 100) * 100.0]
    if 'gw' in s:
        w = s['gw'][0] if sg == 1 else s['gw'][1]
        if w is not None: D['GWALL'] = [w]
    D['OPEN'] = [float(O[i0])]
    if ie - i0 >= 5: D['OR5H'], D['OR5L'] = [float(H[i0:i0 + 5].max())], [float(L[i0:i0 + 5].min())]
    if ie - i0 >= 15: D['OR15H'], D['OR15L'] = [float(H[i0:i0 + 15].max())], [float(L[i0:i0 + 15].min())]
    if ie > i0:
        tp = (H[i0:ie] + L[i0:ie] + C[i0:ie]) / 3; vv = V[i0:ie]
        if vv.sum() > 0: D['VWAP'] = [float((tp * vv).sum() / vv.sum())]
        D['HOD'], D['LOD'] = [float(H[i0:ie].max())], [float(L[i0:ie].min())]
        dp = prof(np.arange(i0, ie), max(0.25, 0.02 * atr))
        if dp: D['DPOC'] = [dp[0]]
    for i, v in enumerate(s['PL']): D[f'PL{i:02d}'] = [v]
    R_.append((float(c[9]) - 0.25) / sd); Y_.append(y)
    for f in FAMS:
        ds = [sg * (e - N) / atr for N in D.get(f, [])]
        for b in BANDS:
            FLAG[(f, 'BEHIND', b)].append(any(0 <= d <= b for d in ds)); FLAG[(f, 'AHEAD', b)].append(any(-b <= d < 0 for d in ds))
R = np.array(R_); Y = np.array(Y_); PP = ((20110101, 20181231), (20190101, 20241231), (20250101, 20261231)); PM = [(Y >= a) & (Y <= b) for a, b in PP]; POOL = PM[0] | PM[1]
rows = []
for key, fl in FLAG.items():
    K = np.array(fl); n = [int((pm & K).sum()) for pm in PM]; gap = []
    for pm in PM:
        k, r = R[pm & K], R[pm & ~K]; gap.append(float(k.mean() - r.mean()) if len(k) and len(r) else float('nan'))
    k, r = R[POOL & K], R[POOL & ~K]
    t = float((k.mean() - r.mean()) / math.sqrt(k.var(ddof=1) / len(k) + r.var(ddof=1) / len(r))) if len(k) > 2 and len(r) > 2 else float('nan')
    rows.append(dict(fam=key[0], pos=key[1], band=key[2], n=n, gap=gap, t=t, kept=[float(R[pm & K].mean()) if (pm & K).any() else float('nan') for pm in PM]))
plc = [r for r in rows if r['fam'].startswith('PL')]; real = [r for r in rows if not r['fam'].startswith('PL')]
pt = np.array([abs(r['t']) for r in plc if r['t'] == r['t'] and min(r['n'][:2]) >= 40]); pmax = float(pt.max()); p95 = float(np.percentile(pt, 95))
def sep(r):
    return r['n'][0] >= 40 and r['n'][1] >= 40 and r['n'][2] >= 10 and r['t'] == r['t'] and all(g == g for g in r['gap']) \
        and (all(g > 0 for g in r['gap']) or all(g < 0 for g in r['gap'])) and abs(r['t']) >= 3.9 and abs(r['t']) > pmax
with open(CSV, 'w') as f:
    f.write('family,position,band_atr,n_p1,n_p2,n_p3,kept_r_p1,kept_r_p2,kept_r_p3,gap_p1,gap_p2,gap_p3,t_p1p2\n')
    for r in rows: f.write(f"{r['fam']},{r['pos']},{r['band']},{r['n'][0]},{r['n'][1]},{r['n'][2]}," + ','.join(f'{x:.4f}' for x in r['kept'] + r['gap']) + f",{r['t']:.3f}\n")
say(__doc__.strip().splitlines()[0])
say(f'flags: {len(R)} · mean R P1 {R[PM[0]].mean():+.3f} · P2 {R[PM[1]].mean():+.3f} · P3 {R[PM[2]].mean():+.3f}')
enough = [r for r in real if min(r['n'][:2]) >= 40 and r['n'][2] >= 10 and r['t'] == r['t']]
same = [r for r in enough if all(g > 0 for g in r['gap']) or all(g < 0 for g in r['gap'])]
say(f'cells: {len(real)} real · {len(enough)} with enough flags · {len(same)} with the same sign in P1, P2 and P3 (chance alone: about {len(enough)/4:.0f})')
say(f'placebo: {len(pt)} cells with enough flags · |t| 95th percentile {p95:.2f} · largest {pmax:.2f}'); say()
def line(r): return (f"{r['fam']:6s} {r['pos']:6s} ≤{r['band']:.2f} | " + ' | '.join(f"{r['n'][i]:4d} {r['kept'][i]:+.3f} {r['gap'][i]:+.3f}" for i in range(3)) + f" | {r['t']:+5.2f} | " + ('SEPARATES' if sep(r) else '—'))
say('the 25 real cells with the largest |t|, among cells with the same sign in all three periods')
say('family position band | P1 n  keptR  gap | P2 n  keptR  gap | P3 n  keptR  gap | t P1+P2 |')
for r in sorted(same, key=lambda r: -abs(r['t']))[:25]: say(line(r))
say(); say('best cell per family (largest |t| with enough flags; * = same sign in all three periods)')
for fam in FAMS[:32]:
    cs = [r for r in enough if r['fam'] == fam]
    if not cs: say(f'{fam:6s} — not enough flags near it'); continue
    r = max(cs, key=lambda r: abs(r['t'])); say(line(r) + (' *' if r in same else ''))
npass = sum(sep(r) for r in real)
say(); say('Gamma = quarterly NQ options only. Every cell: out/flags_node_pool_cells.csv. A pass is a candidate, never a live change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of {len(real)} cells separate')
open(OUT, 'w').write('\n'.join(LN) + '\n')
