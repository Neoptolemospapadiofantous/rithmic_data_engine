#!/usr/bin/env python3
"""pd_entry_price.py — research/preregistered/2026-11-10_pd_entry_price.md. Read-only.
pd_gap_1000 (gap side, 10:00 straight path, stop 0.25 ATR, 2R, flat 15:55): market at the 10:00 close vs limits at a better price."""
import numpy as np, pandas as pd
R = '/home/theone/Desktop/rithmic_engine'
COST = {'NQ': 0.25, 'ES': 0.10}; PV = {'NQ': 20.0, 'ES': 50.0}; TICK = 0.25
I0959, I1000, I1129, I1554 = 29, 30, 119, 384          # RTH bar index from 09:30

def days(sym):
    d = pd.read_csv(f'{R}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    m = ((d.t % 86400) // 60).values
    d = d[(m >= 570) & (m <= 959)]; mm = ((d.t % 86400) // 60).values - 570; dk = (d.t // 86400).values
    out = {}
    for k, idx in pd.Series(np.arange(len(d))).groupby(dk):
        ix = idx.values
        if len(ix) < 350: continue
        a = np.full((390, 5), np.nan); a[mm[ix]] = d[['o', 'h', 'l', 'c', 'v']].values[ix]
        a = pd.DataFrame(a).ffill().bfill().values
        out[k] = a
    return out

def run(sym):
    D = days(sym); keys = sorted(D); rows = []
    trs = []
    for j, k in enumerate(keys):
        a = D[k]; o, h, l, c, v = a.T
        if j > 0:
            pc = D[keys[j - 1]][-1, 3]
            trs.append(max(h.max() - l.min(), abs(h.max() - pc), abs(l.min() - pc)))
        if j < 15: continue
        atr = np.mean(trs[-15:-1])                      # 14 prior sessions (trs[-1] is today's)
        pc = D[keys[j - 1]][-1, 3]; gap = o[0] - pc
        if abs(gap) < 0.1 * atr: continue
        Dd = np.sign(gap); cl = c[I0959]
        rng = max(h[:I1000].max() - l[:I1000].min(), TICK)
        if abs(cl - o[0]) / rng < 0.55 or (cl - o[0]) * Dd <= 0: continue
        tp = (h[:I1000] + l[:I1000] + c[:I1000]) / 3; vw = (tp * v[:I1000]).sum() / max(v[:I1000].sum(), 1)
        lim = {'E0': None, 'E1': (h[I0959] + l[I0959]) / 2, 'E2': vw, 'E3': cl - Dd * 0.1 * atr, 'E4': cl - Dd * 0.2 * atr}
        rec = {'day': pd.Timestamp(k, unit='D'), 'sym': sym}
        for e, L in lim.items():
            if L is None or (L - cl) * Dd >= 0: ent, fb = cl, I1000 - 1      # market / marketable limit: fill at the 10:00 close
            else:
                fb = None
                for b in range(I1000, I1129 + 1):
                    if (Dd > 0 and l[b] <= L - TICK) or (Dd < 0 and h[b] >= L + TICK): fb = b; break
                if fb is None: rec[e] = np.nan; continue
                ent = L
            risk = 0.25 * atr; st = ent - Dd * risk; tg = ent + Dd * 2 * risk; pts = None
            if fb >= I1000 and ((Dd > 0 and l[fb] <= st) or (Dd < 0 and h[fb] >= st)): pts = -risk
            else:
                for b in range(fb + 1, I1554 + 1):
                    hs = (Dd > 0 and l[b] <= st) or (Dd < 0 and h[b] >= st); ht = (Dd > 0 and h[b] >= tg) or (Dd < 0 and l[b] <= tg)
                    if hs: pts = -risk; break
                    if ht: pts = 2 * risk; break
                if pts is None: pts = (c[I1554] - ent) * Dd
            rec[e] = pts - COST[sym]; rec[e + '_R'] = (pts - COST[sym]) / risk
        rows.append(rec)
    return pd.DataFrame(rows)

L = [__doc__.strip().splitlines()[0], '']
E = ['E0', 'E1', 'E2', 'E3', 'E4']
NAMES = {'E0': 'market 10:00 close', 'E1': 'limit 09:59-bar mid', 'E2': 'limit VWAP', 'E3': 'limit 0.1 ATR back', 'E4': 'limit 0.2 ATR back'}
verd = {}
for sym in ('NQ', 'ES'):
    df = run(sym); y = df.day.dt.year
    pers = [('2010-19', 2010, 2019), ('2020-26', 2020, 2026), ('2025-26', 2025, 2026)] if sym == 'NQ' else [('2010-26', 2010, 2026)]
    L.append(f'== {sym}: {len(df)} signal days')
    L.append(f'{"entry":22s} | ' + ' | '.join(f'{p}: {"fill":>5s} {"R/tr":>6s} {"$/yr":>8s} {"missed@E0 $/yr":>14s} {"t vs E0":>7s}' for p, _, _ in pers))
    for e in E:
        cells = []
        for p, lo, hi in pers:
            s = df[(y >= lo) & (y <= hi)]
            yrs = len(s) and (s.day.max() - s.day.min()).days / 365.25 + 1 / 52
            f = s[e].notna(); fill = f.mean()
            usd = s[e].fillna(0) * PV[sym]; e0 = s['E0'] * PV[sym]
            Rt = s.loc[f, e + '_R'].mean() if f.any() else np.nan
            miss = e0[~f].sum() / yrs
            d = usd - e0; t = d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if e != 'E0' and d.std() > 0 else 0.0
            cells.append(f'{p}: {fill:5.0%} {Rt:+6.3f} {usd.sum() / yrs:+8.0f} {miss:+14.0f} {t:+7.2f}')
            verd[(sym, p, e)] = (usd.sum() / yrs, t)
        L.append(f'{e} {NAMES[e]:19s} | ' + ' | '.join(cells))
    L.append('')
L.append('== VERDICT (PASS: $/yr ≥ E0 in NQ 2010-19, 2020-26, 2025-26; paired t ≥ 2 in 2010-19; ES $/yr ≥ E0)')
for e in E[1:]:
    ok = all(verd[('NQ', p, e)][0] >= verd[('NQ', p, 'E0')][0] for p in ('2010-19', '2020-26', '2025-26')) \
        and verd[('NQ', '2010-19', e)][1] >= 2 and verd[('ES', '2010-26', e)][0] >= verd[('ES', '2010-26', 'E0')][0]
    L.append(f'{e} {NAMES[e]}: {"PASS" if ok else "FAIL"}')
open(f'{R}/research/programs/out/pd_entry_price.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
