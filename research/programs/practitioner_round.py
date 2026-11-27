#!/usr/bin/env python3
"""practitioner_round.py — 2026-11-02, research/preregistered/2026-11-02_practitioner_round.md. Read-only.
P1 morning order-flow decline → next-day long; P2 14:00 continuation; P3 midnight-open retrace; P4 5m engulfing candle."""
import math, statistics as st, collections, datetime as dt, csv, numpy as np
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
S, MID = {}, {}
for d, ii in idx.items():
    if len(ii) < 350: continue
    ii = np.array(ii); full = np.full((390, 5), np.nan); full[mod[ii] - 570] = a[ii, 1:6]; S[ymd(d)] = full
mids = np.nonzero(mod == 0)[0]
for i in mids: MID[ymd(int(day[i]))] = a[i, 1]        # 00:00 ET open of the session's calendar day
SES = sorted(S); K = {s: k for k, s in enumerate(SES)}
ATR = {s: (st.mean(np.nanmax(S[p][:, 1]) - np.nanmin(S[p][:, 2]) for p in SES[max(0, k - 14):k]) if k >= 14 else np.nan) for k, s in enumerate(SES)}
PREVC = {s: S[SES[k - 1]][~np.isnan(S[SES[k - 1]][:, 3])][-1, 3] if k else np.nan for k, s in enumerate(SES)}
def c_at(B, m):   # close of the last bar starting before minute offset m (0 = 09:30)
    j = np.nonzero(~np.isnan(B[:m, 3]))[0]; return B[j[-1], 3] if len(j) else np.nan

def tstat(v):
    v = np.asarray(v, float); return v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 and v.std(ddof=1) > 0 else float('nan')
def pf(v):
    v = np.asarray(v, float); g = v[v > 0].sum(); l = -v[v < 0].sum(); return g / l if l > 0 else float('inf')
def control(v, draws=500):
    v = np.asarray(v, float); sims = [(v * rng_.choice([-1, 1], len(v))).mean() for _ in range(draws)]; return 100.0 * np.mean([m < v.mean() for m in sims])
def report(name, T, unit, eras=(('2010-18', 0, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20991231)), fit_to=20241231):
    E = {k: [p for d, p in T if lo <= d <= hi] for k, lo, hi in eras}; fit = [p for d, p in T if d <= fit_to]
    cells = ' | '.join(f'{k} n{len(v):5d} {st.mean(v) if v else float("nan"):+6.2f} {100 * np.mean(np.array(v) > 0) if v else float("nan"):3.0f}%' for k, v in E.items())
    print(f'{name:40} | {cells} | fit t {tstat(fit):+5.2f} PF {pf(fit):4.2f} ctrl {control(fit) if fit else float("nan"):3.0f}% [{unit}]')

