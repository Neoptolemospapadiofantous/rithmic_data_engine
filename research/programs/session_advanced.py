#!/usr/bin/env python3
"""session_advanced.py — research/preregistered/2026-11-06_session_study_advanced.md. Read-only.
S1 time-of-day map (FDR) · S2 session state transitions (mutual information) · S3 overnight high/low vs a random-walk baseline ·
S4 NY open by VIX / weekday · S5 when the 2023+ reversals began (change-point)."""
import bisect, csv, datetime as dt, math, statistics as st, time
import numpy as np
from scipy import stats
ROOT = '/home/theone/Desktop/rithmic_engine'; rng = np.random.default_rng(20261106)
ATR = {int(r[0]): float(r[1]) for r in csv.reader(open(f'{ROOT}/research/programs/inputs_20261019/nq_atr_edge_lab.csv'))}
ERAS = (('2010-18', 20100701, 20181231), ('2019-22', 20190101, 20221231), ('2023-26', 20230101, 20261231))
era_of = lambda d: next((g for g, lo, hi in ERAS if lo <= d <= hi), None)
SES = ('ASIA', 'LONDON', 'NY OPEN', 'MIDDAY', 'CLOSE')
def ses_of(m):
    if m >= 1080 or m < 120: return 'ASIA'
    if m < 570: return 'LONDON'
    if m < 660: return 'NY OPEN'
    if m < 840: return 'MIDDAY'
    if m < 960: return 'CLOSE'
def trade_day(ep, m):
    g = time.gmtime(ep); d = dt.date(g.tm_year, g.tm_mon, g.tm_mday)
    if m >= 1080: d += dt.timedelta(days=1)
    while d.weekday() >= 5: d += dt.timedelta(days=1)
    return d.year * 10000 + d.month * 100 + d.day
SLOTS = [(1080 + 30 * i) % 1440 for i in range(44)]          # 18:00 … 15:30 slot starts
slot_idx = {s: i for i, s in enumerate(SLOTS)}
S, SL, NYB = {}, {}, {}   # session OHLC · per-day slot (open, close) · NY bars (h, l) in order
for line in open(f'{ROOT}/data/edge_lab/cache/NQ.csv'):
    p = line.split(','); ep = int(p[0]); m = (ep % 86400) // 60; s = ses_of(m)
    if s is None: continue
    d = trade_day(ep, m); o, h, l, c = float(p[1]), float(p[2]), float(p[3]), float(p[4])
    x = S.get((d, s))
    if x is None: x = S[(d, s)] = [o, h, l, c]
    else: x[1] = max(x[1], h); x[2] = min(x[2], l); x[3] = c
    sl = slot_idx[m - m % 30]; y = SL.setdefault(d, {}).get(sl)
    if y is None: SL[d][sl] = [o, c]
    else: y[1] = c
    if 570 <= m < 960: NYB.setdefault(d, []).append((h, l))
DAYS = sorted(d for d in {d for d, _ in S} if d in ATR and d >= 20100701 and all((d, s) in S for s in SES))
eff = lambda x: abs(x[3] - x[0]) / (x[1] - x[2]) if x[1] > x[2] else 0.0
state = lambda x: ('UP' if x[3] > x[0] else 'DOWN') if eff(x) >= 0.55 else 'CHOP'

# ── S1 ──
print('S1 TIME-OF-DAY MAP — mean return per half hour in bps of the day\'s ATR (t), BH-FDR q 0.05 per era; * = significant')
def bh(ps, q=0.05):
    o = np.argsort(ps); n = len(ps); ok = np.zeros(n, bool); k = 0
    for r, i in enumerate(o, 1):
        if ps[i] <= q * r / n: k = r
    for r, i in enumerate(o, 1): ok[i] = r <= k
    return ok
res = {}
for g, lo, hi in ERAS:
    ds = [d for d in DAYS if lo <= d <= hi]; ps, mu, tt = [], [], []
    for i in range(44):
        v = [1e4 * (SL[d][i][1] - SL[d][i][0]) / ATR[d] for d in ds if i in SL[d]]
        t = st.mean(v) / (st.stdev(v) / math.sqrt(len(v))); mu.append(st.mean(v)); tt.append(t); ps.append(2 * stats.norm.sf(abs(t)))
    res[g] = (mu, tt, bh(np.array(ps)))
