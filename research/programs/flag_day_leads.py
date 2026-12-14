#!/usr/bin/env python3
"""flag_day_leads.py — research/preregistered/2026-12-10_flag_day_leads.md. Read-only research. → out/flag_day_leads.txt
Seven kept-vs-rest reads on the live 1-minute flag rule's list. Every period was seen before the registration: a pass is a candidate."""
import bisect, csv, datetime as dt, os, statistics
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{ROOT}/research/programs/out/flag_day_leads.txt'
L = []
def say(s=''): L.append(s); print(s, flush=True)
def ymd(days): t = dt.date(1970, 1, 1) + dt.timedelta(days=int(days)); return t.year * 10000 + t.month * 100 + t.day

# ── sessions from the 1-minute cache: 09:30 open, 15:59 close, range, the 09:30–10:59 closes
sess = {}                                  # epoch day → [n, first tod, open, hi, lo, close]
am = {}                                    # epoch day → {minute of day: close}
with open(f'{LIVE}/cache/NQ.csv') as f:
    for ln in f:
        p = ln.split(',')
        try: ep = int(p[0])
        except ValueError: continue
        tod = ep % 86400
        if tod < 34200 or tod >= 57600: continue
        d = ep // 86400; o, h, l, c = float(p[1]), float(p[2]), float(p[3]), float(p[4])
        s = sess.get(d)
        if s is None: sess[d] = [1, tod, o, h, l, c]
        else: s[0] += 1; s[3] = max(s[3], h); s[4] = min(s[4], l); s[5] = c
        if tod < 39600: am.setdefault(d, {})[tod // 60] = c
days = []                                  # ok sessions in order: (ymd, epoch day, open, close, range)
for d in sorted(sess):
    n, t0, o, h, l, c = sess[d]
    if n >= 350 and t0 == 34200: days.append((ymd(d), d, o, c, h - l))
F = {}                                     # ymd → features known at the open
rng_, closes = [], []
for i, (y, d, o, c, r) in enumerate(days):
    if i > 0 and d - days[i - 1][1] > 7: rng_.clear()
    f = {'eday': d}
    if len(rng_) >= 14 and i > 0:
        atr = sum(rng_[-14:]) / 14; pc = days[i - 1][3]; f['atr'] = atr; f['gap'] = o - pc
        if i > 1: f['prev'] = pc - days[i - 2][3]
        if len(closes) >= 51: f['below50'] = pc < sum(closes[-51:-1]) / 50      # the 50 closes before yesterday's
        F[y] = f
    rng_.append(r); closes.append(c)

def fred(name):
    ds, vs = [], []
    for r in csv.reader(open(f'{ROOT}/data/regime/fred_20261126/{name}.csv')):
        try: v = float(r[1])
        except (ValueError, IndexError): continue
        ds.append(int(r[0].replace('-', ''))); vs.append(v)
    return ds, vs
def chg20(s, day):
    ds, vs = s; i = bisect.bisect_left(ds, day) - 1
    if i - 20 < 0 or day > ds[-1] + 10: return None          # no observation in the 10 days before the session → unknown
    return vs[i] - vs[i - 20]
BAA, Y2 = fred('BAA10Y'), fred('DGS2')
M10 = {}
for r in csv.DictReader(open(f'{LIVE}/reports/hold_m1_1000.wf_trades.csv')): M10[int(r['date'])] = int(r['dir'])
m10_last = max(M10)
def skipset(p): return {int(x[:10].replace('-', '')) for x in open(f'{ROOT}/{p}') if x[:1].isdigit()}
FOMC, OPEX = skipset('config/skip_days/fomc.txt'), skipset('config/skip_days/opex_week.txt')
hist = []; LIM = {}
for (y, d, o, c, r) in days:
    f = F.get(y)
    if f is None: continue
    if len(hist) >= 250: LIM[y] = statistics.median(hist[-250:]) * f['atr']
    hist.append(abs(f['gap']) / f['atr'])

# ── the flags the live rule can take
T = []
for ln in open(f'{LIVE}/flags_abkcfg_trades.csv'):
    c = ln.strip().split(',')
    if len(c) < 12 or not c[0].isdigit(): continue
    y = int(c[0]); m = int(c[3][:2]) * 60 + int(c[3][3:]); e, s = float(c[4]), float(c[5]); sd = abs(e - s)
    if y < 20110701 or m >= 660 or sd > 40 or sd <= 0 or y not in F: continue
    f = F[y]; sg = 1 if c[2] == 'LONG' else -1
    cl = [am[f['eday']][k] for k in range(max(570, m - 30), m) if k in am.get(f['eday'], {})]
    er = None
    if len(cl) >= 10:
        path = sum(abs(cl[i] - cl[i - 1]) for i in range(1, len(cl))); er = sg * (cl[-1] - cl[0]) / path if path > 0 else 0.0
    b, y2 = chg20(BAA, y), chg20(Y2, y)
    T.append(dict(d=y, m=m, R=(float(c[9]) - 0.25) / sd, sg=sg,
                  G1=None if 'prev' not in f or f['prev'] == 0 or f['gap'] == 0 else (f['gap'] > 0) == (f['prev'] > 0),
                  G2=0.15 <= abs(f['gap']) / f['atr'] < 0.40,
                  G3=None if b is None else b > 0, G4=None if y2 is None else y2 < 0,
                  G5=None if er is None else er >= 0.30,
                  G6=None if m < 600 or y > m10_last else M10.get(y) == sg,
                  G7=f.get('below50'),
                  live=y in LIM and abs(f['gap']) < LIM[y] and y not in FOMC and y not in OPEX))
NAMES = {'G1': 'gap in yesterday\'s direction', 'G2': 'gap 0.15-0.40 ATR', 'G3': 'credit spread wider, 20 obs', 'G4': '2-year yield lower, 20 obs',
         'G5': 'last 30 min straight >= 0.30', 'G6': '10:00 signal, flag\'s side (entries >= 10:00)', 'G7': 'below the 50-session average'}
rng = np.random.default_rng(20261210)
def pdrop(R, k, draws=20000):
    n = int(k.sum()); N = len(R)
    if n == 0 or n == N: return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); hits = 0
    for _ in range(draws):
        s_ = R[rng.choice(N, n, replace=False)].sum()
        if abs(s_ / n - (tot - s_) / (N - n)) >= obs: hits += 1
    return hits / draws
