#!/usr/bin/env python3
"""band_absorption_night.py — research/preregistered/2026-12-15_band_absorption_night.md. Read-only research. → out/band_absorption_night.txt
VWAP band touch + absorption at the extreme + confirmation candle, in Asia, London and the whole Globex night (ticks, 18:00-anchored VWAP)."""
import glob, math, os, zoneinfo
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = '/media/theone/381C48C51C48803C/databento_20261110'
OUT = f'{ROOT}/research/programs/out/band_absorption_night.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
A = np.loadtxt(f'{DB}/edge_lab_live/cache/NQ.csv', delimiter=',', usecols=(0, 2, 3, 4, 5))
A = A[A[:, 0] >= 1672531200]
EP = A[:, 0].astype(np.int64); TP = (A[:, 1] + A[:, 2] + A[:, 3]) / 3; V = A[:, 4]
COST = 0.25; TICK = 0.25; H18 = 64800; NM = 926
WIN = {'ASIA': (60, 450, 480), 'LONDON': (540, 810, 840), 'GLOBEX': (30, 885, 925)}      # first touch minute, last touch minute, flat minute (since 18:00)
KS = (1.5, 2.0, 2.5, 3.0); TG = (1, 2)
TR = {(w, k): [] for w in WIN for k in KS}
def bands(start):
    """VWAP and SD known at the start of each minute since 18:00 (bars before it)"""
    a0 = int(np.searchsorted(EP, start)); j1 = int(np.searchsorted(EP, start + NM * 60))
    vw = np.full(NM, np.nan); sd = np.full(NM, np.nan)
    if j1 - a0 < 60: return vw, sd
    tp, v, ep = TP[a0:j1], V[a0:j1], EP[a0:j1]; cv = np.cumsum(v); cpv = np.cumsum(tp * v); cp2 = np.cumsum(tp * tp * v)
    k = np.searchsorted(ep, start + np.arange(NM) * 60) - 1; ok = (k >= 0)
    kk = np.clip(k, 0, None); ok &= cv[kk] > 0
    mu = cpv[kk] / np.where(cv[kk] > 0, cv[kk], 1); var = np.maximum(cp2[kk] / np.where(cv[kk] > 0, cv[kk], 1) - mu * mu, 0)
    vw[ok] = mu[ok]; sd[ok] = np.sqrt(var[ok]); return vw, sd
def night_run(d, start, mi, sec, px, sz, buy):
    vw, sd = bands(start)
    first = np.searchsorted(mi, np.arange(NM + 1))
    hi = np.full(NM, np.nan); lo = np.full(NM, np.nan); op = np.full(NM, np.nan); cl = np.full(NM, np.nan)
    for m in range(NM):
        a, b = first[m], first[m + 1]
        if b > a: p = px[a:b]; hi[m], lo[m], op[m], cl[m] = p.max(), p.min(), p[0], p[-1]
    for w, (m_a, m_z, m_flat) in WIN.items():
        end = int(first[m_flat])
        for k in KS:
            for side in (-1, 1):
                m = m_a; n = 0
                while m <= m_z and n < 3:
                    if not np.isfinite(hi[m]) or not np.isfinite(sd[m]) or sd[m] <= 0: m += 1; continue
                    lvl = vw[m] + k * sd[m] if side == -1 else vw[m] - k * sd[m]
                    if (side == -1 and hi[m] < lvl) or (side == 1 and lo[m] > lvl): m += 1; continue
                    m0 = m; X = hi[m] if side == -1 else lo[m]; xb = m; jj = m + 1; conf = -1
                    while jj < m_flat and jj <= xb + 5:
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
                    agg, opp = (bv, sv) if side == -1 else (sv, bv)
                    ent = px[b]; stop = X + TICK if side == -1 else X - TICK; risk = abs(stop - ent)
                    if risk < TICK or (side == -1 and ent >= stop) or (side == 1 and ent <= stop): m = conf + 1; continue
                    r = px[b + 1:end]; out = []; kend = len(r) - 1
                    for t in TG:
                        if side == -1: ta = r <= ent - t * risk - TICK; tz = r >= stop
                        else: ta = r >= ent + t * risk + TICK; tz = r <= stop
                        ka = int(ta.argmax()) if ta.any() else 10**12; kz = int(tz.argmax()) if tz.any() else 10**12
                        if ka == kz == 10**12: pts = side * ((r[-1] if len(r) else ent) - ent); ke = len(r) - 1
                        elif ka < kz: pts = t * risk; ke = ka
                        else: pts = side * (r[kz] - ent); ke = kz
                        out.append((pts - COST) / risk); kend = ke if t == 2 else kend
                    TR[(w, k)].append((d, side, agg, opp, out[0], out[1], risk)); n += 1
                    m = max(conf + 1, int(mi[min(b + 1 + max(kend, 0), len(mi) - 1)]) + 1)
