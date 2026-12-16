#!/usr/bin/env python3
"""or30_box_trades.py — trade list of the 09:30–10:00 box tests of 2026-12-16 (or30_box_fade / _break / _break_gap / _break_path), NQ,
last entry 11:30, flat 12:00, X = 0.50 h and 1.00 h. Not a new test: the same rules with every trade written out, and the trade count and
mean R checked against the four result files. → out/or30_box_trades.csv"""
import datetime as dtm, os, re
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OD = f'{ROOT}/research/programs/out'
A = np.loadtxt('/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3, 4))
A = A[A[:, 0] < 1797379200]                                        # the bars the four tests saw (to 2026-12-15)
EP = A[:, 0].astype(np.int64); O, H, L, C = A[:, 1], A[:, 2], A[:, 3], A[:, 4]; TOD = EP % 86400; DAY = EP // 86400
TICK = 0.25; COST = 0.25; LAST, FLAT = 41400, 43200
def ymd(d): t = dtm.date(1970, 1, 1) + dtm.timedelta(days=int(d)); return t.year * 10000 + t.month * 100 + t.day
def run(o, h, l, c, tod, levels, X, fade):
    """fade: limit at the level (one tick through), side = the trade's side. break: stop entry at the level. Same logic as the tests."""
    out = []; left = list(levels); pos = None; free = 0
    for i in range(len(o)):
        if pos:
            side, ent, stop, tgt, ei = pos
            if tod[i] >= FLAT: out.append((side, ei, ent, stop, tgt, i, o[i], 'flat 12:00')); pos = None; break
            if (side == 1 and l[i] <= stop) or (side == -1 and h[i] >= stop):
                xp = min(o[i], stop) if side == 1 else max(o[i], stop); out.append((side, ei, ent, stop, tgt, i, xp, 'stop')); pos = None; free = i + 1
            elif (side == 1 and h[i] >= tgt + TICK) or (side == -1 and l[i] <= tgt - TICK):
                out.append((side, ei, ent, stop, tgt, i, tgt, 'target')); pos = None; free = i + 1
            continue
        if tod[i] >= FLAT: break
        if tod[i] > LAST or i < free: continue
        for lv in left:
            p, side = lv
            if fade:
                if not ((side == -1 and h[i] >= p + TICK) or (side == 1 and l[i] <= p - TICK)): continue
                left.remove(lv)
                if (side == -1 and o[i] > p) or (side == 1 and o[i] < p): break
                ent = p
            else:
                if not ((side == 1 and h[i] >= p) or (side == -1 and l[i] <= p)): continue
                left.remove(lv); ent = max(o[i], p) if side == 1 else min(o[i], p)
            stop = ent - side * X; tgt = ent + side * X
            if (side == 1 and l[i] <= stop) or (side == -1 and h[i] >= stop): out.append((side, i, ent, stop, tgt, i, stop, 'stop on the entry bar')); free = i + 1
            else: pos = (side, ent, stop, tgt, i)
            break
    if pos: out.append((pos[0], pos[4], pos[1], pos[2], pos[3], len(o) - 1, c[-1], 'end of data'))
    return out
hm = lambda s: f'{int(s) // 3600:02d}:{int(s) % 3600 // 60:02d}'
cut = np.flatnonzero(np.diff(DAY, prepend=-1) != 0); cut = np.append(cut, len(DAY)); prev_close = None; ROWS = []
for a, b in zip(cut[:-1], cut[1:]):
    t = TOD[a:b]; m = (t >= 34200) & (t < 57600)
    if m.sum() < 350: continue
    i0 = a + int(np.argmax(t >= 34200)); box = (TOD[i0:i0 + 30] < 36000)
    pc = prev_close; j1 = a + int(np.flatnonzero(m)[-1]); prev_close = C[j1]
    if TOD[i0] != 34200 or not box.all() or TOD[i0 + 30] != 36000: continue
    bh, bl = H[i0:i0 + 30].max(), L[i0:i0 + 30].min(); h = bh - bl
    if h < 4 * TICK: continue
    s = slice(i0 + 30, j1 + 1); o, hh, ll, cc, tt = O[s], H[s], L[s], C[s], TOD[s]; d = ymd(DAY[a])
    gap = 0 if pc is None else (1 if O[i0] > pc else -1); mv = C[i0 + 29] - O[i0]
    path = gap != 0 and abs(mv) / h >= 0.55 and (1 if mv > 0 else -1) == gap
    brk = [(bh + TICK, 1), (bl - TICK, -1)]
    sets = [('FADE', [(bh, -1), (bl, 1)], True), ('BREAK', brk, False)]
    if gap: sets.append(('BREAK_GAP_SIDE', [v for v in brk if v[1] == gap], False))
    if path: sets.append(('BREAK_GAP_SIDE_PATH_AGREE', [v for v in brk if v[1] == gap], False))
    for X in (0.5, 1.0):
        for nm, lv, fd in sets:
            for side, ei, ent, stop, tgt, xi, xp, why in run(o, hh, ll, cc, tt, lv, X * h, fd):
                pts = side * (xp - ent) - COST
                if why == 'target': pts = X * h - COST
                ROWS.append((nm, d, 'long' if side == 1 else 'short', X, bh, bl, 'up' if gap == 1 else 'down' if gap == -1 else '', hm(tt[ei]), ent, stop, tgt, hm(tt[xi]), xp, why, round(pts, 2), round(pts / (X * h), 4)))
with open(f'{OD}/or30_box_trades.csv', 'w') as f:
    f.write('variant,date,side,bracket_x_box,box_high,box_low,gap,entry_time,entry,stop,target,exit_time,exit,exit_reason,points_net,R_net\n')
    for r in ROWS: f.write(','.join(str(x) for x in r) + '\n')
# check against the result files (X, 'entry ≤ 11:30' row of the NQ block: n and pooled mean R)
SRC = dict(FADE='or30_box_fade.txt', BREAK='or30_box_break.txt', BREAK_GAP_SIDE='or30_box_break_gap.txt', BREAK_GAP_SIDE_PATH_AGREE='or30_box_break_path.txt')
for nm, fn in SRC.items():
    txt = open(f'{OD}/{fn}').read().split('== ES')[0]
    for X in (0.5, 1.0):
        ln = [l for l in txt.splitlines() if l.startswith(f'X {X:.2f} h') and '11:30' in l][0].split('|')
        n0 = int(ln[1]); r0 = float(ln[2].split()[3]); mine = [r[-1] for r in ROWS if r[0] == nm and r[3] == X]
        print(f'{nm:26s} X {X}: {len(mine)} trades, mean R {np.mean(mine):+.3f} · result file {n0}, {r0:+.3f} · {"MATCH" if len(mine) == n0 and abs(np.mean(mine) - r0) < 0.0006 else "DIFFERENT"}')
print(len(ROWS), 'rows →', f'{OD}/or30_box_trades.csv')
