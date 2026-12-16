#!/usr/bin/env python3
"""or30_box_break_path.py — research/preregistered/2026-12-16_or30_box_break_path.md. Read-only research. → out/or30_box_break_path.txt
The 09:30–10:00 high/low box on NQ and ES, traded on its break ON THE GAP'S SIDE, ONLY ON DAYS THE 10:00 PATH AGREES, with an equal stop and target (1:1), 1-minute bars 2010-07 → today."""
import datetime as dtm, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = f'{ROOT}/research/programs/out/or30_box_break_path.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
TICK = 0.25; XS = (0.25, 0.50, 1.00); WINS = ((41400, 43200), (54000, 57300))     # (last entry, flat) seconds ET
def ymd(d): t = dtm.date(1970, 1, 1) + dtm.timedelta(days=int(d)); return t.year * 10000 + t.month * 100 + t.day
def brk(o, h, l, c, tod, levels, X, last, flat, COST):
    """levels = [(stop-entry price, side)] side +1 buy stop, −1 sell stop; bars from 10:00. Returns [(side, pts)]."""
    out = []; left = list(levels); pos = None; free = 0
    for i in range(len(o)):
        if pos:
            side, ent, stop, tgt = pos
            if tod[i] >= flat: out.append((side, side * (o[i] - ent) - COST)); pos = None; break
            if side == 1:
                if l[i] <= stop: out.append((side, min(o[i], stop) - ent - COST)); pos = None; free = i + 1
                elif h[i] >= tgt + TICK: out.append((side, tgt - ent - COST)); pos = None; free = i + 1
            else:
                if h[i] >= stop: out.append((side, ent - max(o[i], stop) - COST)); pos = None; free = i + 1
                elif l[i] <= tgt - TICK: out.append((side, ent - tgt - COST)); pos = None; free = i + 1
            continue
        if tod[i] >= flat: break
        if tod[i] > last or i < free: continue
        for lv in left:
            p, side = lv
            if (side == 1 and h[i] >= p) or (side == -1 and l[i] <= p):
                left.remove(lv); ent = max(o[i], p) if side == 1 else min(o[i], p); stop = ent - side * X; tgt = ent + side * X
                if (side == 1 and l[i] <= stop) or (side == -1 and h[i] >= stop): out.append((side, -X - COST)); free = i + 1
                else: pos = (side, ent, stop, tgt)
                break
    if pos: out.append((pos[0], pos[0] * (c[-1] - pos[1]) - COST))
    return out
