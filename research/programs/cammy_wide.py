#!/usr/bin/env python3
"""cammy_wide.py — research/preregistered/2026-11-09_cammy_wide_stop.md. Read-only.
Cammy zones (cammy_grid.build, tolerance 0.05, NY) with stops 0.30/0.50/0.75 ATR beyond the zone. Env SYM=ES|NQ (SESS forced NY)."""
import math, os, statistics as st, sys
os.environ['SESS'] = 'NY'
import numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import cammy_grid as K
K.TOLS = (0.05,)
SYM = K.SYM; rng = np.random.default_rng(20261109)
SBS = (0.20, 0.30, 0.50, 0.75); TGTS = ('1R', '1.5R', '2R', 'T2'); JUDGED = (0.30, 0.50, 0.75)
ERAS = ((2010, 2018), (2019, 2022), (2023, 2026))

def stop_for(side, lo, hi, sb, atr):
    return (lo - sb * atr) if side == 1 else (hi + sb * atr)

def main():
    days, ev = K.build(); E = ev[0.05]
    years = [d // 10000 for d, *_ in days]; nyrs = (days[-1][0] - days[0][0]) / 10000
    print(f'{SYM} NY: {len(days)} sessions {days[0][0]}..{days[-1][0]}, {len(E)} touch events (tol 0.05)')
    for grade, shelf, label in ((3, True, 'PRIMARY grade A, shelf on'), (2, True, 'info: grade B+, shelf on'), (3, False, 'info: grade A, shelf off')):
        keep = [j for j, e in enumerate(E) if e[3] >= grade and (not shelf or not e[6])]
        print(f'\n== {label} ({len(keep)} events) ==')
        for sb in SBS:
            for tk in TGTS:
                tr = []; cur = None; busy = -1; cnt = 0
                for j in keep:
                    di, m, side, g, lo, hi, sh, k1, k2, lv = E[j]
                    if di != cur: cur, busy, cnt = di, -1, 0
                    if cnt >= 3 or m <= busy: continue
                    d, atr, h, l, c = days[di]; px = hi if side == 1 else lo; stop = stop_for(side, lo, hi, sb, atr)
                    net, R, ex = K.outcome(h, l, c, m, side, px, stop, tk, lv); busy = ex; cnt += 1
                    Rd = abs(px - stop); fR = K.outcome(h, l, c, m, -side, px, px + side * Rd, tk, lv)[1]
                    tr.append((years[di], R, net * 479.0 / atr, fR))
                if len(tr) < 10: print(f'  stop {sb:.2f} {tk:>4}: n {len(tr)}'); continue
                R = np.array([t[1] for t in tr]); P = np.array([t[2] for t in tr]); F = np.array([t[3] for t in tr])
                pf = R[R > 0].sum() / max(1e-9, -R[R < 0].sum()); t_ = R.mean() / (R.std(ddof=1) / math.sqrt(len(R)))
                er = [np.mean([t[1] for t in tr if a <= t[0] <= b] or [np.nan]) for a, b in ERAS]
                en = [sum(1 for t in tr if a <= t[0] <= b) for a, b in ERAS]
                draws = np.array([np.where(rng.random(len(R)) < 0.5, R, F).mean() for _ in range(1000)]); ctl = float((draws < R.mean()).mean())
                w = R[R > 0]; lo_ = R[R <= 0]; nyr = len(R) / nyrs
                ok = sb in JUDGED and all(x > 0 for x in er) and t_ >= 3 and pf >= 1.2 and nyr >= 20 and ctl >= 0.996
                print(f'  stop {sb:.2f} {tk:>4}: n {len(R)} ({nyr:.1f}/yr) win {(R > 0).mean():.0%} avgW {w.mean() if len(w) else 0:+.2f} avgL {lo_.mean() if len(lo_) else 0:+.2f} '
                      f'| net R {R.mean():+.3f} t {t_:+.2f} PF {pf:.2f} | eras {er[0]:+.3f}({en[0]}) {er[1]:+.3f}({en[1]}) {er[2]:+.3f}({en[2]}) '
                      f'| 2019-26 {np.mean([t[1] for t in tr if t[0] >= 2019] or [np.nan]):+.3f} | ctl {ctl:.1%} | {P.mean():+.2f} pts/trade today '
                      f'({P.mean() * (20 if SYM == "NQ" else 50):+.0f} $/contract) {"PASS" if ok else ("FAIL" if sb in JUDGED else "ref")}')
                if label.startswith('PRIMARY') and sb in JUDGED:
                    yy = sorted({t[0] for t in tr})
                    print('      per year: ' + ' '.join(f'{y % 100:02d}:{np.mean([t[1] for t in tr if t[0] == y]):+.2f}/{sum(1 for t in tr if t[0] == y)}' for y in yy))

if __name__ == '__main__':
    main()