stable = []
print('slot   ' + ''.join(f'{g:>22}' for g, _, _ in ERAS))
for i, s in enumerate(SLOTS):
    cells = [f'{res[g][0][i]:+7.1f} (t{res[g][1][i]:+5.1f}){"*" if res[g][2][i] else " "}' for g, _, _ in ERAS]
    print(f'{s // 60:02d}:{s % 60:02d}  ' + ''.join(f'{c:>22}' for c in cells))
    if all(res[g][2][i] for g, _, _ in ERAS) and len({np.sign(res[g][0][i]) for g, _, _ in ERAS}) == 1: stable.append(f'{s // 60:02d}:{s % 60:02d}')
print(f'STABLE slots (FDR-significant, same sign, all three eras): {stable or "none"}\n')

# ── S2 ──
print('S2 SESSION STATES (UP / DOWN / CHOP) — transition matrices, mutual information vs within-era shuffles (Bonferroni p ≤ 0.01)')
CODE = {'UP': 0, 'DOWN': 1, 'CHOP': 2}
def mi(a, b):   # a, b: int arrays 0..2
    j = np.bincount(a * 3 + b, minlength=9).reshape(3, 3) / len(a); pa = j.sum(1, keepdims=True); pb = j.sum(0, keepdims=True)
    nz = j > 0; return float((j[nz] * np.log2(j[nz] / (pa @ pb)[nz])).sum())
PAIRS = [('ASIA', 'LONDON', 0), ('LONDON', 'NY OPEN', 0), ('NY OPEN', 'MIDDAY', 0), ('MIDDAY', 'CLOSE', 0), ('CLOSE', 'ASIA', 1)]
stable2 = []
for a_, b_, nxt in PAIRS:
    ok_all = True; line = f'  {a_:7} → {"next " if nxt else ""}{b_:7}'
    for g, lo, hi in ERAS:
        ds = [d for d in DAYS if lo <= d <= hi]
        if nxt: pr = [(ds[i], ds[i + 1]) for i in range(len(ds) - 1)]
        else: pr = [(d, d) for d in ds]
        A = [state(S[(x, a_)]) for x, _ in pr]; B = [state(S[(y, b_)]) for _, y in pr]
        Ai = np.array([CODE[x] for x in A]); Bi = np.array([CODE[x] for x in B])
        m0 = mi(Ai, Bi); null = [mi(Ai, rng.permutation(Bi)) for _ in range(1000)]; p = float(np.mean([v >= m0 for v in null]))
        cont = [sum(1 for x, y in zip(A, B) if x == s1 and y == s2) for s1 in ('UP', 'DOWN', 'CHOP') for s2 in ('UP', 'DOWN', 'CHOP')]
        upup = sum(1 for x, y in zip(A, B) if x == 'UP' and y == 'UP') / max(1, A.count('UP'))
        dndn = sum(1 for x, y in zip(A, B) if x == 'DOWN' and y == 'DOWN') / max(1, A.count('DOWN'))
        upb = B.count('UP') / len(B); dnb = B.count('DOWN') / len(B)
        line += f' | {g}: MI {m0 * 1000:4.1f} mbit p {p:.3f}  P(UP|UP) {upup:.2f} vs {upb:.2f}  P(DN|DN) {dndn:.2f} vs {dnb:.2f}'
        ok_all &= p <= 0.01
    print(line)
    if ok_all: stable2.append(f'{a_}→{b_}')
print(f'STABLE transitions: {stable2 or "none"}\n')

# ── S3 ──
print('S3 OVERNIGHT LEVELS — NY session (09:30-15:59) vs the overnight (18:00-09:29) high / low; observed − random-walk baseline')
gaps = {}
for d in DAYS:
    on_h = max(S[(d, 'ASIA')][1], S[(d, 'LONDON')][1]); on_l = min(S[(d, 'ASIA')][2], S[(d, 'LONDON')][2]); o = S[(d, 'NY OPEN')][0]
    gaps[d] = (on_h, on_l, o, abs(o - (on_h + on_l) / 2) / ATR[d])
cut = np.percentile([gaps[d][3] for d in DAYS if d <= 20181231], [100 / 3, 200 / 3])
def ny_hl(d):
    b = NYB[d]; return max(h for h, _ in b), min(l for _, l in b)
