#!/usr/bin/env python3
"""vp_session.py — research/preregistered/2026-11-06_volume_profile_session.md. Read-only.
How the volume profile shapes the RTH session, NQ + ES 2010-26: V1 magnet (prior POC vs its mirror), V2 open vs prior value area,
V3 POC migration by 11:00 → afternoon (beyond price momentum), V4 morning profile shape → afternoon."""
import statistics as st, time
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; TICK = 0.25
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))

def load(sym):
    D = {}
    for line in open(f'{ROOT}/data/edge_lab/cache/{sym}.csv'):
        p = line.split(','); ep = int(p[0]); m = (ep % 86400) // 60
        if not 570 <= m < 960: continue
        g = time.gmtime(ep); d = g.tm_year * 10000 + g.tm_mon * 100 + g.tm_mday
        D.setdefault(d, []).append((m, float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
    return D

def profile(bars):
    lo = min(b[3] for b in bars); hi = max(b[2] for b in bars); t0 = int(round(lo / TICK)); n = int(round(hi / TICK)) - t0 + 1
    v = np.zeros(n)
    for _, o, h, l, c, vol in bars:
        a, b = int(round(l / TICK)) - t0, int(round(h / TICK)) - t0
        if vol > 0: v[a:b + 1] += vol / (b - a + 1)
    if v.sum() <= 0: return None
    poc = int(np.argmax(v)); lo_i = hi_i = poc; tot = v.sum(); acc = v[poc]
    while acc < 0.7 * tot and (lo_i > 0 or hi_i < n - 1):
        up = v[hi_i + 1] if hi_i < n - 1 else -1; dn = v[lo_i - 1] if lo_i > 0 else -1
        if up >= dn: hi_i += 1; acc += up
        else: lo_i -= 1; acc += dn
    return (t0 + poc) * TICK, (t0 + lo_i) * TICK, (t0 + hi_i) * TICK   # POC, VAL, VAH

def ols(y, X):
    X = np.column_stack([np.ones(len(y))] + X); y = np.asarray(y)
    b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b; n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X); cov = XtXi @ (X.T * e ** 2) @ X @ XtXi * n / (n - k)
    return b, b / np.sqrt(np.diag(cov))

R = {}
for sym in ('NQ', 'ES'):
    D = load(sym); days = sorted(D)
    rows = []; prev_full = None; ranges = []
    for d in days:
        bars = D[d]; full = bars[-1][0] >= 930
        rng = max(b[2] for b in bars) - min(b[3] for b in bars)
        atr = st.mean(ranges[-14:]) if len(ranges) >= 14 else None
        if prev_full is not None and atr and d >= 20100701 and full and bars[0][0] == 570:
            pp, pval, pvah = prev_full
            o = bars[0][1]; c = bars[-1][4]; H = max(b[2] for b in bars); L = min(b[3] for b in bars)
            mirror = o - (pp - o)
            def first_touch(level):
                for m, _, h, l, _, _ in bars:
                    if l <= level <= h: return m - 570
                return None
            morning = [b for b in bars if b[0] < 660]; after = [b for b in bars if 660 <= b[0] <= 955]
            mp = profile(morning) if len(morning) >= 60 else None
            row = dict(d=d, atr=atr, o=o, c=c, H=H, L=L, poc=pp, val=pval, vah=pvah,
                       t_poc=first_touch(pp) if abs(pp - o) >= TICK else None, t_mir=first_touch(mirror) if abs(pp - o) >= TICK else None,
                       dist=abs(pp - o) / atr)
            if mp and after:
                p11 = morning[-1][4]; mh = max(b[2] for b in morning); ml = min(b[3] for b in morning)
                row.update(P=(p11 - o) / atr, M=(mp[0] - o) / atr, SHAPE=(mp[0] - (mh + ml) / 2) / (mh - ml) if mh > ml else 0.0,
                           AFT=(after[-1][4] - p11) / atr)
            rows.append(row)
        if full:
            pr = profile(bars)
            if pr: prev_full = pr
        ranges.append(rng)
    R[sym] = rows

for sym, rows in R.items():
    print(f'##### {sym}  ({len(rows)} sessions)')
    print('V1 MAGNET — P(session trades through the prior POC) vs its MIRROR (same distance, other side of the open)')
    for g, lo, hi in ERAS:
        rs = [r for r in rows if lo <= r['d'] <= hi and abs(r['poc'] - r['o']) >= TICK]
        a = sum(r['t_poc'] is not None for r in rs); b = sum(r['t_mir'] is not None for r in rs)
        both = [(r['t_poc'] is not None, r['t_mir'] is not None) for r in rs]; x = sum(1 for p, q in both if p and not q); y = sum(1 for p, q in both if q and not p)
        z = (x - y) / max(1, (x + y) ** 0.5)
        tp = [r['t_poc'] for r in rs if r['t_poc'] is not None]; tm = [r['t_mir'] for r in rs if r['t_mir'] is not None]
        print(f'  {g}: POC {100 * a / len(rs):3.0f}%  mirror {100 * b / len(rs):3.0f}%  (sign test z {z:+.1f})  median minutes to touch POC {st.median(tp):3.0f} vs '
              f'mirror {st.median(tm):3.0f}  (n {len(rs)}, median distance {st.median(r["dist"] for r in rs):.2f} ATR)')
    print('V2 OPEN vs PRIOR VALUE AREA — P(up), mean (close−open)/ATR, trend share, P(revisit prior POC)')
    for g, lo, hi in ERAS:
        cells = []
        for nm, f in (('above VAH', lambda r: r['o'] > r['vah']), ('inside', lambda r: r['val'] <= r['o'] <= r['vah']), ('below VAL', lambda r: r['o'] < r['val'])):
            rs = [r for r in rows if lo <= r['d'] <= hi and f(r)]
            if len(rs) < 20: continue
            up = 100 * st.mean(r['c'] > r['o'] for r in rs); mv = st.mean((r['c'] - r['o']) / r['atr'] for r in rs)
            tr = 100 * st.mean(abs(r['c'] - r['o']) / (r['H'] - r['L']) >= 0.55 for r in rs if r['H'] > r['L'])
            rv = 100 * st.mean(r['L'] <= r['poc'] <= r['H'] for r in rs)
            cells.append(f'{nm}: up {up:2.0f}% move {mv:+.3f} trend {tr:2.0f}% POC revisit {rv:2.0f}% (n {len(rs)})')
        print(f'  {g}: ' + ' | '.join(cells))
    for key, label in (('M', 'V3 POC MIGRATION'), ('SHAPE', 'V4 PROFILE SHAPE')):
        print(f'{label} — afternoon (11:00→15:55)/ATR ~ price momentum P + {key}: coefficients (t, HC1)')
        for g, lo, hi in ERAS + (('2019-26', 20190101, 20261231),):
            rs = [r for r in rows if lo <= r['d'] <= hi and 'AFT' in r]
            b, t = ols([r['AFT'] for r in rs], [[r['P'] for r in rs], [r[key] for r in rs]])
            b1, t1 = ols([r['AFT'] for r in rs], [[r[key] for r in rs]])
            print(f'  {g}: P {b[1]:+.3f} (t {t[1]:+.1f})  {key} {b[2]:+.3f} (t {t[2]:+.1f})   | {key} alone {b1[1]:+.3f} (t {t1[1]:+.1f})  n {len(rs)}')
    print()

print('VERDICTS (NQ decides; ES confirms the sign in 2019-26)')
for key in ('M', 'SHAPE'):
    sig, tN = [], None
    for g, lo, hi in ERAS + (('2019-26', 20190101, 20261231),):
        rs = [r for r in R['NQ'] if lo <= r['d'] <= hi and 'AFT' in r]
        b, t = ols([r['AFT'] for r in rs], [[r['P'] for r in rs], [r[key] for r in rs]])
        if g == '2019-26': tN = t[2]
        else: sig.append(np.sign(b[2]))
    rs = [r for r in R['ES'] if r['d'] >= 20190101 and 'AFT' in r]
    bE, _ = ols([r['AFT'] for r in rs], [[r['P'] for r in rs], [r[key] for r in rs]])
    ok = len(set(sig)) == 1 and abs(tN) >= 2.5 and np.sign(bE[2]) == sig[0]
    print(f'  {key}: NQ signs by era {[int(s) for s in sig]}, NQ 2019-26 t {tN:+.2f}, ES 2019-26 sign {int(np.sign(bE[2]))} → {"PASS" if ok else "FAIL"}')
