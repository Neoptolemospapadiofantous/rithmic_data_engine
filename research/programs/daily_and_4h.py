#!/usr/bin/env python3
"""daily_and_4h.py — research/preregistered/2026-11-03_daily_and_4h.md. Read-only.
A: one trade a day from daily-bar rules (09:30 → 15:55, stop 0.5 ATR). B: 4-hour-bar rules (4h hold), prop-legal and all-session venues.
Rule chosen walk-forward each year (best net over the previous 5 years)."""
import math, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261103)
COST, STOPX = 1.36, 0.5
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4]).to_numpy(float)
a = a[np.argsort(a[:, 0], kind='stable')]
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
O, H, L, C = a[:, 1], a[:, 2], a[:, 3], a[:, 4]

def sim(lo_i, hi_i, side, en, stop):
    """walk 1m rows [lo_i, hi_i] (inclusive); stop first; else exit at the last close."""
    if hi_i < lo_i: return None
    seg_l, seg_h = L[lo_i:hi_i + 1], H[lo_i:hi_i + 1]
    hit = np.nonzero(seg_l <= stop)[0] if side > 0 else np.nonzero(seg_h >= stop)[0]
    if len(hit): return side * (stop - en), True
    return side * (C[hi_i] - en), False

def pf(x): x = np.asarray(x); l = -x[x < 0].sum(); return x[x > 0].sum() / l if l > 0 else float('inf')
def mdd(x):
    cc = np.cumsum(np.asarray(x) * 2.0); return float((np.maximum.accumulate(np.concatenate([[0.0], cc]))[1:] - cc).max()) if len(cc) else 0.0

# ---------------- daily RTH bars
rows = collections.defaultdict(list)
rth = (mod >= 570) & (mod < 960)
for i in np.nonzero(rth)[0]: rows[int(day[i])].append(i)
D = []
for dd in sorted(rows):
    ii = np.array(rows[dd])
    if len(ii) < 350: continue
    ex = ii[mod[ii] <= 955]
    D.append(dict(ymd=int((dt.date(1970, 1, 1) + dt.timedelta(days=int(dd))).strftime('%Y%m%d')), i0=ii[0], i_ex=ex[-1],
                  o=O[ii[0]], h=H[ii].max(), l=L[ii].min(), c=C[ii[-1]]))
for k, d in enumerate(D): d['atr'] = np.mean([x['h'] - x['l'] for x in D[k - 14:k]]) if k >= 14 else np.nan
def rsi2(cl):
    ch = np.diff(cl[-3:]); up = ch[ch > 0].sum(); dn = -ch[ch < 0].sum()
    return 100.0 if dn == 0 else 100 - 100 / (1 + up / dn)
DRULES = ['prior-day breakout follow', 'inside day: side of close', 'NR7: side of close', 'two-day momentum', 'two-day reversal',
          'close location follow', 'close location reversal', 'RSI-2 reversal', 'Donchian-20 follow', '50-day trend', 'gap follow', 'gap fade']
def dsig(k):
    p, q = D[k - 1], D[k - 2]; atr = D[k]['atr']; cls = [x['c'] for x in D[k - 60:k]]
    mid = (p['h'] + p['l']) / 2; cl = (p['c'] - p['l']) / max(p['h'] - p['l'], 1e-9); g = D[k]['o'] - p['c']
    s = {}
    s[0] = 1 if p['c'] > q['h'] else -1 if p['c'] < q['l'] else 0
    s[1] = (1 if p['c'] > mid else -1) if (p['h'] < q['h'] and p['l'] > q['l']) else 0
    s[2] = (1 if p['c'] > mid else -1) if (p['h'] - p['l']) <= min(x['h'] - x['l'] for x in D[k - 7:k]) else 0
    s[3] = 1 if (p['c'] > q['c'] > D[k - 3]['c']) else -1 if (p['c'] < q['c'] < D[k - 3]['c']) else 0
    s[4] = -s[3]
    s[5] = 1 if cl >= 0.8 else -1 if cl <= 0.2 else 0
    s[6] = -s[5]
    r = rsi2(np.array(cls)); s[7] = 1 if r < 10 else -1 if r > 90 else 0
    s[8] = 1 if p['c'] > max(x['h'] for x in D[k - 21:k - 1]) else -1 if p['c'] < min(x['l'] for x in D[k - 21:k - 1]) else 0
    m50 = np.mean(cls[-50:]); m50p = np.mean(cls[-55:-5]); s[9] = 1 if (p['c'] > m50 and m50 > m50p) else -1 if (p['c'] < m50 and m50 < m50p) else 0
    s[10] = 1 if g >= 0.1 * atr else -1 if g <= -0.1 * atr else 0
    s[11] = -s[10]
    return s