PP = ((20100101, 20181231), (20190101, 20241231), (20250101, 20991231))
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
def mean(x): return float(x.mean()) if len(x) else float('nan')
say(__doc__.strip().splitlines()[0]); npass = pos = 0
for MK, COST in (('NQ', 0.25), ('ES', 0.10)):
    A = np.loadtxt(f'/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache/{MK}.csv', delimiter=',', usecols=(0, 1, 2, 3, 4))
    EP = A[:, 0].astype(np.int64); O, H, L, C = A[:, 1], A[:, 2], A[:, 3], A[:, 4]; TOD = EP % 86400; DAY = EP // 86400
    rng = np.random.default_rng(20261216); cut = np.flatnonzero(np.diff(DAY, prepend=-1) != 0); cut = np.append(cut, len(DAY))
    RES = {(k, X, w): [] for k in ('BOX', 'PLACEBO', 'AGAINST') for X in XS for w in range(2)}; days = 0; used = 0; prev_close = None; hs = []
    for a, b in zip(cut[:-1], cut[1:]):
        t = TOD[a:b]; m = (t >= 34200) & (t < 57600)
        if m.sum() < 350: continue
        i0 = a + int(np.argmax(t >= 34200)); box = (TOD[i0:i0 + 30] < 36000)
        pc = prev_close; j1 = a + int(np.flatnonzero(m)[-1]); prev_close = C[j1]
        if TOD[i0] != 34200 or not box.all() or TOD[i0 + 30] != 36000: continue
        bh, bl = H[i0:i0 + 30].max(), L[i0:i0 + 30].min(); h = bh - bl
        if h < 4 * TICK: continue
        s = slice(i0 + 30, j1 + 1); o, hh, ll, cc, tt = O[s], H[s], L[s], C[s], TOD[s]; d = ymd(DAY[a]); days += 1; hs.append(h)
        gap = 0 if pc is None else (1 if O[i0] > pc else -1)
        u1, u2 = rng.uniform(0.5, 1.5, 2); plc = [(o[0] + u1 * h, 1), (o[0] - u2 * h, -1)]; real = [(bh + TICK, 1), (bl - TICK, -1)]
        if gap == 0: continue
        mv = C[i0 + 29] - O[i0]
        if abs(mv) / h < 0.55 or (1 if mv > 0 else -1) != gap: continue
        used += 1
        plc = [v for v in plc if v[1] == gap]; agn = [(o[0], gap)]; real = [v for v in real if v[1] == gap]
        for X in XS:
            for w, (last, flat) in enumerate(WINS):
                for side, pts in brk(o, hh, ll, cc, tt, real, X * h, last, flat, COST): RES[('BOX', X, w)].append((d, side, pts / (X * h), gap))
                for side, pts in brk(o, hh, ll, cc, tt, agn, X * h, last, flat, COST): RES[('AGAINST', X, w)].append((d, side, pts / (X * h), gap))
                for side, pts in brk(o, hh, ll, cc, tt, plc, X * h, last, flat, COST): RES[('PLACEBO', X, w)].append((d, side, pts / (X * h), gap))
    hs = np.array(hs); say()
    say(f'== {MK} · days with a full box: {days} · path-agree days: {used} · median box height {np.median(hs):.1f} pt (last 250 days {np.median(hs[-250:]):.1f}) · R after {COST} cost · A 2010–18, B 2019–24, C 2025–26')
    say('cell                    |     n |      A      B      C    all  win    PF      t | placebo A/B/C         | long R  short R | market at 10:00 A/B/C | verdict')
    for X in XS:
        for w, nm in enumerate(('entry ≤ 11:30', 'entry ≤ 15:00')):
            T = np.array(RES[('BOX', X, w)], float); P = np.array(RES[('PLACEBO', X, w)], float)
            d, side, r, gap = T[:, 0], T[:, 1], T[:, 2], T[:, 3]; per = [r[(d >= a) & (d <= b)] for a, b in PP]; pl = [P[(P[:, 0] >= a) & (P[:, 0] <= b), 2] for a, b in PP]
            t = float(r.mean() / (r.std(ddof=1) / math.sqrt(len(r))))
            ok = min(len(v) for v in per) >= 30 and min(mean(v) for v in per) > 0 and t >= 3.3 
            npass += 0; pos += pf(r) > 1; G = np.array(RES[('AGAINST', X, w)], float); ag = [G[(G[:, 0] >= a) & (G[:, 0] <= b), 2] for a, b in PP]; ok = ok and all(mean(per[k]) > mean(pl[k]) and mean(per[k]) > mean(ag[k]) for k in range(3)); npass += bool(ok)
            say(f'X {X:.2f} h · {nm} | {len(r):5d} | {mean(per[0]):+6.3f} {mean(per[1]):+6.3f} {mean(per[2]):+6.3f} {r.mean():+6.3f} {100*(r>0).mean():3.0f} % {pf(r):5.2f} {t:+6.2f} | '
                f'{mean(pl[0]):+6.3f} {mean(pl[1]):+6.3f} {mean(pl[2]):+6.3f} | {mean(r[side==1]):+6.3f} {mean(r[side==-1]):+6.3f} | {mean(ag[0]):+6.3f} {mean(ag[1]):+6.3f} {mean(ag[2]):+6.3f}  | {"PASS" if ok else "FAIL"}')
say(); say(f'cells with PF > 1 after cost: {pos} of 12')
say('Limits: 1-minute bars with pessimistic fills (stop first inside a bar and on the entry bar); the bracket sizes are mine.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 12 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
