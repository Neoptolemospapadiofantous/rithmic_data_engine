#!/usr/bin/env python3
"""gap_side_orb30.py — research/preregistered/2026-11-04_gap_side_orb30.md. Read-only.

Founder 2026-11-04: "30-minute range +6.9 points is fine as a daily one" / "on that we can scale up a little bit".
Gap-side ORB30 on NQ (edge_lab ids gso30 / gso30_hold, controls gso30_against and h100_03_orb30_1r) after
research/programs/gap_side_orb30_readiness.sh has run edge_lab + readiness.cpp (data/readiness/gso30/).

  1. Re-simulates every edge_lab trade of the fixed rule from the 1-min cache (stop = the other side of the 30-min range) and
     checks the gross matches edge_lab trade by trade; reports per-year, trades/yr, win rate, avg R, PF, t, max drawdown $/MNQ
     at today's size and readiness-v2 cost, for the walk-forward file (the standard's input) and the fixed rule on every day.
  2. Reconciliation with the +6.9 baseline (first break of the day on the gap side).
  3. Overlap with the gap retest, the 10:00 pair, the cascade and book M (same day, same direction, daily P&L correlation).
  4. Prop fit: Lucid Flex 50K funded (funded_trend_days.py model) + Tradeify Growth 25K funded (payout_sim.hpp growth_25k) +
     Lucid Flex 50K evaluation; 1-5 MNQ fixed and volatility-sized; alone, as funded leg, added to book M.
  5. Writes data/readiness/gso30/gso30_fixed__trades.csv (fixed rule in wf_trades format) for a supplementary readiness reading.
Output: research/programs/out/gap_side_orb30.txt.
  flock /tmp/mm_research_heavy.lock nice -n 10 python3 research/programs/gap_side_orb30.py
"""
import csv, bisect, math, random, statistics as st
import numpy as np, pandas as pd

ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
G = f'{ROOT}/data/readiness/gso30/reports'; A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
REF = 307.0                       # today's ATR (readiness 2026-11-04: NQ 307)
IS_LO, IS_HI, HO_LO = 20110701, 20241231, 20250101
out = []
def P(s=''): print(s, flush=True); out.append(str(s))

# ───────── day calendar + ATR (edge_lab convention) from funded_trend_days.cpp's day file
DAYS = list(csv.DictReader(open(f'{OUT}/ftd/ftd_days.csv')))
ATRD = {int(r['date']): float(r['atr']) for r in DAYS}
SES = sorted(d for d in ATRD if ATRD[d] == ATRD[d]); IDX = {d: i for i, d in enumerate(SES)}; NS = len(SES)

# ───────── 1-min cache (RTH pivot) to rebuild the ranges
df = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, names=['t', 'o', 'h', 'l', 'c', 'v', 'bv'],
                 usecols=[0, 1, 2, 3, 4])
dt = pd.to_datetime(df.t, unit='s'); mins = (dt.dt.hour * 60 + dt.dt.minute).values
m = (mins >= 570) & (mins < 960); df = df[m]; dt = dt[m]; mins = mins[m]
dkey = (dt.dt.year * 10000 + dt.dt.month * 100 + dt.dt.day).values
dates = np.unique(dkey); di = np.searchsorted(dates, dkey); col = mins - 570
BAR = {}
for k in 'ohlc':
    a = np.full((len(dates), 390), np.nan); a[di, col] = df[k].values; BAR[k] = a
DIX = {int(d): i for i, d in enumerate(dates)}
del df, dt
def rng30(d):
    i = DIX[d]; return np.nanmax(BAR['h'][i, :30]), np.nanmin(BAR['l'][i, :30])

# ───────── cost (readiness v2) and conversion to today's size
def cost_of(hm, stopped):
    return 0.91 + 0.45 + (0.010 if hm in (600, 601) else 0.002) * REF + (0.5 if stopped else 0.0)

