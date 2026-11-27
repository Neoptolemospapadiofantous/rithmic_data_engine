#!/usr/bin/env python3
"""flag_confluence_context.py — research/preregistered/2026-11-04_flag_confluence_context.md. Read-only.
Do market confluences (gap, prior day, opening range, prior-day / overnight levels, ES, 60-min trend, Book M's signal, VIX) agree with
the flags that pay? Discovery 2010-22, confirmation 2023-26, walk-forward + shuffles."""
import csv, calendar, math, bisect
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'
def load_bars(sym):
    ep, o, h, l, c = [], [], [], [], []
    for ln in open(f'{ROOT}/data/edge_lab/cache/{sym}.csv'):
        a = ln.split(','); ep.append(int(a[0])); o.append(float(a[1])); h.append(float(a[2])); l.append(float(a[3])); c.append(float(a[4]))
    return np.array(ep), np.array(o), np.array(h), np.array(l), np.array(c)
NQ = load_bars('NQ'); ES = load_bars('ES')
def et(d, hm):   # ET wall-clock epoch of date d (YYYYMMDD) at minute-of-day hm
    return calendar.timegm((d // 10000, d // 100 % 100, d % 100, 0, 0, 0)) + hm * 60
def idx(B, e): return bisect.bisect_left(B[0], e)              # first bar with ep >= e
def rth(B, d):
    i0, i1 = idx(B, et(d, 570)), idx(B, et(d, 960)); return (i0, i1) if i1 > i0 and B[0][i0] < et(d, 571) else None
DAYS = sorted({int(__import__('time').strftime('%Y%m%d', __import__('time').gmtime(e))) for e in NQ[0][::390]})
NQDAYS = [d for d in sorted({int(__import__('time').strftime('%Y%m%d', __import__('time').gmtime(e))) for e in NQ[0]}) if rth(NQ, d)]
PREV = {d: NQDAYS[k - 1] for k, d in enumerate(NQDAYS) if k}
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    m, dd, y = r['DATE'].split('/'); VIX[int(y + m + dd)] = float(r['CLOSE'])
VD = sorted(VIX)
BOOK = {}
for f in ('data/readiness/all/reports/pdm_mom__full.wf_trades.csv', 'data/readiness/all/reports/pdm_gap__full.wf_trades.csv',
          'data/readiness/reports/so_cascade__full.wf_trades.csv'):
    for r in csv.DictReader(open(f'{ROOT}/{f}')): BOOK.setdefault(int(r['date']), []).append((int(float(r['entry_epoch'])), int(r['dir'])))
T = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/wick_flag_replay_A_feat.csv')):
    d = int(a[0]); hh, mm = map(int, a[3].split(':')); e = et(d, hh * 60 + mm); D = 1 if a[2] == 'LONG' else -1; ent = float(a[4])
    stop = abs(ent - float(a[5])); net = float(a[9]) / stop - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / 20.8
    if d not in PREV: continue
    p = PREV[d]; r0, rp = rth(NQ, d), rth(NQ, p)
    if not r0 or not rp: continue
    o930 = NQ[1][r0[0]]; pc = NQ[4][rp[1] - 1]; po = NQ[1][rp[0]]; ph = NQ[2][rp[0]:rp[1]].max(); pl = NQ[3][rp[0]:rp[1]].min()
    ior = idx(NQ, et(d, 585)); orh = NQ[2][r0[0]:ior].max(); orl = NQ[3][r0[0]:ior].min()
    on0, on1 = idx(NQ, et(p, 960)), r0[0]; onh = NQ[2][on0:on1].max() if on1 > on0 else np.nan; onl = NQ[3][on0:on1].min() if on1 > on0 else np.nan
    ie = idx(NQ, e); c60 = NQ[4][idx(NQ, e - 3600) - 0] if idx(NQ, e - 3600) < ie else np.nan
    s = lambda x: 0 if x is None or (isinstance(x, float) and math.isnan(x)) else (1 if x else -1)
    K = {}
    K['K1 gap'] = s(D * (o930 - pc) > 0) if o930 != pc else 0
    K['K2 prior day'] = s(D * (pc - po) > 0) if pc != po else 0
    K['K3 opening range'] = s(D * (ent - (orh if D > 0 else orl)) > 0)
    K['K4 prior-day level'] = s(D * (ent - (ph if D > 0 else pl)) > 0)
    K['K5 overnight level'] = 0 if math.isnan(onh) else s(D * (ent - (onh if D > 0 else onl)) > 0)
    re = rth(ES, d)
    if re:
        je = idx(ES, e) - 1; K['K6 ES'] = s(D * (ES[4][je] - ES[1][re[0]]) > 0) if je >= re[0] else 0
    else: K['K6 ES'] = 0
    K['K7 60-min trend'] = 0 if math.isnan(c60) else s(D * (ent - c60) > 0)
    b = [x for x in BOOK.get(d, []) if x[0] < e]; K['K8 Book M'] = 0 if not b else (1 if min(b)[1] == D else -1)
    k = bisect.bisect_left(VD, d)
    K['K9 VIX >= 20'] = s(VIX[VD[k - 1]] >= 20) if k >= 1 else 0
    K['K10 VIX fell'] = s(VIX[VD[k - 1]] < VIX[VD[k - 2]]) if k >= 2 else 0
    T.append((d, net, K))
NAMES = list(T[0][2])
Y = np.array([t[1] for t in T]); DT = np.array([t[0] for t in T]); YR = DT // 10000
KM = {n: np.array([t[2][n] for t in T]) for n in NAMES}
SCORE = sum(np.maximum(KM[n], 0) for n in NAMES[:8])
disc, conf = DT < 20230101, DT >= 20230101
def tstat(x): x = np.asarray(x); return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float('nan')
def fm(x): return f'{x.mean():+.3f} n{len(x):4d} t{tstat(x):+.1f}' if len(x) > 2 else f'n{len(x)}'
print(f'flags {len(T)} (discovery 2010-22 {disc.sum()}, confirmation 2023-26 {conf.sum()}); net R at today\'s cost\n')
print(f'{"confluence":20} {"DISCOVERY agree":24} {"disagree":24} | {"CONFIRMATION agree":24} {"disagree":24} diff  verdict')
best = []
for n in NAMES:
    k = KM[n]; ra, rd = Y[disc & (k == 1)], Y[disc & (k == -1)]; ca, cd = Y[conf & (k == 1)], Y[conf & (k == -1)]
    ok = len(ca) >= 60 and len(cd) >= 60 and ca.mean() > 0 and ca.mean() - cd.mean() >= 0.15
    print(f'{n:20} {fm(ra):24} {fm(rd):24} | {fm(ca):24} {fm(cd):24} {ca.mean() - cd.mean() if len(ca) and len(cd) else float("nan"):+.2f}  {"PASS" if ok else "fail"}')
print('\nSCORE = agreeing confluences among K1-K8')
for lo, hi in ((0, 2), (3, 4), (5, 6), (7, 8)):
    m = (SCORE >= lo) & (SCORE <= hi)
    print(f'  {lo}-{hi}: discovery {fm(Y[disc & m]):24} confirmation {fm(Y[conf & m])}')
def walk(Yv, verbose=False):
    took, allv, late = [], [], []
    for y in range(2016, 2027):
        tr, te = YR < y, YR == y
        if te.sum() == 0: continue
        cand = []
        for n in NAMES:
            a, b = Yv[tr & (KM[n] == 1)], Yv[tr & (KM[n] == -1)]
            if len(a) >= 100 and len(b) >= 100: cand.append((a.mean() - b.mean(), n))
        dd, n = max(cand); sel = te & (KM[n] == 1)
        took.append(Yv[sel]); allv.append(Yv[te])
        if verbose: print(f'  {y}: chose {n:20} (train diff {dd:+.2f}) → taken {fm(Yv[sel]):24} all {fm(Yv[te])}')
    return np.concatenate(took).mean() - np.concatenate(allv).mean(), np.concatenate(took), np.concatenate(allv)
print('\nWALK-FORWARD (each year takes the flags the confluence chosen on earlier years agrees with)')
real, tk, al = walk(Y, True)
print(f'  pooled: taken {fm(tk)} vs all {fm(al)} → taken − all {real:+.3f} R')
rng = np.random.default_rng(20261104); sh = []
for _ in range(20):
    Ys = Y.copy()
    for y in np.unique(YR): i = np.nonzero(YR == y)[0]; Ys[i] = rng.permutation(Ys[i])
    sh.append(walk(Ys)[0])
print(f'  shuffles: taken − all median {np.median(sh):+.3f}, max {max(sh):+.3f}; real beats {sum(real > v for v in sh)}/20')
