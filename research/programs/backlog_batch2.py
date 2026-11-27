#!/usr/bin/env python3
"""backlog_batch2.py — research/preregistered/2026-11-22_backlog_batch2.md. Read-only. → out/backlog_batch2.txt
Usage: python3 backlog_batch2.py <dir with flags_filled.csv, flags_rty.csv, flags_zn.csv>"""
import sys, numpy as np, pandas as pd
from scipy.stats import chi2_contingency
ROOTP = '/home/theone/Desktop/rithmic_engine/research/programs'; SC = sys.argv[1]; COST = 0.25
B = pd.read_csv('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv', header=None, usecols=range(6), names=['t', 'o', 'h', 'l', 'c', 'v'])
t = pd.to_datetime(B.t, unit='s'); B['d'] = t.dt.strftime('%Y%m%d').astype(int); B['m'] = t.dt.hour * 60 + t.dt.minute; B = B[(B.m >= 570) & (B.m < 960) & (t.dt.weekday < 5)]
days = [(d, g[['m', 'o', 'h', 'l', 'c', 'v']].values) for d, g in B.groupby('d') if len(g) >= 350]
PN = ['2010-19', '2020-24', '2025-26']; P = lambda d: 0 if d < 20200101 else 1 if d < 20250101 else 2
L = []
def say(s=''): L.append(s); print(s, flush=True)
def st(x): x = np.asarray(x, float); return (x.mean(), len(x), x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else 0.0) if len(x) else (np.nan, 0, 0.0)
def sim(g, i, s, stop, exit_m, trail=None):
    """enter at the open of bar i; stop first on each bar; optional trail behind the best close; exit at the close of the last bar before exit_m"""
    e = g[i, 1]; best = e
    for k in range(i, len(g)):
        if (s > 0 and g[k, 3] <= stop) or (s < 0 and g[k, 2] >= stop): return s * (stop - e) - COST
        if g[k, 0] >= exit_m - 1 or k == len(g) - 1: return s * (g[k, 4] - e) - COST
        if trail is not None:
            best = max(best, g[k, 4]) if s > 0 else min(best, g[k, 4]); ns = best - s * trail; stop = max(stop, ns) if s > 0 else min(stop, ns)
def poc(g, k):
    """POC price of bars 0..k-1: volume spread evenly over each bar's range, 30 equal bins; returns (poc bin, poc price)"""
    lo = g[:k, 3].min(); hi = g[:k, 2].max()
    if hi <= lo: return 15, lo
    w = (hi - lo) / 30; H = np.zeros(30); b0 = np.minimum(((g[:k, 3] - lo) / w).astype(int), 29); b1 = np.minimum(((g[:k, 2] - lo) / w).astype(int), 29)
    for a, b, v in zip(b0, b1, g[:k, 5]): H[a:b + 1] += v / (b - a + 1)
    j = int(H.argmax()); return j, lo + (j + 0.5) * w
