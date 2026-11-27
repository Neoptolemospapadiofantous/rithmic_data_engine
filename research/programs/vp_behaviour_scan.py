#!/usr/bin/env python3
"""vp_behaviour_scan.py — research/preregistered/2026-11-06_vp_behaviour_scan.md. Read-only.
Volume-profile features (VP1-VP10) × 5 sessions × direction / size / trend with the session_patterns replication framework, plus a
descriptive behaviour table (re-entry into prior value, far edge, POC touch, sessions ending inside value). NQ decides, ES confirms."""
import math, statistics as st, sys
import numpy as np
from scipy import stats
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import globex_mr as G
TICK = 0.25
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
SES = ('ASIA', 'LONDON', 'NY OPEN', 'MIDDAY', 'CLOSE')
SL = {'NY OPEN': ('RTH', 0, 90), 'MIDDAY': ('RTH', 90, 270), 'CLOSE': ('RTH', 270, 390), 'ASIA': ('ASIA', 0, 480), 'LONDON': ('LONDON', 0, 450)}

def profile(h, l, v):
    ok = ~np.isnan(h) & (v > 0)
    if ok.sum() < 5: return None
    h, l, v = h[ok], l[ok], v[ok]; t0 = int(round(l.min() / TICK)); n = int(round(h.max() / TICK)) - t0 + 1
    vol = np.zeros(n)
    for hh, ll, vv in zip(h, l, v):
        a, b = int(round(ll / TICK)) - t0, int(round(hh / TICK)) - t0; vol[a:b + 1] += vv / (b - a + 1)
    poc = int(np.argmax(vol)); lo = hi = poc; tot = vol.sum(); acc = vol[poc]
    while acc < 0.7 * tot and (lo > 0 or hi < n - 1):
        up = vol[hi + 1] if hi < n - 1 else -1; dn = vol[lo - 1] if lo > 0 else -1
        if up >= dn: hi += 1; acc += up
        else: lo -= 1; acc += dn
    return (t0 + poc) * TICK, (t0 + lo) * TICK, (t0 + hi) * TICK