def load_edgelab(path, kind, one_r=False):
    """edge_lab trades / wf_trades → list of dicts at today's size. kind 'with' | 'against' | 'plain' | 'wf' (stop in file)."""
    T = []; bad = 0
    for r in csv.DictReader(open(path)):
        d = int(r['date']); ent = int(r['entry_epoch']); dr = int(float(r['dir'])); g = float(r['gross_pts'])
        mae = float(r['mae']); mfe = float(r['mfe']); hm = ent % 86400 // 60
        if 'stop_pts' in r and r.get('stop_pts'):
            sp = float(r['stop_pts']); atr = float(r['atr'])
        else:
            atr = ATRD.get(d, float('nan'))
            if d not in DIX or atr != atr: bad += 1; continue
            hi, lo = rng30(d); i = DIX[d]; k = hm - 570
            px = BAR['o'][i, k]
            sp = max(0.05 * atr, (px - lo) if dr > 0 else (hi - px))
        if one_r and sp > 0:
            if mfe >= sp: g = sp
            mae = max(mae, -sp)
        stopped = sp > 0 and g <= -0.95 * sp
        sc = REF / atr; c = cost_of(hm, stopped)
        net = g * sc - c; dip = min(min(0.0, mae) * sc - c, net)
        T.append(dict(d=d, ent=ent, hm=hm, dir=dr, g=g, sp=sp, atr=atr, mae=mae, mfe=mfe, net=net, dip=dip, R=net / (sp * sc),
                      stop_today=sp * sc, win=g > 0, cost=c))
    return T, bad

