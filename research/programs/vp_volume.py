#!/usr/bin/env python3
"""vp_volume.py — 2026-11-02, research/preregistered/2026-11-02_volume_profile_volume.md. Read-only.
Volume profile (prior day / developing / 5-day composite) × bar relative volume: LVN traversal, volume-confirmed value-area
break vs fade, POC migration, level tests by volume, composite break, profile shape. NQ 1m cache, day session."""
import math, statistics as st, collections, datetime as dt, numpy as np
ROOT = '/home/theone/Desktop/rithmic_engine'; rng_ = np.random.default_rng(20261102)
try:
    import pandas as pd
    a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(dtype=float)
except ImportError:
    a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
idx = collections.defaultdict(list)
for i in np.nonzero((mod >= 570) & (mod < 960))[0]: idx[int(day[i])].append(i)
S = {}   # ymd → 390×5 array (o h l c v), NaN where missing
for d, ii in idx.items():
    if len(ii) < 350: continue
    ii = np.array(ii); full = np.full((390, 5), np.nan); full[mod[ii] - 570] = a[ii, 1:6]; S[ymd(d)] = full
SES = sorted(S)
ATR = {}
for k, s in enumerate(SES):
    ATR[s] = st.mean(np.nanmax(S[p][:, 1]) - np.nanmin(S[p][:, 2]) for p in SES[max(0, k - 14):k]) if k >= 14 else np.nan

def profile(bars, width):
    """volume by price bin (bin index = floor(price / width)); returns dict bin → volume."""
    prof = collections.defaultdict(float)
    for o, h, l, c, v in bars:
        if np.isnan(h) or np.isnan(v) or v <= 0: continue
        b0, b1 = int(math.floor(l / width)), int(math.floor(h / width))
        share = v / (b1 - b0 + 1)
        for b in range(b0, b1 + 1): prof[b] += share
    return prof
def levels(prof, width):
    """POC, VAH, VAL (prices), LVN list, HVN list, share of volume above the POC."""
    if not prof: return None
    bins = sorted(prof); vol = np.array([prof[b] for b in bins]); tot = vol.sum()
    ip = int(np.argmax(vol)); lo = hi = ip; acc = vol[ip]
    while acc < 0.70 * tot:
        up = vol[hi + 1] if hi + 1 < len(bins) else -1; dn = vol[lo - 1] if lo - 1 >= 0 else -1
        if up < 0 and dn < 0: break
        if up >= dn: hi += 1; acc += up
        else: lo -= 1; acc += dn
    mean_va = vol[lo:hi + 1].mean()
    lvn, hvn = [], []
    for j in range(lo + 1, hi):
        if abs(j - ip) < 4: continue
        if vol[j] <= 0.4 * mean_va and vol[j] <= vol[j - 1] and vol[j] <= vol[j + 1]: lvn.append((bins[j] + 0.5) * width)
        if vol[j] >= 1.5 * mean_va and vol[j] >= vol[j - 1] and vol[j] >= vol[j + 1]: hvn.append((bins[j] + 0.5) * width)
    poc = (bins[ip] + 0.5) * width
    above = vol[ip + 1:].sum() / tot if tot > 0 else np.nan
    return dict(poc=poc, vah=(bins[hi] + 1) * width, val=bins[lo] * width, lvn=lvn, hvn=hvn, above=above)

PREV, COMP = {}, {}
for k, s in enumerate(SES):
    if k < 15 or np.isnan(ATR[s]) or ATR[s] <= 0: continue
    w = 0.02 * ATR[s]
    PREV[s] = levels(profile(S[SES[k - 1]], w), w)
    comp = collections.defaultdict(float)
    for p in SES[k - 5:k]:
        for b, v in profile(S[p], w).items(): comp[b] += v
    COMP[s] = levels(comp, w)