def build(sym):
    D = G.load(sym); ATR = G.atr_series(D)
    full = sorted(d for (d, s) in D if s == 'RTH' and D[(d, 'RTH')]['n_real'] >= 350 and not np.isnan(D[(d, 'RTH')]['o'][0]))
    PROF = {d: profile(D[(d, 'RTH')]['h'], D[(d, 'RTH')]['l'], D[(d, 'RTH')]['v']) for d in full}
    days = sorted(d for d in {d for d, s in D if s == 'RTH'} if d in ATR and d >= 20100601)
    def sess(d, s):
        k, a0, a1 = SL[s]; a = D.get((d, k))
        if a is None: return None
        c = a['c'][a0:a1]; ok = ~np.isnan(c)
        if ok.sum() < 0.6 * (a1 - a0): return None
        return dict(o=a['o'][a0:a1][ok][0], c=c[ok][-1], h=np.nanmax(a['h'][a0:a1]), l=np.nanmin(a['l'][a0:a1]))
    rows, beh = [], []
    for d in days:
        i = np.searchsorted(full, d)
        if i < 2: continue
        p1, p2 = full[i - 1], full[i - 2]
        P, Pb = PROF.get(p1), PROF.get(p2)
        if P is None or Pb is None: continue
        poc, val, vah = P; atr = ATR[d]; pc = D[(p1, 'RTH')]['c'][389]
        if np.isnan(pc): pc = D[(p1, 'RTH')]['c'][~np.isnan(D[(p1, 'RTH')]['c'])][-1]
        ov = max(0.0, min(vah, Pb[2]) - max(val, Pb[1])) / max(TICK, min(vah - val, Pb[2] - Pb[1]))
        R = D.get((d, 'RTH'))
        for s in SES:
            x = sess(d, s)
            if x is None: continue
            o = x['o']
            f = dict(VP1=1.0 if o > vah else (0.0 if val <= o <= vah else np.nan), VP2=1.0 if o < val else (0.0 if val <= o <= vah else np.nan),
                     VP3=(o - poc) / atr, VP4=abs(o - poc) / atr, VP5=(vah - val) / atr, VP6=(poc - Pb[0]) / atr, VP7=ov,
                     VP8=(pc - val) / (vah - val) if vah > val else np.nan)
            if s in ('MIDDAY', 'CLOSE') and R is not None:
                k0 = 90 if s == 'MIDDAY' else 270; dp = profile(R['h'][:k0], R['l'][:k0], R['v'][:k0])
                f['VP9'] = (dp[0] - o) / atr if dp else np.nan
                cc = R['c'][:k0]; cc = cc[~np.isnan(cc)]; f['VP10'] = float(np.mean((cc >= val) & (cc <= vah))) if len(cc) else np.nan
            rng_ = x['h'] - x['l']
            rows.append(dict(d=d, s=s, f=f, T1=(x['c'] - o) / atr, T2=rng_ / atr,
                             T3=float(rng_ > 0 and abs(x['c'] - o) / rng_ >= 0.55), inside_end=bool(val <= x["c"] <= vah)))
        # behaviour on the RTH session
        if R is not None and R['n_real'] >= 350 and not np.isnan(R['o'][0]):
            o = R['o'][0]; h, l = R['h'], R['l']
            loc = 'above VAH' if o > vah else 'below VAL' if o < val else 'inside'
            def first(mask):
                w = np.nonzero(mask)[0]; return int(w[0]) if len(w) else None
            t_poc = first((l <= poc) & (h >= poc))
            t_in = t_far = None
            if loc == 'above VAH':
                t_in = first(l <= vah)
                if t_in is not None: t_far = first(l[t_in:] <= val); t_far = None if t_far is None else t_far + t_in
            elif loc == 'below VAL':
                t_in = first(h >= val)
                if t_in is not None: t_far = first(h[t_in:] >= vah); t_far = None if t_far is None else t_far + t_in
            beh.append(dict(d=d, loc=loc, t_in=t_in, t_far=t_far, t_poc=t_poc))
    return rows, beh

def test(rows, s, fk, tk):
    R = [r for r in rows if r['s'] == s and not np.isnan(r['f'].get(fk, np.nan))]
    if fk in ('VP1', 'VP2'): grp = lambda r: 'top' if r['f'][fk] == 1.0 else 'bot'
    else:
        disc = [r['f'][fk] for r in R if r['d'] <= 20181231]
        if len(disc) < 60: return None
        c1, c2 = np.percentile(disc, 100 / 3), np.percentile(disc, 200 / 3)
        grp = lambda r: 'top' if r['f'][fk] >= c2 else 'bot' if r['f'][fk] <= c1 else 'mid'
    out = {}
    for g, lo, hi in ERAS + (('2019-26', 20190101, 20261231),):
        a = [r[tk] for r in R if lo <= r['d'] <= hi and grp(r) == 'top']; b = [r[tk] for r in R if lo <= r['d'] <= hi and grp(r) == 'bot']
        if len(a) < 20 or len(b) < 20: out[g] = (np.nan, 1.0); continue
        out[g] = (st.mean(a) - st.mean(b), float(stats.ttest_ind(a, b, equal_var=False).pvalue))
    return out

NAMES = dict(VP1='open above prior VAH (vs inside)', VP2='open below prior VAL (vs inside)', VP3='open − prior POC (signed)',
             VP4='|open − prior POC| distance', VP5='prior value-area width', VP6='POC migration (prior vs day before)',
             VP7='overlap of the prior two value areas', VP8='prior close location in value', VP9='developing POC − session open',
             VP10='share of today inside prior value')
TN = dict(T1='DIRECTION', T2='SIZE', T3='TREND')
NQ, NQB = build('NQ'); ES, ESB = build('ES')
res = []
for s in SES:
    for fk in NAMES:
        if fk in ('VP9', 'VP10') and s not in ('MIDDAY', 'CLOSE'): continue
        for tk in ('T1', 'T2', 'T3'):
            o = test(NQ, s, fk, tk)
            if o: res.append((s, fk, tk, o))
