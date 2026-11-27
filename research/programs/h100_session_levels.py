#!/usr/bin/env python3
"""h100_session_levels.py — 2026-11-03, research/preregistered/2026-11-03_h100_session_levels.md (lane 2, hypotheses 21-40).
Read-only. Descriptive items D33 D34 D36 D39 D32 and the prior-day-VWAP test D40.
NQ 1m cache (data/edge_lab/cache/NQ.csv), epochs are ET wall clock. RTH = 09:30-15:59 bars."""
import collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261103)
COST = 1.5
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(dtype=float)
t = a[:, 0].astype(np.int64); mod = (t % 86400) // 60
tday = (t + 6 * 3600) // 86400                    # trading day: 18:00 ET starts the next day
cal = t // 86400
rth = (mod >= 570) & (mod < 960)
on = ~rth & ((mod < 570) | (mod >= 1080))         # 18:00 -> 09:29
idx_r = collections.defaultdict(list); idx_on = collections.defaultdict(list)
for i in np.nonzero(rth)[0]: idx_r[int(cal[i])].append(i)
for i in np.nonzero(on)[0]: idx_on[int(tday[i])].append(i)
D = lambda d: dt.date(1970, 1, 1) + dt.timedelta(days=int(d))
ymd = lambda d: int(D(d).strftime('%Y%m%d'))

def roll_thursdays():
    out = []
    for y in range(2010, 2027):
        for m in (3, 6, 9, 12):
            f = dt.date(y, m, 15); f += dt.timedelta(days=(4 - f.weekday()) % 7)   # third Friday
            out.append(f - dt.timedelta(days=8))
    return out
ROLLS = roll_thursdays()
def in_roll(d):
    x = D(d); return any(-5 <= (x - r).days <= 9 for r in ROLLS)

days = []; ranges = []
for d in sorted(idx_r):
    ii = np.array(idx_r[d]); ii = ii[np.argsort(mod[ii])]
    if len(ii) < 300 or mod[ii[0]] != 570: ranges.append(None); continue
    o, h, l, c, v = (a[ii, k] for k in range(1, 6)); ms = mod[ii]
    oi = np.array(idx_on.get(d, []), dtype=int)
    days.append(dict(d=d, y=ymd(d), o=o, h=h, l=l, c=c, v=v, ms=ms, rng=h.max() - l.min(),
                     onh=a[oi, 2].max() if len(oi) > 60 else np.nan, onl=a[oi, 3].min() if len(oi) > 60 else np.nan,
                     vw=np.sum((h + l + c) / 3 * v) / max(v.sum(), 1), roll=in_roll(d)))
for k, x in enumerate(days):
    x['atr'] = np.mean([y['rng'] for y in days[k - 14:k]]) if k >= 14 else np.nan
    x['adr'] = np.mean([y['rng'] for y in days[k - 20:k]]) if k >= 20 else np.nan
    x['prev'] = days[k - 1] if k else None
days = [x for x in days if x['prev'] is not None and not np.isnan(x['adr'])]
print(f'{len(days)} RTH sessions {days[0]["y"]}..{days[-1]["y"]}')
ERAS = [('2010-18', 0, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 99999999)]
era = lambda y: next(n for n, a_, b in ERAS if a_ <= y <= b)

# ── D33 / D34 gap fill by % bucket and timing ─────────────────────────────────────────────────
print('\n== D33/D34 gap fill (RTH trades back to the prior RTH close), roll-window days excluded')
B = [(0, .25), (.25, .5), (.5, 1), (1, 99)]
tab = collections.defaultdict(lambda: [0, 0, 0, 0, 0])   # n, by10:30, by12:00, by close, (unused)
for x in days:
    if x['roll']: continue
    pc = x['prev']['c'][-1]; g = (x['o'][0] - pc) / pc * 100
    if g == 0: continue
    hit = np.nonzero(x['l'] <= pc)[0] if g > 0 else np.nonzero(x['h'] >= pc)[0]
    fm = x['ms'][hit[0]] if len(hit) else 9999
    b = next(k for k, (lo, hi) in enumerate(B) if lo <= abs(g) < hi)
    for key in ((era(x['y']), 'up' if g > 0 else 'dn', b), ('all', 'up' if g > 0 else 'dn', b)):
        r = tab[key]; r[0] += 1; r[1] += fm < 630; r[2] += fm < 720; r[3] += fm < 960
