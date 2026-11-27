#!/usr/bin/env python3
"""session_patterns.py — research/preregistered/2026-11-06_session_patterns.md. Read-only.
13 pre-session features × 5 sessions × 3 targets (direction, size, trend); discovery 2010-18 with BH-FDR, replication 2019-22 AND 2023-26;
directional survivors sized against cost and checked on ES."""
import bisect, csv, datetime as dt, math, statistics as st, sys
import numpy as np
from scipy import stats
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
ROOT = G.ROOT
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
SES = ('ASIA', 'LONDON', 'NY OPEN', 'MIDDAY', 'CLOSE')
SL = {'NY OPEN': ('RTH', 0, 90), 'MIDDAY': ('RTH', 90, 270), 'CLOSE': ('RTH', 270, 390), 'ASIA': ('ASIA', 0, 480),
      'LONDON': ('LONDON', 0, 450), 'RTHDAY': ('RTH', 0, 390)}
VIX = {}
for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    try: m_, d_, y_ = r[0].split('/'); VIX[int(y_) * 10000 + int(m_) * 100 + int(d_)] = float(r[4])
    except (ValueError, IndexError): pass
VD = sorted(VIX)
def vix_before(d):
    i = bisect.bisect_left(VD, d) - 1
    return (VIX[VD[i]], VIX[VD[i]] / VIX[VD[i - 5]] - 1) if i >= 5 else (None, None)