# ---- P1: morning order-flow imbalance from the 1m book cache (ts, delta/vol, ?, buy, sell), 2023-03 →
OFI_raw, OFI_norm = {}, {}
buy = collections.defaultdict(float); sell = collections.defaultdict(float)
for r in csv.reader(open(f'{ROOT}/data/edge_lab/cache/NQ.book.csv')):
    ts = int(r[0]); m = (ts % 86400) // 60
    if 570 <= m < 600:
        d = ymd(ts // 86400); buy[d] += float(r[3]); sell[d] += float(r[4])
for d in buy:
    if d in K and buy[d] + sell[d] > 0: OFI_raw[d] = buy[d] - sell[d]; OFI_norm[d] = (buy[d] - sell[d]) / (buy[d] + sell[d])
print(f'sessions {SES[0]} → {SES[-1]} ({len(SES)}); morning OFI days {len(OFI_raw)} ({min(OFI_raw)} → {max(OFI_raw)})')
print('\nP1 — morning OFI (09:30-09:59) declining k days → long the NEXT session 09:30 → 15:55 (pts after 1-pt cost); 2023-03+ only')
E1 = (('2023-24', 20230101, 20241231), ('2025-26', 20250101, 20991231))
for nm, OFI in (('raw Σ(buy−sell)', OFI_raw), ('normalised delta/volume', OFI_norm)):
    for k in (1, 2, 3):
        T = []
        for s in SES:
            i = K[s]
            if i < k + 1: continue
            prev = [SES[i - j] for j in range(1, k + 2)]      # yesterday, the day before, …
            if any(p not in OFI for p in prev): continue
            if all(OFI[prev[j]] < OFI[prev[j + 1]] for j in range(k)):
                B = S[s]; o, c = B[0, 0], c_at(B, 386)
                if not np.isnan(o) and not np.isnan(c): T.append((s, (c - o) - 1.0))
        report(f'  {nm}, {k} declining day(s)', T, 'pts', E1, 20991231)
    # base rate: every day long
T = [(s, c_at(S[s], 386) - S[s][0, 0] - 1.0) for s in SES if s >= 20230301 and not np.isnan(S[s][0, 0]) and not np.isnan(c_at(S[s], 386))]
report('  base rate: long every day 2023-03+', T, 'pts', E1, 20991231)

print('\nP2 — 14:00 continuation: |prior close → 14:00| ≥ k % → continue 14:00 → 15:55 (pts after cost)')
for k in (1.0, 1.5, 2.0):
    T = []
    for s in SES:
        B = S[s]; pc = PREVC[s]; p14 = c_at(B, 270); c = c_at(B, 386)
        if np.isnan(pc) or np.isnan(p14) or np.isnan(c): continue
        r = p14 / pc - 1
        if abs(r) >= k / 100: T.append((s, np.sign(r) * (c - p14) - 1.0))
    report(f'  |move to 14:00| >= {k} %', T, 'pts')

print('\nP3 — midnight open (00:00 ET price of the session day)')
hit = {'above': [], 'below': []}; T = []
for s in SES:
    if s not in MID or np.isnan(ATR.get(s, np.nan)): continue
    B = S[s]; o = B[0, 0]; m = MID[s]; lo = np.nanmin(B[:, 2]); hi = np.nanmax(B[:, 1])
    if np.isnan(o): continue
    if o > m: hit['above'].append((s, 1.0 if lo <= m else 0.0))
    elif o < m: hit['below'].append((s, 1.0 if hi >= m else 0.0))
    e = c_at(B, 6)                                           # 09:35 close
    if np.isnan(e): continue
    d_ = o - m
    if abs(d_) >= 0.2 * ATR[s]:
        dirn = -1 if d_ > 0 else 1; tgt = m; dist = abs(e - m)
        if dist <= 0: continue
        stop = e - dirn * dist; r = None
        for j in range(6, 386):
            h, l, c = B[j, 1], B[j, 2], B[j, 3]
            if np.isnan(h): continue
            if (l <= stop if dirn > 0 else h >= stop): r = -1.0; break
            if (h >= tgt if dirn > 0 else l <= tgt): r = 1.0; break
        if r is None: c = c_at(B, 386); r = dirn * (c - e) / dist if not np.isnan(c) else 0.0
        T.append((s, r - 1.0 / dist))
for side, H in hit.items():
    for lab, lo_, hi_ in (('2010-18', 0, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20991231)):
        v = [x for d, x in H if lo_ <= d <= hi_]; print(f'  open {side} midnight: retraced to it {100 * np.mean(v) if v else float("nan"):3.0f} % of {len(v)} days ({lab})')
report('  trade: fade toward the midnight open, 1:1', T, 'R')

print('\nP4 — 5m engulfing candle at the close, stop = bar extreme (floor 0.1 ATR), 09:35-14:00, ≤ 3/day (R after cost)')
for rr in (1.0, 2.0):
    T = []
    for s in SES:
        if np.isnan(ATR.get(s, np.nan)): continue
        B = S[s]; n = 0; j = 5
        while j + 5 <= 275 and n < 3:
            x, y = B[j:j + 5], B[j - 5:j]
            if np.isnan(x[:, 3]).all() or np.isnan(y[:, 3]).all(): j += 5; continue
            o, h, l, c = x[0, 0], np.nanmax(x[:, 1]), np.nanmin(x[:, 2]), x[~np.isnan(x[:, 3])][-1, 3]
            po, pc = y[0, 0], y[~np.isnan(y[:, 3])][-1, 3]
            dirn = 0
            if pc < po and o <= pc and c >= po and c > o: dirn = 1
            elif pc > po and o >= pc and c <= po and c < o: dirn = -1
            if dirn:
                dist = max((c - l) if dirn > 0 else (h - c), 0.1 * ATR[s]); stop = c - dirn * dist; tgt = c + dirn * rr * dist; r = None; m = j + 5
                for m in range(j + 5, 386):
                    hh, ll, cc = B[m, 1], B[m, 2], B[m, 3]
                    if np.isnan(hh): continue
                    if (ll <= stop if dirn > 0 else hh >= stop): r = -1.0; break
                    if (hh >= tgt if dirn > 0 else ll <= tgt): r = rr; break
                if r is None: cc = c_at(B, 386); r = dirn * (cc - c) / dist if not np.isnan(cc) else 0.0
                T.append((s, r - 1.0 / dist)); n += 1; j = ((m // 5) + 1) * 5; continue
            j += 5
    report(f'  engulfing, target {rr:.0f}R', T, 'R')