ps = np.array([o['2010-18'][1] for *_, o in res]); order = np.argsort(ps); n = len(ps); k = 0
for r_, i in enumerate(order, 1):
    if ps[i] <= 0.05 * r_ / n: k = r_
fdr = np.zeros(n, bool)
for r_, i in enumerate(order, 1): fdr[i] = r_ <= k
surv = [x for j, x in enumerate(res) if fdr[j] and all(np.sign(x[3][g][0]) == np.sign(x[3]['2010-18'][0]) and x[3][g][1] <= 0.05 for g in ('2019-22', '2023-26'))]
print(f'{n} tests; FDR-significant in 2010-18: {fdr.sum()}; REPLICATED (same sign, p ≤ 0.05 in 2019-22 AND 2023-26): {len(surv)}\n')
for tk in ('T1', 'T3', 'T2'):
    print(f'--- {TN[tk]} ---')
    for s, fk, tk2, o in surv:
        if tk2 != tk: continue
        line = f'  {s:8} {NAMES[fk]:38} top − bottom: ' + '  '.join(f'{g} {o[g][0]:+.3f} (p {o[g][1]:.0e})' for g, _, _ in ERAS)
        if tk == 'T1':
            pts = o['2019-26'][0] * 307; oe = test(ES, s, fk, tk)
            line += f' | ≈ {pts:+.1f} pts at today\'s ATR ({abs(pts) / 1.36:.1f}× cost{" — tradeable-sized" if abs(pts) >= 2.72 else ""}) | ES 2019-26 {oe["2019-26"][0]:+.3f} (p {oe["2019-26"][1]:.2f})'
        print(line)
print('\n--- directional tests FDR-significant in 2010-18 that did NOT replicate ---')
for j, (s, fk, tk, o) in enumerate(res):
    if tk == 'T1' and fdr[j] and (s, fk, tk, o) not in surv:
        print(f'  {s:8} {NAMES[fk]:38} ' + '  '.join(f'{g} {o[g][0]:+.3f} (p {o[g][1]:.2f})' for g, _, _ in ERAS))

print('\nBEHAVIOUR TABLE (RTH session vs the prior full session\'s profile)')
for sym, B, rows in (('NQ', NQB, NQ), ('ES', ESB, ES)):
    print(f'== {sym}')
    for g, lo, hi in ERAS:
        cells = []
        for loc in ('above VAH', 'below VAL', 'inside'):
            b = [x for x in B if lo <= x['d'] <= hi and x['loc'] == loc]
            if not b: continue
            pin = [x for x in b if x['t_in'] is not None]; pfar = [x for x in b if x['t_far'] is not None]; ppoc = [x for x in b if x['t_poc'] is not None]
            if loc == 'inside':
                cells.append(f'inside n {len(b)}: POC touched {100 * len(ppoc) / len(b):.0f} % (median {st.median([x["t_poc"] for x in ppoc]) if ppoc else 0:.0f} min)')
            else:
                cells.append(f'{loc} n {len(b)}: back in value {100 * len(pin) / len(b):.0f} % (median {st.median([x["t_in"] for x in pin]) if pin else 0:.0f} min), '
                             f'far edge after re-entry {100 * len(pfar) / max(1, len(pin)):.0f} % of re-entries ({100 * len(pfar) / len(b):.0f} % of all; median '
                             f'{st.median([x["t_far"] for x in pfar]) if pfar else 0:.0f} min), POC {100 * len(ppoc) / len(b):.0f} %')
        print(f'  {g}:\n    ' + '\n    '.join(cells))
    print('  P(session ends inside prior value): ' + ' | '.join(
        f'{s} ' + '/'.join(f'{100 * st.mean(r["inside_end"] for r in rows if r["s"] == s and lo <= r["d"] <= hi):.0f}' for _, lo, hi in ERAS) for s in SES) + '  (%, by era)')
