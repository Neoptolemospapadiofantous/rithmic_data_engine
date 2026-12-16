#!/usr/bin/env python3
"""or30_box_fade_es.py — research/preregistered/2026-12-16_or30_box_fade_es.md. Read-only research. → out/or30_box_fade_es.txt
The 09:30–10:00 high/low box on ES, faded at its edges with an equal stop and target (1:1), 1-minute bars 2010-07 → today."""
import datetime as dtm, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = f'{ROOT}/research/programs/out/or30_box_fade_es.txt'; LN = []
def say(s=''): LN.append(s); print(s, flush=True)
A = np.loadtxt('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache/ES.csv', delimiter=',', usecols=(0, 1, 2, 3, 4))
EP = A[:, 0].astype(np.int64); O, H, L, C = A[:, 1], A[:, 2], A[:, 3], A[:, 4]; TOD = EP % 86400; DAY = EP // 86400
TICK = 0.25; COST = 0.10; XS = (0.25, 0.50, 1.00); WINS = ((41400, 43200), (54000, 57300))     # (last entry, flat) seconds ET
def ymd(d): t = dtm.date(1970, 1, 1) + dtm.timedelta(days=int(d)); return t.year * 10000 + t.month * 100 + t.day
def fade(o, h, l, c, tod, levels, X, last, flat):
    """levels = [(price, side)] side −1 sell at the level, +1 buy; bars from 10:00. Returns [(side, pts)]."""
    out = []; left = list(levels); pos = None; free = 0
    for i in range(len(o)):
        if pos:
            side, ent, stop, tgt = pos
            if tod[i] >= flat: out.append((side, side * (o[i] - ent) - COST)); pos = None; break
            if side == -1:
                if h[i] >= stop: out.append((side, ent - max(o[i], stop) - COST)); pos = None; free = i + 1
                elif l[i] <= tgt - TICK: out.append((side, X - COST)); pos = None; free = i + 1
            else:
                if l[i] <= stop: out.append((side, min(o[i], stop) - ent - COST)); pos = None; free = i + 1
                elif h[i] >= tgt + TICK: out.append((side, X - COST)); pos = None; free = i + 1
            continue
        if tod[i] >= flat: break
        if tod[i] > last or i < free: continue
        for lv in left:
            p, side = lv
            if (side == -1 and h[i] >= p + TICK) or (side == 1 and l[i] <= p - TICK):
                if (side == -1 and o[i] > p) or (side == 1 and o[i] < p): left.remove(lv); break      # opened through the level: no resting fill at the level
                left.remove(lv); stop = p + X if side == -1 else p - X; tgt = p - X if side == -1 else p + X
                if (side == -1 and h[i] >= stop) or (side == 1 and l[i] <= stop): out.append((side, -X - COST)); free = i + 1
                else: pos = (side, p, stop, tgt)
                break
    if pos: out.append((pos[0], pos[0] * (c[-1] - pos[1]) - COST))
    return out
rng = np.random.default_rng(20261216)
cut = np.flatnonzero(np.diff(DAY, prepend=-1) != 0); cut = np.append(cut, len(DAY))
RES = {(k, X, w): [] for k in ('BOX', 'PLACEBO') for X in XS for w in range(2)}; days = 0; prev_close = None; hs = []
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
    u1, u2 = rng.uniform(0.5, 1.5, 2); plc = [(o[0] + u1 * h, -1), (o[0] - u2 * h, 1)]
    for X in XS:
        for w, (last, flat) in enumerate(WINS):
            for side, pts in fade(o, hh, ll, cc, tt, [(bh, -1), (bl, 1)], X * h, last, flat): RES[('BOX', X, w)].append((d, side, pts / (X * h), gap))
            for side, pts in fade(o, hh, ll, cc, tt, plc, X * h, last, flat): RES[('PLACEBO', X, w)].append((d, side, pts / (X * h), gap))
PP = ((20100101, 20181231), (20190101, 20241231), (20250101, 20991231))
def pf(x): g = x[x > 0].sum(); l = -x[x < 0].sum(); return g / l if l > 0 else float('nan')
def mean(x): return float(x.mean()) if len(x) else float('nan')
say(__doc__.strip().splitlines()[0]); hs = np.array(hs)
say(f'days with a full box: {days} · median box height {np.median(hs):.1f} pt (last 250 days {np.median(hs[-250:]):.1f}) · R after 0.10 cost · A 2010–18, B 2019–24, C 2025–26')
say(); say('cell                    |     n |      A      B      C    all  win    PF      t | placebo A/B/C         | short R  long R | gap side / against | verdict')
npass = pos = 0
for X in XS:
    for w, nm in enumerate(('entry ≤ 11:30, flat 12:00', 'entry ≤ 15:00, flat 15:55')):
        T = np.array(RES[('BOX', X, w)], float); P = np.array(RES[('PLACEBO', X, w)], float)
        d, side, r, gap = T[:, 0], T[:, 1], T[:, 2], T[:, 3]; per = [r[(d >= a) & (d <= b)] for a, b in PP]; pl = [P[(P[:, 0] >= a) & (P[:, 0] <= b), 2] for a, b in PP]
        t = float(r.mean() / (r.std(ddof=1) / math.sqrt(len(r))))
        ok = min(len(v) for v in per) >= 30 and min(mean(v) for v in per) > 0 and t >= 3.1 and all(mean(per[k]) > mean(pl[k]) for k in range(3))
        npass += bool(ok); pos += pf(r) > 1; ws = side == gap                      # a fade on the gap's side = long at the low after a gap up, short at the high after a gap down
        say(f'X {X:.2f} h · {nm[:13]} | {len(r):5d} | {mean(per[0]):+6.3f} {mean(per[1]):+6.3f} {mean(per[2]):+6.3f} {r.mean():+6.3f} {100*(r>0).mean():3.0f} % {pf(r):5.2f} {t:+6.2f} | '
            f'{mean(pl[0]):+6.3f} {mean(pl[1]):+6.3f} {mean(pl[2]):+6.3f} | {mean(r[side==-1]):+6.3f} {mean(r[side==1]):+6.3f} | {mean(r[ws]):+6.3f} / {mean(r[~ws & (gap != 0)]):+6.3f}    | {"PASS" if ok else "FAIL"}')
say(); say(f'cells with PF > 1 after cost: {pos} of 6')
say('Limits: 1-minute bars with pessimistic fills (through-by-a-tick limits, stop first inside a bar); the bracket sizes are mine.')
say('A pass is a candidate for a forward record, never a rule change.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 6 cells pass')
open(OUT, 'w').write('\n'.join(LN) + '\n')