print(f'{"era":8}{"side":5}{"|gap| %":>10}{"n":>6}{"fill%":>7}{"<10:30":>8}{"<12:00":>8}  (share of ALL gaps in the bucket)')
for e in ['all'] + [n for n, *_ in ERAS]:
    for s in ('up', 'dn'):
        for b, (lo, hi) in enumerate(B):
            n, f1, f2, f3, _ = tab[(e, s, b)]
            if n: print(f'{e:8}{s:5}{f"{lo}-{hi if hi < 99 else "+"}":>10}{n:6}{100*f3/n:7.1f}{100*f1/n:8.1f}{100*f2/n:8.1f}')

# ── D36 overnight range / ADR20 vs RTH range / ADR20 ──────────────────────────────────────────
print('\n== D36 overnight range (18:00-09:29) / ADR20 vs RTH range / ADR20')
def spear(u, w): return np.corrcoef(pd.Series(u).rank(), pd.Series(w).rank())[0, 1]
for e in ['all'] + [n for n, *_ in ERAS]:
    S = [x for x in days if not np.isnan(x['onh']) and (e == 'all' or era(x['y']) == e)]
    r_on = np.array([(x['onh'] - x['onl']) / x['adr'] for x in S]); r_rth = np.array([x['rng'] / x['adr'] for x in S])
    q = pd.qcut(r_on, 5, labels=False)
    qs = ' '.join(f'Q{k+1} {r_on[q==k].mean():.2f}->{r_rth[q==k].mean():.2f}' for k in range(5))
    print(f'{e:8} n {len(S):5}  spearman {spear(r_on, r_rth):+.3f}  (ON/ADR -> RTH/ADR by ON quintile) {qs}')

# ── D39 first 1-minute bar vs the day ────────────────────────────────────────────────────────
print('\n== D39 first RTH 1-minute bar (09:30 close-open) vs the day (15:59 close - 09:30 open) and the rest (15:55 open - 09:31 open)')
rows = []
for x in days:
    ms = x['ms']
    if ms[1] != 571 or 955 not in ms: continue
    fb = x['c'][0] - x['o'][0]
    if fb == 0: continue
    j = int(np.nonzero(ms == 955)[0][0])
    rows.append((x['y'], np.sign(fb), abs(fb) / x['atr'], x['c'][-1] - x['o'][0], x['o'][j] - x['o'][1]))
R = pd.DataFrame(rows, columns=['y', 's', 'fbz', 'day', 'rest'])
def d39(df, lab):
    same_day = (np.sign(df.day) == df.s).mean(); same_rest = (np.sign(df.rest) == df.s).mean()
    net = df.s * df.rest - COST
    print(f'{lab:22} n {len(df):5}  same-sign day {100*same_day:5.1f}%  rest {100*same_rest:5.1f}%  follow 09:31->15:55 net {net.mean():+7.2f} pts t {net.mean()/net.std()*np.sqrt(len(df)):+5.2f}')
d39(R, 'all')
for n, lo, hi in ERAS: d39(R[(R.y >= lo) & (R.y <= hi)], n)
R['q'] = pd.qcut(R.fbz, 5, labels=False)
for k in range(5): d39(R[R.q == k], f'|bar|/ATR Q{k+1} ({R.fbz[R.q==k].mean():.3f})')

# ── D32 round numbers: x000 / x500 / other x00 ───────────────────────────────────────────────
print('\n== D32 first RTH touch per level per day (09:31-15:00): share that goes 0.1 ATR THROUGH before 0.1 ATR back')
cnt = collections.defaultdict(lambda: [0, 0])
for x in days:
    k = 0.1 * x['atr']; o, h, l, c, ms = x['o'], x['h'], x['l'], x['c'], x['ms']
    for L in range(int(np.ceil(l.min() / 100) * 100), int(h.max()) + 1, 100):
        cls = 'x000' if L % 1000 == 0 else 'x500' if L % 500 == 0 else 'x00'
        for j in range(1, len(ms)):
            if ms[j] > 900: break
            if l[j] <= L <= h[j] and c[j - 1] != L:
                if l[:j].min() <= L <= h[:j].max(): break      # not the first RTH touch
                up = c[j - 1] < L                              # approached from below: through = up
                res = None
                for m in range(j + 1, len(ms)):
                    thr = h[m] >= L + k if up else l[m] <= L - k
                    bck = l[m] <= L - k if up else h[m] >= L + k
                    if thr or bck: res = 1 if thr and not bck else 0 if bck and not thr else None; break
                if res is not None:
                    for e in (era(x['y']), 'all'):
                        cnt[(e, cls)][0] += 1; cnt[(e, cls)][1] += res
                break
