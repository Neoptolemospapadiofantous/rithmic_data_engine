"""Sensitivity + control checks for the 2026-11-18 gap / first-hour / macro tables. python3 validate.py <nq_rth.csv> <VIX csv>"""
import csv, sys, collections, datetime as dt, bisect, random
random.seed(1)
vix = {}
for r in csv.reader(open(sys.argv[2])):
    try: vix[dt.datetime.strptime(r[0], "%m/%d/%Y").date().isoformat()] = float(r[4])
    except Exception: pass
vd = sorted(vix)
days = collections.OrderedDict()
for r in csv.reader(open(sys.argv[1])):
    if len(r) < 6: continue
    days.setdefault(r[0], []).append((int(float(r[1])), float(r[2]), float(r[3]), float(r[4]), float(r[5])))
def third_friday(y, m):
    d = dt.date(y, m, 1); d += dt.timedelta(days=(4 - d.weekday()) % 7); return d + dt.timedelta(days=14)
roll = set()
for y in range(2010, 2027):
    for m in (3, 6, 9, 12):
        f = third_friday(y, m)
        for k in range(-6, 5): roll.add((f + dt.timedelta(days=k)).isoformat())      # the week before expiry to the Tuesday after
def build(exclude):
    rng, closes, rows, pc, pd, since_hole = [], [], [], None, None, 999
    for d, b in days.items():
        if len(b) < 330: pc = None; continue
        o, c = b[0][1], b[-1][4]; h = max(x[2] for x in b); l = min(x[3] for x in b)
        A = sum(rng[-14:]) / 14 if len(rng) >= 14 else None
        if pd and (dt.date.fromisoformat(d) - dt.date.fromisoformat(pd)).days > 10: since_hole = 0
        ok = pc is not None and (dt.date.fromisoformat(d) - dt.date.fromisoformat(pd)).days <= 5
        i = bisect.bisect_left(vd, d)
        skip = ("roll" in exclude and d in roll) or ("hole" in exclude and since_hole < 200)
        if A and ok and len(closes) >= 200 and i >= 1 and not skip:
            fh = [x for x in b if x[0] < 630]; p = fh[-1][4]; r1 = max(x[2] for x in fh) - min(x[3] for x in fh)
            pre = [x for x in b if x[0] < 600]; p10 = pre[-1][4]; r10 = max(x[2] for x in pre) - min(x[3] for x in pre)
            gap = (o - pc) / A; st = abs(p - o) / r1 if r1 else 0
            rows.append(dict(d=d, gap=gap, straight=st >= 0.55 and abs(p - o) / A >= 0.25, side=(c - o) * (p - o) > 0, fhd=1 if p > o else -1,
                             filled=(l <= pc) if gap > 0 else (h >= pc), rngpct=100 * (h - l) / o, up=c > o, v=vix[vd[i - 1]],
                             wk=100 * (closes[-1] - closes[-6]) / closes[-6], a200=closes[-1] > sum(closes[-200:]) / 200,
                             s10=r10 > 0 and abs(p10 - o) / r10 >= 0.55 and abs(p10 - o) / A >= 0.18, d10=1 if p10 > o else -1, left10=(c - p10) / A,
                             right10=(c - o) * (p10 - o) > 0))
        rng.append(h - l); closes.append(c); pc, pd = c, d; since_hole += 1
    return rows
def pct(xs, k): return 100 * sum(1 for x in xs if x[k]) / len(xs) if xs else float('nan')
def summary(rows):
    st = [x for x in rows if x['straight']]; big = [x for x in rows if abs(x['gap']) >= 0.15]
    ag = [x for x in big if x['straight'] and x['fhd'] * x['gap'] < 0]
    s10 = [x for x in rows if x['s10']]
    return [len(rows), pct(rows, 'straight'), pct(st, 'side'), pct(ag, 'side'), 100 - 100 * sum(1 for x in ag if (1 if x['side'] else -1) * 1 > 0 and True) / len(ag) if False else pct(ag, 'filled'),
            pct([x for x in rows if abs(x['gap']) < 0.15], 'filled'), pct([x for x in rows if abs(x['gap']) > 0.5], 'filled'),
            sum(x['rngpct'] for x in rows if x['v'] < 15) / max(1, sum(1 for x in rows if x['v'] < 15)), sum(x['rngpct'] for x in rows if x['v'] >= 30) / max(1, sum(1 for x in rows if x['v'] >= 30)),
            pct(rows, 'up'), pct([x for x in rows if x['wk'] > 3], 'straight'), pct(s10, 'right10'), 470 * sum(x['d10'] * x['left10'] for x in s10) / len(s10)]
H = ["sessions", "straight %", "straight holds %", "…against gap holds %", "…against gap: gap filled %", "small gap filled %", "large gap filled %", "range VIX<15 %", "range VIX>=30 %", "up days %", "straight after wk>3% %", "10:00 straight right %", "10:00 pts left"]
base = build(()); cases = [("as reported", base), ("without roll weeks", build(("roll",))), ("without 200 sessions after a data hole", build(("hole",))), ("without both", build(("roll", "hole")))]
print("1. SENSITIVITY — the headline numbers with roll weeks and post-hole sessions removed")
print(f"{'':<42}" + "".join(f"{n[:14]:>16}" for n, _ in cases))
vals = [summary(r) for _, r in cases]
for i, h in enumerate(H): print(f"{h:<42}" + "".join(f"{v[i]:>16.1f}" for v in vals))
print("\n2. CONTROL — is 'the first hour's side' more than the upward drift? Same days, a RANDOM side instead of the first hour's (200 draws)")
st = [x for x in base if x['straight']]
ctl = []
for _ in range(200): ctl.append(100 * sum(1 for x in st if (random.choice((1, -1)) > 0) == x['up']) / len(st))
print(f"   straight days: first hour's side holds {pct(st,'side'):.1f}%   random side {sum(ctl)/len(ctl):.1f}% (max of 200 draws {max(ctl):.1f}%)   always-up {pct(st,'up'):.1f}%")
print("\n3. LOOK-AHEAD CHECK — label a day with the NEXT day's first hour instead (a label that cannot know today): should fall to ~50 %")
sh = [(a, b) for a, b in zip(base, base[1:]) if b['straight']]
print(f"   today's close on the side of TOMORROW's straight first hour: {100*sum(1 for a,b in sh if (1 if a['up'] else -1)==b['fhd'])/len(sh):.1f}% (n {len(sh)})")
print("\n4. STABILITY — 'straight first hour holds', by year")
by = collections.defaultdict(list)
for x in st: by[x['d'][:4]].append(x['side'])
print("   " + "  ".join(f"{y}:{100*sum(v)/len(v):.0f}%" for y, v in sorted(by.items())))
print(f"   lowest year {min(100*sum(v)/len(v) for v in by.values()):.0f}%, highest {max(100*sum(v)/len(v) for v in by.values()):.0f}%")
