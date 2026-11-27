#!/usr/bin/env python3
"""flag_journal_ticks.py — research/preregistered/2026-11-05_flag_journal_ticks.md. Read-only.
Do the journal's reason ticks (ES with it, VWAP level, VWAP slope, prior-day / overnight level, fast / clean pole, strong day) add to
gap-side flags? Discovery 2010-22, confirmation 2023-26, within-year shuffles."""
import csv, calendar, math, bisect
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
def load_bars(sym):
    A = np.loadtxt(f'{ROOT}/data/edge_lab/cache/{sym}.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
    return A[:, 0].astype(np.int64), A[:, 1], A[:, 2], A[:, 3], A[:, 4], A[:, 5]
NQ = load_bars('NQ'); ES = load_bars('ES')
def et(d, hm): return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + hm * 60
def idx(B, e): return int(np.searchsorted(B[0], e))
def rth(B, d):
    i0, i1 = idx(B, et(d, 570)), idx(B, et(d, 960)); return (i0, i1) if i1 > i0 and B[0][i0] < et(d, 571) else None
import time
NQDAYS = [d for d in sorted({int(time.strftime('%Y%m%d', time.gmtime(e))) for e in NQ[0][::30]}) if rth(NQ, d)]
PREV = {d: NQDAYS[k - 1] for k, d in enumerate(NQDAYS) if k}
CUM = {}
def vw(d, i0, j):   # VWAP and SD over bars i0..j-1 (cumulative per day, cached)
    if d not in CUM:
        r = rth(NQ, d); s = slice(r[0], r[1]); tp = (NQ[2][s] + NQ[3][s] + NQ[4][s]) / 3; v = np.maximum(NQ[5][s], 1e-9)
        CUM[d] = (r[0], np.cumsum(v), np.cumsum(tp * v), np.cumsum(tp * tp * v))
    b, cv, cpv, cp2 = CUM[d]; k = j - b - 1
    if k < 0: return None
    m = cpv[k] / cv[k]; return m, math.sqrt(max(cp2[k] / cv[k] - m * m, 0.0))
rows = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/wick_flag_replay_A_feat.csv')):
    d = int(a[0]); hh, mm = map(int, a[3].split(':')); e = et(d, hh * 60 + mm); D = 1 if a[2] == 'LONG' else -1; ent = float(a[4])
    stp = float(a[5]); stop = abs(ent - stp); net = float(a[9]) / stop - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / 20.8
    if d not in PREV: continue
    p = PREV[d]; r0, rp = rth(NQ, d), rth(NQ, p)
    if not r0 or not rp: continue
    o930 = NQ[1][r0[0]]; pc = NQ[4][rp[1] - 1]
    if D * (o930 - pc) <= 0: continue                                   # gap side only (the manual rule)
    ph = NQ[2][rp[0]:rp[1]].max(); pl = NQ[3][rp[0]:rp[1]].min()
    on0, on1 = idx(NQ, et(p, 960)), r0[0]; onh = NQ[2][on0:on1].max() if on1 > on0 else np.nan; onl = NQ[3][on0:on1].min() if on1 > on0 else np.nan
    ie = idx(NQ, e); s = lambda x: 1 if x else -1
    J = {}
    re = rth(ES, d); je = idx(ES, e) - 1
    J['J1 ES with it'] = s(D * (ES[4][je] - ES[1][re[0]]) > 0) if re and je >= re[0] else 0
    v_now = vw(d, r0[0], ie); v_30 = vw(d, r0[0], ie - 30) if ie - 30 > r0[0] else None
    ext = stp + D * 0.25                                                # the flag's extreme (the stop is 1 tick beyond it)
    if v_now and v_now[1] > 0:
        m, sd = v_now; J['J2 pullback at VWAP lvl'] = s(min(abs(ext - m), abs(ext - m - sd), abs(ext - m + sd)) <= 0.15 * sd)
        J['J3 VWAP slope with it'] = s(D * (m - v_30[0]) >= 0.2 * sd) if v_30 else 0
    else: J['J2 pullback at VWAP lvl'] = J['J3 VWAP slope with it'] = 0
    J['J4 J2 and J3'] = 1 if J['J2 pullback at VWAP lvl'] == 1 and J['J3 VWAP slope with it'] == 1 else (-1 if J['J2 pullback at VWAP lvl'] and J['J3 VWAP slope with it'] else 0)
    J['J5 beyond prior-day lvl'] = s(D * (ent - (ph if D > 0 else pl)) > 0)
    J['J6 beyond overnight lvl'] = 0 if math.isnan(onh) else s(D * (ent - (onh if D > 0 else onl)) > 0)
    rows.append((d, net, J, int(a[14]), float(a[21]), float(a[22])))   # pole_bars, pole_up, straight
DT = np.array([r[0] for r in rows]); Y = np.array([r[1] for r in rows]); YR = DT // 10000
disc, conf = DT < 20230101, DT >= 20230101
PB = np.array([r[3] for r in rows]); PU = np.array([r[4] for r in rows]); ST = np.array([r[5] for r in rows])
KM = {n: np.array([r[2][n] for r in rows]) for n in rows[0][2]}
KM['J7 fast pole'] = np.where(PB <= np.median(PB[disc]), 1, -1)
KM['J8 clean pole'] = np.where(PU >= 0.8, 1, -1)
KM['J9 strong day'] = np.where(ST >= np.median(ST[disc]), 1, -1)
def tstat(x): return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
def fm(x): return f'{x.mean():+.3f} n{len(x):4d} t{tstat(x):+.1f}' if len(x) > 2 else f'n{len(x)}'
print(f'gap-side flags {len(Y)} (discovery 2010-22 {disc.sum()} {Y[disc].mean():+.3f} R, confirmation 2023-26 {conf.sum()} {Y[conf].mean():+.3f} R); net R at today\'s cost')
print(f'pole_bars median (2010-22) {np.median(PB[disc]):.0f}, straight median {np.median(ST[disc]):.3f}\n')
print(f'{"tick":24} {"DISCOVERY agree":22} {"disagree":22} | {"CONFIRM agree":22} {"disagree":22}  diff  shuf  verdict')
rng = np.random.default_rng(20261105)
for n, k in KM.items():
    ra, rd, ca, cd = Y[disc & (k == 1)], Y[disc & (k == -1)], Y[conf & (k == 1)], Y[conf & (k == -1)]
    diff = ca.mean() - cd.mean() if len(ca) and len(cd) else float('nan'); ddisc = ra.mean() - rd.mean() if len(ra) and len(rd) else float('nan')
    beat = 0
    for _ in range(20):
        Ys = Y.copy()
        for y in np.unique(YR): i = np.nonzero(YR == y)[0]; Ys[i] = rng.permutation(Ys[i])
        a2, d2 = Ys[conf & (k == 1)], Ys[conf & (k == -1)]
        beat += (len(a2) and len(d2) and diff > a2.mean() - d2.mean())
    ok = len(ca) >= 40 and len(cd) >= 40 and ca.mean() > 0 and diff >= 0.15 and ddisc > 0 and beat >= 19
    print(f'{n:24} {fm(ra):22} {fm(rd):22} | {fm(ca):22} {fm(cd):22} {diff:+.2f} {beat:2d}/20  {"PASS" if ok else "fail"}')
SC = sum(np.maximum(KM[n], 0) for n in ('J1 ES with it', 'J2 pullback at VWAP lvl', 'J3 VWAP slope with it', 'J5 beyond prior-day lvl',
                                        'J6 beyond overnight lvl', 'J7 fast pole', 'J8 clean pole', 'J9 strong day'))
print('\nJ10 SCORE (agreeing ticks of J1-J3, J5-J9) — reported, not judged')
for lo, hi in ((0, 2), (3, 4), (5, 8)):
    m = (SC >= lo) & (SC <= hi); print(f'  {lo}-{hi}: discovery {fm(Y[disc & m]):22} confirmation {fm(Y[conf & m])}')
