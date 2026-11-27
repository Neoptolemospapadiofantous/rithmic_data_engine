#!/usr/bin/env python3
"""level_flow_first_signal.py — research/preregistered/2026-11-24_level_flow_first_signal.md. Read-only research.
An "Orion-like" build: 20 levels, an order-flow rule on the touch bar, direction towards value, only the day's first signal minute,
tuned on one year (2023-11-06 → 2024-11-05) and judged on the data around it. → out/level_flow_first_signal.txt
SMOKE=1: day counts, level coverage and TUNE signal counts only (no trade results, nothing written)."""
import calendar, math, os, itertools, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out/level_flow_first_signal.txt'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv'
PER = {'PRE': (20230301, 20231105), 'TUNE': (20231106, 20241105), 'A': (20241106, 20260319), 'B': (20260921, 20261105)}
COST, COST_NQ, SLIP, RISK = 1.25, 0.25, 0.50, 250.0
LV = ['PD high', 'PD low', 'PD close', 'PD POC', 'PD VAH', 'PD VAL', 'ON high', 'ON low', 'ON POC', 'ON VAH', 'ON VAL', 'PW high', 'PW low',
      'VWAP', 'VWAP+1', 'VWAP-1', 'VWAP+2', 'VWAP-2', 'OR5 high', 'OR5 low']
VAL = ['V1 PD POC', 'V2 VWAP']; FLOW = ['F0 none', 'F1 absorb 10%', 'F1 absorb 20%', 'F2 initiative 10%', 'F2 initiative 20%', 'F3 volume 1.5x']
STOPS = [0.10, 0.15, 0.20]; EXITS = ['E1 half 0.75R/BE/3R', 'E2 1R', 'E3 2R']
L = []
def say(s=''): L.append(s); print(s, flush=True)

