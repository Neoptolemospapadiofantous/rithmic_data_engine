# metals_reopen_check.py — 2026-11-03: quote-quality check of the 18:00 ET reopen for the METALS lane (audit note: gold's
# 18:00->03:00 drift sits mostly in the first 30 min after the reopen). HistData bars are BID only, so the spread itself is not
# visible; this reports what is: bar presence, mean 1-min range, and the share of the overnight move (18:00->08:20) that is
# already made by 18:30. DIAGNOSTIC ONLY — no verdict is changed by it. usage: python3 metals_reopen_check.py DATA_DIR
import sys, os, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from metals_sim import *
G, A = pickle.load(open(f'{S}/built.pkl', 'rb'))
for d in (G, A):
    k = np.where(d['good'])[0]; rng = (d['H'][k] - d['L'][k]) / d['atr'][k][:, None]
    pres = ~np.isnan(d['C'][k])
    base = np.nanmean(rng[:, off(3, 0):off(8, 0)])
    print(f"{d['p']}: mean 1-min range / ATR, 03:00-08:00 baseline {base:.4f}")
    for lo, hi, nm in ((0, 1, '18:00'), (1, 5, '18:01-04'), (5, 15, '18:05-14'), (15, 30, '18:15-29'), (30, 60, '18:30-59'), (off(8, 20), off(8, 21), '08:20')):
        print(f"   {nm:9s} range x{np.nanmean(rng[:, lo:hi]) / base:5.2f}  bars present {pres[:, lo:hi].mean():.1%}")
    o0 = np.array([opn(d, j, 0) for j in k]); o30 = np.array([opn(d, j, 30) for j in k]); o860 = np.array([opn(d, j, 860) for j in k])
    m = ~np.isnan(o0 + o30 + o860)
    tot = (o860 - o0)[m] / d['atr'][k][m]; first = (o30 - o0)[m] / d['atr'][k][m]
    print(f"   overnight 18:00->08:20: mean {tot.mean():+.4f} ATR; 18:00->18:30 part mean {first.mean():+.4f} ATR; "
          f"corr(first30, total) {np.corrcoef(first, tot)[0, 1]:+.2f}; |first30| mean {np.abs(first).mean():.3f} vs |total| {np.abs(tot).mean():.3f}")
    for y0, y1 in ((2010, 2017), (2018, 2024), (2025, 2026)):
        yy = np.array([int(str(d['dates'][j])[:4]) for j in k])[m]; s = (yy >= y0) & (yy <= y1)
        print(f"     {y0}-{y1}: 18:00->18:30 mean {first[s].mean():+.4f}  18:30->08:20 mean {(tot - first)[s].mean():+.4f} ATR (n {s.sum()})")