for g, lo, hi in ERAS:
    ds = [d for d in DAYS if lo <= d <= hi and d in NYB]
    for pos in ('above ON', 'inside ON', 'below ON'):
        sub = []
        for d in ds:
            on_h, on_l, o, _ = gaps[d]; ps_ = 'above ON' if o > on_h else 'below ON' if o < on_l else 'inside ON'
            if ps_ == pos: sub.append(d)
        if len(sub) < 20: continue
        hi_, lo_, both, hf, bh_ = 0, 0, 0, 0, []
        for d in sub:
            on_h, on_l, o, _ = gaps[d]; H, L = ny_hl(d)
            a, b = H > on_h, L < on_l; hi_ += a; lo_ += b; both += a and b
            if a and b:   # which first
                for h, l in NYB[d]:
                    if h > on_h: hf += 1; break
                    if l < on_l: break
            R = H - L; u = rng.random(200); Hs = o + u * R; Ls = Hs - R   # random placement of the day's NY range around its open
            bh_.append(((Hs > on_h).mean(), (Ls < on_l).mean()))
        n = len(sub); bH = st.mean(x for x, _ in bh_); bL = st.mean(y for _, y in bh_)
        print(f'  {g} open {pos:9} n {n:4d}: takes ON high {100 * hi_ / n:3.0f}% (base {100 * bH:3.0f}%)  ON low {100 * lo_ / n:3.0f}% '
              f'(base {100 * bL:3.0f}%)  both {100 * both / n:3.0f}%  high first when both {100 * hf / max(1, both):3.0f}%')
print()

# ── S4 ──
print('S4 NY OPEN by prior-VIX bucket and weekday — range ÷ ATR, efficiency, trend share; Kruskal-Wallis on range ÷ ATR')
vix = {}
for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    try: m_, d_, y_ = r[0].split('/'); vix[int(y_) * 10000 + int(m_) * 100 + int(d_)] = float(r[4])
    except (ValueError, IndexError): pass
vd = sorted(vix)
def prior_vix(d):
    i = bisect.bisect_left(vd, d) - 1; return vix[vd[i]] if i >= 0 else None
