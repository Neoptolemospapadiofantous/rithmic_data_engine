#!/usr/bin/env python3
"""survivors_book.py — research/preregistered/2026-11-24_survivors_book.md. Research only. → out/survivors_book.txt
Survivors book (flags + 10:00 momentum scale-out + gap retest [+ gap breakout + ES gap retest]) vs the current prop book
(flags + weak-day + cascade) on Lucid Flex 50K: fresh starts, steady state, paired block bootstrap, own account.
SMOKE=1: leg counts, the check against abk_corrected_launch.book() and the chosen size only."""
import os, sys, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
exec(open(f'{ROOT}/research/programs/abk_corrected_launch.py').read().split("# ── A. reconciliation")[0])
_src = open(f'{ROOT}/research/programs/account_distributions.py').read()
exec(_src[_src.index('def sim_lu('):_src.index('def sim_et(')])                      # the Lucid account sim, unchanged
L = ['survivors_book.py — survivors book vs the current prop book (research/preregistered/2026-11-24_survivors_book.md)', '']
REP = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/out_filled/reports'
ESF = '/media/theone/381C48C51C48803C/databento_20261110/cache_filled/ES.csv'
SMOKE = bool(os.environ.get('SMOKE'))

D = build(FILLED, f'{OUT}/flags_abkcfg_trades_filled.csv')
idx = np.array(D.idx); n = len(idx); di = {d: j for j, d in enumerate(D.idx)}; SC = D.ANOW / D.atr

def load(path):
    B = pd.read_csv(path, header=None, usecols=[0, 1, 2, 3, 4, 5], names=['t', 'o', 'h', 'l', 'c', 'v'])
    dt = pd.to_datetime(B.t, unit='s'); B['date'] = (dt.dt.year * 10000 + dt.dt.month * 100 + dt.dt.day).astype(int); B['m'] = dt.dt.hour * 60 + dt.dt.minute; B['wd'] = dt.dt.weekday
    return B
NQB = load(FILLED)
def rth(B):
    R = B[(B.m >= 570) & (B.m < 960) & (B.wd < 5)]
    return {k: (g.m.values, g.o.values.astype(float), g.h.values.astype(float), g.l.values.astype(float), g.c.values.astype(float), g.v.values.astype(float), g.index.values) for k, g in R.groupby('date')}
GNQ = rth(NQB)