B = pd.read_csv(CACHE, header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'b'])
T = B.t.values.astype(np.int64); O = B.o.values; H = B.h.values; Lo = B.l.values; C = B.c.values; V = B.v.values.astype(float); BV = B.b.values.astype(float)
MOD = ((T % 86400) // 60).astype(int)
def ep(d, minute): return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + 60 * minute

def profile(i, j):
    """(POC, VAH, VAL) of bars i..j-1, volume spread evenly over each bar's range"""
    h, l, v = H[i:j], Lo[i:j], V[i:j]; lo, hi = l.min(), h.max()
    if hi <= lo or v.sum() <= 0: return np.nan, np.nan, np.nan
    bn = max(0.25, round(C[j - 1] * 0.00005 / 0.25) * 0.25); nb = int((hi - lo) / bn) + 1
    a0 = np.clip(((l - lo) / bn).astype(int), 0, nb - 1); b0 = np.clip(((h - lo) / bn).astype(int), 0, nb - 1)
    per = v / (b0 - a0 + 1); d = np.zeros(nb + 1); np.add.at(d, a0, per); np.subtract.at(d, b0 + 1, per); p = np.cumsum(d)[:nb]
    k = int(np.argmax(p)); li = hi_i = k; acc = p[k]; tot = p.sum()
    while acc < 0.70 * tot and (li > 0 or hi_i < nb - 1):
        dn = p[li - 1] if li > 0 else -1.0; up = p[hi_i + 1] if hi_i < nb - 1 else -1.0
        if up >= dn: hi_i += 1; acc += up
        else: li -= 1; acc += dn
    return lo + (k + 0.5) * bn, lo + (hi_i + 1) * bn, lo + li * bn

# ---- NY day table
dk = pd.to_datetime(T // 86400, unit='D'); KEY = (dk.year * 10000 + dk.month * 100 + dk.day).values
m = (MOD >= 570) & (MOD < 960) & (dk.weekday.values < 5)
R0 = pd.DataFrame({'d': KEY[m], 'h': H[m], 'l': Lo[m], 'c': C[m], 'mod': MOD[m]}); g = R0.groupby('d')
DAY = pd.DataFrame({'n': g.size(), 'hi': g.h.max(), 'lo': g.l.min(), 'close': g.c.last(), 'm0': g['mod'].first()})
DAY = DAY[(DAY.n >= 350) & (DAY.m0 == 570)].copy(); DAY['atr'] = (DAY.hi - DAY.lo).rolling(14).mean().shift(1)
dts = pd.to_datetime(DAY.index.astype(str), format='%Y%m%d'); iso = dts.isocalendar(); DAY['wk'] = (iso.year.values * 100 + iso.week.values)
WK = DAY.groupby('wk').agg(hi=('hi', 'max'), lo=('lo', 'min')); WKS = list(WK.index)
DLIST = list(DAY.index)

def build(i):
    """everything one NY day needs: its bars, the 20 levels per signal bar, VALUE, flow masks"""
    d = DLIST[i]; p = DLIST[i - 1]; atr = DAY.atr.iloc[i]
    if not atr > 0: return None
    i0, i1 = np.searchsorted(T, ep(d, 570)), np.searchsorted(T, ep(d, 955))
    sj = np.where(MOD[i0:i1] < 630)[0]
    if len(sj) < 50: return None
    p0, p1 = np.searchsorted(T, ep(p, 570)), np.searchsorted(T, ep(p, 960))
    n0 = np.searchsorted(T, ep(d, 570) - 930 * 60)
    ppoc, pvah, pval = profile(p0, p1)
    if i0 - n0 >= 200: opoc, ovah, oval = profile(n0, i0); onh, onl = H[n0:i0].max(), Lo[n0:i0].min()
    else: opoc = ovah = oval = onh = onl = np.nan
    w = DAY.wk.iloc[i]; wi = WKS.index(w); pwh, pwl = (WK.hi.iloc[wi - 1], WK.lo.iloc[wi - 1]) if wi > 0 else (np.nan, np.nan)
    tp = (H[n0:i1] + Lo[n0:i1] + C[n0:i1]) / 3; vv = V[n0:i1]; cv = np.cumsum(vv); cp = np.cumsum(vv * tp); cq = np.cumsum(vv * tp * tp)
    g_ = (i0 - n0) + sj - 1                                    # cumulative through the previous bar
    ok = (g_ >= 0) & (cv[np.maximum(g_, 0)] > 0); vw = np.where(ok, cp[np.maximum(g_, 0)] / np.maximum(cv[np.maximum(g_, 0)], 1e-9), np.nan)
    sd = np.where(ok, np.sqrt(np.maximum(cq[np.maximum(g_, 0)] / np.maximum(cv[np.maximum(g_, 0)], 1e-9) - vw * vw, 0)), np.nan)
    o, h, l, c, v, b, mod = O[i0:i1], H[i0:i1], Lo[i0:i1], C[i0:i1], V[i0:i1], BV[i0:i1], MOD[i0:i1]
    ns = len(sj); one = np.ones(ns)
    or_ok = mod[sj] >= 575; f5 = mod < 575
    orh = np.where(or_ok, h[f5].max() if f5.any() else np.nan, np.nan); orl = np.where(or_ok, l[f5].min() if f5.any() else np.nan, np.nan)
    LM = np.vstack([one * DAY.hi.iloc[i - 1], one * DAY.lo.iloc[i - 1], one * DAY.close.iloc[i - 1], one * ppoc, one * pvah, one * pval,
                    one * onh, one * onl, one * opoc, one * ovah, one * oval, one * pwh, one * pwl, vw, vw + sd, vw - sd, vw + 2 * sd, vw - 2 * sd, orh, orl])
    pv = V[max(i0 - 25, 0):i1]; off = i0 - max(i0 - 25, 0)
    avg20 = np.array([pv[off + j - 20:off + j].mean() if off + j >= 20 else np.nan for j in sj])
    delta = 2 * b[sj] - v[sj]
    hasflow = b[sj].sum() > 0
    nxt = (sj + 1 < len(o))
    return dict(d=d, atr=atr, o=o, h=h, l=l, c=c, mod=mod, sj=sj, LM=LM, V=[one * ppoc, vw], delta=delta, vol=v[sj], avg20=avg20, hasflow=hasflow, nxt=nxt)

def flowmask(D_, f, dr):
    if f == 0: return np.ones(len(D_['sj']), bool)
    if f in (1, 2): q = 0.10 if f == 1 else 0.20; return dr * D_['delta'] <= -q * D_['vol']
    if f in (3, 4): q = 0.10 if f == 3 else 0.20; return dr * D_['delta'] >= q * D_['vol']
    return D_['vol'] >= 1.5 * D_['avg20']

def direction(D_, vi):
    cs = D_['c'][D_['sj']]; return np.where(cs < D_['V'][vi], 1, np.where(cs > D_['V'][vi], -1, 0))

def signals(D_, vi, f):
    """20 × bars boolean: the level held on this bar, with the flow rule"""
    sj = D_['sj']; dr = direction(D_, vi); hs, ls, cs = D_['h'][sj], D_['l'][sj], D_['c'][sj]; LM = D_['LM']
    with np.errstate(invalid='ignore'):
        touch = (ls[None, :] <= LM) & (LM <= hs[None, :])
        held = touch & (((dr == 1)[None, :] & (cs[None, :] > LM)) | ((dr == -1)[None, :] & (cs[None, :] < LM)))
    return held & (flowmask(D_, f, dr) & D_['nxt'] & (dr != 0))[None, :], dr

MEMO = {}
def sim(i, D_, j, dr, s, e):
    """gross points, R in points, bars held — entry at the open of bar j+1"""
    key = (i, j, dr, s, e)
    if key in MEMO: return MEMO[key]
    o, h, l, c = D_['o'], D_['h'], D_['l'], D_['c']; k0 = j + 1; ent = o[k0]; R = s * D_['atr']; stop = ent - dr * R
    tgt = ent + dr * R * (3.0 if e == 0 else 1.0 if e == 1 else 2.0); half = False; got = 0.0; rem = 1.0; k = k0
    for k in range(k0, len(o)):
        adv = l[k] if dr == 1 else h[k]; fav = h[k] if dr == 1 else l[k]
        if dr * (adv - stop) <= 0:
            fill = (min(stop, o[k]) if dr == 1 else max(stop, o[k])) - dr * SLIP; got += rem * dr * (fill - ent); rem = 0.0; break
        if e == 0 and not half and dr * (fav - (ent + dr * 0.75 * R)) >= 0:
            half = True; got += 0.5 * 0.75 * R; rem = 0.5; stop = ent
            if dr * (fav - tgt) >= 0: got += rem * dr * (tgt - ent); rem = 0.0; break
            if dr * (c[k] - ent) <= 0: got += rem * (-SLIP); rem = 0.0; break
            continue
        if dr * (fav - tgt) >= 0: got += rem * dr * (tgt - ent); rem = 0.0; break
    if rem > 0: got += rem * dr * (c[len(o) - 1] - ent)
    MEMO[key] = (got, R, k - k0 + 1); return MEMO[key]

# ---- build the days
lo_i = DLIST.index(next(d for d in DLIST if d >= 20100801))
DD = {}
for i in range(lo_i, len(DLIST)):
    x = build(i)
    if x is not None: DD[i] = x
def days(a, z, flow=True): return [i for i in DD if a <= DD[i]['d'] <= z and (DD[i]['hasflow'] or not flow)]
PD_ = {k: days(a, z) for k, (a, z) in PER.items()}

if os.environ.get('SMOKE'):
    for k in PER: print(f'{k}: {len(PD_[k])} flow days ({PER[k][0]} → {PER[k][1]})')
    cov = np.mean([np.isfinite(DD[i]['LM']).mean(axis=1) for i in PD_['TUNE']], axis=0)
    print('level coverage in TUNE (share of signal bars with the level defined): ' + ' · '.join(f'{n} {100 * c_:.0f}%' for n, c_ in zip(LV, cov)))
    am = np.mean([DD[i]['atr'] for i in PD_['TUNE']]); print(f'ATR14 TUNE mean {am:.0f} pts → stops ' + ' / '.join(f'{x * am:.0f}' for x in STOPS) + ' pts')
    for vi in range(2):
        for f in range(6):
            n_ = [signals(DD[i], vi, f)[0] for i in PD_['TUNE']]
            print(f'  {VAL[vi]:10s} {FLOW[f]:18s} TUNE days with any signal {sum(x.any() for x in n_):3d} / {len(n_)} · level-signals per day {np.mean([x.any(axis=1).sum() for x in n_]):.1f}')
    raise SystemExit

# ---- first signal per level per day, per (VALUE, flow rule)
FIRST = {}                                                       # (vi, f) → {day: (first bar per level (−1 none), dr array)}
def first(vi, f, i):
    k = (vi, f, i)
    if k not in FIRST:
        sg, dr = signals(DD[i], vi, f); fj = np.where(sg.any(axis=1), sg.argmax(axis=1), -1); FIRST[k] = (fj, dr)
    return FIRST[k]

def level_trades(vi, f, s, e, dl, k):
    out = []
    for i in dl:
        fj, dr = first(vi, f, i)
        if fj[k] >= 0: j = int(DD[i]['sj'][fj[k]]); out.append(sim(i, DD[i], j, int(dr[fj[k]]), s, e))
    return out

def system(vi, f, s, e, dl, keep):
    """one trade a day: the first signal minute among the kept levels → rows (day index, gross pts, R pts, bars, levels signalling)"""
    out = []
    for i in dl:
        fj, dr = first(vi, f, i); a = np.where(keep & (fj >= 0), fj, 10 ** 6)
        if a.min() < 10 ** 6:
            q = int(a.min()); j = int(DD[i]['sj'][q]); g_, R, n_ = sim(i, DD[i], j, int(dr[q]), s, e); out.append((i, g_, R, n_, int((a == q).sum()), j))
    return out

def rr(rows, cost=COST): return np.array([(x[1] - cost) / x[2] for x in rows]) if rows else np.array([])
def tstat(x): return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std(ddof=1) > 0 else 0.0
UNSEEN = PD_['PRE'] + PD_['A'] + PD_['B']

CELLS = []
for vi, f, s, e in itertools.product(range(2), range(6), STOPS, range(3)):
    keep = np.zeros(20, bool)
    for k in range(20):
        t_ = level_trades(vi, f, s, e, PD_['TUNE'], k); x = np.array([(a[0] - COST) / a[1] for a in t_])
        keep[k] = len(x) >= 5 and x.mean() > 0
    tu = rr(system(vi, f, s, e, PD_['TUNE'], keep)); un = rr(system(vi, f, s, e, UNSEEN, keep)) if keep.any() else np.array([])
    CELLS.append(dict(vi=vi, f=f, s=s, e=e, keep=keep, tu=tu, un=un, t=tstat(tu) if len(tu) >= 60 else -9.0))
def cname(c): return f"{VAL[c['vi']]} · {FLOW[c['f']]} · stop {c['s']:.2f} ATR · {EXITS[c['e']]}"

say('Levels + order flow, first signal of the day, tuned on one year — research/preregistered/2026-11-24_level_flow_first_signal.md')
say(f"flow days: " + ' · '.join(f'{k} {len(v)}' for k, v in PD_.items()) + f' · cost {COST} pt a trade (MNQ $2.50), stop fills {SLIP} pt worse'); say()
ok = [c for c in CELLS if len(c['tu']) >= 60 and len(c['un']) >= 30]
tm = np.array([c['tu'].mean() for c in ok]); um = np.array([c['un'].mean() for c in ok])
say(f'== All cells with ≥ 60 TUNE trades ({len(ok)} of {len(CELLS)}): how much of the tuned result survives')
say(f'  mean R in TUNE: median {np.median(tm):+.3f}, positive in {100 * (tm > 0).mean():.0f} % of cells · on unseen data: median {np.median(um):+.3f}, positive in {100 * (um > 0).mean():.0f} %')
say(f'  rank correlation TUNE vs unseen {pd.Series(tm).corr(pd.Series(um), method="spearman"):+.2f} · mean shrink (unseen − TUNE) {np.mean(um - tm):+.3f} R'); say()
say('== The 10 best TUNE cells, on unseen data (kept levels in brackets)')
for c in sorted(CELLS, key=lambda c: -c['t'])[:10]:
    say(f"  {cname(c):70s} [{int(c['keep'].sum()):2d}] TUNE {len(c['tu']):3d} tr {c['tu'].mean():+.3f} R t {c['t']:+.2f} | unseen {len(c['un']):3d} tr {c['un'].mean() if len(c['un']) else 0:+.3f} R t {tstat(c['un']):+.2f}")
say()
BEST = max(CELLS, key=lambda c: c['t']); vi, f, s, e, keep = BEST['vi'], BEST['f'], BEST['s'], BEST['e'], BEST['keep']
say(f"== LOCKED cell: {cname(BEST)} · kept levels: {', '.join(n for n, k in zip(LV, keep) if k)}")

def dollars(rows):
    out = []
    for i, g_, R, n_, nl, j in rows:
        q = max(1, int(RISK // (R * 2))); out.append((DD[i]['d'], q * 2 * (g_ - COST), q, R, n_))
    return out
def stats(rows, lab):
    if not rows: say(f'  {lab:22s} no trades'); return
    x = rr(rows); x2 = rr(rows, COST_NQ); dl = dollars(rows); usd = np.array([a[1] for a in dl]); eq = np.cumsum(usd); dd = (eq - np.maximum.accumulate(np.maximum(eq, 0))).min()
    mo = pd.Series(usd, index=pd.to_datetime([str(a[0]) for a in dl])).resample('ME').sum(); mo = mo[mo != 0]
    pf = usd[usd > 0].sum() / max(-usd[usd < 0].sum(), 1e-9)
    say(f'  {lab:22s} trades {len(x):4d} | R {x.mean():+.3f} t {tstat(x):+.2f} (at 0.25 pt cost {x2.mean():+.3f}) | win {100 * (usd > 0).mean():.1f} % | PF {pf:.2f} | net ${usd.sum():+,.0f} | max drawdown ${dd:,.0f} |'
        f' months in profit {100 * (mo > 0).mean():.0f} % | worst day ${usd.min():,.0f} | avg stop {np.mean([a[3] for a in dl]):.1f} pts, {np.mean([a[2] for a in dl]):.1f} MNQ | median {int(np.median([a[4] for a in dl]))} min')
    return x, pf
SYS = {k: system(vi, f, s, e, PD_[k], keep) for k in PER}; ALLU = SYS['PRE'] + SYS['A'] + SYS['B']
say("   seller's claim         trades  632 | R +0.349 | win 66.6 % | PF 2.01 | net $+44,983 | max drawdown $-2,088 | months in profit 86 % | worst day $-1,222 | avg stop 44.8 pts, 3.0 MNQ | median 12 min")
stats(SYS['TUNE'], 'TUNE (in-sample)')
for k in ('PRE', 'A', 'B'): stats(SYS[k], f'{k} (unseen)')
res = stats(ALLU, 'ALL UNSEEN'); say()

say('== Untuned baseline: all 20 levels, F0, V1 PD POC, stop 0.15 ATR, E1')
allk = np.ones(20, bool)
for k in PER: stats(system(0, 0, 0.15, 0, PD_[k], allk), k)
say()
say("== Each level alone under the locked cell's rules: TUNE vs unseen (trades, mean R)")
for k in range(20):
    a = np.array([(q[0] - COST) / q[1] for q in level_trades(vi, f, s, e, PD_['TUNE'], k)]); b_ = np.array([(q[0] - COST) / q[1] for q in level_trades(vi, f, s, e, UNSEEN, k)])
    say(f"  {LV[k]:9s} {'KEPT' if keep[k] else '    '} TUNE {len(a):3d} {a.mean() if len(a) else 0:+.3f} | unseen {len(b_):3d} {b_.mean() if len(b_) else 0:+.3f}")
kk = [k for k in range(20) if keep[k]]
if kk:
    ku = [np.mean([(q[0] - COST) / q[1] for q in level_trades(vi, f, s, e, UNSEEN, k)] or [0]) for k in kk]
    say(f'  kept levels still positive on unseen data: {sum(u > 0 for u in ku)} of {len(kk)}')
say()

# ---- random-minute control on the unseen trades' days
rng = np.random.default_rng(20261124); draws = []
udays = [r[0] for r in ALLU]
for _ in range(300):
    x = []
    for i in udays:
        D_ = DD[i]; dr = direction(D_, vi); cand = np.where(D_['nxt'] & (dr != 0))[0]
        if len(cand) == 0: continue
        q = int(rng.choice(cand)); g_, R, n_ = sim(i, D_, int(D_['sj'][q]), int(dr[q]), s, e); x.append((g_ - COST) / R)
    draws.append(np.mean(x))
p95 = float(np.percentile(draws, 95)); xu = rr(ALLU); pct = 100 * np.mean(np.array(draws) < (xu.mean() if len(xu) else -9))
say(f'== Random-minute control (same days, same direction rule, stop and exit; 300 draws): mean {np.mean(draws):+.3f} R, 95th percentile {p95:+.3f} R · real {xu.mean() if len(xu) else 0:+.3f} R beats {pct:.0f} % of draws'); say()

say("== Locked cell's price-only twin (flow rule off, same levels / VALUE / stop / exit) before the flow data")
for lab, a, z in [('2010-19', 20100801, 20191231), ('2020 → 2023-02', 20200101, 20230228)]: stats(system(vi, 0, s, e, days(a, z, flow=False), keep), lab)
say()

xp, xa = rr(SYS['PRE']), rr(SYS['A']); pf = res[1] if res else 0.0
c1 = len(xu) >= 100 and xu.mean() > 0 and tstat(xu) >= 2; c2 = len(xp) > 0 and len(xa) > 0 and xp.mean() > 0 and xa.mean() > 0; c3 = len(xu) > 0 and xu.mean() >= p95; c4 = pf >= 1.3
say(f"VERDICT: {'PASS (candidate for a dry run)' if c1 and c2 and c3 and c4 else 'FAIL'} — locked cell {cname(BEST)}: TUNE {len(BEST['tu'])} trades {BEST['tu'].mean():+.3f} R (t {BEST['t']:+.2f}) → unseen {len(xu)} trades {xu.mean() if len(xu) else 0:+.3f} R (t {tstat(xu):+.2f}), PF {pf:.2f} ·"
    f" 1 pooled t ≥ 2 {'yes' if c1 else 'no'} · 2 PRE and A both positive {'yes' if c2 else 'no'} · 3 beats 95 % of random minutes {'yes' if c3 else 'no'} · 4 PF ≥ 1.3 {'yes' if c4 else 'no'}")
open(OUT, 'w').write('\n'.join(L) + '\n')