for e in ['all'] + [n for n, *_ in ERAS]:
    print(f'{e:8}' + '  '.join(f'{cls} n {cnt[(e,cls)][0]:5} through {100*cnt[(e,cls)][1]/max(cnt[(e,cls)][0],1):5.1f}%' for cls in ('x000', 'x500', 'x00')))

# ── D40 prior-day RTH VWAP ───────────────────────────────────────────────────────────────────
print('\n== D40 prior-day RTH VWAP: first touch 10:00-15:00, entry next bar open, +/- k ATR barrier, 60-bar limit; placebo = level +/- 0.25 ATR')
def trade(x, L, k):
    o, h, l, c, ms = x['o'], x['h'], x['l'], x['c'], x['ms']
    for j in range(1, len(ms) - 1):
        if ms[j] < 600: continue
        if ms[j] >= 900: return None
        if l[j] <= L <= h[j] and c[j - 1] != L:
            side = 1 if c[j - 1] > L else -1                   # bounce direction (back the way price came)
            e = o[j + 1]; K = k * x['atr']; end = min(j + 60, len(ms) - 1)
            out = {}
            for s, nm in ((side, 'bounce'), (-side, 'break')):
                g = c[end] - e; g *= s; win = None
                for m in range(j + 1, end + 1):
                    adv = (l[m] <= e - K) if s > 0 else (h[m] >= e + K)
                    fav = (h[m] >= e + K) if s > 0 else (l[m] <= e - K)
                    if adv: g = -K; win = 0; break
                    if fav: g = K; win = 1; break
                out[nm] = (g - COST, win)
            return out
    return None
def report(rows, lab):
    fit = [r for r in rows if 20110101 <= r[0] <= 20241231]; ho = [r for r in rows if r[0] >= 20250101]
    n = np.array([r[1] for r in fit]); wr = np.mean([r[2] for r in fit if r[2] is not None])
    pf = n[n > 0].sum() / max(-n[n < 0].sum(), 1e-9)
    e1 = np.mean([r[1] for r in fit if r[0] <= 20181231]); e2 = np.mean([r[1] for r in fit if r[0] >= 20190101])
    print(f'  {lab:22} 2011-24 n {len(n):5} hit-first {100*wr:5.1f}%  net {n.mean():+7.2f} t {n.mean()/n.std()*np.sqrt(len(n)):+5.2f} PF {pf:4.2f}'
          f'  eras {e1:+6.2f} / {e2:+6.2f}  holdout n {len(ho)} net {np.mean([r[1] for r in ho]) if ho else float("nan"):+7.2f}')
    return wr, len(n)
for k in (0.1, 0.2):
    real = collections.defaultdict(list); plc = collections.defaultdict(list)
    for x in days:
        L = x['prev']['vw']; r = trade(x, L, k)
        if r:
            for nm, (g, w) in r.items(): real[nm].append((x['y'], g, w))
        r = trade(x, L + rng.choice([-1, 1]) * 0.25 * x['atr'], k)
        if r:
            for nm, (g, w) in r.items(): plc[nm].append((x['y'], g, w))
    print(f' k = {k} ATR')
    for nm in ('bounce', 'break'):
        w1, n1 = report(real[nm], f'pdVWAP {nm}'); w0, n0 = report(plc[nm], f'placebo {nm}')
        se = np.sqrt(w1 * (1 - w1) / n1 + w0 * (1 - w0) / n0)
        print(f'  {nm}: real - placebo hit rate {100*(w1-w0):+.1f} pts = {(w1-w0)/se:+.2f} SE')
