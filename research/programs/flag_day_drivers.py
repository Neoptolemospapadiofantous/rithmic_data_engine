#!/usr/bin/env python3
"""flag_day_drivers.py — research/preregistered/2026-11-05_flag_day_drivers.md. Read-only.
T1 tech-led gap (NQ gap % beyond ES in its direction), T2 wider earnings list (15 more NQ members), T3 wide 09:30-09:44 range — each vs
gap-side flag results (arm D replay, out/flag_tf_series/tf_12345.csv)."""
import bisect, csv, datetime as dt, statistics as st, sys, time
import numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; SEED = 20261105; NPERM = 5000; PCRIT = 0.0167
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}

def sessions(sym):   # date → dict(open, close (last RTH bar), last minute, or_hi, or_lo)
    S = {}
    for line in open(f'{ROOT}/data/edge_lab/cache/{sym}.csv'):
        p = line.split(','); ep = int(p[0]); m = (ep % 86400) // 60
        if not 570 <= m < 960: continue
        g = time.gmtime(ep); d = g.tm_year * 10000 + g.tm_mon * 100 + g.tm_mday
        o, h, l, c = float(p[1]), float(p[2]), float(p[3]), float(p[4])
        s = S.get(d)
        if s is None: s = S[d] = {'open': o if m == 570 else None, 'close': c, 'last': m, 'oh': -1e18, 'ol': 1e18}
        if m == 570: s['open'] = o
        if m >= s['last']: s['close'], s['last'] = c, m
        if m < 585: s['oh'] = max(s['oh'], h); s['ol'] = min(s['ol'], l)
    return S
NQ, ES = sessions('NQ'), sessions('ES')
DAYS = sorted(NQ)
def prior_full(S, days):   # date → close of the prior FULL session (last bar ≥ 15:30)
    out, last = {}, None
    for d in days:
        if last is not None: out[d] = last
        if S[d]['last'] >= 930: last = S[d]['close']
    return out
PNQ, PES = prior_full(NQ, DAYS), prior_full(ES, sorted(ES))

# flags: per trade (date, net R) and per session sum
T = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_tf_series/tf_12345.csv')):
    d = int(a[0]); s = abs(float(a[4]) - float(a[5]))
    if d not in ATR or s <= 0: continue
    T.append((d, float(a[9]) / s - (1.36 + (0.5 if a[11] in ('stop', 'trail') else 0.0)) / (s * 307.0 / ATR[d])))
SESS = [d for d in DAYS if d >= 20100701 and d in ATR]
SR = dict.fromkeys(SESS, 0.0)
for d, x in T: SR[d] = SR.get(d, 0.0) + x
YR = lambda d: d // 10000
rng = np.random.default_rng(SEED)
PER = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231), ('2019-26', 20190101, 20261231))

def perm_p(label, unit, lo, hi):
    """two-sided p of mean(in) − mean(out) under a within-year shuffle of the SESSION label; unit = 'session' or 'trade'"""
    days = [d for d in SESS if lo <= d <= hi and d in label]
    by_year = {}
    for d in days: by_year.setdefault(YR(d), []).append(d)
    def diff(lab):
        if unit == 'session':
            a = [SR[d] for d in days if lab[d]]; b = [SR[d] for d in days if not lab[d]]
        else:
            a = [x for d, x in T if d in lab and lab[d] and lo <= d <= hi]; b = [x for d, x in T if d in lab and not lab[d] and lo <= d <= hi]
        return (st.mean(a) - st.mean(b)) if a and b else float('nan')
    obs = diff(label); null = []
    for _ in range(NPERM):
        lab = {}
        for y, ds in by_year.items():
            k = sum(label[d] for d in ds); pick = set(rng.choice(len(ds), size=k, replace=False).tolist()) if k else set()
            for i, d in enumerate(ds): lab[d] = i in pick
        null.append(diff(lab))
    null = np.array(null); null = null[~np.isnan(null)]
    return obs, float((np.abs(null) >= abs(obs)).mean())