def build(sym):
    D = G.load(sym); ATR = G.atr_series(D)
    days = sorted({d for d, s in D if s == 'RTH' and d in ATR and d >= 20100601})
    def sess(d, s):
        k, a0, a1 = SL[s]; a = D.get((d, k))
        if a is None: return None
        o, h, l, c, v = a['o'][a0:a1], a['h'][a0:a1], a['l'][a0:a1], a['c'][a0:a1], a['v'][a0:a1]
        ok = ~np.isnan(c)
        if ok.sum() < 0.6 * (a1 - a0): return None
        oo = o[ok][0]; cc = c[ok][-1]; hh = np.nanmax(h); ll = np.nanmin(l)
        return dict(o=oo, c=cc, h=hh, l=ll, v=float(np.nansum(v)), r=hh - ll)
    S = {(d, s): sess(d, s) for d in days for s in SES + ('RTHDAY',)}
    vol_hist = {s: [] for s in SES}; rows = []
    for i, d in enumerate(days):
        if i < 6: continue
        pd = days[i - 1]; atr = ATR[d]; R0 = S[(pd, 'RTHDAY')]; R5 = S[(days[i - 5], 'RTHDAY')]
        vx, vx5 = vix_before(d); wd = dt.date(d // 10000, d // 100 % 100, d % 100).weekday()
        for s in SES:
            x = S[(d, s)]
            prev = R0 if s == 'ASIA' else S[(d, SES[SES.index(s) - 1])]
            if x is None or prev is None or R0 is None: continue
            pv = prev['v']; vh = vol_hist[s]
            f = dict(F1=(prev['c'] - prev['o']) / atr, F2=prev['r'] / atr,
                     F3=abs(prev['c'] - prev['o']) / prev['r'] if prev['r'] > 0 else np.nan,
                     F4=(prev['c'] - prev['l']) / prev['r'] if prev['r'] > 0 else np.nan,
                     F5=pv / st.mean(vh[-20:]) if len(vh) >= 20 and st.mean(vh[-20:]) > 0 else np.nan,
                     F8=vx if vx is not None else np.nan, F9=vx5 if vx5 is not None else np.nan,
                     F10mon=1.0 if wd == 0 else (0.0 if wd in (1, 2, 3) else np.nan), F10fri=1.0 if wd == 4 else (0.0 if wd in (1, 2, 3) else np.nan),
                     F11=(R0['c'] - R0['l']) / R0['r'] if R0['r'] > 0 else np.nan, F12=(R0['c'] - R0['o']) / atr,
                     F13=(R0['c'] - R5['c']) / atr if R5 else np.nan)
            if s in ('NY OPEN', 'MIDDAY', 'CLOSE'):
                A1, L1, RD = S[(d, 'ASIA')], S[(d, 'LONDON')], S[(d, 'RTHDAY')]
                f['F6'] = (L1['c'] - A1['o']) / atr if A1 and L1 else np.nan
                f['F7'] = (RD['o'] - R0['c']) / atr if RD else np.nan
            vh.append(prev['v'])
            rows.append(dict(d=d, s=s, f=f, T1=(x['c'] - x['o']) / atr, T2=x['r'] / atr,
                             T3=float(x['r'] > 0 and abs(x['c'] - x['o']) / x['r'] >= 0.55)))
    return rows
def test(rows, s, fk, tk, cuts=None):
    """→ per era (diff top − bottom, p), cuts used"""
    R = [r for r in rows if r['s'] == s and not np.isnan(r['f'].get(fk, np.nan))]
    if fk.startswith('F10'):
        grp = lambda r: 'top' if r['f'][fk] == 1.0 else 'bot'
    else:
        if cuts is None:
            disc = [r['f'][fk] for r in R if r['d'] <= 20181231]
            if len(disc) < 60: return None, None
            cuts = (np.percentile(disc, 100 / 3), np.percentile(disc, 200 / 3))
        grp = lambda r: 'top' if r['f'][fk] >= cuts[1] else 'bot' if r['f'][fk] <= cuts[0] else 'mid'
    out = {}
    for g, lo, hi in ERAS + (('2019-26', 20190101, 20261231),):
        a = [r[tk] for r in R if lo <= r['d'] <= hi and grp(r) == 'top']; b = [r[tk] for r in R if lo <= r['d'] <= hi and grp(r) == 'bot']
        if len(a) < 20 or len(b) < 20: out[g] = (np.nan, 1.0, len(a), len(b)); continue
        t = stats.ttest_ind(a, b, equal_var=False)
        out[g] = (st.mean(a) - st.mean(b), float(t.pvalue), len(a), len(b))
    return out, cuts

NQ = build('NQ')
FEATS = ['F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10mon', 'F10fri', 'F11', 'F12', 'F13']
NAMES = dict(F1='prev session return', F2='prev session range', F3='prev session trendiness', F4='prev session close location',
             F5='prev session volume', F6='overnight return', F7='gap', F8='VIX level', F9='VIX 5-day change', F10mon='Monday (vs Tue-Thu)',
             F10fri='Friday (vs Tue-Thu)', F11='prior day close location (IBS)', F12='prior day return', F13='5-day return')
TN = dict(T1='direction', T2='size', T3='trend')
res = []
for s in SES:
    for fk in FEATS:
        if fk in ('F6', 'F7') and s in ('ASIA', 'LONDON'): continue
        for tk in ('T1', 'T2', 'T3'):
            o, cuts = test(NQ, s, fk, tk)
            if o: res.append((s, fk, tk, o, cuts))
ps = np.array([o['2010-18'][1] for *_, o, _ in res]); order = np.argsort(ps); n = len(ps); k = 0
for r_, i in enumerate(order, 1):
    if ps[i] <= 0.05 * r_ / n: k = r_
fdr = np.zeros(n, bool)
for r_, i in enumerate(order, 1): fdr[i] = r_ <= k
print(f'{n} tests; FDR-significant in 2010-18: {fdr.sum()}')
ES = None; surv = []
for j, (s, fk, tk, o, cuts) in enumerate(res):
    d0 = o['2010-18'][0]
    rep = fdr[j] and all(np.sign(o[g][0]) == np.sign(d0) and o[g][1] <= 0.05 for g in ('2019-22', '2023-26'))
    if rep: surv.append((s, fk, tk, o, cuts))
print(f'REPLICATED (FDR in 2010-18, same sign and p ≤ 0.05 in 2019-22 AND 2023-26): {len(surv)}\n')
for tk in ('T1', 'T3', 'T2'):
    print(f'--- {TN[tk].upper()} ---')
    for s, fk, tk2, o, cuts in surv:
        if tk2 != tk: continue
        line = f'  {s:8} {NAMES[fk]:32} top − bottom: ' + '  '.join(f'{g} {o[g][0]:+.3f} (p {o[g][1]:.0e})' for g, _, _ in ERAS)
        if tk == 'T1':
            pts = o['2019-26'][0] * 307
            if ES is None: ES = build('ES')
            oe, _ = test(ES, s, fk, tk)
            line += f'  | ≈ {pts:+.1f} pts/session at today\'s ATR ({abs(pts) / 1.36:.1f}× cost) | ES 2019-26 {oe["2019-26"][0]:+.3f} (p {oe["2019-26"][1]:.2f})'
        if tk == 'T3': line += '  (trend-session share)'
        print(line)
print('\n--- near misses: directional patterns FDR-significant in 2010-18 that did NOT replicate (first 12) ---')
for j, (s, fk, tk, o, cuts) in enumerate(res):
    if tk == 'T1' and fdr[j] and (s, fk, tk) not in [(a, b, c) for a, b, c, *_ in surv]:
        print(f'  {s:8} {NAMES[fk]:32} ' + '  '.join(f'{g} {o[g][0]:+.3f} (p {o[g][1]:.2f})' for g, _, _ in ERAS))
