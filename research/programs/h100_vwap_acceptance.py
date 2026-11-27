#!/usr/bin/env python3
"""2026-11-03 h100 #69 (descriptive, no trade rule): does the time NQ spends on one side of the RTH VWAP in the first hour
(09:30-10:29, share of 1-min closes above the VWAP as of that bar) predict the side of VWAP the session closes on (15:59 close vs
the final VWAP), and the close vs the 10:30 price? Compared with the plain base rate "side of VWAP at the 10:29 close".
Pre-registration: research/preregistered/2026-11-03_h100_vwap_reversal_continuation.md. Reads data/edge_lab/cache/NQ.csv
(ET wall-clock epochs). Output: research/programs/out/h100_vwap_acceptance.txt"""
import datetime as dt
sess = {}
with open("data/edge_lab/cache/NQ.csv") as f:
    for line in f:
        p = line.split(",")
        ts = int(p[0]); m = (ts // 60) % 1440
        if m < 570 or m >= 960: continue
        d = ts // 86400
        sess.setdefault(d, []).append((m, float(p[2]), float(p[3]), float(p[4]), float(p[5])))
rows = []
for d, bars in sess.items():
    bars.sort()
    if len(bars) < 360 or bars[0][0] != 570: continue
    pv = vv = 0.0; above = n1 = 0; vw1030 = c1030 = None
    for (m, h, l, c, v) in bars:
        pv += (h + l + c) / 3 * v; vv += v
        vw = pv / vv if vv > 0 else c
        if m < 630:
            n1 += 1; above += c > vw
            if m == 629: vw1030, c1030 = vw, c
    if vw1030 is None or n1 < 50: continue
    last = bars[-1]
    if last[0] < 955: continue
    rows.append((dt.date(1970, 1, 1) + dt.timedelta(days=d), above / n1, c1030 > vw1030, last[3] > pv / vv, last[3] > c1030))
out = []
def rep(title, rs):
    out.append(f"\n{title}: {len(rs)} sessions")
    base = sum(r[3] for r in rs) / len(rs)
    out.append(f"  unconditional: close above VWAP {100*base:.1f} %, close above the 10:30 price {100*sum(r[4] for r in rs)/len(rs):.1f} %")
    same = sum((r[2] == r[3]) for r in rs) / len(rs)
    out.append(f"  base rate: close on the SAME side of VWAP as at 10:29  {100*same:.1f} %")
    out.append("  first-hour share above VWAP | sessions | close above VWAP | close above 10:30 price | close on the majority side")
    for lo_, hi_ in ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.01)):
        b = [r for r in rs if lo_ <= r[1] < hi_]
        if not b: continue
        maj = sum((r[3] == (r[1] >= .5)) for r in b) / len(b)
        out.append(f"  {int(lo_*100):3d}-{min(100,int(hi_*100)):3d} %                    | {len(b):8d} | {100*sum(r[3] for r in b)/len(b):15.1f} % | {100*sum(r[4] for r in b)/len(b):22.1f} % | {100*maj:.1f} %")
    # does share add anything beyond the 10:29 side? split the extreme buckets by the 10:29 side
    for side in (True, False):
        b = [r for r in rs if r[2] == side]
        hi_s = [r for r in b if (r[1] >= .8 if side else r[1] < .2)]; mid_s = [r for r in b if (.2 <= r[1] < .8)]
        if hi_s and mid_s:
            f = lambda x: 100 * sum(r[3] == side for r in x) / len(x)
            out.append(f"  10:29 {'above' if side else 'below'} VWAP: same-side close when the first hour was ≥ 80 % on that side {f(hi_s):.1f} % (n {len(hi_s)}) vs 20-80 % {f(mid_s):.1f} % (n {len(mid_s)})")
rep("2010-07 → 2024-12", [r for r in rows if r[0].year <= 2024])
rep("2025-01 → 2026-10 (holdout era)", [r for r in rows if r[0].year >= 2025])
txt = "h100 #69 — first-hour VWAP acceptance vs the close side (NQ RTH, 1-min, RTH-anchored VWAP of typical price)\n" + "\n".join(out)
open("research/programs/out/h100_vwap_acceptance.txt", "w").write(txt + "\n"); print(txt)