rng = []; r5 = []; month_n = {}; prev_shape = None
T1 = {}; T45 = {}; T2 = {}; T3a = []; T3b = []; T4 = []; SH = []
for d, g in days:
    A = np.mean(rng[-14:]) if len(rng) >= 14 else None; rng.append(g[:, 2].max() - g[:, 3].min())
    mo = d // 100; month_n[mo] = month_n.get(mo, 0) + 1; ism = month_n[mo] in (1, 3); p = P(d); n = len(g); mm = g[:, 0].astype(int)
    bj, _ = poc(g, n); shape = 0 if bj >= 20 else 1 if bj <= 9 else 2; net = g[-1, 4] - g[0, 1]
    if A: SH.append((d, prev_shape, shape, net / A))
    r5_prev = list(r5[-14:])
    for a in range(0, n - 4, 5): r5.append(g[a:a + 5, 2].max() - g[a:a + 5, 3].min())
    ps = prev_shape; prev_shape = shape
    if not A or len(r5_prev) < 14: continue
    i600 = int(np.searchsorted(mm, 600))
    if i600 >= n or mm[i600] != 600 or i600 < 30: continue
    # B1 / #45
    taken = set()
    for k in range(i600, min(i600 + 30, n - 1)):
        if mm[k] > 629: break
        done5 = (k + 1) // 5; rr = (r5_prev + [g[a:a + 5, 2].max() - g[a:a + 5, 3].min() for a in range(0, done5 * 5, 5)])[-14:]; atr5 = np.mean(rr)
        for Lb in (15, 30):
            if k - Lb < 0: continue
            mv = g[k, 4] - g[k - Lb, 4]; s = 1 if mv > 0 else -1
            for kk in (0.5, 0.8, 1.5):
                for src, thr in (('5m', kk * atr5), ('day', kk * A / 12)):
                    if src == 'day' and Lb != 15: continue
                    if abs(mv) < thr: continue
                    for ex in ('trail', 'time'):
                        if src == 'day' and ex != 'trail': continue
                        key = (src, kk, Lb, ex)
                        if key in taken: continue
                        taken.add(key); e_m = 955 if ex == 'trail' else mm[k + 1] + 45
                        pts = sim(g, k + 1, s, g[k + 1, 1] - s * 0.05 * A, e_m, 0.033 * A if ex == 'trail' else None)
                        (T1 if src == '5m' else T45).setdefault(key, []).append((d, s, pts))
                        if key == ('5m', 0.8, 15, 'trail'):
                            T3b.append((d, ism, pts)); _, pp = poc(g, k + 1); T4.append((d, s * (g[k + 1, 1] - pp) > 0, pts))
    # B2
    mv = g[i600, 1] - g[0, 1]
    for thr in (0.25, 0.50):
        if abs(mv) >= thr * A:
            s = -1 if mv > 0 else 1
            for ex in (660, 955): T2.setdefault((thr, ex), []).append((d, s, sim(g, i600, s, g[i600, 1] - s * 0.25 * A, ex)))
    # B3a
    if ism:
        hi = g[i600 - 5:i600, 2].max(); lo = g[i600 - 5:i600, 3].min()
        for k in range(i600, min(i600 + 15, n - 1)):
            if g[k, 4] > hi or g[k, 4] < lo:
                s = 1 if g[k, 4] > hi else -1; T3a.append((d, s, sim(g, k + 1, s, lo if s > 0 else hi, 660))); break
V = {}
def line(name, rows, tag=None, col=2):
    X = pd.DataFrame(rows); X['p'] = X[0].map(P); s_ = [st(X[X.p == p][col]) for p in range(3)]; ok = all(m > 0 and tt >= 2 for m, n, tt in s_)
    if tag: V[tag] = 'PASS' if ok else 'FAIL'
    say(f'   {name:44s} ' + ' | '.join(f'{m:+6.2f} pt (n {n:4d}, t {tt:+.1f})' for m, n, tt in s_) + (f'   → {"PASS" if ok else "FAIL"}' if tag else '')); return ok
say(__doc__.strip().splitlines()[0]); say('periods ' + ' | '.join(PN) + ' · net points per trade, cost 0.25'); say()
say('B1. THE 10:00 MOMENTUM RULE (trend_tod_1000), 36 cells'); n1 = 0
for key in sorted(T1):
    for side, nm in ((0, 'both'), (1, 'long'), (-1, 'short')):
        rows = [r for r in T1[key] if side == 0 or r[1] == side]; n1 += line(f'k {key[1]} · L {key[2]} · {key[3]:5s} · {nm}', rows, None)
V['B1 10:00 momentum sweep'] = f'{n1} of 36 cells PASS'; say(f'   → {n1} of 36 cells pass in all three periods')
say('   #45, threshold from the day\'s ATR14 ÷ 12:'); n45 = sum(line(f'k {key[1]} · L 15 · trail · both', T45[key], None) for key in sorted(T45)); V['#45 day-ATR threshold'] = f'{n45} of 3 PASS'
say(); say('B2. FADE AT 10:00'); n2 = sum(line(f'open drive ≥ {thr} ATR · exit {"11:00" if ex == 660 else "15:55"}', T2[(thr, ex)], None) for thr, ex in sorted(T2)); V['B2 fade at 10:00'] = f'{n2} of 4 PASS'
say(); say('B3. ISM DAYS (1st and 3rd session of the month)'); line('(a) break of the 09:55-09:59 range, exit 11:00', T3a, 'B3a ISM-day breakout')
line('(b) base cell on ISM days', [r for r in T3b if r[1]], None); line('(b) base cell on the other days', [r for r in T3b if not r[1]], None)
say(); say('B4. PROFILE SHAPE (P = POC in the top third, b = bottom third, D = middle)'); NM = ['P', 'b', 'D']
S_ = pd.DataFrame(SH, columns=['d', 'prev', 'shape', 'net']).dropna(subset=['prev']); S_['prev'] = S_.prev.astype(int); S_['p'] = S_.d.map(P); res = []; hits = None
for p in [0, 1, 2]:
    X = S_[S_.p == p]; T = pd.crosstab(X.prev, X['shape']).reindex(index=range(3), columns=range(3), fill_value=0).values; chi, pv, _, ex = chi2_contingency(T); base = T.sum(0) / T.sum(); pr = T / T.sum(1, keepdims=True); res.append(pv)
    say(f'   {PN[p]}: chi-square p = {pv:.4f} · base ' + ' '.join(f'{NM[j]} {100*base[j]:.0f}%' for j in range(3)) + ' · ' + ' ; '.join(f'after {NM[i]}: ' + ' '.join(f'{NM[j]} {100*pr[i,j]:.0f}%' for j in range(3)) for i in range(3)))
    ratio = pr / base; hi_ = np.where(ratio >= 1.30, 1, np.where(ratio <= 0.70, -1, 0)) * (ex >= 20); hits = hi_ if hits is None else np.where(hits == hi_, hits, 0)