def report(name, label, unit):
    rows = {}
    for g, lo, hi in PER:
        if unit == 'session':
            a = [SR[d] for d in SESS if lo <= d <= hi and label.get(d)]; b = [SR[d] for d in SESS if lo <= d <= hi and d in label and not label[d]]
        else:
            a = [x for d, x in T if lo <= d <= hi and label.get(d)]; b = [x for d, x in T if lo <= d <= hi and d in label and not label[d]]
        rows[g] = (st.mean(a) - st.mean(b), len(a), len(b))
        print(f'  {g}: in {st.mean(a):+.3f} (n {len(a)})  out {st.mean(b):+.3f} (n {len(b)})  diff {rows[g][0]:+.3f}  R/{unit}')
    obs, p = perm_p(label, unit, 20190101, 20261231)
    print(f'  permutation 2019-26 (within year, by session, {NPERM}): diff {obs:+.3f}, two-sided p {p:.4f}')
    return rows, p

# ── T1 tech-led gap ──
print('=== T1 tech-led gap: EXCESS = sign(NQ gap) × (NQ gap % − ES gap %)')
EX = {}
for d in SESS:
    if d in PNQ and d in PES and d in ES and NQ[d]['open'] and ES[d]['open']:
        gn = NQ[d]['open'] / PNQ[d] - 1; ge = ES[d]['open'] / PES[d] - 1
        if gn != 0: EX[d] = np.sign(gn) * (gn - ge)
cut = np.percentile([EX[d] for d in EX if d <= 20181231], 200 / 3)
L1 = {d: EX[d] >= cut for d in EX}
print(f'  top-tercile cut (2010-18) {cut * 100:.3f} %; 2026-11-05 EXCESS {EX.get(20261105, float("nan")) * 100:.3f} % → {"TOP" if L1.get(20261105) else "not top"}')
r1, p1 = report('T1', L1, 'session')
pass1 = r1['2019-22'][0] >= 0.10 and r1['2023-26'][0] >= 0.10 and p1 <= PCRIT
print(f'  → {"PASS" if pass1 else "FAIL"}\n')

