#!/usr/bin/env python3
"""flag_matrix.py — research/preregistered/2026-11-06_flag_matrix.md. Read-only.
M1 162-cell condition matrix, M2 ridge on 20 features, M3 ridge on 20 features + pairwise products — expanding window, per chart group."""
import bisect, csv, datetime as dt, statistics as st, sys
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT; rng = np.random.default_rng(20261106); ALPHA = 0.0167
ERAS = (('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
NQ = G.load('NQ'); AN = G.atr_series(NQ); NOW = AN[max(AN)]
SESS = [d for d in sorted(AN) if d >= 20100701 and (d, 'RTH') in NQ]
days = sorted(d for (d, s) in NQ if s == 'RTH'); ix = {d: i for i, d in enumerate(days)}; AD = sorted(AN)
VIX = {}
for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    try: m_, d_, y_ = r[0].split('/'); VIX[int(y_) * 10000 + int(m_) * 100 + int(d_)] = float(r[4])
    except (ValueError, IndexError): pass
VD = sorted(VIX)
def vix_prior(d): i = bisect.bisect_left(VD, d) - 1; return VIX[VD[i]] if i >= 0 else np.nan
ATRREL = {d: AN[d] / float(np.median([AN[x] for x in AD[i - 250:i]])) for i, d in enumerate(AD) if i >= 250}
def lastc(d):
    c = NQ[(d, 'RTH')]['c']; c = c[~np.isnan(c)]; return c[-1] if len(c) else np.nan
def mins(h): a, b = map(int, h.split(':')); return a * 60 + b - 570
T = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_battery2/base_feat.csv')):
    d = int(a[0]); R = abs(float(a[4]) - float(a[5])); i = ix.get(d)
    if d not in AN or R <= 0 or i is None or i < 21: continue
    k = mins(a[3]); di = 1 if a[2] == 'LONG' else -1; atr = AN[d]; rth = NQ[(d, 'RTH')]; o = rth['o'][0]; pc = lastc(days[i - 1])
    if np.isnan(o) or np.isnan(pc) or k < 1: continue
    vol = lambda dd: float(np.nansum(NQ[(dd, 'RTH')]['v'][:k])); bv = st.mean(vol(days[j]) for j in range(i - 20, i))
    p = NQ[(days[i - 1], 'RTH')]; last = rth['c'][k - 1]
    ctx = [di * (o - pc) / atr, ATRREL.get(d, np.nan), vol(d) / bv if bv > 0 else np.nan, di * (last - o) / atr,
           (np.nanmax(rth['h'][:k]) - np.nanmin(rth['l'][:k])) / atr, (np.nanmax(p['h']) - np.nanmin(p['l'])) / atr,
           float(dt.date(d // 10000, d // 100 % 100, d % 100).weekday()), vix_prior(d)]
    tf = int(a[12])
    T.append(dict(hh=a[3], why=a[1], d=d, y=d // 10000, tf=tf, grp='1m' if tf == 1 else '2m' if tf == 2 else '3-5m', dir=di, k=k, gap=abs(o - pc) / atr,
                  x=np.array([float(v) for v in a[13:25]] + ctx),
                  r=float(a[9]) / R - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (R * NOW / AN[d])))
T = [t for t in T if not np.isnan(t['x']).any()]
print(f'{len(T)} trades with every feature')
# M1 cells
early = [t for t in T if t['y'] <= 2014]
ca = np.percentile([t['x'][13] for t in early], [100 / 3, 200 / 3]); cg = np.percentile([t['gap'] for t in early], [100 / 3, 200 / 3])
def cell(t):
    tb = 0 if t['k'] < 45 else 1 if t['k'] < 75 else 2
    return (t['grp'], t['dir'], tb, int(np.searchsorted(ca, t['x'][13])), int(np.searchsorted(cg, t['gap'])))
for t in T:
    if t['y'] >= 2015:
        h = [u['r'] for u in T if u['y'] < t['y'] and cell(u) == cell(t)]
        t['M1s'] = sum(h) / (len(h) + 20) if h else 0.0; t['M1'] = t['M1s'] > 0
def ridge(mode):
    for Y in range(2015, 2027):
        for g in ('1m', '2m', '3-5m'):
            tr = [t for t in T if t['y'] < Y and t['grp'] == g]; te = [t for t in T if t['y'] == Y and t['grp'] == g]
            if len(tr) < 60 or not te: continue
            X = np.array([t['x'] for t in tr]); mu, sd = X.mean(0), X.std(0) + 1e-9
            def f(x):
                z = (x - mu) / sd
                if mode == 'M3': z = np.concatenate([z, np.array([z[i] * z[j] for i in range(len(z)) for j in range(i + 1, len(z))])])
                return z
            Z = np.array([f(t['x']) for t in tr]); y = np.array([t['r'] for t in tr]); lam = 10 * Z.shape[1]
            b = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
            cuts = np.percentile(Z @ b, [20, 40, 60, 80])
            for t in te: t[mode + 'g'] = 'EDCBA'[int(np.searchsorted(cuts, f(t['x']) @ b))]; t[mode] = t[mode + 'g'] in 'ABC'
ridge('M2'); ridge('M3')
def sess(keep):
    s = dict.fromkeys(SESS, 0.0)
    for t in T:
        if t['d'] in s and keep(t): s[t['d']] += t['r']
    return s
B = sess(lambda t: True)
for m, nm in (('M1', 'M1 162-cell matrix'), ('M2', 'M2 ridge 20 features'), ('M3', 'M3 ridge 20 + pairs')):
    X = sess(lambda t: t.get(m, True))
    per = [st.mean([X[d] - B[d] for d in SESS if lo <= d <= hi]) for _, lo, hi in ERAS]
    dd = np.array([X[d] - B[d] for d in SESS if d >= 20190101]); boot = np.array([rng.choice(dd, len(dd)).mean() for _ in range(5000)])
    p = float((boot <= 0).mean()); ok = per[0] > 0 and per[1] > 0 and p <= ALPHA
    line = f'{nm:22} per session vs every flag: 2019-22 {per[0]:+.4f}  2023-26 {per[1]:+.4f}  p {p:.4f} → {"PASS" if ok else "FAIL"}'
    for g, lo, hi in ERAS:
        k_ = [t['r'] for t in T if lo <= t['d'] <= hi and t.get(m)]; s_ = [t['r'] for t in T if lo <= t['d'] <= hi and not t.get(m, True)]
        line += f'\n{"":22} {g}: kept {st.mean(k_):+.3f} (n {len(k_)})  skipped {st.mean(s_) if s_ else float("nan"):+.3f} (n {len(s_)})'
    if m != 'M1':
        for g, lo, hi in ERAS:
            line += f'\n{"":22} {g} by grade: ' + '  '.join(f'{gr} {st.mean([t["r"] for t in T if lo <= t["d"] <= hi and t.get(m + "g") == gr] or [float("nan")]):+.2f}' for gr in 'ABCDE')
    print(line)

with open(f'{ROOT}/research/programs/out/flag_matrix_m1_kept.csv', 'w') as f:   # account test (2026-11-06_flag_matrix_account.md)
    for t in T:
        if t['y'] >= 2015: f.write(f"{t['d']},{t['hh']},{t['why']},{int(t['M1'])},{t.get('M2g', '')},{t['M1s']:.5f}\n")
