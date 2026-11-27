#!/usr/bin/env python3
"""vwap_sd_vp_cost.py — copy of vwap_sd_vp.py for research/preregistered/2026-11-03_cost_reduction.md (a): identical events and
reporting, cost is the only change (scenarios MNQ = the original, NQ_hi, NQ_lo). Read-only.
Original: research/preregistered/2026-11-03_vwap_sd_vp.md.
NQ + ES: VWAP ± 2/2.5/3 SD touches, fade / fade-on-rejection / follow-on-break, volume-profile filters, walk-forward cell choice."""
import math, collections, itertools, datetime as dt, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'
rng = np.random.default_rng(20261103)
KS, ACTS, FILTS, TGTS = (2.0, 2.5, 3.0), ('fade-touch', 'fade-reject', 'follow-break'), ('F0 none', 'F1 outside PD value', 'F2 near PD POC/VAH/VAL', 'F3 LVN today'), (1, 2)
SCENARIOS = {'MNQ (original)': {'NQ': (1.36, 0.5), 'ES': (0.5, 0.25)},
             'NQ_hi (comm 0.25)': {'NQ': (0.70, 0.5), 'ES': (0.25, 0.25)},
             'NQ_lo (comm 0.175)': {'NQ': (0.625, 0.5), 'ES': (0.25, 0.25)}}

def value_area(c, v):
    ok = ~np.isnan(c) & (v > 0); c, v = c[ok], v[ok]
    if len(c) < 60: return None
    w = 0.0005 * c.mean(); b = np.floor(c / w).astype(int); lo = b.min()
    vol = np.bincount(b - lo, weights=v); poc = int(vol.argmax()); tot = vol.sum(); L = R = poc; acc = vol[poc]
    while acc < 0.7 * tot:
        nl = vol[L - 1] if L > 0 else -1; nr = vol[R + 1] if R + 1 < len(vol) else -1
        if nr >= nl: R += 1; acc += vol[R]
        else: L -= 1; acc += vol[L]
    return (lo + poc + 0.5) * w, (lo + R + 1) * w, (lo + L) * w

def events(market):
    a = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{market}.csv', header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(float)
    t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
    idx = collections.defaultdict(list)
    for i in np.nonzero((mod >= 570) & (mod < 960))[0]: idx[int(day[i])].append(i)
    out = []; prev = None; rngs = []
    for d in sorted(idx):
        ii = np.array(idx[d])
        if len(ii) < 350: prev = None; continue
        B = np.full((390, 5), np.nan); B[mod[ii] - 570] = a[ii, 1:6]
        o, h, l, c, v = B.T; vv = np.nan_to_num(v)
        ymd = int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
        if prev is not None and prev['va'] is not None and len(rngs) >= 14:
            atr = float(np.mean(rngs[-14:])); poc, vah, val = prev['va']
            tp = np.nan_to_num((h + l + c) / 3); cv = np.cumsum(vv); pv = np.cumsum(tp * vv)
            vw = np.where(cv > 0, pv / np.where(cv > 0, cv, 1), np.nan)
            sd = np.sqrt(np.clip(np.where(cv > 0, np.cumsum(vv * tp * tp) / np.where(cv > 0, cv, 1), np.nan) - vw ** 2, 0, None))
            w = 0.0005 * c[~np.isnan(c)][0]
            done = set()
            for i in range(30, 330):
                if np.isnan(h[i]) or np.isnan(vw[i - 1]) or sd[i - 1] <= 0: continue
                for k in KS:
                    for side in (1, -1):              # +1 = upper band
                        if (k, side) in done: continue
                        band = vw[i - 1] + side * k * sd[i - 1]
                        if not ((h[i] >= band) if side > 0 else (l[i] <= band)): continue
                        done.add((k, side))
                        # developing profile up to the previous bar
                        cc = c[:i]; m_ = ~np.isnan(cc) & (vv[:i] > 0)
                        if m_.sum() < 20: continue
                        bins = np.floor(cc[m_] / w).astype(int); lo_ = bins.min(); hist = np.bincount(bins - lo_, weights=vv[:i][m_])
                        bb = int(np.floor(band / w)) - lo_
                        lvn = (hist[bb] if 0 <= bb < len(hist) else 0.0) < 0.3 * hist.max()
                        filt = {0: True, 1: (band > vah) if side > 0 else (band < val),
                                2: min(abs(band - poc), abs(band - vah), abs(band - val)) <= 0.10 * atr, 3: bool(lvn)}
                        R = sd[i - 1]
                        rej = (c[i] < band) if side > 0 else (c[i] > band)
                        brk = not rej
                        e = i + 1
                        while e < 386 and np.isnan(o[e]): e += 1
                        if e >= 380: continue
                        en = o[e]
                        for act in ACTS:
                            if act == 'fade-reject' and not rej: continue
                            if act == 'follow-break' and not brk: continue
                            dirn = -side if act.startswith('fade') else side
                            for tg in TGTS:
                                stop = en - dirn * R; tgt = en + dirn * tg * R; g = None; st = False
                                for j in range(e, 386):
                                    if np.isnan(c[j]): continue
                                    if (l[j] <= stop) if dirn > 0 else (h[j] >= stop): g, st = -R, True; break
                                    if (h[j] >= tgt) if dirn > 0 else (l[j] <= tgt): g = tg * R; break
                                    if j == 385: g = dirn * (c[j] - en); break
                                if g is None: continue
                                for fi, ok in filt.items():
                                    if ok: out.append((ymd, (k, act, fi, tg), g, st, R, atr))   # cost applied per scenario below
        prev = dict(va=value_area(c, vv)); rngs.append(np.nanmax(h) - np.nanmin(l))
    return out

