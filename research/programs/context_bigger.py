#!/usr/bin/env python3
"""context_bigger.py — part C of research/preregistered/2026-11-03_context_takeskip.md. Read-only.
Weekly position and 20-session trend as take/skip filters on the gap retest and the 10:00 pair."""
import csv, math, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4]).to_numpy(float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
rth = (mod >= 570) & (mod < 960)
idx = collections.defaultdict(list)
for i in np.nonzero(rth)[0]: idx[int(day[i])].append(i)
S = []   # (ymd, date, open, high, low, close)
for dd in sorted(idx):
    ii = np.array(idx[dd])
    if len(ii) < 350: continue
    ii = ii[np.argsort(mod[ii])]
    d = dt.date(1970, 1, 1) + dt.timedelta(days=int(dd))
    S.append((int(d.strftime('%Y%m%d')), d, a[ii[0], 1], a[ii, 2].max(), a[ii, 3].min(), a[ii[-1], 4]))
ctx = {}
for k in range(25, len(S)):
    ymd, d, o = S[k][0], S[k][1], S[k][2]
    atr = np.mean([s[3] - s[4] for s in S[k - 14:k]])
    closes = [s[5] for s in S[k - 20:k]]; m20 = np.mean(closes); last = S[k - 1][5]
    trend = 1 if last > m20 + 0.5 * atr else -1 if last < m20 - 0.5 * atr else 0
    wk = d.isocalendar()[:2]
    prevw = [s for s in S[max(0, k - 12):k] if s[1].isocalendar()[:2] != wk]
    if not prevw: continue
    lastwk = prevw[-1][1].isocalendar()[:2]; pw = [s for s in prevw if s[1].isocalendar()[:2] == lastwk]
    hi = max(s[3] for s in pw); lo = min(s[4] for s in pw)
    pos = (o - lo) / (hi - lo) if hi > lo else 0.5
    ctx[ymd] = (trend, pos)
def load(sid):
    out = []
    for r in csv.DictReader(open(f'{A}/{sid}__full.wf_trades.csv')):
        d = int(r['date']); k = 307.0 / float(r['atr']); g = float(r['gross_pts']); sp = float(r['stop_pts'])
        out.append((d, int(r['dir']), g * k - 1.36 - (0.5 if g <= -0.98 * sp else 0)))
    return out
def stat(x): x = np.asarray(x, float); return x.mean(), x.std(ddof=1) / math.sqrt(len(x)) if len(x) > 1 else float('nan'), len(x)
def pf(x): x = np.asarray(x); l = -x[x < 0].sum(); return x[x > 0].sum() / l if l > 0 else float('inf')
RULES = {'agrees with 20-session trend': lambda tr, pos, dr: tr == dr,
         'not chasing: skip longs in top third / shorts in bottom third of last week': lambda tr, pos, dr: not ((dr > 0 and pos > 2 / 3) or (dr < 0 and pos < 1 / 3))}
print('pts per MNQ trade at today size, cost 1.36 (+0.5 on stops); 2011-24 | holdout 2025-26')
for sid in ('gap_or_retest', 'pdm_gap', 'pdm_mom', 'm1_10am_all', 'hw_gap_or_retest_rr075_s1'):
    T = [x for x in load(sid) if x[0] in ctx]
    print(f'\n{sid}: {len(T)} trades')
    for rn, rule in RULES.items():
        res = {}
        for per, lo, hi in (('fit', 20110101, 20241231), ('ho', 20250101, 20261231)):
            tk = [x[2] for x in T if lo <= x[0] <= hi and rule(*ctx[x[0]], x[1])]
            sk = [x[2] for x in T if lo <= x[0] <= hi and not rule(*ctx[x[0]], x[1])]
            res[per] = (tk, sk)
        tk, sk = res['fit']; mt, st, nt = stat(tk); ms, ss, ns = stat(sk)
        diff = mt - ms; se = math.sqrt(st ** 2 + ss ** 2); keep = nt / (nt + ns)
        htk, hsk = res['ho']; hd = (np.mean(htk) if htk else float('nan')) - (np.mean(hsk) if hsk else float('nan'))
        ok = diff >= 2 * se and hd > 0 and keep >= 0.6
        print(f'  {rn:72} take {nt:4d} {mt:+6.2f} PF {pf(tk):4.2f} | skip {ns:4d} {ms:+6.2f} PF {pf(sk):4.2f} | diff {diff:+6.2f} ± {se:5.2f} '
              f'keep {100*keep:3.0f}% | holdout diff {hd:+6.2f} (take {len(htk)} PF {pf(htk):4.2f}) {"PASS" if ok else "fail"}')
