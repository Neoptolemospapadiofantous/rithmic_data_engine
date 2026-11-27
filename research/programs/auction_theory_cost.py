#!/usr/bin/env python3
"""auction_theory_cost.py — copy of auction_theory.py for research/preregistered/2026-11-03_cost_reduction.md (a): identical trades and
reporting, COST per round trip is the only change (MNQ 1.36 = the original, NQ_hi 0.70, NQ_lo 0.625; STOPX 0.5 kept). Read-only.
Original: research/preregistered/2026-11-03_auction_theory.md.
Composite 5m volume profile (previous N sessions) + session VWAP → responsive / initiative / composite-80% trades on NQ."""
import math, collections, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261103)
STOPX = 0.5
SCENARIOS = {'MNQ (original)': 1.36, 'NQ_hi (comm 0.25)': 0.70, 'NQ_lo (comm 0.175)': 0.625}
a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/NQ.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(float)
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60     # ET wall clock
rth = (mod >= 570) & (mod < 960)
idx = collections.defaultdict(list)
for i in np.nonzero(rth)[0]: idx[int(day[i])].append(i)
S = []
for dd in sorted(idx):
    ii = np.array(idx[dd]); ms = mod[ii]
    if len(ii) < 350: continue
    B = np.full((390, 5), np.nan); B[ms - 570] = a[ii, 1:6]
    o, h, l, c, v = B.T
    # 5m bars
    o5 = np.array([o[k * 5:(k + 1) * 5][~np.isnan(o[k * 5:(k + 1) * 5])][0] if np.any(~np.isnan(o[k * 5:(k + 1) * 5])) else np.nan for k in range(78)])
    h5 = np.array([np.nanmax(h[k * 5:(k + 1) * 5]) if np.any(~np.isnan(h[k * 5:(k + 1) * 5])) else np.nan for k in range(78)])
    l5 = np.array([np.nanmin(l[k * 5:(k + 1) * 5]) if np.any(~np.isnan(l[k * 5:(k + 1) * 5])) else np.nan for k in range(78)])
    c5 = np.array([c[k * 5:(k + 1) * 5][~np.isnan(c[k * 5:(k + 1) * 5])][-1] if np.any(~np.isnan(c[k * 5:(k + 1) * 5])) else np.nan for k in range(78)])
    v5 = np.array([np.nansum(v[k * 5:(k + 1) * 5]) for k in range(78)])
    tp = np.nan_to_num((h5 + l5 + c5) / 3); pv = np.cumsum(tp * v5); cv = np.cumsum(v5)
    vw = np.where(cv > 0, pv / np.where(cv > 0, cv, 1), np.nan)
    ymd = int((dt.date(1970, 1, 1) + dt.timedelta(days=int(dd))).strftime('%Y%m%d'))
    S.append(dict(d=ymd, h=h, l=l, c=c, o=o, o5=o5, h5=h5, l5=l5, c5=c5, v5=v5, vw=vw, rng=np.nanmax(h) - np.nanmin(l)))
print(f'{len(S)} sessions {S[0]["d"]}..{S[-1]["d"]}', flush=True)