def table(rows, title, judge):
    say(f'=== {title}: {len(rows)} flags'); ncand = 0
    say('read                                          | P1 kept n   R    rest n   R     p (x60)    | P2 kept n   R    rest n   R     p     | L2 kept n   R   rest R | kept share | verdict')
    for g, nm in NAMES.items():
        X = [r for r in rows if r[g] is not None]
        if not X: say(f'{g} {nm:42s} | no data'); continue
        d = np.array([r['d'] for r in X]); R = np.array([r['R'] for r in X]); k = np.array([bool(r[g]) for r in X])
        P1 = d <= 20191231; P2 = d >= 20200101; L2 = d >= 20241106
        def cell(P): return int((k & P).sum()), (R[k & P].mean() if (k & P).any() else float('nan')), int((~k & P).sum()), (R[~k & P].mean() if (~k & P).any() else float('nan'))
        a, b, c = cell(P1), cell(P2), cell(L2)
        p1 = pdrop(R[P1], k[P1]) if judge else float('nan'); p2 = pdrop(R[P2], k[P2]) if judge else float('nan')
        ok = (min(a[0], a[2], b[0], b[2]) >= 30 and a[1] > a[3] and b[1] > b[3] and c[0] > 0 and c[2] > 0 and c[1] > c[3]
              and min(1.0, p1 * 60) <= 0.05 and p2 <= 0.10) if judge else False
        ncand += ok
        say(f'{g} {nm:42s} | {a[0]:5d} {a[1]:+.3f} {a[2]:5d} {a[3]:+.3f}  {p1:.4f} ({min(1.0, p1 * 60):.2f}) | {b[0]:5d} {b[1]:+.3f} {b[2]:5d} {b[3]:+.3f}  {p2:.4f} | {c[0]:4d} {c[1]:+.3f} {c[3]:+.3f} | {100 * k.mean():4.0f} %    | '
            + (('CANDIDATE' if ok else 'FAIL') if judge else 'not judged'))
    return ncand
say(__doc__.strip().splitlines()[0])
say(f'flags the live rule can take (entry before 11:00, stop <= 40 pts, from 2011-07): {len(T)} · last {max(r["d"] for r in T)} · macro series end {BAA[0][-1]} · 10:00 list ends {m10_last}')
allR = np.array([r['R'] for r in T]); dd = np.array([r['d'] for r in T])
say(f'all: P1 {allR[dd <= 20191231].mean():+.3f} R (n {(dd <= 20191231).sum()}) · P2 {allR[dd >= 20200101].mean():+.3f} R (n {(dd >= 20200101).sum()}) · L2 {allR[dd >= 20241106].mean():+.3f} R (n {(dd >= 20241106).sum()})')
say()
nc = table(T, 'ALL FLAGS THE LIVE RULE CAN TAKE (judged)', True)
say()
table([r for r in T if r['live']], 'ONLY THE FLAGS THE LIVE DAY FILTER KEEPS (printed, not judged)', False)
say()
say('Every period was seen on 2026-12-10 before this registration. A candidate earns a dry arm and the account-level test; no rule changes.')
say(f'VERDICT: {"PASS" if nc else "FAIL"} — {nc} of {len(NAMES)} reads are candidates (bar: >= 30 kept and rest in P1 and P2, kept > rest in P1, P2 and L2, P1 p x 60 <= 0.05, P2 p <= 0.10)')
open(OUT, 'w').write('\n'.join(L) + '\n')
