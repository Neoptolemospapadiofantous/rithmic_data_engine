"""Large gap that fails after 10:00 → trade the gap fill.
Plan: research/preregistered/2026-11-19_large_gap_fail_after_10.md
Usage: PGPASSWORD=… python3 large_gap_fail_after_10.py > out/large_gap_fail_after_10.txt
"""
import collections, datetime as dt, math, os, psycopg2

COST = {"NQ": 0.25, "ES": 0.10}


def load(sym):
    con = psycopg2.connect(host="127.0.0.1", dbname="rithmic", user="rithmic_user", password=os.environ["PGPASSWORD"])
    cur = con.cursor("b")
    cur.itersize = 200000
    cur.execute("""select to_char(minute at time zone 'America/New_York','YYYY-MM-DD'),
                          extract(hour from minute at time zone 'America/New_York')*60
                        + extract(minute from minute at time zone 'America/New_York'), open, high, low, close
                   from bars_1m where symbol=%s order by minute""", (sym,))
    days = collections.OrderedDict()
    for d, m, o, h, l, c in cur:
        m = int(m)
        if 570 <= m <= 959:
            days.setdefault(d, []).append((m, o, h, l, c))
    con.close()
    return days


def trades(days, sym, gmin, gmax, stop_kind, exit_kind):
    out, rng, pc, pd = [], [], None, None
    for d, bars in days.items():
        if len(bars) < 380:
            pc = None
            continue
        o, h, l = bars[0][1], max(b[2] for b in bars), min(b[3] for b in bars)
        A = sum(rng[-14:]) / 14 if len(rng) >= 14 else None
        ok = pc is not None and (dt.date.fromisoformat(d) - dt.date.fromisoformat(pd)).days <= 5
        if A and ok:
            gap = (o - pc) / A
            if gmin <= abs(gap) < gmax:
                g = 1 if gap > 0 else -1
                pre = [b for b in bars if b[0] < 600]
                ext = max(b[2] for b in pre) if g > 0 else min(b[3] for b in pre)   # high (gap up) set before 10:00
                filled = (min(b[3] for b in pre) <= pc) if g > 0 else (max(b[2] for b in pre) >= pc)
                ex = [b for b in bars if b[0] < 954]
                c_exit = ex[-1][4]
                for i, b in enumerate(bars):
                    if b[0] < 600:
                        continue
                    if b[0] >= 690 or filled:
                        break
                    # session extreme must still be the pre-10:00 one
                    if (g > 0 and b[2] > ext) or (g < 0 and b[3] < ext):
                        break
                    if (g > 0 and b[3] <= pc) or (g < 0 and b[2] >= pc):
                        break   # filled inside this bar — nothing left to trade
                    if (g > 0 and b[4] < o) or (g < 0 and b[4] > o):
                        dirn = -g
                        e = b[4]
                        stop = ext + 0.25 * g if stop_kind == "A" else e - dirn * 0.15 * A
                        risk = abs(stop - e)
                        res = None
                        for x in bars[i + 1:]:
                            if x[0] >= 954:
                                break
                            if (dirn < 0 and x[2] >= stop) or (dirn > 0 and x[3] <= stop):
                                res = -risk
                                break
                            if exit_kind == "X1" and ((dirn < 0 and x[3] <= pc) or (dirn > 0 and x[2] >= pc)):
                                res = abs(e - pc)
                                break
                        if res is None:
                            res = dirn * (c_exit - e)
                        net = res - COST[sym]
                        if risk > 0:
                            out.append((d, net / risk, net, b[0]))
                        break
        rng.append(h - l)
        pc, pd = bars[-1][4], d
    return out


def per(d):
    return 0 if d < "2020" else 1 if d < "2025" else 2


def stats(xs):
    if len(xs) < 2:
        return None
    n = len(xs)
    m = sum(x[1] for x in xs) / n
    sd = (sum((x[1] - m) ** 2 for x in xs) / (n - 1)) ** .5
    return n, m, m / (sd / math.sqrt(n)) if sd else 0, sum(x[2] for x in xs) / n, 100 * sum(x[1] > 0 for x in xs) / n


def line(name, xs):
    s = stats(xs)
    if not s:
        return f"{name:<38} none", None
    eras = []
    for k in range(3):
        sub = [x for x in xs if per(x[0]) == k]
        eras.append((sum(x[1] for x in sub) / len(sub)) if sub else float("nan"))
        eras[-1] = (eras[-1], len(sub))
    e = "  ".join(f"{m:+.2f}R(n{n})" for m, n in eras)
    return (f"{name:<38} n {s[0]:4}  {s[1]:+.3f} R  t {s[2]:+.2f}  {s[3]:+6.1f} pts  win {s[4]:4.1f}% | {e}", eras)


if __name__ == "__main__":
    data = {s: load(s) for s in ("NQ", "ES")}
    print("LARGE GAP THAT FAILS AFTER 10:00 → TRADE THE GAP FILL. Periods: 2010-19 | 2020-24 | 2025-26. Cost NQ 0.25 / ES 0.10 pt.")
    res = {}
    for sym in ("NQ", "ES"):
        print(f"\n== {sym}")
        for (gmin, gmax, gname) in ((0.50, 99, "|gap|>=0.50"), (0.30, 99, "|gap|>=0.30"), (0.75, 99, "|gap|>=0.75"), (0, 0.20, "CONTROL |gap|<0.20")):
            for sk in ("A", "B"):
                for xk in ("X1", "X2"):
                    xs = trades(data[sym], sym, gmin, gmax, sk, xk)
                    txt, eras = line(f"{gname} stop {sk} exit {xk}", xs)
                    print(txt)
                    res[(sym, gname, sk, xk)] = (stats(xs), eras, xs)
    # pass rule
    p = res[("NQ", "|gap|>=0.50", "A", "X1")]
    c = res[("NQ", "CONTROL |gap|<0.20", "A", "X1")]
    es = res[("ES", "|gap|>=0.50", "A", "X1")]
    r1 = p[0] and all(m > 0 for m, n in p[1]) and p[0][2] >= 2.0
    r2 = p[0] and c[0] and all(pm > cm for (pm, _), (cm, _) in zip(p[1], c[1]))
    r3 = es[0] and sum(m > 0 for m, n in es[1]) >= 2
    print(f"\nPASS RULE: (1) all periods > 0 and t >= 2: {bool(r1)}  (2) beats small-gap control every period: {bool(r2)}  (3) ES >= 2 of 3 periods: {bool(r3)}")
    print("VERDICT:", "PASS" if (r1 and r2 and r3) else "FAIL")
    print("\nNQ primary trades since 2025:")
    for d, R, pts, m in p[2]:
        if d >= "2025":
            print(f"  {d} entry {m//60:02d}:{m%60:02d}  {R:+.2f} R  {pts:+.1f} pts")
