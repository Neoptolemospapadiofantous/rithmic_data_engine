#!/usr/bin/env python3
"""Independent audit (2026-10-31): fresh implementation of three NQ rules from rule text only.
gap_or_retest, weak day + VIX long, pd_gap_1000. Writes trade lists to the scratch dir given as argv[1]
and a summary to stdout. Data: data/edge_lab/cache/NQ.csv (ET wall clock as UTC epoch)."""
import sys, os, csv, datetime as dt
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
# MODE 'own' = the rule text as given; 'pipe' = re-run with the definitions found in src/research/bars.hpp afterwards
# (ok days = >=350 RTH bars starting 09:30 only, ATR/pc chain over ok days, rollwin = roll Thursday -3..+6 calendar
# days, readiness weak = pibs <= 0.5 && vix >= 20) to show the remaining differences are definitions only.
MODE = sys.argv[2] if len(sys.argv) > 2 else 'own'
COST = 1.0
START, END = dt.date(2011, 1, 1), dt.date(2026, 10, 16)

a = np.loadtxt(os.path.join(ROOT, 'data/edge_lab/cache/NQ.csv'), delimiter=',', usecols=(0, 1, 2, 3, 4))
ep = a[:, 0].astype(np.int64)
mod = (ep % 86400) // 60
day = ep // 86400
rth = (mod >= 570) & (mod < 960)
ep, mod, day, O, H, L, C = ep[rth], mod[rth], day[rth], a[rth, 1], a[rth, 2], a[rth, 3], a[rth, 4]
# per-day slices
ud, idx = np.unique(day, return_index=True)
idx = list(idx) + [len(day)]
S = []  # sessions
for k, d in enumerate(ud):
    s, e = idx[k], idx[k + 1]
    S.append(dict(d=dt.date(1970, 1, 1) + dt.timedelta(days=int(d)), m=mod[s:e], o=O[s:e], h=H[s:e], l=L[s:e], c=C[s:e]))
if MODE == 'pipe':
    S = [s for s in S if len(s['m']) >= 350 and s['m'][0] == 570]
n = len(S)
rng = np.array([s['h'].max() - s['l'].min() for s in S])
dclose = np.array([s['c'][-1] for s in S]); dopen = np.array([s['o'][0] for s in S])
dhi = np.array([s['h'].max() for s in S]); dlo = np.array([s['l'].min() for s in S])

# VIX
vix = {}
with open(os.path.join(ROOT, 'data/regime/VIX_History.csv')) as f:
    for r in csv.DictReader(f):
        m_, d_, y_ = r['DATE'].split('/'); vix[dt.date(int(y_), int(m_), int(d_))] = float(r['CLOSE'])
vdates = np.array(sorted(vix)); vvals = np.array([vix[d] for d in vdates])

def prior_vix(d):
    i = np.searchsorted(vdates, d) - 1
    return vvals[i] if i >= 0 else np.nan

# roll dates: third Friday of Mar/Jun/Sep/Dec
rolls = []
for y in range(2010, 2027):
    for mo in (3, 6, 9, 12):
        x = dt.date(y, mo, 15)
        x += dt.timedelta(days=(4 - x.weekday()) % 7)
        rolls.append(x)
skip = np.zeros(n, bool)
dates = [s['d'] for s in S]
if MODE == 'pipe':
    for k_, d_ in enumerate(dates):
        for R in rolls:
            th = R - dt.timedelta(days=8)
            if th - dt.timedelta(days=3) <= d_ <= th + dt.timedelta(days=6): skip[k_] = True
for R in (rolls if MODE == 'own' else []):
    # first session index with date >= R (session crossing the roll from prior session), plus following 6
    j = np.searchsorted(np.array(dates), R)
    if 0 < j < n:
        skip[j:j + 7] = True

# Wilder RSI2 on RTH closes
def rsi2_series(c):
    out = np.full(len(c), np.nan); ag = al = None
    for i in range(1, len(c)):
        ch = c[i] - c[i - 1]; g, l_ = max(ch, 0), max(-ch, 0)
        if i < 2: ag, al = g, l_; continue
        if i == 2: ag, al = (ag + g) / 2, (al + l_) / 2
        else: ag, al = (ag * 1 + g) / 2, (al * 1 + l_) / 2
        out[i] = 100 if al == 0 else 100 - 100 / (1 + ag / al)
    return out
rsi2 = rsi2_series(dclose)

def bar_at(s, minute):
    w = np.where(s['m'] == minute)[0]
    return int(w[0]) if len(w) else None

def simulate(s, ei, side, stop, tgt):
    """enter at open of bar index ei; returns exit idx, exit price, reason."""
    for i in range(ei, len(s['m'])):
        if s['m'][i] >= 955:
            return i, s['o'][i], 'eod'
        o, h, l = s['o'][i], s['h'][i], s['l'][i]
        if side > 0:
            if o <= stop: return i, o, 'stop_open'
            if l <= stop: return i, stop, 'stop'
            if o >= tgt: return i, o, 'tgt_open'
            if h >= tgt: return i, tgt, 'tgt'
        else:
            if o >= stop: return i, o, 'stop_open'
            if h >= stop: return i, stop, 'stop'
            if o <= tgt: return i, o, 'tgt_open'
            if l <= tgt: return i, tgt, 'tgt'
    i = len(s['m']) - 1
    return i, s['c'][i], 'lastclose'