DT = collections.defaultdict(list)   # rule -> [(ymd, net_real, net_v2, net_opp)]
for k in range(60, len(D)):
    d = D[k]; atr = d['atr']
    if not atr > 0: continue
    sc = 307.0 / atr
    for ri, sd in dsig(k).items():
        if sd == 0: continue
        en = d['o']; stop = en - sd * 0.5 * atr
        g, st = sim(d['i0'], d['i_ex'], sd, en, stop); go, so = sim(d['i0'], d['i_ex'], -sd, en, en + sd * 0.5 * atr)
        cr = COST + (STOPX if st else 0); co = COST + (STOPX if so else 0)
        DT[ri].append((d['ymd'], (g - cr) * sc, g * sc - cr, (go - co) * sc))

# ---------------- 4-hour bars anchored at 18:00 ET
tday = np.where(mod >= 1080, day + 1, day); bucket = ((mod - 1080) % 1440) // 240
key = tday * 10 + bucket
starts = np.nonzero(np.diff(key, prepend=key[0] - 1) != 0)[0]; ends = np.append(starts[1:] - 1, len(key) - 1)
B4 = []
datr = {d['ymd']: d['atr'] for d in D}
for s0, e0 in zip(starts, ends):
    if e0 - s0 < 120: continue        # thin / partial bars (holiday sessions) skipped
    td = int(tday[s0]); ymd = int((dt.date(1970, 1, 1) + dt.timedelta(days=td)).strftime('%Y%m%d'))
    B4.append(dict(ymd=ymd, b=int(bucket[s0]), i0=s0, i1=e0, o=O[s0], h=H[s0:e0 + 1].max(), l=L[s0:e0 + 1].min(), c=C[e0]))
cl4 = np.array([x['c'] for x in B4]); ema = np.empty_like(cl4); al = 2 / 21
for j in range(len(cl4)): ema[j] = cl4[j] if j == 0 else al * cl4[j] + (1 - al) * ema[j - 1]
BRULES = ['4h breakout follow', '4h breakout reversal', 'EMA-20 trend side', 'two-bar momentum', 'two-bar reversal',
          'close location follow', 'close location reversal']
def bsig(j):
    p, q = B4[j], B4[j - 1]; cl = (p['c'] - p['l']) / max(p['h'] - p['l'], 1e-9)
    s = {}
    s[0] = 1 if p['c'] > q['h'] else -1 if p['c'] < q['l'] else 0
    s[1] = -s[0]
    s[2] = 1 if (p['c'] > ema[j] and ema[j] > ema[j - 3]) else -1 if (p['c'] < ema[j] and ema[j] < ema[j - 3]) else 0
    s[3] = 1 if (p['c'] > q['c'] > B4[j - 2]['c']) else -1 if (p['c'] < q['c'] < B4[j - 2]['c']) else 0
    s[4] = -s[3]
    s[5] = 1 if cl >= 0.8 else -1 if cl <= 0.2 else 0
    s[6] = -s[5]
    return s
