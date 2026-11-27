import csv, sys, collections
days = collections.OrderedDict()
for r in csv.reader(open(sys.argv[1])):
    if len(r) < 6: continue
    days.setdefault(r[0], []).append((int(float(r[1])), float(r[2]), float(r[3]), float(r[4]), float(r[5])))
rows, rng, prev_close, prev_date = [], [], None, None
import datetime as dt
for d, bars in days.items():
    if len(bars) < 330:                       # half days / holes: skip, and break the chain
        prev_close = None; continue
    o, c = bars[0][1], bars[-1][4]
    h, l = max(b[2] for b in bars), min(b[3] for b in bars)
    A = sum(rng[-14:]) / 14 if len(rng) >= 14 else None
    rng.append(h - l)
    fh = [b for b in bars if b[0] < 630]
    gapok = prev_close is not None and (dt.date.fromisoformat(d) - dt.date.fromisoformat(prev_date)).days <= 5
    if A and h > l and len(fh) >= 55 and gapok:
        p = fh[-1][4]; r1 = max(b[2] for b in fh) - min(b[3] for b in fh)
        if r1 > 0:
            st, mv = abs(p - o) / r1, abs(p - o) / A
            cat = "straight" if st >= 0.55 and mv >= 0.25 else "choppy" if st < 0.30 else "middle"
            gap = (o - prev_close) / A
            filled = (l <= prev_close) if gap > 0 else (h >= prev_close)
            filled1h = (min(b[3] for b in fh) <= prev_close) if gap > 0 else (max(b[2] for b in fh) >= prev_close)
            rows.append(dict(d=d, cat=cat, gap=gap, fhdir=1 if p > o else -1, trend=abs(c - o) >= 0.5 * (h - l),
                             side=(c - o) * (p - o) > 0, gapside=(c - o) * gap > 0, filled=filled, filled1h=filled1h,
                             rest=(c - p) / A))
    prev_close, prev_date = c, d
def era(d): return 0 if d < "2019" else 1 if d < "2023" else 2
def pct(xs, k): return f"{100*sum(1 for x in xs if x[k])/len(xs):5.1f}%" if xs else "   - "
def eras(xs, k): return " ".join(pct([x for x in xs if era(x['d']) == e], k).strip() for e in range(3))
N = len(rows); print(f"NQ RTH sessions with a gap and a first hour: {N}  ({rows[0]['d']} .. {rows[-1]['d']})")
def gsz(g): a = abs(g); return "small <0.15" if a < 0.15 else "medium 0.15-0.5" if a < 0.5 else "large >0.5"
print("\n1. First-hour category by gap size (row %)")
for z in ("small <0.15", "medium 0.15-0.5", "large >0.5"):
    xs = [x for x in rows if gsz(x['gap']) == z]
    print(f"  {z:<16} n {len(xs):4} ({100*len(xs)/N:4.1f}% of days) | " + "  ".join(f"{c} {100*sum(1 for x in xs if x['cat']==c)/len(xs):4.1f}%" for c in ("straight","middle","choppy")))
print("\n2. Does the first hour go WITH the gap?  (first-hour direction = gap direction)")
for z in ("small <0.15", "medium 0.15-0.5", "large >0.5"):
    for s, nm in ((1, "gap up"), (-1, "gap down")):
        xs = [x for x in rows if gsz(x['gap']) == z and (x['gap'] > 0) == (s > 0)]
        w = [dict(x, w=x['fhdir'] * x['gap'] > 0) for x in xs]
        print(f"  {z:<16} {nm:<8} n {len(xs):4} first hour with the gap {pct(w,'w')} | eras {eras(w,'w')} | gap filled in 1h {pct(xs,'filled1h')} by close {pct(xs,'filled')}")
print("\n3. Each first-hour category, split by whether the first hour went WITH or AGAINST the gap (gaps >= 0.15 ATR only)")
print("   category  gap     n    share  trend-day  closes on 1st-hour side (eras)            closes on gap side   rest of day in 1st-hour dir (ATR)")
big = [x for x in rows if abs(x['gap']) >= 0.15]
for c in ("straight", "middle", "choppy"):
    for rel, nm in ((True, "with"), (False, "against")):
        xs = [x for x in big if x['cat'] == c and (x['fhdir'] * x['gap'] > 0) == rel]
        rest = sum(x['fhdir'] * x['rest'] for x in xs) / len(xs)
        print(f"   {c:<9} {nm:<7} {len(xs):4}  {100*len(xs)/len(big):4.1f}%   {pct(xs,'trend')}     {pct(xs,'side')}  ({eras(xs,'side')})      {pct(xs,'gapside')}        {rest:+.3f}")
    xs = [x for x in rows if x['cat'] == c and abs(x['gap']) < 0.15]
    rest = sum(x['fhdir'] * x['rest'] for x in xs) / len(xs)
    print(f"   {c:<9} {'no gap':<7} {len(xs):4}  {'':5}   {pct(xs,'trend')}     {pct(xs,'side')}  ({eras(xs,'side')})      {'':6}        {rest:+.3f}")
print("\n4. Same, by gap direction (gaps >= 0.15 ATR): straight first hour only")
for s, nm in ((1, "gap up"), (-1, "gap down")):
    for f, fn in ((1, "first hour up"), (-1, "first hour down")):
        xs = [x for x in big if x['cat'] == "straight" and (x['gap'] > 0) == (s > 0) and x['fhdir'] == f]
        print(f"   {nm:<8} {fn:<16} n {len(xs):4}  trend-day {pct(xs,'trend')}  closes on 1st-hour side {pct(xs,'side')} ({eras(xs,'side')})  gap filled by close {pct(xs,'filled')}")
print("\ncheck vs the study (all days): " + "  ".join(f"{c} {100*sum(1 for x in rows if x['cat']==c)/N:.1f}% trend {pct([x for x in rows if x['cat']==c],'trend').strip()} side {pct([x for x in rows if x['cat']==c],'side').strip()}" for c in ("straight","middle","choppy")))