def composite(k, N):
    ref = S[k - 1]['c5'][~np.isnan(S[k - 1]['c5'])][-1]; w = 0.0005 * ref
    vol = collections.Counter()
    for s in S[k - N:k]:
        for j in range(78):
            if np.isnan(s['h5'][j]) or s['v5'][j] <= 0: continue
            b0, b1 = int(s['l5'][j] // w), int(s['h5'][j] // w)
            share = s['v5'][j] / (b1 - b0 + 1)
            for b in range(b0, b1 + 1): vol[b] += share
    bins = sorted(vol); lo = bins[0]; arr = np.array([vol.get(b, 0.0) for b in range(lo, bins[-1] + 1)])
    poc = int(arr.argmax()); L = R = poc; acc = arr[poc]; tot = arr.sum()
    while acc < 0.7 * tot:
        nl = arr[L - 1] if L > 0 else -1; nr = arr[R + 1] if R + 1 < len(arr) else -1
        if nr >= nl: R += 1; acc += arr[R]
        else: L -= 1; acc += arr[L]
    return (lo + R + 1) * w, (lo + L) * w, (lo + poc + 0.5) * w     # VAH, VAL, POC

def sim(s, e, side, entry, stop, tgt):
    h, l, c = s['h'], s['l'], s['c']
    for i in range(e, 386):
        if np.isnan(c[i]): continue
        if (l[i] <= stop) if side > 0 else (h[i] >= stop): return side * (stop - entry), True
        if tgt is not None and ((h[i] >= tgt) if side > 0 else (l[i] <= tgt)): return side * (tgt - entry), False
        if i == 385: return side * (c[i] - entry), False
    return None, False

def first_open(s, i):
    while i < 386 and np.isnan(s['o'][i]): i += 1
    return i

def trade(s, j, side, stop, tgt, out, atr, setup_tgt_none=False):
    e = first_open(s, (j + 1) * 5)
    if e >= 385: return False
    en = s['o'][e]
    if side * (en - stop) <= 0: return False
    if tgt is not None and side * (tgt - en) <= 0: return False
    g, st = sim(s, e, side, en, stop, tgt)
    if g is None: return False
    r = abs(en - stop)
    tgo = None if tgt is None else en - side * abs(tgt - en)
    go, sto = sim(s, e, -side, en, en + side * r, tgo)
    out.append((s['d'], g, st, go, sto, r, atr))     # cost applied per scenario below
    return True

READS = collections.OrderedDict()
for N in (3, 5, 10):
    for key in (f'1 responsive N{N}', f'2 initiative 2R N{N}', f'2 initiative hold N{N}', f'3 composite-80% N{N}'): READS[key] = []
    for k in range(max(N, 15), len(S)):
        s = S[k]; atr = float(np.mean([x['rng'] for x in S[k - 14:k]]))
        if np.isnan(s['o5'][0]): continue
        vah, val, poc = composite(k, N); op = s['o5'][0]; vw = s['vw']; c5, h5, l5 = s['c5'], s['h5'], s['l5']
        balance = val <= op <= vah
        done1 = done2 = done3 = False
        for j in range(5, 60):
            if np.isnan(c5[j]) or np.isnan(vw[j]): continue
            # 1 responsive: look above / below and fail, balance day, VWAP inside value
            if balance and not done1 and val < vw[j] < vah:
                if h5[j] > vah and val < c5[j] < vah:
                    done1 = trade(s, j, -1, h5[j] + 0.05 * atr, poc, READS[f'1 responsive N{N}'], atr)
                elif l5[j] < val and val < c5[j] < vah:
                    done1 = trade(s, j, 1, l5[j] - 0.05 * atr, poc, READS[f'1 responsive N{N}'], atr)
            # 2 initiative: acceptance outside value with VWAP behind it
            if not done2 and j >= 6 and not np.isnan(c5[j - 1]) and not np.isnan(vw[j - 6]):
                for side in (1, -1):
                    edge = vah if side > 0 else val
                    if side * (c5[j - 1] - edge) > 0 and side * (c5[j] - edge) > 0 and side * (c5[j] - vw[j]) > 0 and side * (vw[j] - vw[j - 6]) > 0:
                        stop = edge - side * 0.10 * atr
                        e = first_open(s, (j + 1) * 5)
                        if e < 385:
                            en = s['o'][e]; r = abs(en - stop)
                            a1 = trade(s, j, side, stop, en + side * 2 * r, READS[f'2 initiative 2R N{N}'], atr)
                            a2 = trade(s, j, side, stop, None, READS[f'2 initiative hold N{N}'], atr)
                            done2 = a1 or a2
                        break
            # 3 open outside value, back inside with acceptance → other edge
            if not balance and not done3 and j >= 1 and not np.isnan(c5[j - 1]):
                if op > vah and val < c5[j - 1] < vah and val < c5[j] < vah:
                    done3 = trade(s, j, -1, vah + 0.10 * atr, val, READS[f'3 composite-80% N{N}'], atr)
                elif op < val and val < c5[j - 1] < vah and val < c5[j] < vah:
                    done3 = trade(s, j, 1, val - 0.10 * atr, vah, READS[f'3 composite-80% N{N}'], atr)
    print(f'  N={N} done', flush=True)

def pf(x): x = np.asarray(x); l = -x[x < 0].sum(); return x[x > 0].sum() / l if l > 0 else float('inf')
def mdd(x):
    cc = np.cumsum(np.asarray(x) * 2.0); return float((np.maximum.accumulate(np.concatenate([[0.0], cc]))[1:] - cc).max()) if len(cc) else 0.0
RAW = READS
def price(rows, COST):
    out = []
    for d_, g, st, go, sto, r, atr in rows:
        k = 307.0 / atr; cr = COST + (STOPX if st else 0); co = COST + (STOPX if sto else 0)
        out.append((d_, (g - cr) * k, g * k - cr, ((go if go is not None else 0) - co) * k, (g - cr) / r))
    return out
for SCEN, COST in SCENARIOS.items():
  rng = np.random.default_rng(20261103)
  print(f'\n#################### cost scenario {SCEN}: COST {COST} + STOPX {STOPX}', flush=True)
  READS = collections.OrderedDict((k, price(v, COST)) for k, v in RAW.items())
  print('\npts per MNQ trade at today size; REAL = cost at each day price (judged), v2 = today cost on today size')
  cands = []
  for name, rows in READS.items():
      fit = [r for r in rows if 20110101 <= r[0] <= 20241231]; ho = [r for r in rows if r[0] >= 20250101]
      if len(fit) < 30: print(f'  {name:24} too few ({len(fit)})'); continue
      x = np.array([r[1] for r in fit]); xv = np.array([r[2] for r in fit]); op_ = np.array([r[3] for r in fit]); R = np.array([r[4] for r in fit])
      tt = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))); e1 = np.mean([r[1] for r in fit if r[0] <= 20181231]); e2 = np.mean([r[1] for r in fit if r[0] >= 20190101])
      ct = 100 * np.mean([np.where(rng.random(len(x)) < .5, x, op_).mean() < x.mean() for _ in range(400)])
      hm = np.mean([r[1] for r in ho]) if ho else float('nan'); nyr = len(fit) / 14
      ok = tt >= 3 and pf(x) >= 1.2 and e1 > 0 and e2 > 0 and hm > 0 and ct >= 95 and nyr >= 10
      if ok: cands.append(name)
      print(f'  {name:24} n/yr {nyr:5.1f} win {100*np.mean(x > 0):4.1f}% net {x.mean():+7.2f} (v2 {xv.mean():+7.2f}) R {R.mean():+6.3f} t {tt:+5.2f} '
            f'PF {pf(x):4.2f} 11-18 {e1:+7.2f} 19-24 {e2:+7.2f} ctrl {ct:3.0f} maxDD ${mdd(x):6.0f} | hold {hm:+7.2f} n {len(ho)} PF {pf([r[1] for r in ho]) if ho else float("nan"):4.2f}  {"CANDIDATE" if ok else "fail"}', flush=True)
  print('\ncandidates:', cands or 'none')