# ── T2 wider earnings list ──
def release_sessions(path):
    rel = []
    for line in open(path):
        if line.startswith('#') or not line.strip(): continue
        y, mo, da = int(line[0:4]), int(line[5:7]), int(line[8:10]); h, mi = int(line[11:13]), int(line[14:16])
        rel.append(dt.date(y, mo, da).toordinal() * 1440 + h * 60 + mi)
    rel.sort(); out = set(); last_full = None
    for d in DAYS:
        if last_full is not None:
            lo = dt.date(last_full // 10000, last_full // 100 % 100, last_full % 100).toordinal() * 1440 + 960
            hi = dt.date(d // 10000, d // 100 % 100, d % 100).toordinal() * 1440 + 570
            i = bisect.bisect_left(rel, lo)
            if i < len(rel) and rel[i] < hi: out.add(d)
        if NQ[d]['last'] >= 930: last_full = d
    return out
MEGA = release_sessions(f'{ROOT}/research/programs/inputs_earnings/megacap_earnings_edgar.txt')
WIDE = release_sessions(f'{ROOT}/research/programs/inputs_earnings/nq_large15_earnings_edgar.txt')
print('=== T2 wider earnings list: sessions reached by one of 15 more NQ members and by none of the 7 mega-caps, vs no release at all')
L2 = {d: d in WIDE for d in SESS if d not in MEGA}
print(f'  sessions: X {sum(L2.values())}, none {sum(1 for v in L2.values() if not v)}; 2026-11-05 in X: {L2.get(20261105)}')
r2, p2 = report('T2', L2, 'trade')
nX = sum(1 for d, _ in T if L2.get(d))
pass2 = abs(r2['2019-26'][0]) >= 0.15 and nX >= 80 and np.sign(r2['2010-18'][0]) == np.sign(r2['2019-26'][0]) and p2 <= PCRIT
print(f'  n(X trades) {nX} → {"PASS (" + ("worse" if r2["2019-26"][0] < 0 else "better") + ")" if pass2 else "FAIL"}\n')

# ── T3 wide opening ──
print('=== T3 wide opening: VOLA = 09:30-09:44 range ÷ mean of the previous 20 sessions; W = top 2010-18 tercile')
VOLA = {}
for i, d in enumerate(DAYS):
    if i < 20: continue
    pr = [NQ[x]['oh'] - NQ[x]['ol'] for x in DAYS[i - 20:i] if NQ[x]['oh'] > NQ[x]['ol']]
    if pr and NQ[d]['oh'] > NQ[d]['ol'] and st.mean(pr) > 0: VOLA[d] = (NQ[d]['oh'] - NQ[d]['ol']) / st.mean(pr)
cut3 = np.percentile([VOLA[d] for d in VOLA if d in SR and d <= 20181231], 200 / 3)
L3 = {d: VOLA[d] >= cut3 for d in VOLA if d in SR}
print(f'  top-tercile cut (2010-18) {cut3:.2f}; 2026-11-05 VOLA {VOLA.get(20261105, float("nan")):.2f}')
print('  per TRADE (decisive):'); r3, p3 = report('T3', L3, 'trade')
pass3 = r3['2019-22'][0] >= 0.15 and r3['2023-26'][0] >= 0.15 and p3 <= PCRIT
print('  per SESSION (descriptive):'); report('T3s', L3, 'session')
print(f'  → step 1 {"PASS" if pass3 else "FAIL"}')
if pass3:
    sys.path.insert(0, f'{ROOT}/research/programs')
    import account_per_strategy as A, final_audit_accounts as FA
    def flags_fn(wide_mult):
        F, by = {}, {}
        for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_tf_series/tf_12345.csv')):
            d = int(a[0]); sp = abs(float(a[4]) - float(a[5]))
            if d not in ATR or sp <= 0: continue
            risk = 130 * (wide_mult if L3.get(d) else 1)
            s_ = sp * 307.0 / ATR[d]; g = float(a[9]) / sp; n = min(20, max(1, round(risk / (s_ * 2.0))))
            net = (g * s_ - 1.36 - (0.5 if a[11] == 'stop' else 0.0)) * 2.0 * n; worst = (-s_ - 1.36) * 2.0 * n
            F.setdefault(d, []).append((net, worst)); by.setdefault(d // 10000, []).append(net)
        M = {y: st.mean(v) for y, v in by.items()}
        def f(d, keep):
            L = F.get(d)
            if not L: return None
            run = worst = 0.0
            for n_, w in L:
                sh = (1 - keep) * M[d // 10000]; worst = min(worst, run + w - sh); run += n_ - sh
            return run, min(worst, run)
        return f
    Mx, C, GOR = A.day_fn('M', 3), A.day_fn('cascade', 3), A.day_fn('gor', 2)
    for keep in (0.5, 0.0):
        for g, lo, hi, H, step in A.PER:
            for nm, mult in (('flags $130 always', 1), ('flags $260 on wide days', 2)):
                for lname, lineup in (('flags-only 1 acct', [(flags_fn(mult), flags_fn(mult))]),
                                      ('L0 M·M·C·F', [(Mx, GOR), (Mx, GOR), (C, GOR), (flags_fn(mult), GOR)])):
                    starts = [i for i in range(0, len(A.CAL), step) if lo <= A.CAL[i] <= hi and i + 25 + H <= len(A.CAL)]
                    res = []
                    for i0 in starts:
                        out = [A.account(i0 + 5 * k, i0 + H, keep, ev, fu) for k, (ev, fu) in enumerate(lineup)]
                        res.append([None if f is None else f + 5 * k for k, (_, f) in enumerate(out)])
                    n = len(res)
                    le6 = 100 * sum(any(f is not None and f <= 126 for f in fs) for fs in res) / n
                    nev = 100 * sum(all(f is None for f in fs) for fs in res) / n
                    print(f'  step 2 edge {int(keep * 100)}% {g} {lname:18} {nm:24} paid ≤6 mo {le6:3.0f}%  never {nev:3.0f}%')