BK = (('<15', 0, 15), ('15-20', 15, 20), ('20-30', 20, 30), ('≥30', 30, 999))
stable4 = []
for nm, keyf, groups in (('VIX', lambda d: next((b for b, lo, hi in BK if (prior_vix(d) or -1) >= lo and (prior_vix(d) or -1) < hi), None), [b for b, _, _ in BK]),
                        ('weekday', lambda d: dt.date(d // 10000, d // 100 % 100, d % 100).strftime('%a'), ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'])):
    ok = True; order = []
    for g, lo, hi in ERAS:
        cells, samples = [], []
        for b in groups:
            ds = [d for d in DAYS if lo <= d <= hi and keyf(d) == b]
            if len(ds) < 15: cells.append(f'{b}: n {len(ds)}'); continue
            xs = [S[(d, 'NY OPEN')] for d in ds]; rr = [(x[1] - x[2]) / ATR[d] for d, x in zip(ds, xs)]
            samples.append(rr); cells.append(f'{b}: {st.mean(rr):.2f}×ATR eff {st.mean(eff(x) for x in xs):.2f} trend {100 * st.mean(eff(x) >= 0.55 for x in xs):2.0f}% (n {len(ds)})')
        p = stats.kruskal(*samples).pvalue if len(samples) > 1 else 1.0; ok &= p <= 0.01
        print(f'  {nm} {g}: KW p {p:.4f}\n      ' + '\n      '.join(cells))
    if ok: stable4.append(nm)
print(f'STABLE regime effects on the NY open range: {stable4 or "none"}  (range ÷ ATR mixes in the day\'s own size — read with care)\n')

# ── S5 ──
print('S5 WHEN DID IT CHANGE — change-point in (condition − rest) R per trade; rolling 250 trades at year ends')
A_, R_ = f'{ROOT}/data/readiness/all/reports', f'{ROOT}/data/readiness/reports'
casc = [(int(r['date']), int(float(r['dir'])), float(r['net_pts']) / float(r['stop_pts']))
        for r in csv.DictReader(open(f'{R_}/so_cascade__full.wf_trades.csv')) if float(r['stop_pts']) > 0]
flg = []
for a in csv.reader(open(f'{ROOT}/research/programs/out/flag_tf_series/tf_12345.csv')):
    d = int(a[0]); s_ = abs(float(a[4]) - float(a[5]))
    if d in ATR and s_ > 0:
        flg.append((d, 1 if a[2] == 'LONG' else -1, float(a[9]) / s_ - (1.36 + (0.5 if a[11] == 'stop' else 0.0)) / (s_ * 307.0 / ATR[d])))
def lon_agree(d, di):
    x = S.get((d, 'LONDON')); return x is not None and eff(x) >= 0.55 and (1 if x[3] > x[0] else -1) == di
# wide 09:30-09:44 range vs the previous 20 sessions (top 2010-18 tercile), as in flag_day_drivers.py
orr = {}
for d in DAYS:
    b = NYB.get(d)
    if b and len(b) >= 15: orr[d] = max(h for h, _ in b[:15]) - min(l for _, l in b[:15])
od = sorted(orr); vola = {}
for i, d in enumerate(od):
    if i >= 20 and st.mean(orr[x] for x in od[i - 20:i]) > 0: vola[d] = orr[d] / st.mean(orr[x] for x in od[i - 20:i])
vcut = np.percentile([vola[d] for d in vola if d <= 20181231], 200 / 3)
EFF = {'CASCADE × London agrees': [(d, lon_agree(d, di), r) for d, di, r in casc if (d, 'LONDON') in S],
       'FLAGS × London agrees': [(d, lon_agree(d, di), r) for d, di, r in flg if (d, 'LONDON') in S],
       'FLAGS × wide opening': [(d, vola[d] >= vcut, r) for d, di, r in flg if d in vola]}
def cp_stat(seq):
    n = len(seq); lo_, hi_ = int(0.2 * n), int(0.8 * n); best, bk = 0.0, None
    c = np.array([x[1] for x in seq]); r = np.array([x[2] for x in seq])
    cs_c = np.cumsum(c * r); cs_n = np.cumsum(c); cs_r = np.cumsum(r); idx = np.arange(1, n + 1)
    for k in range(lo_, hi_, 5):
        a1, n1 = cs_c[k - 1], cs_n[k - 1]; b1 = cs_r[k - 1] - a1; m1 = k - n1
        a2, n2 = cs_c[-1] - a1, cs_n[-1] - n1; b2 = (cs_r[-1] - cs_r[k - 1]) - a2; m2 = (n - k) - n2
        if min(n1, m1, n2, m2) < 15: continue
        dlt = abs((a1 / n1 - b1 / m1) - (a2 / n2 - b2 / m2))
        if dlt > best: best, bk = dlt, k
    return best, bk
for nm, seq in EFF.items():
    seq = sorted(seq); best, k = cp_stat(seq)
    null = []
    for _ in range(1000):
        perm = rng.permutation(len(seq)); null.append(cp_stat([(seq[i][0], seq[j][1], seq[j][2]) for i, j in enumerate(perm)])[0])
    p = float(np.mean([v >= best for v in null]))
    def dmean(part):
        a = [r for _, c, r in part if c]; b = [r for _, c, r in part if not c]; return st.mean(a) - st.mean(b) if a and b else float('nan')
    roll = []
    for y in range(2012, 2027):
        part = [x for x in seq if x[0] <= y * 10000 + 1231][-250:]
        if len(part) >= 100: roll.append(f'{y}:{dmean(part):+.2f}')
    print(f'  {nm}: change-point at {seq[k][0] if k else "–"} (diff {dmean(seq[:k]):+.3f} before → {dmean(seq[k:]):+.3f} after, p {p:.3f})')
    print(f'      rolling last-250-trade diff at year end: {" ".join(roll)}')
print('  NY OPEN itself, rolling 250 sessions at year end (efficiency / trend share / range ÷ ATR):')
row = []
for y in range(2011, 2027):
    ds = [d for d in DAYS if d <= y * 10000 + 1231][-250:]; xs = [S[(d, 'NY OPEN')] for d in ds]
    row.append(f'{y}: {st.mean(eff(x) for x in xs):.2f}/{100 * st.mean(eff(x) >= 0.55 for x in xs):.0f}%/{st.mean((x[1] - x[2]) / ATR[d] for d, x in zip(ds, xs)):.2f}')
print('      ' + '  '.join(row))
