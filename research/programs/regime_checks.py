#!/usr/bin/env python3
"""regime_checks.py — research/gap_by_first_hour_2026-11-18.md section 6 (hypotheses fixed there before the run). Read-only.
  python3 regime_checks.py <nq_rth.csv> <VIX_History.csv> <flags_abkcfg_trades.csv>"""
import csv, sys, collections, datetime as dt, bisect, random
random.seed(20261118)
vix = {}
for r in csv.reader(open(sys.argv[2])):
    try: vix[dt.datetime.strptime(r[0], "%m/%d/%Y").date().isoformat()] = float(r[4])
    except Exception: pass
vd = sorted(vix)
days = collections.OrderedDict()
for r in csv.reader(open(sys.argv[1])):
    if len(r) < 6: continue
    days.setdefault(r[0], []).append((int(float(r[1])), float(r[2]), float(r[3]), float(r[4]), float(r[5])))
rng, closes, reg, proxy = [], [], {}, []
for d, b in days.items():
    if len(b) < 330: continue
    o, c = b[0][1], b[-1][4]; h = max(x[2] for x in b); l = min(x[3] for x in b)
    A = sum(rng[-14:]) / 14 if len(rng) >= 14 else None
    i = bisect.bisect_left(vd, d)
    if A and len(closes) >= 200 and i >= 1:
        v = vix[vd[i - 1]]; pc = closes[-1]
        reg[d] = dict(v=v, a200=pc > sum(closes[-200:]) / 200, wk=100 * (pc - closes[-6]) / closes[-6])
        pre = [x for x in b if x[0] < 600]; post = [x for x in b if x[0] >= 600]
        p = pre[-1][4]; r1 = max(x[2] for x in pre) - min(x[3] for x in pre)
        if r1 > 0 and abs(p - o) / r1 >= 0.55 and abs(p - o) / A >= 0.18:
            s = 1 if p > o else -1; stop = 0.35 * A; res = None
            for x in post:
                if (s > 0 and x[3] <= p - stop) or (s < 0 and x[2] >= p + stop): res = -stop; break
            if res is None: res = s * (c - p)
            proxy.append((d, (res - 1.5) / stop))
    rng.append(h - l); closes.append(c)
flags = []
for r in csv.reader(open(sys.argv[3])):
    d = f"{r[0][:4]}-{r[0][4:6]}-{r[0][6:]}"; risk = abs(float(r[4]) - float(r[5])) * float(r[7]) * 2.0
    if risk > 0 and d in reg: flags.append((d, float(r[10]) / risk))
out = []
def P(s=""): out.append(s); print(s)
def mean(x): return sum(x) / len(x) if x else float('nan')
def per(xs, lo, hi): return [r for d, r in xs if lo <= d < hi]
def perm(xs, flag):
    """two-sided permutation p of mean(R | flag) − mean(R | not flag), shuffling the DAY labels (trades of a day stay together)"""
    byday = collections.defaultdict(list)
    for d, r in xs: byday[d].append(r)
    ds = sorted(byday); lab = [flag(d) for d in ds]
    def stat(lb):
        a = [r for d, f in zip(ds, lb) if f for r in byday[d]]; b = [r for d, f in zip(ds, lb) if not f for r in byday[d]]
        return mean(a) - mean(b)
    obs = stat(lab); n = 0
    for _ in range(10000):
        random.shuffle(lab)
        if abs(stat(lab)) >= abs(obs): n += 1
    return obs, (n + 1) / 10001
SAMPLES = (("A flags (engine list)", flags), ("B 10:00 proxy", proxy))
P(f"regime_checks — {dt.date.today()}  ·  flags {len(flags)} trades {flags[0][0]}..{flags[-1][0]}  ·  proxy {len(proxy)} trades")
for nm, xs in SAMPLES:
    P(f"  baseline {nm:<24} all {mean([r for _, r in xs]):+.3f} R (n {len(xs)})  2010-19 {mean(per(xs,'2010','2020')):+.3f}  2020-26 {mean(per(xs,'2020','2030')):+.3f}")
P("\nT1 — net R per trade by prior VIX (reported, not pass/fail)")
for nm, xs in SAMPLES:
    P(f"  {nm}")
    for lo, hi in ((0, 15), (15, 20), (20, 30), (30, 999)):
        z = [(d, r) for d, r in xs if lo <= reg[d]['v'] < hi]
        P(f"    VIX {lo:>2}-{hi:<3} n {len(z):4}  all {mean([r for _, r in z]):+.3f}  2010-19 {mean(per(z,'2010','2020')):+.3f} (n {len(per(z,'2010','2020'))})  2020-26 {mean(per(z,'2020','2030')):+.3f} (n {len(per(z,'2020','2030'))})  winners {100*mean([r > 0 for _, r in z]):.0f}%")
    o, p = perm(xs, lambda d: reg[d]['v'] >= 20); P(f"    VIX >= 20 minus VIX < 20: {o:+.3f} R, permutation p {p:.3f}")
def test(title, flag):
    P(f"\n{title}"); verdict = []
    for nm, xs in SAMPLES:
        a = [(d, r) for d, r in xs if flag(d)]; b = [(d, r) for d, r in xs if not flag(d)]
        d1 = mean(per(a,'2010','2020')) - mean(per(b,'2010','2020')); d2 = mean(per(a,'2020','2030')) - mean(per(b,'2020','2030'))
        o, p = perm(xs, flag)
        P(f"  {nm:<24} in-cell {mean([r for _, r in a]):+.3f} R (n {len(a)}, {100*len(a)/len(xs):.0f}%)  other days {mean([r for _, r in b]):+.3f} R (n {len(b)})")
        P(f"  {'':<24} difference 2010-19 {d1:+.3f} (n {len(per(a,'2010','2020'))})  2020-26 {d2:+.3f} (n {len(per(a,'2020','2030'))})  whole {o:+.3f}  permutation p {p:.3f}")
        verdict.append((d1 < 0 and d2 < 0, p))
    ok = all(v[0] for v in verdict) and any(v[1] < 0.017 for v in verdict)
    P(f"  VERDICT: {'PASS — worse in the cell, both periods, both samples, p < 0.017' if ok else 'FAIL — no rule'}")
test("T2 — after a 5-session rise > 3 % (H: trades earn less)", lambda d: reg[d]['wk'] > 3)
test("T3 — above the 200-day average with prior VIX >= 20 (H: trades earn less)", lambda d: reg[d]['a200'] and reg[d]['v'] >= 20)
open(__file__.replace("regime_checks.py", "out/regime_checks.txt"), "w").write("\n".join(out) + "\n")