T = {'gap_or_k25': [], 'gap_or_k35': [], 'weak': [], 'pd_gap': []}
stats = dict(sessions=0, skip_roll=0, no0930=0, no1555=0)
for k in range(14, n):
    s = S[k]
    if not (START <= s['d'] <= END): continue
    stats['sessions'] += 1
    if skip[k]: stats['skip_roll'] += 1; continue
    i930 = bar_at(s, 570)
    if i930 is None: stats['no0930'] += 1; continue
    if bar_at(s, 955) is None: stats['no1555'] += 1
    # data hole > 7 calendar days (2015-09, 2026-03..09): no prior close across it and 14 fresh sessions for ATR
    if any((S[j]['d'] - S[j-1]['d']).days > 7 for j in range(k - 13, k + 1)): stats['hole'] = stats.get('hole', 0) + 1; continue
    atr = rng[k - 14:k].mean(); pc = dclose[k - 1]
    o930 = s['o'][i930]; gap = (o930 - pc) / atr
    rec = lambda name, side, ei, xi, xp, why, entry: T[name].append(dict(
        date=s['d'].strftime('%Y%m%d'), side=side, entry_min=int(s['m'][ei]), entry=entry,
        exit_min=int(s['m'][xi]), exit=xp, gross=side * (xp - entry), net=side * (xp - entry) - COST, why=why, atr=atr))
    # 1 gap OR retest
    if abs(gap) >= 0.1:
        orm = (s['m'] >= 570) & (s['m'] < 585)
        if orm.any():
            orh, orl = s['h'][orm].max(), s['l'][orm].min()
            for bnd in range(590, 841, 5):  # 09:50 .. 14:00 boundaries
                w = (s['m'] >= bnd - 5) & (s['m'] < bnd)
                if not w.any(): continue
                bh, bl = s['h'][w].max(), s['l'][w].min(); bc = s['c'][np.where(w)[0][-1]]
                side = 0
                if gap > 0 and bl <= orh and bc > orh: side = 1
                if gap < 0 and bh >= orl and bc < orl: side = -1
                if side:
                    ei = next((i for i in range(len(s['m'])) if s['m'][i] >= bnd), None)
                    if ei is None or s['m'][ei] >= 955: break
                    e = s['o'][ei]
                    for kk, name in ((0.25, 'gap_or_k25'), (0.35, 'gap_or_k35')):
                        sp = kk * atr
                        xi, xp, why = simulate(s, ei, side, e - side * sp, e + side * 2 * sp)
                        rec(name, side, ei, xi, xp, why, e)
                    break
    # 2 weak + VIX
    p = k - 1
    ibs = (dclose[p] - dlo[p]) / (dhi[p] - dlo[p]) if dhi[p] > dlo[p] else 0.5
    weak = ibs < 0.3 or (rsi2[p] < 20) or (dclose[p] < dclose[p - 1] < dclose[p - 2]) or (dclose[p] - dopen[p] < -atr)
    if MODE == 'pipe': weak = ibs <= 0.5
    if weak and prior_vix(s['d']) >= 20:
        xi = next((i for i in range(len(s['m'])) if s['m'][i] >= 955), len(s['m']) - 1)
        xp = s['o'][xi] if s['m'][xi] >= 955 else s['c'][xi]
        rec('weak', 1, i930, xi, xp, 'eod', o930)
    # 3 path x gap at 10:00
    i959, i1000 = bar_at(s, 599), bar_at(s, 600)
    if i959 is not None and i1000 is not None and abs(gap) >= 0.1:
        w = (s['m'] >= 570) & (s['m'] < 600)
        hh, ll = s['h'][w].max(), s['l'][w].min()
        mv = (s['o'][i1000] if MODE == 'pipe' else s['c'][i959]) - o930  # pipeline: px = open of the 10:00 bar
        if hh > ll and abs(mv) / (hh - ll) >= 0.55 and np.sign(mv) == np.sign(gap):
            side = int(np.sign(gap)); e = s['o'][i1000]; sp = 0.25 * atr
            xi, xp, why = simulate(s, i1000, side, e - side * sp, e + side * 2 * sp)
            rec('pd_gap', side, i1000, xi, xp, why, e)

print('sessions', stats)
PER = [('2011-18', '2011', '2018'), ('2019-22', '2019', '2022'), ('2023-24', '2023', '2024'), ('2025-26', '2025', '2026'), ('ALL', '2011', '2026')]
def summ(df):
    if not len(df): return 'n=0'
    w = df.net > 0; pf = df.net[w].sum() / -df.net[~w].sum() if (~w).any() else np.inf
    return f'n={len(df):4d} win={w.mean()*100:5.1f}% PF={pf:5.2f} pts/tr={df.net.mean():6.2f}'
for name, tr in T.items():
    df = pd.DataFrame(tr); df.to_csv(os.path.join(OUT, f'{name}.csv'), index=False)
    print(f'== {name}')
    for lab, y0, y1 in PER:
        sub = df[(df.date.str[:4] >= y0) & (df.date.str[:4] <= y1)] if len(df) else df
        print(f'  {lab:8s} {summ(sub)}')
