import csv, sys, collections, datetime as dt, random
days = collections.OrderedDict()
for r in csv.reader(open(sys.argv[1])):
    if len(r) < 6: continue
    days.setdefault(r[0], []).append((int(float(r[1])), float(r[2]), float(r[3]), float(r[4]), float(r[5])))
COST = 1.5
def run(T, need_straight, minmv, rel):
    """decision at minute T (ET minutes). rel: 'against' = fade the gap toward the prior close; 'with' = go with gap."""
    out, rng, pc, pd = [], [], None, None
    for d, bars in days.items():
        if len(bars) < 330: pc = None; continue
        o, c = bars[0][1], bars[-1][4]; h = max(b[2] for b in bars); l = min(b[3] for b in bars)
        A = sum(rng[-14:]) / 14 if len(rng) >= 14 else None; rng.append(h - l)
        ok = pc is not None and (dt.date.fromisoformat(d) - dt.date.fromisoformat(pd)).days <= 5
        if A and ok:
            gap = (o - pc) / A
            pre = [b for b in bars if b[0] < T]; post = [b for b in bars if b[0] >= T]
            if abs(gap) >= 0.15 and len(pre) >= T - 570 - 3 and post:
                p = pre[-1][4]; hi = max(b[2] for b in pre); lo = min(b[3] for b in pre); r1 = hi - lo
                st = abs(p - o) / r1 if r1 > 0 else 0; mv = abs(p - o) / A
                g = 1 if gap > 0 else -1; fh = 1 if p > o else -1
                unfilled = (lo > pc) if g > 0 else (hi < pc)
                if rel == 'against' and fh == -g and unfilled and (not need_straight or st >= 0.55) and mv >= minmv:
                    dirn = -g; entry = p; target = pc; stop = hi + 0.25 if dirn < 0 else lo - 0.25
                    risk = abs(stop - entry); dist = abs(entry - target)
                    if risk > 0 and dist > 0:
                        res = None
                        for b in post:
                            if dirn < 0:
                                if b[2] >= stop: res = -risk; break
                                if b[3] <= target: res = dist; break
                            else:
                                if b[3] <= stop: res = -risk; break
                                if b[2] >= target: res = dist; break
                        if res is None: res = dirn * (c - entry)
                        filled = (min(b[3] for b in post) <= pc) if g > 0 else (max(b[2] for b in post) >= pc)
                        out.append((d, (res - COST) / risk, res - COST, filled, dist / risk, dist / A))
        pc, pd = c, d
    return out
def era(d): return 0 if d < "2019" else 1 if d < "2023" else 2
def show(name, xs):
    if not xs: print(name, "none"); return
    n = len(xs); m = sum(x[1] for x in xs) / n; sd = (sum((x[1] - m) ** 2 for x in xs) / (n - 1)) ** .5; t = m / (sd / n ** .5)
    yrs = 16.3
    e = " ".join(f"{sum(x[1] for x in xs if era(x[0])==k)/max(1,sum(1 for x in xs if era(x[0])==k)):+.2f}R(n{sum(1 for x in xs if era(x[0])==k)})" for k in range(3))
    print(f"{name:<44} n {n:4} ({n/yrs:4.0f}/yr) gap fills later {100*sum(x[3] for x in xs)/n:4.1f}%  target/risk {sum(x[4] for x in xs)/n:4.2f}  net {m:+.3f} R/trade  t {t:+.2f}  {sum(x[2] for x in xs)/n:+.1f} pts | {e}")
print("FADE THE GAP when the early move is already going against it and the gap is still open. Entry at the decision close, target = prior close, stop = the period's extreme. Cost 1.5 pts.")
for T, nm in ((585, "09:45"), (600, "10:00"), (630, "10:30")):
    show(f"{nm} any path, moved >=0.10", run(T, False, 0.10, 'against'))
    show(f"{nm} straight path, moved >=0.10", run(T, True, 0.10, 'against'))
    show(f"{nm} straight path, moved >=0.25", run(T, True, 0.25, 'against'))
