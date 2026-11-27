import glob, csv, math
from collections import defaultdict
import sys, json
S = sys.argv[1]
SESS = sys.argv[2] if len(sys.argv) > 2 else None
SM = json.load(open(f'{S}/sess.json')) if SESS else {}
YEARS = 3.05
COST = 0.25
meta = {}
for r in csv.reader(open(f'{S}/in.csv')):
    meta[int(r[0])] = (int(r[2]), int(r[3]))          # dir, start_us
rows = {}
for f in glob.glob(f'{S}/out_*.csv'):
    for r in csv.reader(open(f)):
        if len(r) < 11 or r[0] == 'id': continue
        rows[int(r[0])] = r
def stats(x):
    n = len(x)
    if n < 2: return n, float('nan'), float('nan')
    m = sum(x) / n; sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1))
    return n, m, m / (sd / math.sqrt(n)) if sd > 0 else float('nan')
HALF = 1727740800 * 10**6   # 2024-10-01 UTC
print('S  set      n   win%   ideal_net   real_net  t     H1 net(n)       H2 net(n)      touch_real')
res = {}
NAN = [0]
for s in (1, 2, 3, 4, 5):
    for ctl in (0, 1):
        base = s * 10000000 + ctl * 5000000
        tr = []
        for i, r in rows.items():
            if not (base <= i < base + 5000000) or r[1] != '1': continue
            if SESS and SM.get(str(i % 5000000 % 10000000)) != SESS: continue
            d, st = meta[i]
            ei, er, xi, xr, xti, xtr = map(float, (r[3], r[4], r[6], r[7], r[9], r[10]))
            if any(math.isnan(v) for v in (ei, er, xi, xr, xti, xtr)): NAN[0] += 1; continue
            tr.append((st, d * (xi - ei) - COST, d * (xr - er) - COST, d * (xtr - er) - COST))
        tr.sort()
        keep, last = [], -10**18
        for t in tr:                                  # one-at-a-time proxy: skip triggers < 5 min after the last kept
            if t[0] - last >= 300 * 10**6: keep.append(t); last = t[0]
        ideal = [t[1] for t in keep]; real = [t[2] for t in keep]; touch = [t[3] for t in keep]
        n, m, tt = stats(real); _, mi, _ = stats(ideal); _, mt, _ = stats(touch)
        h1 = stats([t[2] for t in keep if t[0] < HALF]); h2 = stats([t[2] for t in keep if t[0] >= HALF])
        win = 100 * sum(v > 0 for v in real) / max(n, 1)
        res[(s, ctl)] = real
        if not ctl:
            gross = [v + COST for v in real]          # points before fees
            out = []
            for lab, n_, pv, c in (('1 MNQ',1,2,0.91),('10 MNQ',10,2,0.91),('20 MNQ',20,2,0.91),('40 MNQ',40,2,0.91),('1 NQ',1,20,0.25),('2 NQ',2,20,0.25),('4 NQ',4,20,0.25)):
                pl = [(g - c) * pv * n_ for g in gross]; eq = pk = dd = 0
                for v in pl: eq += v; pk = max(pk, eq); dd = max(dd, pk - eq)
                out.append(f"{lab} {sum(pl)/YEARS:+,.0f}/yr dd {dd:,.0f}")
            print('     $ ' + ' | '.join(out))
        print(f"{s}  {'control' if ctl else 'flag   '} {n:5d} {win:5.1f}  {mi:+8.3f}  {m:+8.3f} {tt:+5.2f}  {h1[1]:+.3f}({h1[0]})  {h2[1]:+.3f}({h2[0]})  {mt:+.3f}")
    a, b = res[(s, 0)], res[(s, 1)]
    if len(a) > 1 and len(b) > 1:
        na, ma, _ = stats(a); nb, mb, _ = stats(b)
        va = sum((v - ma) ** 2 for v in a) / (na - 1); vb = sum((v - mb) ** 2 for v in b) / (nb - 1)
        print(f"   flag − control {ma - mb:+.3f} pts, t {(ma - mb) / math.sqrt(va / na + vb / nb):+.2f}")

print('rows dropped (nan price):', NAN[0])