ok = all(v < 0.01 for v in res) and (hits != 0).any(); V['B4i shape Markov'] = 'PASS' if ok else 'FAIL'; say(f'   (i) shape transitions → {V["B4i shape Markov"]}')
say('   (ii) today\'s open→close move (ATR) by yesterday\'s shape: ' + ' ; '.join(f'{NM[k]} ' + ' | '.join('%+.3f (t %+.1f)' % (st(S_[(S_.prev == k) & (S_.p == p)].net)[0], st(S_[(S_.prev == k) & (S_.p == p)].net)[2]) for p in range(3)) for k in range(3)))
cols = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
def flags(fn, cost):
    F = pd.read_csv(f'{SC}/{fn}', header=None).iloc[:, :12].set_axis(cols, axis=1); F['R'] = (F.pts - cost) / (F.entry - F.stop).abs(); return F
F = flags('flags_filled.csv', 0.25); PS = dict(zip(S_.d, S_.prev)); F['ps'] = F.date.map(PS); F = F.dropna(subset=['ps']); F['p'] = F.date.map(P); MINN = [40, 40, 20]; vv = []
for k in range(3):
    x = F[F.ps == k]; o = F[F.ps != k]; per = [x[x.p == p].R.mean() for p in range(3)]; oth = [o[o.p == p].R.mean() for p in range(3)]; n = [int((x.p == p).sum()) for p in range(3)]; en = all(a >= b for a, b in zip(n, MINN))
    v = 'FILTER' if en and all(q < 0 for q in per) else 'SIZE HINT' if en and all(a <= b - 0.15 for a, b in zip(per, oth)) else 'read only'; vv.append(v)
    say(f'   (ii) flags after a {NM[k]} day: ' + ' | '.join(f'{a:+.2f} ({b})' for a, b in zip(per, n)) + ' · the other flags ' + ' | '.join(f'{a:+.2f}' for a in oth) + f'   → {v}')
V['B4ii shape → flags'] = 'PASS' if any(v != 'read only' for v in vv) else 'FAIL'
say('   (iii) #49 the base cell, entry beyond the developing POC in the trade\'s direction vs not:'); a = line('beyond the developing POC', [r for r in T4 if r[1]], None); line('not beyond', [r for r in T4 if not r[1]], None); V['#49 developing POC'] = 'PASS' if a else 'FAIL'
say(); say('B5. THE FLAG RULE ON OTHER MARKETS (same binary and config, prices scaled to a 0.25 tick): R per flag')
for fn, nm, cost, per in (('flags_rty.csv', 'RTY', 0.25, [(20170101, 20191231, '2017-19'), (20200101, 20241231, '2020-24'), (20250101, 20261231, '2025-26')]), ('flags_zn.csv', 'ZN', 0.08, [(20100101, 20191231, '2010-19'), (20200101, 20241231, '2020-24'), (20250101, 20261231, '2025-26')])):
    X = flags(fn, cost); s_ = [(lab, st(X[(X.date >= a) & (X.date <= b)].R)) for a, b, lab in per]; big = [x for _, x in s_ if x[1] >= 100]; ok = len(big) > 0 and all(m > 0 and tt >= 2 for m, n, tt in big); V[f'B5 flags on {nm}'] = 'PASS' if ok else 'FAIL'
    say(f'   {nm}: ' + ' | '.join(f'{lab} {m:+.2f} R (n {n}, t {tt:+.1f})' for lab, (m, n, tt) in s_) + f' · all {X.R.mean():+.2f} R (n {len(X)})   → {V[f"B5 flags on {nm}"]}')
say(); say('VERDICT: ' + ' · '.join(f'{k} {v}' for k, v in V.items()))
open(f'{ROOTP}/out/backlog_batch2.txt', 'w').write('\n'.join(L) + '\n')
