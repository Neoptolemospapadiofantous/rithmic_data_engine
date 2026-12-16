#!/usr/bin/env python3
"""band_absorption_3sd.py — research/preregistered/2026-12-15_band_absorption_3sd.md. Read-only research. → out/band_absorption_3sd.txt
VWAP ± 3 / 2.5 SD touch, absorption at the extreme (aggressor volume per price, from ticks), entry on the confirmation candle."""
import datetime as dtm, glob, math, os, zoneinfo
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{ROOT}/research/programs/out/band_absorption_3sd.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def ymd(days): t = dtm.date(1970, 1, 1) + dtm.timedelta(days=int(days)); return t.year * 10000 + t.month * 100 + t.day
A = np.loadtxt(f'{DB}/edge_lab_live/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4, 5))
A = A[A[:, 0] >= 1672531200 - 40 * 86400]
EP = A[:, 0].astype(np.int64); O, H, L, C, V = A[:, 1], A[:, 2], A[:, 3], A[:, 4], A[:, 5]
TOD = EP % 86400; DAY = EP // 86400; TP = (H + L + C) / 3; COST = 0.25; TICK = 0.25
# sessions (RTH) for ATR14, and per-day band tables: BAND[d][anchor] = arrays over minutes 09:30..11:39 of (vwap, sd) through the previous minute
rth = (TOD >= 34200) & (TOD < 57600); idx = np.flatnonzero(rth)
st = np.flatnonzero(np.diff(DAY[idx], prepend=-1) != 0); bounds = list(zip(idx[st], np.append(idx[st[1:] - 1], idx[-1]) + 1))
S = [dict(d=ymd(DAY[i0]), eday=int(DAY[i0]), i0=i0, i1=i1, rng=H[i0:i1].max() - L[i0:i1].min(), open=O[i0]) for i0, i1 in bounds if i1 - i0 >= 350 and TOD[i0] == 34200]
NM = 130; BYDAY = {}
def bands(a0, i0):
    """a0 = anchor bar index, i0 = 09:30 bar index → vwap, sd known at the start of each minute 09:30+m (bars before it)"""
    e0 = EP[i0]; vw = np.full(NM, np.nan); sd = np.full(NM, np.nan)
    j1 = int(np.searchsorted(EP, e0 + NM * 60)); tp, v, ep = TP[a0:j1], V[a0:j1], EP[a0:j1]
    cv = np.cumsum(v); cpv = np.cumsum(tp * v); cp2 = np.cumsum(tp * tp * v)
    for m in range(NM):
        k = int(np.searchsorted(ep, e0 + m * 60)) - 1
        if k < 0 or cv[k] <= 0: continue
        mu = cpv[k] / cv[k]; vw[m] = mu; sd[m] = math.sqrt(max(cp2[k] / cv[k] - mu * mu, 0.0))
    return vw, sd
for j, s in enumerate(S):
    if s['d'] < 20230301 or s['d'] > 20260331 or j < 15: continue
    if any(S[k]['eday'] - S[k - 1]['eday'] > 7 for k in range(j - 13, j + 1)): continue
    s['atr'] = sum(S[k]['rng'] for k in range(j - 14, j)) / 14; i0 = s['i0']
    a_eth = int(np.searchsorted(EP, EP[i0] - 55800))
    s['band'] = {'RTH': bands(i0, i0), 'ETH': bands(a_eth, i0)}; BYDAY[s['d']] = s
KS = (3.0, 2.5); ANCH = ('RTH', 'ETH'); TG = (1, 2)
TR = {(a, k): [] for a in ANCH for k in KS}        # rows: d, side, B, S, R1, R2
def day_run(s, sec, px, sz, buy):
    mi = (sec - 34200) // 60                                         # minute index of each print
    nb = int(mi.max()) + 1
    first = np.searchsorted(mi, np.arange(nb + 1))                   # print index where each minute starts
    hi = np.full(nb, np.nan); lo = np.full(nb, np.nan); op = np.full(nb, np.nan); cl = np.full(nb, np.nan)
    for m in range(nb):
        a, b = first[m], first[m + 1]
        if b > a: p = px[a:b]; hi[m], lo[m], op[m], cl[m] = p.max(), p.min(), p[0], p[-1]
    end = int(np.searchsorted(sec, 41970))
    for anch in ANCH:
        vw, sd = s['band'][anch]
        for k in KS:
            for side in (-1, 1):                                     # -1 = short at the upper band, +1 = long at the lower band
                m = 15; n = 0
                while m <= 105 and m < nb and n < 3:
                    if not np.isfinite(hi[m]) or not np.isfinite(sd[m]) or sd[m] <= 0: m += 1; continue
                    lvl = vw[m] + k * sd[m] if side == -1 else vw[m] - k * sd[m]
                    if (side == -1 and hi[m] < lvl) or (side == 1 and lo[m] > lvl): m += 1; continue
                    m0 = m; X = hi[m] if side == -1 else lo[m]; xb = m; jj = m + 1; conf = -1
                    while jj < nb and jj <= xb + 5:
                        if not np.isfinite(hi[jj]): jj += 1; continue
                        if (side == -1 and hi[jj] > X) or (side == 1 and lo[jj] < X):
                            X = hi[jj] if side == -1 else lo[jj]; xb = jj; jj += 1; continue
                        if side == -1 and cl[jj] < op[jj] and cl[jj] < lo[xb]: conf = jj; break
                        if side == 1 and cl[jj] > op[jj] and cl[jj] > hi[xb]: conf = jj; break
                        jj += 1
                    if conf < 0: m = jj; continue
                    a, b = first[m0], first[conf + 1]
                    if b >= end - 1: break
                    zone = (px[a:b] >= X - 2.0) if side == -1 else (px[a:b] <= X + 2.0)
                    bv = float(sz[a:b][zone & (buy[a:b] == 1)].sum()); sv = float(sz[a:b][zone & (buy[a:b] == 0)].sum())
                    agg, opp = (bv, sv) if side == -1 else (sv, bv)  # agg = the side being absorbed (buyers at a high, sellers at a low)
                    ent = px[b]; stop = X + TICK if side == -1 else X - TICK; risk = abs(stop - ent)
                    if risk < TICK: m = conf + 1; continue
                    r = px[b + 1:end]; out = []; kend = len(r) - 1
                    for t in TG:
                        if side == -1: ta = r <= ent - t * risk - TICK; tz = r >= stop
                        else: ta = r >= ent + t * risk + TICK; tz = r <= stop
                        ka = int(ta.argmax()) if ta.any() else 10**12; kz = int(tz.argmax()) if tz.any() else 10**12
                        if ka == kz == 10**12: pts = side * ((r[-1] if len(r) else ent) - ent); ke = len(r) - 1
                        elif ka < kz: pts = t * risk; ke = ka
                        else: pts = side * (r[kz] - ent); ke = kz
                        out.append((pts - COST) / risk); kend = ke if t == 2 else kend
                    TR[(anch, k)].append((s['d'], side, agg, opp, out[0], out[1])); n += 1
                    xs = sec[min(b + 1 + max(kend, 0), len(sec) - 1)]; m = max(conf + 1, int((xs - 34200) // 60) + 1)
NY = zoneinfo.ZoneInfo('America/New_York'); used = 0; seen = set()
for f in sorted(glob.glob(f'{DB}/open_ticks/*.csv.zst')):
    z = pd.read_csv(f, header=None, names=list('abcdef'), usecols=list('abcde'), dtype={'a': 'category'})
    z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY)
    dd = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).to_numpy(); sec = (t.dt.hour * 3600 + t.dt.minute * 60 + t.dt.second).to_numpy()
    px = z.c.to_numpy(float); sz = z.d.to_numpy(float); buy = z.e.to_numpy(float).astype(np.int8)
    keep = (sec >= 34200) & (sec < 42000); dd, sec, px, sz, buy = dd[keep], sec[keep], px[keep], sz[keep], buy[keep]
    for d in np.unique(dd):
        s = BYDAY.get(int(d))
        if s is None or d in seen: continue
        m = dd == d
        if m.sum() < 1000 or abs(px[m][0] - s['open']) > 0.5 * s['atr']: continue
        seen.add(d); used += 1; day_run(s, sec[m], px[m], sz[m], buy[m])
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331))
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
def stat(x):
    if len(x) < 3: return f'{len(x):4d}      —     —     —      —', float('nan')
    t = float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))); return f'{len(x):4d} {x.mean():+6.3f} {100*(x>0).mean():3.0f} % {pf(x):5.2f} {t:+5.2f}', t