BT = {'prop': collections.defaultdict(list), 'all': collections.defaultdict(list)}
cnt = {'prop': collections.Counter(), 'all': collections.Counter()}
for j in range(20, len(B4) - 1):
    nb = B4[j + 1]
    if nb['ymd'] not in datr or not datr[nb['ymd']] > 0: continue
    atr4 = np.mean([x['h'] - x['l'] for x in B4[j - 14:j]]); sc = 307.0 / datr[nb['ymd']]
    for ri, sd in bsig(j).items():
        if sd == 0: continue
        en = nb['o']; stop = en - sd * 0.5 * atr4
        for venue in ('prop', 'all'):
            if venue == 'prop':
                if nb['b'] not in (3, 4): continue
                if nb['b'] == 4:      # 10:00 bar: hold to 15:55
                    ii = np.arange(nb['i0'], min(nb['i0'] + 600, len(t)))
                    ii = ii[(tday[ii] == tday[nb['i0']]) & (mod[ii] <= 955) & (mod[ii] >= 600)]
                    if len(ii) == 0: continue
                    i_end = ii[-1]
                else: i_end = nb['i1']
            else: i_end = nb['i1']
            k_ = (venue, nb['ymd'], ri)
            if cnt[venue][k_[1:]] >= 3: continue
            g, st = sim(nb['i0'], i_end, sd, en, stop); go, so = sim(nb['i0'], i_end, -sd, en, en + sd * 0.5 * atr4)
            cr = COST + (STOPX if st else 0); co = COST + (STOPX if so else 0)
            BT[venue][ri].append((nb['ymd'], (g - cr) * sc, g * sc - cr, (go - co) * sc)); cnt[venue][k_[1:]] += 1

def report(title, T, names, min_yr):
    print(f'\n===== {title}')
    print('  each rule, full 2011-24 (real cost): trades/yr, PF, net pts/trade (v2)')
    for ri in sorted(T):
        f = [x for x in T[ri] if 20110101 <= x[0] <= 20241231]
        if f: print(f'    {names[ri]:28} {len(f)/14:6.1f}/yr PF {pf([x[1] for x in f]):4.2f} net {np.mean([x[1] for x in f]):+7.2f} (v2 {np.mean([x[2] for x in f]):+7.2f})')
    wf = []; picks = []
    for Y in range(2016, 2027):
        best = None
        for ri, v in T.items():
            past = [x[1] for x in v if Y - 5 <= x[0] // 10000 <= Y - 1]
            if len(past) >= 50 and (best is None or sum(past) > best[0]): best = (sum(past), ri)
        if best is None or best[0] <= 0: picks.append((Y, 'stand aside')); continue
        picks.append((Y, names[best[1]])); wf += [x for x in T[best[1]] if x[0] // 10000 == Y]
    print('  walk-forward picks:', '; '.join(f'{y} {n}' for y, n in picks))
    if len(wf) < 10: print('  WALK-FORWARD: too few trades → FAIL'); return
    xs = np.array([x[1] for x in wf]); op = np.array([x[3] for x in wf]); m = xs.mean(); tt = m / (xs.std(ddof=1) / math.sqrt(len(xs)))
    per = lambda lo, hi: np.mean([x[1] for x in wf if lo <= x[0] // 10000 <= hi] or [float('nan')])
    ct = 100 * np.mean([np.where(rng.random(len(xs)) < .5, xs, op).mean() < m for _ in range(400)]); nyr = len(xs) / 10.8
    ok = tt >= 3 and pf(xs) >= 1.2 and per(2016, 2020) > 0 and per(2021, 2024) > 0 and per(2025, 2026) > 0 and ct >= 95 and nyr >= min_yr
    print(f'  WALK-FORWARD 2016-26: {len(xs)} trades ({nyr:.0f}/yr) win {100*np.mean(xs > 0):.1f}% net {m:+.2f} t {tt:+.2f} PF {pf(xs):.2f} '
          f'| 16-20 {per(2016,2020):+.2f} 21-24 {per(2021,2024):+.2f} 25-26 {per(2025,2026):+.2f} | random-dir {ct:.0f}% | maxDD 1 MNQ ${mdd(xs):.0f} → {"PASS" if ok else "FAIL"}', flush=True)
report('A. DAILY timeframe, one trade a day 09:30 → 15:55, stop 0.5 ATR', DT, DRULES, 20)
report('B(i). 4-HOUR timeframe, PROP-LEGAL (entries 06:00 / 10:00, out by 15:55)', BT['prop'], BRULES, 50)
report('B(ii). 4-HOUR timeframe, ALL SESSIONS (research only, overnight holds)', BT['all'], BRULES, 50)