NY = zoneinfo.ZoneInfo('America/New_York'); used = 0; seen = set()
for f in sorted(glob.glob(f'{DB}/all_ticks/*.csv.zst')):
    z = pd.read_csv(f, header=None, names=list('abcde'), dtype={'a': 'category'})
    z = z[z.a == 'T']
    t = pd.to_datetime(z.b.astype(np.int64), unit='us', utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    et = ((t - pd.Timestamp('1970-01-01')) // pd.Timedelta(seconds=1)).to_numpy(np.int64)
    sid = (et - H18) // 86400; mi = ((et - H18) % 86400) // 60
    px = z.c.to_numpy(float); sz = z.d.to_numpy(float); buy = z.e.to_numpy(float).astype(np.int8)
    keep = mi < NM; sid, mi, et, px, sz, buy = sid[keep], mi[keep], et[keep], px[keep], sz[keep], buy[keep]
    cut = np.flatnonzero(np.diff(sid, prepend=sid[0] - 1) != 0); cut = np.append(cut, len(sid))
    for i in range(len(cut) - 1):
        a, b = cut[i], cut[i + 1]; s = int(sid[a])
        if s in seen or b - a < 5000 or mi[a] > 30 or mi[b - 1] < 900: continue   # whole nights only: month files cut the month-end night in two
        seen.add(s); used += 1; start = s * 86400 + H18
        dt = pd.Timestamp(start + 86400 - H18, unit='s'); d = dt.year * 10000 + dt.month * 100 + dt.day    # the date the night ends on
        night_run(d, start, mi[a:b], et[a:b], px[a:b], sz[a:b], buy[a:b])
PP = ((20230301, 20240331), (20240401, 20250331), (20250401, 20260331))
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
def stat(x):
    if len(x) < 3: return f'{len(x):4d}      —     —     —      —', float('nan')
    t = float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))); return f'{len(x):4d} {x.mean():+6.3f} {100*(x>0).mean():3.0f} % {pf(x):5.2f} {t:+5.2f}', t
say(__doc__.strip().splitlines()[0])
say(f'nights with ticks: {used} · R after 0.25 cost · periods A 2023-03→24-03, B 24-04→25-03, C 25-04→26-03 · columns: n, mean R, win, PF, t')
npass = 0; pos = 0
for w in WIN:
    for k in KS:
        T = np.array(TR[(w, k)], dtype=float); say()
        if not len(T): say(f'== {w} VWAP ± {k} SD: no confirmed touches'); continue
        d, side, agg, opp = T[:, 0], T[:, 1], T[:, 2], T[:, 3]
        say(f'== {w} VWAP ± {k} SD · confirmed touches {len(T)} (short {int((side==-1).sum())}, long {int((side==1).sum())}) · median aggressor volume at the extreme {np.median(agg):.0f} vs {np.median(opp):.0f} · median stop {np.median(T[:, 6]):.2f} pt')
        for ti, t in enumerate(TG):
            R = T[:, 4 + ti]; say(f'  target {t} R')
            groups = [('ALL (reference)', np.ones(len(T), bool), None), ('NOT ABSORBED (ref)', agg < opp, None)] + [(f'ABSORBED ratio ≥ {r}', (agg >= r * opp) & (agg >= 20), r) for r in (1.5, 2.0)]
            allm = [R[(d >= a) & (d <= b)].mean() if ((d >= a) & (d <= b)).any() else float('nan') for a, b in PP]
            for nm, g, r in groups:
                x = R[g]; txt, tt = stat(x); per = [R[g & (d >= a) & (d <= b)] for a, b in PP]
                pm = ' '.join(f'{len(v):3d} {v.mean():+6.3f}' if len(v) else '  0      —' for v in per)
                sh = R[g & (side == -1)]; lg = R[g & (side == 1)]
                line = f'    {nm:20s} | {txt} | A/B/C {pm} | short {len(sh):3d} {(sh.mean() if len(sh) else float("nan")):+6.3f} · long {len(lg):3d} {(lg.mean() if len(lg) else float("nan")):+6.3f}'
                if r is not None:
                    ok = (min(len(v) for v in per) >= 20 and min(v.mean() for v in per) > 0 and tt >= 3.3 and all(per[i].mean() > allm[i] for i in range(3)))
                    npass += bool(ok); pos += bool(len(x) and pf(x) > 1); line += ' | ' + ('PASS' if ok else 'FAIL')
                say(line)
say(); say(f'absorbed cells with PF > 1 after cost: {pos} of 48')
say('Limits: 37 months; GLOBEX contains ASIA and LONDON; the ratio, volume floor, stop and target numbers are mine — he gives none.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 48 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
