import csv, sys, collections, datetime as dt
vix = {}
for r in csv.reader(open(sys.argv[2])):
    try: vix[dt.datetime.strptime(r[0], "%m/%d/%Y").date().isoformat()] = float(r[4])
    except Exception: pass
days = collections.OrderedDict()
for r in csv.reader(open(sys.argv[1])):
    if len(r) < 6: continue
    days.setdefault(r[0], []).append((int(float(r[1])), float(r[2]), float(r[3]), float(r[4]), float(r[5])))
rng, closes, rows, vd = [], [], [], sorted(vix)
import bisect
for d, b in days.items():
    if len(b) < 330: continue
    o, c = b[0][1], b[-1][4]; h = max(x[2] for x in b); l = min(x[3] for x in b)
    A = sum(rng[-14:]) / 14 if len(rng) >= 14 else None
    i = bisect.bisect_left(vd, d)
    if A and len(closes) >= 200 and i >= 2:
        v1, v2 = vix[vd[i - 1]], vix[vd[i - 2]]
        fh = [x for x in b if x[0] < 630]; p = fh[-1][4]; r1 = max(x[2] for x in fh) - min(x[3] for x in fh)
        st = abs(p - o) / r1 if r1 else 0; straight = st >= 0.55 and abs(p - o) / A >= 0.25
        ma200, ma50 = sum(closes[-200:]) / 200, sum(closes[-50:]) / 50; pc = closes[-1]
        rows.append(dict(d=d, up=c > o, rng=(h - l) / A, rngpct=100 * (h - l) / o, straight=straight, sup=straight and p > o, sdn=straight and p < o,
                         trend=abs(c - o) >= 0.5 * (h - l), ret=100 * (c - o) / o, a200=pc > ma200, a50=pc > ma50,
                         v=v1, vch=v1 - v2, wk=(pc - closes[-6]) / closes[-6] * 100 if len(closes) > 6 else 0,
                         follow=((c - p) * (1 if p > o else -1) / A) if straight else None, sside=(c - o) * (p - o) > 0 if straight else None))
    rng.append(h - l); closes.append(c)
def line(name, xs):
    n = len(xs); m = lambda k: 100 * sum(1 for x in xs if x[k]) / n
    st = [x for x in xs if x['straight']]
    su = sum(1 for x in st if x['sup']); 
    print(f"{name:<34}{n:>5} {100*n/len(rows):>5.1f}% | up-day {m('up'):4.1f}%  avg {sum(x['ret'] for x in xs)/n:+.3f}%  range {sum(x['rngpct'] for x in xs)/n:4.2f}% | straight {m('straight'):4.1f}% (up {100*su/max(1,len(st)):4.1f}%)  holds {100*sum(1 for x in st if x['sside'])/max(1,len(st)):4.1f}%  trend-day {m('trend'):4.1f}%")
print(f"NQ RTH {rows[0]['d']} .. {rows[-1]['d']}, {len(rows)} sessions. Everything on the left is known BEFORE the open (prior closes).")
print(f"{'regime':<34}{'n':>5} {'share':>6} | open->close                              | first hour")
line("ALL", rows)
print("-- daily trend"); line("above 200-day avg", [x for x in rows if x['a200']]); line("below 200-day avg", [x for x in rows if not x['a200']])
line("above 200 and above 50", [x for x in rows if x['a200'] and x['a50']]); line("above 200, below 50 (pullback)", [x for x in rows if x['a200'] and not x['a50']])
line("below 200, above 50 (bounce)", [x for x in rows if not x['a200'] and x['a50']]); line("below 200 and below 50", [x for x in rows if not x['a200'] and not x['a50']])
print("-- fear (prior VIX close)")
for lo, hi in ((0, 15), (15, 20), (20, 30), (30, 99)): line(f"VIX {lo}-{hi}", [x for x in rows if lo <= x['v'] < hi])
print("-- prior day's VIX change"); line("VIX fell > 1", [x for x in rows if x['vch'] < -1]); line("VIX about flat", [x for x in rows if -1 <= x['vch'] <= 1]); line("VIX rose > 1", [x for x in rows if x['vch'] > 1]); line("VIX rose > 3", [x for x in rows if x['vch'] > 3])
print("-- last 5 sessions"); line("down > 3%", [x for x in rows if x['wk'] < -3]); line("down 1-3%", [x for x in rows if -3 <= x['wk'] < -1]); line("flat ±1%", [x for x in rows if -1 <= x['wk'] <= 1]); line("up 1-3%", [x for x in rows if 1 < x['wk'] <= 3]); line("up > 3%", [x for x in rows if x['wk'] > 3])
print("-- combined"); line("above 200 + VIX < 20", [x for x in rows if x['a200'] and x['v'] < 20]); line("above 200 + VIX >= 20", [x for x in rows if x['a200'] and x['v'] >= 20]); line("below 200 + VIX < 20", [x for x in rows if not x['a200'] and x['v'] < 20]); line("below 200 + VIX >= 20", [x for x in rows if not x['a200'] and x['v'] >= 20])