def five(B):
    """5m bars from the 390 1m rows: list of (o,h,l,c,v, end_index) for bars ending at offsets 5,10,...,390."""
    out = []
    for j in range(0, 390, 5):
        x = B[j:j + 5]
        if np.isnan(x[:, 3]).all(): out.append(None); continue
        out.append((x[0, 0], np.nanmax(x[:, 1]), np.nanmin(x[:, 2]), x[~np.isnan(x[:, 3])][-1, 3], np.nansum(x[:, 4]), j + 4))
    return out

def sim_r(signal_fn, maxtr=2):
    """R-trades: signal_fn(s, bars5, i, ctx) → dir or 0 at bar i's close (entries 09:35-14:00 = bar index 1..53); stop 0.25 ATR, target 2R,
    exits on later 1m bars (stop first if both), flat at the 15:55 close. Returns list of (ymd, R net of cost)."""
    trades = []
    for s in SES:
        if s not in PREV or PREV[s] is None: continue
        B = S[s]; F = five(B); atr = ATR[s]; cost_r = 1.0 / (0.25 * atr); n = 0; i = 1; pos = 0
        while i < len(F) and n < maxtr:
            f = F[i]
            if f is None: i += 1; continue
            if i <= 53:
                dirn = signal_fn(s, F, i)
                if dirn:
                    entry = f[3]; stop = entry - dirn * 0.25 * atr; tgt = entry + dirn * 0.5 * atr; n += 1
                    r = None
                    for m in range(f[5] + 1, 386):
                        h, l, c = B[m, 1], B[m, 2], B[m, 3]
                        if np.isnan(h): continue
                        if (l <= stop if dirn > 0 else h >= stop): r = -1.0; break
                        if (h >= tgt if dirn > 0 else l <= tgt): r = 2.0; break
                        if m == 385: r = dirn * (c - entry) / (0.25 * atr)
                    if r is None: r = dirn * (B[385, 3] - entry) / (0.25 * atr) if not np.isnan(B[385, 3]) else 0.0
                    trades.append((s, r - cost_r)); i = max(i + 1, (m // 5) + 1); continue
            i += 1
    return trades
def brv(F, i):
    prev = [F[j][4] for j in range(max(0, i - 20), i) if F[j] is not None]
    return F[i][4] / st.mean(prev) if len(prev) >= 6 and st.mean(prev) > 0 else np.nan

def v1(s, F, i, need_vol=True):
    f = F[i]; L = PREV[s]['lvn']
    for lv in L:
        if (f[0] < lv < f[3]) or (f[0] > lv > f[3]):
            if not need_vol or (not np.isnan(brv(F, i)) and brv(F, i) >= 1.5): return 1 if f[3] > lv else -1
    return 0
def va_break(s, F, i, levels_=None):
    P = levels_ or PREV[s]; f, g = F[i], F[i - 1]
    if g is None: return 0
    if f[3] > P['vah'] and g[3] <= P['vah']: return 1
    if f[3] < P['val'] and g[3] >= P['val']: return -1
    return 0
def v2b(s, F, i):
    d = va_break(s, F, i); b = brv(F, i); return d if d and not np.isnan(b) and b >= 1.5 else 0
def v2f(s, F, i):
    d = va_break(s, F, i); b = brv(F, i); return -d if d and not np.isnan(b) and b < 0.8 else 0
def v4(s, F, i, accept):
    f, g = F[i], F[i - 1]
    if g is None: return 0
    b = brv(F, i)
    if np.isnan(b): return 0
    for lv in (PREV[s]['poc'], PREV[s]['vah'], PREV[s]['val']):
        if f[2] <= lv <= f[1] and not (g[2] <= lv <= g[1]):
            came_from = 1 if g[3] > lv else -1          # +1 = price was above the level
            if accept and b >= 1.5 and (f[3] - lv) * came_from < 0: return -came_from    # closed through it → continue through
            if not accept and b < 0.7 and (f[3] - lv) * came_from > 0: return came_from  # held → back the way it came
    return 0
def v5(s, F, i):
    if s not in COMP or COMP[s] is None: return 0
    d = va_break(s, F, i, COMP[s]); b = brv(F, i); return d if d and not np.isnan(b) and b >= 1.5 else 0

def tstat(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 and v.std(ddof=1) > 0 else float('nan')
def pf(v):
    v = np.asarray(v, float); g = v[v > 0].sum(); l = -v[v < 0].sum(); return g / l if l > 0 else float('inf')
def control(v, draws=500):
    v = np.asarray(v, float); sims = [(v * rng_.choice([-1, 1], len(v))).mean() for _ in range(draws)]; return 100.0 * np.mean([m < v.mean() for m in sims])
def report(name, T, unit='R'):
    E = {'2010-18': [p for d, p in T if d <= 20181231], '2019-24': [p for d, p in T if 20190101 <= d <= 20241231], '2025-26': [p for d, p in T if d >= 20250101]}
    fit = [p for d, p in T if d <= 20241231]
    cells = ' | '.join(f'n{len(v):5d} {st.mean(v) if v else float("nan"):+6.2f}' for v in E.values())
    print(f'{name:38} | {cells} | t {tstat(fit):+5.2f} PF {pf(fit):4.2f} win {100 * np.mean(np.array(fit) > 0) if fit else float("nan"):3.0f}% /yr {len(fit) / 14.5:4.0f} ctrl {control(fit) if fit else float("nan"):3.0f}% [{unit}]')

print(f'sessions {SES[0]} → {SES[-1]} ({len(SES)}); profiles {len(PREV)}; bin = 0.02 ATR; stop 0.25 ATR, target 2R, cost 1 pt; per-trade mean by era')
print('V1 LVN traversal'); report('  V1  through an LVN, bRV >= 1.5', sim_r(lambda s, F, i: v1(s, F, i, True))); report('  V1a through an LVN, any volume', sim_r(lambda s, F, i: v1(s, F, i, False)))
print('V2 value-area break by bar volume'); report('  V2b break, bRV >= 1.5', sim_r(v2b)); report('  V2f fade, bRV < 0.8', sim_r(v2f))
print('V4 level test by volume'); report('  V4a accept (bRV >= 1.5, close through)', sim_r(lambda s, F, i: v4(s, F, i, True))); report('  V4r reject (bRV < 0.7, held)', sim_r(lambda s, F, i: v4(s, F, i, False)))
print('V5 composite 5-day VA break, bRV >= 1.5'); report('  V5', sim_r(v5))
# ---- day trades
print('V3 POC migration at 11:00 → 15:55 (pts after cost)')
T3 = []
for k, s in enumerate(SES):
    if s not in PREV or PREV[s] is None: continue
    B = S[s]; w = 0.02 * ATR[s]
    dev = levels(profile(B[:90], w), w); first = levels(profile(B[:60], w), w)
    if not dev or not first or np.isnan(B[89, 3]) or np.isnan(B[385, 3]): continue
    px = B[89, 3]
    if dev['poc'] > first['poc'] and dev['poc'] > PREV[s]['poc'] and px > dev['poc']: T3.append((s, (B[385, 3] - px) - 1.0))
    elif dev['poc'] < first['poc'] and dev['poc'] < PREV[s]['poc'] and px < dev['poc']: T3.append((s, (px - B[385, 3]) - 1.0))
report('  V3', T3, 'pts')
print('V6 profile shape: share of yesterday\'s volume above its POC (pts, 09:30 → 15:55)')
T6 = []
for s in SES:
    if s not in PREV or PREV[s] is None or np.isnan(PREV[s]['above']): continue
    B = S[s]
    if np.isnan(B[0, 0]) or np.isnan(B[385, 3]): continue
    if PREV[s]['above'] >= 0.60: T6.append((s, (B[385, 3] - B[0, 0]) - 1.0))
    elif PREV[s]['above'] <= 0.40: T6.append((s, (B[0, 0] - B[385, 3]) - 1.0))
report('  V6', T6, 'pts')
