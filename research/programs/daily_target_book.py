#!/usr/bin/env python3
"""daily_target_book.py — research/preregistered/2026-11-11_daily_target_book.md. Read-only research.
Founder: "as many high win rate days as possible. treat each day for like a 100-500 usd days. for the gap as well." Every validated day
setup (10:00 momentum, ORB 15 gap side, gap retest, weakness × VIX) with a fixed $ target / stop, one trade, done; and the book of them
(first trigger owns the day). → out/daily_target_book.txt"""
import sys, csv, numpy as np
from datetime import datetime
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import m10_validate as V
ROOT = '/home/theone/Desktop/rithmic_engine'
OUT = f'{ROOT}/research/programs/out/daily_target_book.txt'
PV, COST, TICK = 20.0, 0.25, 0.25
TGT = [100, 200, 300, 500]; SM = [1, 2, 3]
PER = {'2011-19': (20110101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231)}
L = []
def say(s=''): L.append(s); print(s, flush=True)


def vix_closes():
    out = []
    for r in csv.reader(open(f'{ROOT}/data/regime/VIX_History.csv')):
        try: out.append((int(datetime.strptime(r[0], '%m/%d/%Y').strftime('%Y%m%d')), float(r[4])))
        except (ValueError, IndexError): pass
    return sorted(out)


def entries(D):
    """→ {day: [(setup, entry_bar_index, fill, side)]} using only information available at each entry."""
    vx = vix_closes(); import bisect
    vd = [x[0] for x in vx]
    E = {}
    for n, d in enumerate(D):
        if n == 0: continue
        p = D[n - 1]; mm = d['mm']; o, h, l, c = d['o'], d['h'], d['l'], d['c']
        ev = []
        s, _ = V.side(d)                                                     # M10
        k = np.flatnonzero(mm == 30)
        if s and len(k): ev.append(('M10', int(k[0]), o[int(k[0])], s))
        gap = o[0] - p['c'][-1]; g = int(np.sign(gap)) if abs(gap) >= 0.1 * d['atr'] else 0
        rng = np.flatnonzero(mm < 15)
        if g and len(rng) == 15:                                             # ORB 15 gap side
            hi, lo = h[rng].max(), l[rng].min(); trig = hi + TICK if g > 0 else lo - TICK
            for i in np.flatnonzero((mm >= 15) & (mm < 120)):
                if (g > 0 and h[i] >= trig) or (g < 0 and l[i] <= trig):
                    ev.append(('ORB', int(i), max(trig, o[i]) if g > 0 else min(trig, o[i]), g)); break
            for q in range(5, 270, 5):                                       # gap retest: 5m bars [q, q+5) from 09:35, decide at the close
                b = np.flatnonzero((mm >= q) & (mm < q + 5))
                if len(b) < 5: continue
                bl, bh, bc = l[b].min(), h[b].max(), c[b[-1]]
                if (g > 0 and bl <= hi and bc > hi) or (g < 0 and bh >= lo and bc < lo):
                    nx = np.flatnonzero(mm == q + 5)
                    if len(nx): ev.append(('GR', int(nx[0]), o[int(nx[0])], g))
                    break
        ph, pl, pc = p['h'].max(), p['l'].min(), p['c'][-1]                  # weakness × VIX
        ibs = (pc - pl) / (ph - pl) if ph > pl else 0.5
        j = bisect.bisect_left(vd, d['day']) - 1
        if j >= 0 and ibs <= 0.3 and vx[j][1] >= 20: ev.append(('WV', 0, o[0], 1))
        E[d['day']] = (d, ev)
    return E


def exit_pnl(d, j0, fill, s, tp_pts, sp_pts):
    o, h, l, c, mm = d['o'], d['h'], d['l'], d['c'], d['mm']
    sp = fill - s * sp_pts; tp = fill + s * tp_pts
    end = np.flatnonzero(mm >= 384); end = int(end[0]) if len(end) else len(mm) - 1
    for i in range(j0, end + 1):
        if (s > 0 and l[i] <= sp) or (s < 0 and h[i] >= sp):
            xp = sp if i == j0 else (min(sp, o[i]) if s > 0 else max(sp, o[i])); return (s * (xp - fill) - COST) * PV
        if (s > 0 and h[i] >= tp) or (s < 0 and l[i] <= tp): return (tp_pts - COST) * PV
    return (s * (c[end] - fill) - COST) * PV


def stats(v):
    v = np.array(v)
    if len(v) < 3: return None
    eq = np.cumsum(v)
    return dict(n=len(v), g=100 * (v > 0).mean(), m=v.mean(), t=v.mean() / (v.std(ddof=1) / np.sqrt(len(v))), worst=v.min(),
                dd=float((np.maximum.accumulate(eq) - eq).max()))


def main():
    D = V.days_of(f'{V.FILLED}/NQ.csv', 'NQ'); E = entries(D)
    sess = {p: sum(1 for k in E if lo <= k <= hi) for p, (lo, hi) in PER.items()}
    cnt = {}
    for k, (d, ev) in E.items():
        for e in ev: cnt[e[0]] = cnt.get(e[0], 0) + 1
    say(f'daily $-target book — {len(E)} sessions; setup days: ' + ', '.join(f'{k} {v}' for k, v in sorted(cnt.items())) + ' · 1 NQ, $5')
    rng = np.random.default_rng(4)
    for setup in ('M10', 'ORB', 'GR', 'WV', 'BOOK'):
        say(f'== {setup}')
        for T in TGT:
            tp = T / PV + COST
            for m in SM:
                sp = tp * m; rows = []; ctl_in = []
                for k, (d, ev) in E.items():
                    if setup == 'BOOK':
                        if not ev: continue
                        e = min(ev, key=lambda x: x[1])
                    else:
                        e = next((x for x in ev if x[0] == setup), None)
                        if e is None: continue
                    rows.append((k, exit_pnl(d, e[1], e[2], e[3], tp, sp))); ctl_in.append((k, d, e))
                ctl = [np.mean([exit_pnl(d, e[1], e[2], int(rng.choice([1, -1])), tp, sp) for k, d, e in ctl_in if 20200101 <= k]) for _ in range(200)]
                p95 = float(np.percentile(ctl, 95)); line = []; ok = True
                for p, (lo, hi) in PER.items():
                    s = stats([x for kk, x in rows if lo <= kk <= hi])
                    if s is None: line.append(f'{p}: —'); ok = False; continue
                    line.append(f"{p}: {s['n']:4d}d ({100 * s['n'] / sess[p]:3.0f}%) green {s['g']:4.1f}% {s['m']:+6.0f} $/d t {s['t']:+5.2f} worst {s['worst']:+5,.0f} DD {s['dd']:6,.0f}")
                    if p == '2020-26':
                        ok = ok and s['g'] >= 65 and s['m'] > 0 and s['t'] >= 2 and s['m'] > p95 and (setup != 'BOOK' or 100 * s['n'] / sess[p] >= 50)
                    if p == '2011-19': ok = ok and s['m'] > 0
                say(f"  ${T:3d} target, stop {m}x ({sp:5.2f} pts) | " + ' | '.join(line) + f' | coin p95 {p95:+.0f} | {"GOOD" if ok else "no"}')
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