def edge_leg(name, G):
    """minute path (points), closed points and trade count per day from an edge_lab walk-forward list"""
    t = pd.read_csv(f'{REP}/{name}__full.wf_trades.csv'); P_ = np.zeros((n, NM)); C_ = np.zeros(n); N_ = np.zeros(n); used = 0
    for r in t.itertuples():
        d = int(r.date)
        if d not in di or d not in G: continue
        mm, o, h, l, c, v, _ = G[d]; j = di[d]; em = int((r.entry_epoch % 86400) // 60); xm = int((r.exit_epoch % 86400) // 60); s = int(r.dir)
        b = np.nonzero(mm == em)[0]
        if not len(b): continue
        E = o[b[0]]; stop = float(r.stop_pts); path = np.zeros(NM)
        for q in range(b[0], len(mm)):
            k = mm[q] - M0
            if k < 0 or k >= NM: continue
            if mm[q] < xm:
                adv = (l[q] - E) if s > 0 else (E - h[q]); path[k] = max(adv, -stop) if stop > 0 else adv
            else: path[k] = r.gross_pts
        path[max(0, min(xm, M1) - M0):] = r.gross_pts
        P_[j] += path; C_[j] += r.gross_pts; N_[j] += 1; used += 1
    return P_, C_, N_, used

def m10_leg():
    """the 10:00 momentum scale-out (volume_pattern_working.m10): per unit = the average of the two halves, in points"""
    days = sorted(GNQ); rng = pd.Series({d: GNQ[d][2].max() - GNQ[d][3].min() for d in days if len(GNQ[d][0]) >= 350}); atr = rng.rolling(14).mean().shift(1)
    allc = NQB.c.values.astype(float); P_ = np.zeros((n, NM)); C_ = np.zeros(n); N_ = np.zeros(n); used = 0
    for d in days:
        if d not in di or d not in atr.index: continue
        A = atr[d]; mm, o, h, l, c, v, gi = GNQ[d]
        if not A > 0 or mm[0] != 570 or len(mm) < 350 or mm[29] != 599 or mm[30] != 600: continue
        G = gi[0] + 29; seg = allc[G - 45:G + 1]; mv = seg[-1] - seg[0]; pth = np.abs(np.diff(seg)).sum(); s = int(np.sign(mv))
        vw = np.cumsum((h + l + c) / 3 * v) / np.maximum(np.cumsum(v), 1)
        if s == 0 or pth <= 0 or abs(mv) / pth < 0.30 or (c[29] - vw[29]) * s <= 0 or (c[29] - o[0]) * s <= 0: continue
        R = 0.15 * A; ps = s * o[30]; r1 = r2 = None; be = False; path = np.zeros(NM); last = 30
        for i in range(30, len(mm)):
            if mm[i] > 954: break
            last = i; a = min(s * h[i], s * l[i]) - ps; f = max(s * h[i], s * l[i]) - ps
            if r1 is None and a <= -R: r1 = -R
            if r2 is None and a <= (0.0 if be else -R): r2 = 0.0 if be else -R
            if f >= R:
                if r1 is None: r1 = R
                be = True
            v1 = r1 if r1 is not None else max(a, -R); v2 = r2 if r2 is not None else max(a, 0.0 if be else -R)
            k = mm[i] - M0
            if 0 <= k < NM: path[k] = (v1 + v2) / 2
        e = s * c[last] - ps; fin = ((e if r1 is None else r1) + (e if r2 is None else r2)) / 2
        k = mm[last] - M0; path[min(k + 1, NM):] = fin
        if r1 is not None and r2 is not None: path[max(0, mm[last] - M0):] = fin
        j = di[d]; P_[j] = path; C_[j] = fin; N_[j] = 1; used += 1
    return P_, C_, N_, used

LEG = {'flags': (D.Ap, D.Ag, D.An, 2.0), 'weak': (D.Wpp, D.Wg, D.Wn, 2.0), 'casc': (D.Kpp, D.Kg, D.Kn, 2.0)}
a = m10_leg(); LEG['m10'] = (a[0], a[1], a[2], 2.0); say(f'10:00 momentum scale-out: {a[3]} trades, mean {a[1][a[2] > 0].mean():+.2f} pts')
for nm, G, pv in (('gap_or_retest', GNQ, 2.0), ('gap_breakout', GNQ, 2.0)):
    a = edge_leg(nm, G); LEG[nm] = (a[0], a[1], a[2], pv); say(f'{nm}: {a[3]} trades, mean gross {a[1][a[2] > 0].mean():+.2f} pts')
GES = rth(load(ESF)); a = edge_leg('es_gap_or_retest', GES); LEG['es_gor'] = (a[0], a[1], a[2], 5.0); say(f'es_gap_or_retest: {a[3]} trades, mean gross {a[1][a[2] > 0].mean():+.2f} pts'); del GES, NQB

def book2(spec, frame='S', cost=2.5):
    """spec: {leg: micros}. (closed $ per day, worst open $ of the day), the arithmetic of abk_corrected_launch.book()"""
    sc = np.ones(n) if frame == 'U' else SC; tc = np.zeros(n); tp = np.zeros((n, NM))
    for lg, q in spec.items():
        if q == 0: continue
        path, g, cnt, pv = LEG[lg]; cst = cost * q * cnt
        tp += pv * q * path * sc[:, None] - cst[:, None]; tc += pv * q * g * sc - cst
    return tc, np.minimum(tp.min(axis=1), tc)

CUR = {'flags': 3, 'weak': 1, 'casc': 3}
for fr in ('S', 'U'):
    c1, w1 = book2(CUR, fr); s0, w0 = book(D, (3, 1, 3), fr, 2.5)
    say(f'check CURRENT frame {fr} vs abk_corrected_launch.book(): max |closed diff| {np.abs(c1 - s0.values).max():.6f} $, max |worst diff| {np.abs(w1 - w0.values).max():.6f} $')
sd0 = book2(CUR)[0].std()
def pick(legs):
    best = None
    for m in range(1, 7):
        sd = book2({'flags': 3, **{k: m for k in legs}})[0].std()
        if best is None or abs(sd - sd0) < abs(best[1] - sd0): best = (m, sd)
    return best
m3, sd3 = pick(['m10', 'gap_or_retest']); m5, sd5 = pick(['m10', 'gap_or_retest', 'gap_breakout', 'es_gor'])
say(f'daily sd (frame S): CURRENT ${sd0:,.0f} · S3 at m = {m3}: ${sd3:,.0f} · S5 at m = {m5}: ${sd5:,.0f}'); say()
if SMOKE: raise SystemExit
BOOKS = {'CURRENT flags 3 / weak 1 / cascade 3': CUR,
         f'S3 flags 3 / 10:00 {m3} / gap retest {m3}': {'flags': 3, 'm10': m3, 'gap_or_retest': m3},
         f'S5 flags 3 + 4 legs at {m5}': {'flags': 3, 'm10': m5, 'gap_or_retest': m5, 'gap_breakout': m5, 'es_gor': m5}}
KEY = list(BOOKS); SENS = {}
for dm in (-1, 1):
    if 1 <= m3 + dm <= 6: SENS[f'S3 sensitivity m = {m3 + dm}'] = {'flags': 3, 'm10': m3 + dm, 'gap_or_retest': m3 + dm}

PER = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2024-26': (20240101, 20261231)}
PM = {k: np.nonzero((idx >= lo) & (idx <= hi))[0] for k, (lo, hi) in PER.items()}
def fresh(cl, wo, per, H=252, step=5):
    pos = PM[per]; net = []; first = []; ev = []
    for o_ in range(0, len(pos) - H + 1, step):
        sl = pos[o_:o_ + H]; cash, fees, e, bl, pp = sim_lu(cl[sl].tolist(), wo[sl].tolist()); net.append(cash - fees); ev.append(e); first.append(pp[0] + 1 if pp else H + 1)
    return np.array(net), np.array(first), np.array(ev)

FS = {}
for fr in ('S', 'U'):
    say(f'== 1. FRESH STARTS — Lucid Flex 50K, a new trader every 5 sessions, 252 sessions, frame {fr}, $2.50 per micro' + ('  ← HEADLINE' if fr == 'S' else ''))
    for per in PER:
        for nm, spec in {**BOOKS, **(SENS if fr == 'S' else {})}.items():
            cl, wo = book2(spec, fr); net, first, ev = fresh(cl, wo, per); FS[(fr, per, nm)] = net
            q = np.percentile(net, [5, 25, 50, 75, 95]); med = np.median(first)
            say(f'  {per} {nm:38s} n {len(net):3d} | net$ 5/25/50/75/95: {q[0]:+7.0f} {q[1]:+7.0f} {q[2]:+7.0f} {q[3]:+7.0f} {q[4]:+7.0f} | P(net>0) {100 * (net > 0).mean():3.0f}% | no payout {100 * (first > 252).mean():3.0f}% | evals {ev.mean():4.1f} | 1st payout med ' + (f'{int(med)}' if med <= 252 else '>252') + ' sess')
        say()

say('== 2. STEADY STATE — one continuous path per period, frame S (net $ / yr · payouts / yr · evaluations / yr · blown / yr)')
for per, (lo, hi) in PER.items():
    pos = PM[per]; yrs = (pd.Timestamp(str(idx[pos[-1]])) - pd.Timestamp(str(idx[pos[0]]))).days / 365.25
    for nm in KEY:
        cl, wo = book2(BOOKS[nm]); cash, fees, e, bl, pp = sim_lu(cl[pos].tolist(), wo[pos].tolist())
        say(f'  {per} {nm:38s} net {(cash - fees) / yrs:+8.0f} · payouts {len(pp) / yrs:4.1f} · evals {e / yrs:4.1f} · blown {bl / yrs:4.1f}')
say()

say('== 3. PAIRED BLOCK BOOTSTRAP — 2020-26, frame S, 300 resamples of 20-session blocks, the same days for every book: net $ / yr')
pos = PM['2020-26']; rng_ = np.random.default_rng(20261124); nb = len(pos) // 20; yrs = len(pos) / 252.0; RES = {nm: [] for nm in KEY}
ARR = {nm: book2(BOOKS[nm]) for nm in KEY}
for _ in range(300):
    st = rng_.integers(0, len(pos) - 20, nb); sl = np.concatenate([pos[s:s + 20] for s in st])
    for nm in KEY:
        cl, wo = ARR[nm]; cash, fees, e, bl, pp = sim_lu(cl[sl].tolist(), wo[sl].tolist()); RES[nm].append((cash - fees) / yrs)
BOOT = {}
for nm in KEY:
    r = np.array(RES[nm]); d = r - np.array(RES[KEY[0]]); BOOT[nm] = d
    say(f'  {nm:38s} net/yr 5/50/95: {np.percentile(r, 5):+8.0f} {np.percentile(r, 50):+8.0f} {np.percentile(r, 95):+8.0f}' +
        ('' if nm == KEY[0] else f' | minus CURRENT 5/50/95: {np.percentile(d, 5):+8.0f} {np.percentile(d, 50):+8.0f} {np.percentile(d, 95):+8.0f} | better in {100 * (d > 0).mean():3.0f}% of resamples'))
say()

say('== 4. OWN ACCOUNT — frame U (real dollars), no account rules: net $ / yr · deepest drawdown (intraday worst included) · worst day · losing months')
for per in ('2020-26', '2024-26'):
    pos = PM[per]; yrs = (pd.Timestamp(str(idx[pos[-1]])) - pd.Timestamp(str(idx[pos[0]]))).days / 365.25
    for nm in KEY:
        cl, wo = book2(BOOKS[nm], 'U'); c = cl[pos]; w = wo[pos]; eq = np.cumsum(c); pk = np.maximum.accumulate(np.concatenate([[0.0], eq]))[:-1]
        dd = min((eq - np.maximum(pk, eq)).min(), (np.concatenate([[0.0], eq[:-1]]) + w - pk).min()); mo = pd.Series(c).groupby(idx[pos] // 100).sum()
        say(f'  {per} {nm:38s} net {c.sum() / yrs:+8.0f} · drawdown {dd:+8.0f} · worst day {w.min():+7.0f} · losing months {100 * (mo < 0).mean():3.0f}%')
say()

verd = []
for nm in KEY[1:]:
    up = dn = True
    for per in ('2020-26', '2024-26'):
        a_, b_ = FS[('S', per, nm)], FS[('S', per, KEY[0])]; dp = 100 * ((a_ > 0).mean() - (b_ > 0).mean()); dm = np.median(a_) - np.median(b_)
        up = up and dp >= 5 and dm > 0; dn = dn and dp <= -5 and dm < 0
    up = up and np.percentile(BOOT[nm], 5) > 0; dn = dn and np.percentile(BOOT[nm], 95) < 0
    verd.append(f'{nm.split(" ")[0]} {"BETTER" if up else "WORSE" if dn else "NO DETECTABLE DIFFERENCE"} than CURRENT')
say('VERDICT: ' + ' · '.join(verd))
open(f'{OUT}/survivors_book.txt', 'w').write('\n'.join(L) + '\n')