def stats(T, lo, hi):
    x = [t for t in T if lo <= t['d'] <= hi]
    if not x: return None
    net = np.array([t['net'] for t in x]); yrs = sorted({t['d'] // 10000 for t in x})
    ny = (min(hi, SES[-1]) // 10000 - max(lo, x[0]['d']) // 10000) + 1
    eq = np.cumsum(net * 2); dd = float(np.max(np.maximum.accumulate(np.r_[0, eq])[1:] - eq)) if len(eq) else 0
    gw = net[net > 0].sum(); gl = -net[net < 0].sum()
    ym = {y: net[[t['d'] // 10000 == y for t in x]] for y in yrs}
    return dict(n=len(x), per_yr=len(x) / ny, mean=net.mean(), pf=gw / gl if gl > 0 else 99, t=net.mean() / net.std(ddof=1) * math.sqrt(len(net)),
                win=np.mean([t['win'] for t in x]) * 100, R=np.mean([t['R'] for t in x]), dd=dd, ypos=sum(v.sum() > 0 for v in ym.values()),
                ny=len(yrs), ym=ym, x2=(net - np.array([t['cost'] for t in x])).mean(), usd_yr=net.sum() * 2 / ny)

def line(name, s):
    if not s: return f'  {name:28} no trades'
    return (f'  {name:28} n {s["n"]:4d} ({s["per_yr"]:4.1f}/yr) {s["mean"]:+6.2f} pts/trade · PF {s["pf"]:.2f} · t {s["t"]:+.2f} · win {s["win"]:3.0f}% · '
            f'{s["R"]:+.3f} R · yrs+ {s["ypos"]}/{s["ny"]} · 2×cost {s["x2"]:+.2f} · ${s["usd_yr"]:+6.0f}/yr/MNQ · max DD ${s["dd"]:5.0f}/MNQ')

# ───────── 1. trade files
FIX, b1 = load_edgelab(f'{G}/gso30__full.trades.csv', 'with')
HOLD, b2 = load_edgelab(f'{G}/gso30_hold__full.trades.csv', 'with')
AG, b3 = load_edgelab(f'{G}/gso30_against__full.trades.csv', 'against')
PLAIN, b4 = load_edgelab(f'{G}/h100_03_orb30_1r__full.trades.csv', 'plain')
WF, _ = load_edgelab(f'{G}/gso30__full.wf_trades.csv', 'wf')
WFH, _ = load_edgelab(f'{G}/gso30_hold__full.wf_trades.csv', 'wf')
P('# Gap-side ORB30 — research/preregistered/2026-11-04_gap_side_orb30.md')
P(f'today ATR {REF} · cost readiness v2 (1.36 + 0.010×ATR on 10:00/10:01 fills else 0.002×ATR, +0.5 on a stop) · sessions {NS} {SES[0]}..{SES[-1]}')
P(f'trades loaded (fixed rule): gso30 {len(FIX)} · hold {len(HOLD)} · against {len(AG)} · plain ORB30 {len(PLAIN)} · dropped (no day/ATR) {b1}/{b2}/{b3}/{b4}')

# re-simulation check: entry + 1R / stop / 15:55 from the cache must give edge_lab's gross
def resim(t, target_r=1.0):
    i = DIX[t['d']]; k = t['hm'] - 570; e = BAR['o'][i, k]; sp = t['sp']; dr = t['dir']
    hi = BAR['h'][i, k:385]; lo = BAR['l'][i, k:385]; cl = BAR['c'][i, k:385]
    for j in range(len(hi)):
        if hi[j] != hi[j]: continue
        s = (lo[j] <= e - sp) if dr > 0 else (hi[j] >= e + sp)
        if s: return -sp
        if target_r and ((hi[j] >= e + target_r * sp) if dr > 0 else (lo[j] <= e - target_r * sp)): return target_r * sp
    v = cl[~np.isnan(cl)]; return dr * (v[-1] - e)
mm = [abs(resim(t) - t['g']) for t in FIX]
P(f'resim check gso30: |gross diff| ≤ 0.25 pt on {sum(x <= 0.25 for x in mm)}/{len(mm)} trades (max {max(mm):.2f}) — '
  'differences = bars that open through the stop (edge_lab fills at the open) or edge_lab ATR-day edge cases')

# wf_trades-format file of the fixed rule for a supplementary readiness reading
with open(f'{ROOT}/data/readiness/gso30/gso30_fixed__trades.csv', 'w') as f:
    f.write('date,entry_epoch,exit_epoch,dir,gross_pts,net_pts,mae,mfe,var,stop_pts,atr\n')
    for t in FIX: f.write(f"{t['d']},{t['ent']},0,{t['dir']},{t['g']},{t['g'] - 1},{t['mae']},{t['mfe']},0,{t['sp']},{t['atr']}\n")

P('\n## 1. Results at today\'s size and today\'s cost (pts per MNQ-trade = NQ points; $ = ×2 per MNQ)')
for lo, hi, lab in ((IS_LO, IS_HI, 'walk-forward window 2011-07 → 2024-12'), (HO_LO, 20261231, 'SEALED HOLDOUT 2025-01 → 2026-10-16 (looked at once)')):
    P(f' {lab}')
    for nm, T in (('V1 gso30 wf file (standard)', WF), ('V1 gso30 fixed rule, every day', FIX), ('V2 hold wf file', WFH),
                  ('V2 hold fixed rule', HOLD), ('control: against the gap', AG), ('control: plain ORB30 1R', PLAIN)):
        P(line(nm, stats(T, lo, hi)))
s = stats(FIX, IS_LO, 20261231); sh = stats(HOLD, IS_LO, 20261231); sa = stats(AG, IS_LO, 20261231); sp_ = stats(PLAIN, IS_LO, 20261231)
P('\n per year, fixed rule (pts/trade, n) — V1 1R | V2 hold | against gap | plain ORB30')
for y in sorted(s['ym']):
    def c(S): v = S['ym'].get(y); return f'{v.mean():+7.2f} ({len(v):3d})' if v is not None and len(v) else '      —      '
    P(f'  {y}  {c(s)} | {c(sh)} | {c(sa)} | {c(sp_)}')

# ───────── 2. reconciliation with +6.9 (first break of the day on the gap side; baseline window 2013-24)
def first_break_gapside(t):
    i = DIX[t['d']]; hi, lo = rng30(t['d']); k = t['hm'] - 570          # entry bar; break bar = k-1
    cl = BAR['c'][i, 30:k - 1]
    other = (cl < lo) if t['dir'] > 0 else (cl > hi)
    return not np.any(np.nan_to_num(other.astype(float)).astype(bool))
FB = [t for t in FIX if first_break_gapside(t)]
P('\n## 2. Reconciliation with the +6.9 baseline (orb_break_model: OOS 2013-24, gap side = FIRST break, no postroll filter)')
P(line('fixed rule 2013-24', stats(FIX, 20130101, 20241231)))
P(line('first break was gap side 2013-24', stats(FB, 20130101, 20241231)))
P(line('gap-side break AFTER an against break', stats([t for t in FIX if not first_break_gapside(t)], 20130101, 20241231)))

# ───────── 3. overlap
def lw(p, one_r=False): return load_edgelab(p, 'wf', one_r)[0]
LEG = {'gap_or_retest': lw(f'{RR}/gap_or_retest__full.wf_trades.csv'),
       'gor075 (funded leg)': lw(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv'),
       'pd_gap 1R': lw(f'{A}/pdm_gap__full.wf_trades.csv', True), 'pd_mom 1R': lw(f'{A}/pdm_mom__full.wf_trades.csv', True),
       'cascade': lw(f'{RR}/so_cascade__full.wf_trades.csv')}
def first_per_day(T):
    o = {}
    for t in T:
        if t['d'] not in o or t['ent'] < o[t['d']]['ent']: o[t['d']] = t
    return o
LEG['10:00 pair'] = list(first_per_day(LEG['pd_gap 1R'] + LEG['pd_mom 1R']).values())
LEG['book M (gor075+cascade+pair)'] = list(first_per_day(LEG['gor075 (funded leg)'] + LEG['cascade'] + LEG['10:00 pair']).values())
P('\n## 3. Overlap, 2011-07 → 2024-12 (gso30 fixed rule vs each leg\'s walk-forward trades)')
P('  leg                          leg days | gso30 days with the leg | same direction | leg days with gso30 | corr daily P&L all sessions | shared days')
gd = first_per_day([t for t in FIX if IS_LO <= t['d'] <= IS_HI])
sess = [d for d in SES if IS_LO <= d <= IS_HI]
for nm, T in LEG.items():
    ld = first_per_day([t for t in T if IS_LO <= t['d'] <= IS_HI])
    both = [d for d in gd if d in ld]; same = sum(gd[d]['dir'] == ld[d]['dir'] for d in both)
    a = np.array([gd[d]['net'] if d in gd else 0 for d in sess]); b = np.array([ld[d]['net'] if d in ld else 0 for d in sess])
    cs = np.corrcoef([gd[d]['net'] for d in both], [ld[d]['net'] for d in both])[0, 1] if len(both) > 2 else float('nan')
    P(f'  {nm:28} {len(ld):5d} | {len(both):4d} / {len(gd)} = {100 * len(both) / len(gd):4.1f}% | {100 * same / max(1, len(both)):5.1f}% | '
      f'{100 * len(both) / max(1, len(ld)):4.1f}% | {np.corrcoef(a, b)[0, 1]:+.2f} | {cs:+.2f}')
dd_ = first_per_day(LEG['book M (gor075+cascade+pair)']); nb = [d for d in gd if d not in dd_]
P(line('gso30 on days book M is flat', stats([gd[d] for d in nb], IS_LO, IS_HI)))
P(line('gso30 on days book M trades', stats([gd[d] for d in gd if d in dd_], IS_LO, IS_HI)))

# ───────── 4. prop fit
def series(legs, keep, sizes):
    """per session (net$, dip$) for a first-signal book. legs: list of (name, trades, size) — size int or 'vol:q'."""
    best = [None] * NS; S = [None] * NS
    for nm, T, q in legs:
        by = {}
        for t in T: by.setdefault(t['d'] // 10000, []).append(t['net'])
        ym = {y: st.mean(v) for y, v in by.items()}
        for t in T:
            j = IDX.get(t['d'])
            if j is None: continue
            if best[j] is not None and t['ent'] >= best[j]: continue
            c = (1 - keep) * ym[t['d'] // 10000]
            n = sizes(t, q)
            best[j] = t['ent']; S[j] = ((t['net'] - c) * 2 * n, (t['dip'] - c) * 2 * n, n)
    return S
MED = st.median([t['stop_today'] for t in FIX if 20140101 <= t['d'] <= IS_HI])
def sizes(t, q):
    if isinstance(q, str): qq = int(q.split(':')[1]); return max(1, min(5, round(qq * MED / t['stop_today'])))
    return q
def compile_s(S):
    ix = [j for j in range(NS) if S[j] is not None]; return ix, [S[j][0] for j in ix], [S[j][1] for j in ix]

FLEX = dict(start=50000, dd=2000, dll=1200, lock_at=2100, wday=150, cap=2000, pmin=500, split=0.9)
def funded_flex(C, i0, capi, H=252):
    ix, nets, dips = C; end = min(i0 + H, capi); F = FLEX
    bal = peak = F['start']; locked = False; wins = 0; cyc0 = bal; paid = 0.0; npay = 0; first = None
    for t in range(bisect.bisect_left(ix, i0), len(ix)):
        j = ix[t]
        if j >= end: break
        p = nets[t]; dip = dips[t]
        if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']
        floor = F['start'] + 100 if locked else peak - F['dd']
        if bal + dip <= floor: return paid, npay, first, npay == 0
        bal += p; peak = max(peak, bal); locked = locked or bal - F['start'] > F['lock_at']
        wins += p >= F['wday']
        if wins >= 5 and bal - cyc0 > 0:
            amt = min(F['cap'], 0.5 * (bal - F['start']))
            if amt >= F['pmin']:
                bal -= amt; paid += amt * F['split']; npay += 1; wins = 0; cyc0 = bal; locked = True
                if first is None: first = j + 1 - i0
    return paid, npay, first, False

GR = dict(start=25000, dd=1000, lock=100, dll=600, wday=100, nwin=5, minp=1500, cons=0.35, share=0.5, cap=1000)
def funded_growth(C, i0, capi, H=252):
    ix, nets, dips = C; end = min(i0 + H, capi); F = GR
    bal = peak = F['start']; locked = False; wins = 0; cyc0 = bal; cbest = 0.0; paid = 0.0; npay = 0; first = None
    for t in range(bisect.bisect_left(ix, i0), len(ix)):
        j = ix[t]
        if j >= end: break
        p = nets[t]; dip = dips[t]
        if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']        # soft DLL: the day is closed at −$600
        floor = F['start'] + F['lock'] if locked else min(peak - F['dd'], F['start'] + F['lock'])
        if bal + dip <= floor: return paid, npay, first, npay == 0
        bal += p; peak = max(peak, bal); wins += p >= F['wday']; cbest = max(cbest, p)
        cp = bal - cyc0
        if wins >= F['nwin'] and bal - F['start'] >= F['minp'] and cp > 0 and cbest <= F['cons'] * cp:
            amt = min(F['cap'], F['share'] * (bal - F['start']))
            bal -= amt; paid += amt; npay += 1; wins = 0; cyc0 = bal; cbest = 0.0; locked = True
            if first is None: first = j + 1 - i0
    return paid, npay, first, False

def eval_flex(C, i0, capi, H=126):
    """Lucid Flex 50K evaluation: $3,000 target, $2,000 EOD trail (locks at start+100), 50 % consistency, ≥2 days, DLL −1,200.
    → (passed, blown, sessions to pass)"""
    ix, nets, dips = C; end = min(i0 + H, capi); bal = peak = 50000.0; best = 0.0; days = 0
    for t in range(bisect.bisect_left(ix, i0), len(ix)):
        j = ix[t]
        if j >= end: break
        p = nets[t]; dip = dips[t]
        if dip <= -1200: p = -1200; dip = -1200
        floor = min(peak - 2000, 50100)
        if bal + dip <= floor: return False, True, None
        bal += p; peak = max(peak, bal); days += 1; best = max(best, p)
        if bal - 50000 >= 3000 and days >= 2 and best <= 0.5 * (bal - 50000): return True, False, j + 1 - i0
    return False, False, None

def starts(lo, hi): return [i for i in range(0, NS, 5) if lo <= SES[i] <= hi]
def capidx(d): return bisect.bisect_right(SES, d)
CH_LO, CH_HI = 20140301, 20241231; ST = starts(CH_LO, CH_HI); CAP = capidx(CH_HI)
STH = starts(20250102, 20250930); CAPH = NS
def run(S, fn, stx, cap):
    C = compile_s(S); R = [fn(C, i, cap) for i in stx]; fs = sorted(r[2] for r in R if r[2] is not None)
    return dict(paid=st.mean(r[0] for r in R), pays=st.mean(r[1] for r in R), blow=100 * st.mean(r[3] for r in R),
                le3=100 * st.mean(r[2] is not None and r[2] <= 63 for r in R), wk=(fs[len(fs) // 2] / 5 if fs else float('nan')),
                per=[r[0] for r in R], blows=[float(r[3]) for r in R])
def run_eval(S, stx, cap):
    C = compile_s(S); R = [eval_flex(C, i, cap) for i in stx]; ps = sorted(r[2] for r in R if r[2] is not None)
    return 100 * st.mean(r[0] for r in R), 100 * st.mean(r[1] for r in R), (ps[len(ps) // 2] / 5 if ps else float('nan'))
def qkey(i): return SES[i] // 10000 * 10 + (SES[i] // 100 % 100 - 1) // 3
def boot(a, b, stx, n=2000, seed=7):
    q = [qkey(i) for i in stx]; Q = sorted(set(q)); Gq = {k: [x - y for x, y, z in zip(a, b, q) if z == k] for k in Q}
    rnd = random.Random(seed); mm = []
    for _ in range(n): s = [v for _ in Q for v in Gq[rnd.choice(Q)]]; mm.append(st.mean(s))
    mm.sort(); return st.mean(x - y for x, y in zip(a, b)), mm[int(0.05 * n)], mm[int(0.95 * n)]
def daystat(S, lo, hi):
    v = [S[j] for j in range(NS) if S[j] and lo <= SES[j] <= hi]
    if not v: return dict(worst=0, wdip=0, ty=0, nq=0)
    ny = hi // 10000 - lo // 10000 + 1
    return dict(worst=min(x[0] for x in v), wdip=min(x[1] for x in v), ty=len(v) / ny, nq=st.mean(x[2] for x in v),
                dll12=sum(x[1] <= -1200 for x in v), dll6=sum(x[1] <= -600 for x in v))

P('\n## 4. Prop fit (fresh FUNDED accounts, 12-month horizon, a start every 5th session; edge kept 50 % unless noted)')
st1 = sorted(t['stop_today'] * 2 for t in FIX if 20140101 <= t['d'] <= IS_HI)
sth = sorted(t['stop_today'] * 2 for t in FIX if t['d'] >= HO_LO)
pct = lambda v, p: v[min(len(v) - 1, int(p * len(v)))]
P(f' $ risk per trade on 1 MNQ (stop = the whole 30-min range from the fill, today\'s size): 2014-24 median ${pct(st1, .5):.0f}, '
  f'p10 ${pct(st1, .1):.0f}, p90 ${pct(st1, .9):.0f}, p99 ${pct(st1, .99):.0f}, max ${st1[-1]:.0f} · holdout median ${pct(sth, .5):.0f}, p90 ${pct(sth, .9):.0f}, max ${sth[-1]:.0f}')
P(f'   (raw range at today\'s ATR 307: median {MED:.0f} pts from the fill; vol-sized contracts = clamp(round(q × {MED:.0f} / stop), 1, 5))')
INC = [('gor075', LEG['gor075 (funded leg)'], 2)]
BM = lambda q: [('gor075', LEG['gor075 (funded leg)'], q), ('cascade', LEG['cascade'], q), ('pair', LEG['10:00 pair'], q)]
CASES = {}
def case(key, legs, keep=0.5):
    if (key, keep) not in CASES: CASES[(key, keep)] = series(legs, keep, sizes)
    return CASES[(key, keep)]
inc = case('inc', INC); rinc = run(inc, funded_flex, ST, CAP); rincg = run(inc, funded_growth, ST, CAP)
P(f' incumbent funded leg (gap retest 0.75R, 2 MNQ) under THIS cost model: Flex ${rinc["paid"]:.0f}/yr, blown before 1st payout {rinc["blow"]:.0f} % '
  f'(funded_trend_days report: 31 % with its flat 1.36 cost) · Growth 25K ${rincg["paid"]:.0f}/yr blown {rincg["blow"]:.0f} %')
BENCH = rinc['blow']
P('\n scaling curve — choice window starts 2014-03 → 2024-12 (paths capped 2024-12-31)')
P('  spec                         | Lucid Flex 50K funded: $/yr [90% CI] · payouts/yr · blown<1st · ≤3mo · med wk | Growth 25K funded: $/yr · pays/yr · blown · med wk | Flex eval: pass ≤6mo · blown · med wk | worst day $ (dip) · DLL hits 1200/600 · trades/yr')
ROWS = {}
specs = [(f'gso30 alone {q} MNQ', [('gso30', FIX, q)]) for q in (1, 2, 3, 4, 5)]
specs += [(f'gso30 alone vol q={q}', [('gso30', FIX, f'vol:{q}')]) for q in (1, 2, 3, 4, 5)]
specs += [(f'gso30 hold alone {q} MNQ', [('gso30h', HOLD, q)]) for q in (1, 2, 3)]
specs += [('incumbent gor075 2 MNQ', INC), ('book M 2 MNQ', BM(2))]
specs += [(f'book M 2 + gso30 {q}', BM(2) + [('gso30', FIX, q)]) for q in (1, 2, 3, 4, 5)]
specs += [(f'book M 2 + gso30 vol q={q}', BM(2) + [('gso30', FIX, f'vol:{q}')]) for q in (1, 2, 3)]
for nm, legs in specs:
    S = case(nm, legs); rf = run(S, funded_flex, ST, CAP); rg = run(S, funded_growth, ST, CAP); ev = run_eval(S, ST, CAP)
    _, lo, hi = boot(rf['per'], [0] * len(rf['per']), ST); ds = daystat(S, CH_LO, CH_HI); ROWS[nm] = (S, rf, rg)
    P(f'  {nm:28} | ${rf["paid"]:5.0f} [{lo:5.0f},{hi:5.0f}] · {rf["pays"]:.2f} · {rf["blow"]:3.0f}% · {rf["le3"]:3.0f}% · {rf["wk"]:5.1f} | '
      f'${rg["paid"]:5.0f} · {rg["pays"]:.2f} · {rg["blow"]:3.0f}% · {rg["wk"]:5.1f} | {ev[0]:3.0f}% · {ev[1]:3.0f}% · {ev[2]:5.1f} | '
      f'{ds["worst"]:6.0f} ({ds["wdip"]:6.0f}) · {ds["dll12"]}/{ds["dll6"]} · {ds["ty"]:5.1f}')
P('\n same, edge kept 100 % (Flex funded $/yr | blown):')
for nm, legs in specs:
    rf = run(case(nm, legs, 1.0), funded_flex, ST, CAP); P(f'  {nm:28} ${rf["paid"]:5.0f} | {rf["blow"]:3.0f}%')
P('\n does adding gso30 to book M raise payouts? (book M + gso30) − book M, Flex funded $/yr, 90 % quarter-block CI; blown before 1st')
bm = ROWS['book M 2 MNQ'][1]
for q in (1, 2, 3, 4, 5):
    r = ROWS[f'book M 2 + gso30 {q}'][1]; d = boot(r['per'], bm['per'], ST); db = boot(r['blows'], bm['blows'], ST)
    P(f'  + gso30 {q} MNQ: {d[0]:+6.0f} [{d[1]:+5.0f}, {d[2]:+5.0f}] $/yr · blown {r["blow"]:.0f} vs {bm["blow"]:.0f} % (diff CI [{100 * db[1]:+.0f}, {100 * db[2]:+.0f}] pp)')
P('\n gso30 alone vs the incumbent funded leg (Flex $/yr diff, 90 % CI)')
for q in (1, 2, 3, 4, 5):
    r = ROWS[f'gso30 alone {q} MNQ'][1]; d = boot(r['per'], rinc['per'], ST)
    P(f'  {q} MNQ: {d[0]:+6.0f} [{d[1]:+5.0f}, {d[2]:+5.0f}]')
rec = [q for q in (1, 2, 3, 4, 5) if ROWS[f'gso30 alone {q} MNQ'][1]['blow'] <= BENCH]
recv = [q for q in (1, 2, 3, 4, 5) if ROWS[f'gso30 alone vol q={q}'][1]['blow'] <= BENCH]
P(f'\n RECOMMENDED SIZE (largest with blown-before-1st ≤ incumbent {BENCH:.0f} % on Flex 50K): fixed {max(rec) if rec else "none"} MNQ · vol-sized q={max(recv) if recv else "none"}')

P('\n holdout starts 2025-01 → 2025-09 (paths to 2026-10-15; NQ cache has no bars 2026-03-20 … 09-18) — reported, not used to choose')
for nm in ['incumbent gor075 2 MNQ', 'book M 2 MNQ', 'gso30 alone 1 MNQ', 'gso30 alone 2 MNQ', 'gso30 alone 3 MNQ', 'book M 2 + gso30 2 MNQ'.replace(' MNQ', '')]:
    S = ROWS[nm][0]; rf = run(S, funded_flex, STH, CAPH); rg = run(S, funded_growth, STH, CAPH)
    P(f'  {nm:28} Flex ${rf["paid"]:5.0f} blown {rf["blow"]:3.0f}% med wk {rf["wk"]:5.1f} · Growth ${rg["paid"]:5.0f} blown {rg["blow"]:3.0f}%')

open(f'{OUT}/gap_side_orb30.txt', 'w').write('\n'.join(out) + '\n')
print('wrote', f'{OUT}/gap_side_orb30.txt')
