#!/usr/bin/env python3
"""level_skip_trail.py — research/preregistered/2026-11-24_level_skip_trail.md. Read-only research. → out/level_skip_trail.txt
Levels on the trades that already work: A skip a trade with a level close ahead; B arm a trail / break-even stop when the trade reaches a level.
SMOKE=1: trade counts and the room distribution only (nothing written)."""
import calendar, math, os, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/level_skip_trail.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
PER = [('2011-19', 20110101, 20191231), ('2020 → Nov-24', 20200101, 20241105), ('last 2 yrs', 20241106, 20991231)]
LISTS = {'GOR': f'{C}/out_filled/reports/gap_or_retest__full.wf_trades.csv', 'CASC': f'{C}/out_filled/reports/so_cascade__full.wf_trades.csv',
         'HOLD': f'{ROOT}/research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'}
SLIP = 0.50; L = []
def say(s=''): L.append(s); print(s, flush=True)

B = pd.read_csv(f'{C}/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
T = B.t.values.astype(np.int64); O = B.o.values; H = B.h.values; Lo = B.l.values; Cl = B.c.values; V = B.v.values.astype(float)
MOD = ((T % 86400) // 60).astype(int)
def ep(d, minute): return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + 60 * minute
def profile(i, j):
    h, l, v = H[i:j], Lo[i:j], V[i:j]; lo, hi = l.min(), h.max()
    if hi <= lo or v.sum() <= 0: return np.nan, np.nan, np.nan
    bn = max(0.25, round(Cl[j - 1] * 0.00005 / 0.25) * 0.25); nb = int((hi - lo) / bn) + 1
    a0 = np.clip(((l - lo) / bn).astype(int), 0, nb - 1); b0 = np.clip(((h - lo) / bn).astype(int), 0, nb - 1)
    per = v / (b0 - a0 + 1); d = np.zeros(nb + 1); np.add.at(d, a0, per); np.subtract.at(d, b0 + 1, per); p = np.cumsum(d)[:nb]
    k = int(np.argmax(p)); li = hi_i = k; acc = p[k]; tot = p.sum()
    while acc < 0.70 * tot and (li > 0 or hi_i < nb - 1):
        dn = p[li - 1] if li > 0 else -1.0; up = p[hi_i + 1] if hi_i < nb - 1 else -1.0
        if up >= dn: hi_i += 1; acc += up
        else: li -= 1; acc += dn
    return lo + (k + 0.5) * bn, lo + (hi_i + 1) * bn, lo + li * bn

dk = pd.to_datetime(T // 86400, unit='D'); KEY = (dk.year * 10000 + dk.month * 100 + dk.day).values
m = (MOD >= 570) & (MOD < 960) & (dk.weekday.values < 5)
R0 = pd.DataFrame({'d': KEY[m], 'h': H[m], 'l': Lo[m], 'c': Cl[m], 'mod': MOD[m]}); g = R0.groupby('d')
DAY = pd.DataFrame({'n': g.size(), 'hi': g.h.max(), 'lo': g.l.min(), 'close': g.c.last(), 'm0': g['mod'].first()}); DAY = DAY[(DAY.n >= 350) & (DAY.m0 == 570)].copy()
iso = pd.to_datetime(DAY.index.astype(str), format='%Y%m%d').isocalendar(); DAY['wk'] = iso.year.values * 100 + iso.week.values
WK = DAY.groupby('wk').agg(hi=('hi', 'max'), lo=('lo', 'min')); WKS = list(WK.index); DL = list(DAY.index); POS = {d: i for i, d in enumerate(DL)}
LVC = {}
def levels(d):
    if d in LVC: return LVC[d]
    out = None
    if d in POS and POS[d] > 0:
        i = POS[d]; p = DL[i - 1]; p0, p1 = np.searchsorted(T, ep(p, 570)), np.searchsorted(T, ep(p, 960)); poc, vah, val = profile(p0, p1)
        i0 = np.searchsorted(T, ep(d, 570)); n0 = np.searchsorted(T, ep(d, 570) - 930 * 60)
        onh, onl = (H[n0:i0].max(), Lo[n0:i0].min()) if i0 - n0 >= 200 else (np.nan, np.nan)
        wi = WKS.index(DAY.wk.iloc[i]); pwh, pwl = (WK.hi.iloc[wi - 1], WK.lo.iloc[wi - 1]) if wi > 0 else (np.nan, np.nan)
        out = np.array([DAY.hi.iloc[i - 1], DAY.lo.iloc[i - 1], DAY.close.iloc[i - 1], poc, vah, val, onh, onl, pwh, pwl])
    LVC[d] = out; return out

class Book:
    def __init__(s, name, path):
        t = pd.read_csv(path); t = t[t.stop_pts > 0].reset_index(drop=True); rows = []
        for r in t.itertuples():
            i = np.searchsorted(T, r.entry_epoch); lv = levels(int(r.date))
            if i >= len(T) or T[i] != r.entry_epoch or lv is None: continue
            E = O[i]; dist = int(r.dir) * (lv - E); dist = dist[np.isfinite(dist) & (dist >= 0)] / r.stop_pts
            room = dist.min() if len(dist) else np.inf; far = dist[dist >= 0.25]; lvl = far.min() if len(far) else np.inf
            rows.append((int(r.date), r.entry_epoch, r.exit_epoch, int(r.dir), r.gross_pts, r.net_pts, r.stop_pts, room, lvl))
        s.name = name; s.n_list = len(t); s.t = pd.DataFrame(rows, columns=['date', 'ee', 'xe', 'dir', 'gross', 'net', 'R', 'room', 'lvl'])
        s.fixed = float(np.median(s.t.lvl[(s.t.date <= 20191231) & np.isfinite(s.t.lvl)]))
    def walk(s, r, arm, mode):
        """gross points and whether the arm distance was reached; arm in R (inf = never); mode 'trail' (0.25 R behind best) or 'be'"""
        if not np.isfinite(arm): return r.gross, False
        i = np.searchsorted(T, r.ee); j = np.searchsorted(T, r.xe); d = r.dir; E = O[i]; R = r.R; stop = -R; best = 0.0; on = False
        for q in range(i, j):
            adv = (Lo[q] - E) if d > 0 else (E - H[q]); fav = (H[q] - E) if d > 0 else (E - Lo[q])
            if adv <= stop:
                return (stop - SLIP, on) if stop > -R else (r.gross, on)
            if fav > best: best = fav
            if best >= arm * R:
                on = True; ns = best - 0.25 * R if mode == 'trail' else 0.0
                if ns > stop: stop = ns
        return r.gross, on
    def cell(s, kind, mode):
        w = [s.walk(r, (r.lvl if kind == 'L' else s.fixed), mode) for r in s.t.itertuples()]
        return 3 * (2.0 * np.array([x[0] for x in w]) - 2.5), np.array([x[1] for x in w])

def dd(u):
    if not len(u): return 0.0
    eq = np.cumsum(u); return float((eq - np.maximum.accumulate(np.maximum(eq, 0))).min())
def welch(a, b):
    if len(a) < 3 or len(b) < 3: return 0.0
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); return (a.mean() - b.mean()) / se if se > 0 else 0.0
def yrs(a, z, last): return max((pd.to_datetime(str(min(z, last))) - pd.to_datetime(str(a))).days / 365.25, 0.1)

BK = {k: Book(k, p) for k, p in LISTS.items()}
say('Levels on the trades that already work: skip rule and level-armed trail — research/preregistered/2026-11-24_level_skip_trail.md')
for b in BK.values():
    x = b.t.room; say(f'{b.name}: {len(b.t)} of {b.n_list} trades with an entry bar and levels · room to the nearest level ahead: median {np.median(x[np.isfinite(x)]):.2f} R, < 0.5 R {100 * (x < 0.5).mean():.0f} %, < 1 R {100 * (x < 1).mean():.0f} %, none ahead {100 * (~np.isfinite(x)).mean():.0f} % · fixed twin arms at {b.fixed:.2f} R')
if os.environ.get('SMOKE'): raise SystemExit
say('3 micros, $2.50 a micro a trade, moved-stop exits 0.50 pt worse.'); say()

say('== PART A — skip a trade with a level close ahead (mean R of the list\'s net; KEPT vs SKIPPED)')
CA = []
for b in BK.values():
    t = b.t; r = (t.net / t.R).values; usd = 3 * (2.0 * t.gross.values - 2.5)
    for thr in (0.5, 1.0):
        sk = (t.room < thr).values; ok = True; signs = []; parts = []; ddok = True
        for (lab, a, z), need in zip(PER, (20, 20, 10)):
            p = ((t.date >= a) & (t.date <= z)).values; K, S = r[p & ~sk], r[p & sk]
            if len(K) < need or len(S) < need: ok = False
            df = (K.mean() - S.mean()) if len(K) and len(S) else 0.0; signs.append(df > 0)
            d0, d1 = dd(usd[p]), dd(usd[p & ~sk]); ddok &= d1 > d0
            parts.append(f'{lab}: kept {K.mean() if len(K) else 0:+.3f} ({len(K)}) skipped {S.mean() if len(S) else 0:+.3f} ({len(S)}) · dd ${d0:,.0f} → ${d1:,.0f} · net ${usd[p].sum():+,.0f} → ${usd[p & ~sk].sum():+,.0f}')
        p2 = (t.date >= 20200101).values; tv = welch(r[p2 & ~sk], r[p2 & sk])
        CA.append([f'{b.name} room < {thr} R', ok, all(signs), tv, ddok, parts])
ps = [math.erfc(abs(c[3]) / math.sqrt(2)) for c in CA]; order = np.argsort(ps); adj = [1.0] * len(ps); run = 0.0
for rank, i in enumerate(order): run = max(run, min(1.0, ps[i] * (len(ps) - rank))); adj[i] = run
passA = []
for c, pa in zip(CA, adj):
    good = c[1] and c[2] and c[3] >= 2 and pa < 0.05 and c[4]
    if good: passA.append(c[0])
    say(f'  {c[0]}: t {c[3]:+.2f}, Holm p {pa:.2f}, {"enough trades" if c[1] else "too few"}, kept better in all periods {"yes" if c[2] else "no"}, drawdown smaller in all {"yes" if c[4] else "no"} → {"PASS (candidate)" if good else "FAIL"}')
    for q in c[5]: say('      ' + q)
say()

say('== PART B — arm a stop when the trade reaches its level (L) vs the same rule at a fixed distance (F)')
rng = np.random.default_rng(20261124); passB = []
for b in BK.values():
    t = b.t; base = 3 * (2.0 * t.gross.values - 2.5); last = int(t.date.max()); res = {'BASE': (base, np.zeros(len(t), bool))}
    for kind in 'LF':
        for mi, mode in enumerate(('trail', 'be')): res[f'{kind}{mi + 1}'] = b.cell(kind, mode)
    say(f'-- {b.name} ({100 * np.isfinite(t.lvl).mean():.0f} % of trades have a level ≥ 0.25 R ahead; {100 * res["L1"][1].mean():.0f} % reach it)')
    for nm, (u, on) in res.items():
        say(f"  {nm:4s} " + ' | '.join(f"{lab}: ${u[((t.date >= a) & (t.date <= z)).values].sum() / yrs(a, z, last):+8,.0f}/yr dd ${dd(u[((t.date >= a) & (t.date <= z)).values]):8,.0f} win {100 * (u[((t.date >= a) & (t.date <= z)).values] > 0).mean():3.0f}%" for lab, a, z in PER))
    p20 = (t.date >= 20200101).values; i20 = np.where(p20)[0]
    for mi in (1, 2):
        u = res[f'L{mi}'][0]; f = res[f'F{mi}'][0]; pm = [((t.date >= a) & (t.date <= z)).values for _, a, z in PER]
        D = all(dd(u[p]) > dd(base[p]) for p in pm)
        nb = max(len(i20) // 20, 1); wins = 0
        for _ in range(1000):
            st = rng.integers(0, max(len(i20) - 20, 1), nb); ix = np.concatenate([i20[s_:s_ + 20] for s_ in st]); wins += dd(u[ix]) > dd(base[ix])
        Bq = wins / 1000 >= 0.80
        P = u[pm[1]].sum() > 0 and u[pm[2]].sum() > 0 and u[p20].sum() >= 0.5 * base[p20].sum()
        Cq = sum(dd(u[p]) > dd(f[p]) for p in pm) >= 2 and u[p20].sum() >= f[p20].sum()
        good = D and Bq and P and Cq
        if good: passB.append(f'{b.name} L{mi}')
        say(f"  {b.name} L{mi} ({'trail 0.25 R' if mi == 1 else 'break-even'} at the level): D drawdown smaller in all 3 {'yes' if D else 'no'} · B bootstrap {100 * wins / 1000:.0f} % (need 80) · P net 2020 → ${u[p20].sum():+,.0f} vs list ${base[p20].sum():+,.0f} {'yes' if P else 'no'} · C beats the fixed twin {'yes' if Cq else 'no'} → {'PASS (candidate)' if good else 'FAIL'}")
    say()
say(f"VERDICT: A skip rule {len(passA)} of {len(CA)} cells PASS{' — ' + ' · '.join(passA) if passA else ''} · B level-armed stop {len(passB)} of 6 cells PASS{' — ' + ' · '.join(passB) if passB else ''}")
open(OUT, 'w').write('\n'.join(L) + '\n')
