#!/usr/bin/env python3
"""2026-11-03 h100 lane 61-90 (#82 inside day, #88 NR7): build per-session day flags from the NQ 1m cache and write them as
`events.csv` ("YYYYMMDD,earn") into scratch edge_lab data dirs, so the spec variable `earn` reads "the PRIOR RTH session was an
inside day" (dir id/) or "...was an NR7 day" (dir nr7/). Every other cache file is symlinked. Read-only on the cache.
Pre-registration: research/preregistered/2026-11-03_h100_vwap_reversal_continuation.md.
usage: h100_dayflags.py OUTROOT   → OUTROOT/id, OUTROOT/nr7 (+ a count summary on stdout)"""
import os, sys, datetime as dt
CACHE = "data/edge_lab/cache"
out = sys.argv[1]
hi, lo, order = {}, {}, []
with open(f"{CACHE}/NQ.csv") as f:
    for line in f:
        p = line.split(",", 5)
        ts = int(p[0]); m = (ts // 60) % 1440
        if m < 570 or m >= 960: continue          # RTH 09:30-15:59 ET (epochs are ET wall clock)
        d = (ts // 86400)
        h, l = float(p[2]), float(p[3])
        if d not in hi: hi[d], lo[d] = h, l; order.append(d)
        else:
            if h > hi[d]: hi[d] = h
            if l < lo[d]: lo[d] = l
order.sort()
def ymd(d): return (dt.date(1970, 1, 1) + dt.timedelta(days=d)).strftime("%Y%m%d")
def wkdays_between(a, b):   # trading days strictly between two dates (Mon-Fri only), for the "consecutive sessions" check
    return sum(1 for k in range(a + 1, b) if (dt.date(1970, 1, 1) + dt.timedelta(days=k)).weekday() < 5)
inside, nr7 = [], []
for i in range(1, len(order)):
    d = order[i]
    if i + 1 >= len(order): break
    nxt = order[i + 1]
    # flag the NEXT session; require d-1 → d → next to be consecutive weekdays in the data (≤ 1 missing weekday = a holiday)
    if wkdays_between(order[i - 1], d) > 1 or wkdays_between(d, nxt) > 1: continue
    if hi[d] < hi[order[i - 1]] and lo[d] > lo[order[i - 1]]: inside.append(nxt)
    if i >= 6 and all(wkdays_between(order[k - 1], order[k]) <= 1 for k in range(i - 5, i + 1)):
        rng = [hi[order[k]] - lo[order[k]] for k in range(i - 6, i + 1)]
        if rng[-1] < min(rng[:-1]): nr7.append(nxt)
for name, days in (("id", inside), ("nr7", nr7)):
    dd = os.path.join(out, name); os.makedirs(dd, exist_ok=True)
    for fn in os.listdir(CACHE):
        if fn == "events.csv" or fn.endswith(".tmp"): continue
        dst = os.path.join(dd, fn)
        if not os.path.lexists(dst): os.symlink(os.path.abspath(os.path.join(CACHE, fn)), dst)
    with open(os.path.join(dd, "events.csv"), "w") as g:
        for d in days: g.write(f"{ymd(d)},earn\n")
    yrs = {}
    for d in days: yrs[ymd(d)[:4]] = yrs.get(ymd(d)[:4], 0) + 1
    print(f"{name}: {len(days)} flagged sessions of {len(order)}; per year {dict(sorted(yrs.items()))}")