def pf(x): x = np.asarray(x); lo = -x[x < 0].sum(); return x[x > 0].sum() / lo if lo > 0 else float('inf')
def mdd(x):
    cc = np.cumsum(np.asarray(x) * 2.0); return float((np.maximum.accumulate(np.concatenate([[0.0], cc]))[1:] - cc).max()) if len(cc) else 0.0
def name(cell): return f'k{cell[0]} {cell[1]} {FILTS[cell[2]]} {cell[3]}R'
RAW = {m: events(m) for m in ('NQ', 'ES')}
def price(m, costs):
    cost, sx = costs[m]; out = []
    for ymd, cell, g, st, R, atr in RAW[m]:
        net_r = (g - cost - (sx if st else 0)) / R
        opp_r = (-g - cost - (sx if not st and g > 0 else 0)) / R
        out.append((ymd, cell, net_r, opp_r, (g - cost - (sx if st else 0)) * 307.0 / atr, g / R))
    return out
for SCEN, COSTS in SCENARIOS.items():
  rng = np.random.default_rng(20261103)
  print(f'\n#################### cost scenario {SCEN}: NQ {COSTS["NQ"]}, ES {COSTS["ES"]}', flush=True)
  EV = {m: price(m, COSTS) for m in ('NQ', 'ES')}
  for m in EV: print(f'{m}: {len(EV[m])} cell-events', flush=True)
  byc = {m: collections.defaultdict(list) for m in EV}
  for m in EV:
      for x in EV[m]: byc[m][x[1]].append(x)
  for chooser, other in (('NQ', 'ES'), ('ES', 'NQ')):
      print(f'\n========== choosing market {chooser} (confirmation on {other})')
      ins = sorted(((np.mean([x[2] for x in v if 20110101 <= x[0] <= 20241231] or [0]), k, len([1 for x in v if 20110101 <= x[0] <= 20241231])) for k, v in byc[chooser].items()), reverse=True)
      print('  in-sample best cells 2011-24 (back-fit view): mean R after cost / n')
      for mR, k, n_ in ins[:6]: print(f'    {name(k):52} {mR:+.3f} R  n {n_}')
      print(f'  worst cell: {name(ins[-1][1])} {ins[-1][0]:+.3f} R; cells with mean > 0: {sum(1 for z in ins if z[0] > 0)} of {len(ins)}')
      wf = []; conf = []; picks = []
      for Y in range(2016, 2027):
          best = None
          for k, v in byc[chooser].items():
              past = [x[2] for x in v if Y - 5 <= x[0] // 10000 <= Y - 1]
              if len(past) >= 40 and (best is None or sum(past) > best[0]): best = (sum(past), k)
          if best is None or best[0] <= 0: picks.append(f'{Y}: aside'); continue
          picks.append(f'{Y}: {name(best[1])}')
          wf += [x for x in byc[chooser][best[1]] if x[0] // 10000 == Y]; conf += [x for x in byc[other][best[1]] if x[0] // 10000 == Y]
      print('  picks: ' + ' | '.join(picks))
      if len(wf) < 20: print('  WALK-FORWARD: too few trades'); continue
      xs = np.array([x[2] for x in wf]); op = np.array([x[3] for x in wf]); mR = xs.mean(); tt = mR / (xs.std(ddof=1) / math.sqrt(len(xs)))
      per = lambda lo, hi: np.mean([x[2] for x in wf if lo <= x[0] // 10000 <= hi] or [float('nan')])
      ct = 100 * np.mean([np.where(rng.random(len(xs)) < .5, xs, op).mean() < mR for _ in range(400)]); nyr = len(xs) / 10.8
      cm = np.mean([x[2] for x in conf]) if conf else float('nan')
      ok = tt >= 3 and pf(xs) >= 1.2 and per(2016, 2020) > 0 and per(2021, 2024) > 0 and per(2025, 2026) > 0 and ct >= 95 and nyr >= 20 and cm > 0
      pts = [x[4] for x in wf]
      print(f'  WALK-FORWARD 2016-26: {len(xs)} trades ({nyr:.0f}/yr) win {100*np.mean(xs > 0):.1f}% {mR:+.3f} R t {tt:+.2f} PF {pf(xs):.2f} | '
            f'16-20 {per(2016,2020):+.3f} 21-24 {per(2021,2024):+.3f} 25-26 {per(2025,2026):+.3f} | rand-dir {ct:.0f}% | {other} confirm {cm:+.3f} R ({len(conf)}) '
            f'| maxDD 1 micro ${mdd(pts):.0f} → {"PASS" if (ok and chooser == "NQ") else ("FAIL" if chooser == "NQ" else "info")}', flush=True)

  print('\n========== gross (before any cost) mean R per cell, 2011-24 — is there an edge to pay costs from?')
  for m in ('NQ', 'ES'):
      g = sorted(((np.mean([x[5] for x in v if 20110101 <= x[0] <= 20241231]), k, len([1 for x in v if 20110101 <= x[0] <= 20241231])) for k, v in byc[m].items()), reverse=True)
      print(f'  {m}: best gross cells:')
      for mR, k, n_ in g[:5]:
          xs = np.array([x[5] for x in byc[m][k] if 20110101 <= x[0] <= 20241231]); se = xs.std(ddof=1) / math.sqrt(len(xs))
          print(f'    {name(k):52} {mR:+.3f} R ± {se:.3f}  n {n_}')
      print(f'  {m}: cells with gross mean > 0: {sum(1 for z in g if z[0] > 0)} of {len(g)}; all-touch F0 averages: ' +
            ', '.join(f"{a} {np.mean([x[5] for kk, v in byc[m].items() if kk[1] == a and kk[2] == 0 for x in v]):+.3f}" for a in ACTS))

  print('\n========== holdout check of the one cell positive gross on BOTH markets (chosen on 2011-24): k3 fade near PD POC/VAH/VAL')
  for m in ('NQ', 'ES'):
      for act in ('fade-touch', 'fade-reject'):
          for tg in (1, 2):
              v = byc[m][(3.0, act, 2, tg)]
              for per, lo, hi in (('2011-24', 20110101, 20241231), ('2025-26', 20250101, 20261231)):
                  xs = [x[5] for x in v if lo <= x[0] <= hi]; nr = [x[2] for x in v if lo <= x[0] <= hi]
                  if xs: print(f'  {m} {act:11} {tg}R {per}: n {len(xs):4d} gross {np.mean(xs):+.3f} R ± {np.std(xs, ddof=1)/math.sqrt(len(xs)) if len(xs) > 1 else 0:.3f} | net (real cost) {np.mean(nr):+.3f} R')