say(__doc__.strip().splitlines()[0])
say(f'days with ticks and bands: {used} · R after 0.25 cost · periods A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03 · columns: n, mean R, win, PF, t')
npass = 0
for anch in ANCH:
    for k in KS:
        T = np.array(TR[(anch, k)], dtype=float); say()
        if not len(T): say(f'== {anch} VWAP ± {k} SD: no confirmed touches'); continue
        d, side, agg, opp = T[:, 0], T[:, 1], T[:, 2], T[:, 3]
        say(f'== {anch} VWAP ± {k} SD · confirmed touches {len(T)} (short {int((side==-1).sum())}, long {int((side==1).sum())}) · median aggressor volume at the extreme {np.median(agg):.0f} vs {np.median(opp):.0f}')
        for ti, t in enumerate(TG):
            R = T[:, 4 + ti]; say(f'  target {t} R')
            groups = [('ALL (reference)', np.ones(len(T), bool), None), ('NOT ABSORBED (ref)', agg < opp, None)] + [(f'ABSORBED ratio ≥ {r}', (agg >= r * opp) & (agg >= 100), r) for r in (1.5, 2.0)]
            allm = [R[(d >= a) & (d <= b)].mean() if ((d >= a) & (d <= b)).any() else float('nan') for a, b in PP]
            for nm, g, r in groups:
                x = R[g]; txt, tt = stat(x); per = [R[g & (d >= a) & (d <= b)] for a, b in PP]
                pm = ' '.join(f'{len(v):3d} {v.mean():+6.3f}' if len(v) else '  0      —' for v in per)
                sh = R[g & (side == -1)]; lg = R[g & (side == 1)]
                line = f'    {nm:20s} | {txt} | A/B/C {pm} | short {len(sh):3d} {(sh.mean() if len(sh) else float("nan")):+6.3f} · long {len(lg):3d} {(lg.mean() if len(lg) else float("nan")):+6.3f}'
                if r is not None:
                    ok = (min(len(v) for v in per) >= 20 and min(v.mean() for v in per) > 0 and tt >= 3.0 and all(per[i].mean() > allm[i] for i in range(3)))
                    npass += bool(ok); line += ' | ' + ('PASS' if ok else 'FAIL')
                say(line)
say(); say('Limits: mornings only (ticks end 11:40 ET), 37 months, and the numbers for "big ratio", stop and target are mine — he gives none.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 16 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
