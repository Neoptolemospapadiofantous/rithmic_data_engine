"""Entry timing on the large-gap-fail lead.
Plan: research/preregistered/2026-11-19_gap_fail_entry_timing.md
Usage: PGPASSWORD=… python3 gap_fail_entry_timing.py > out/gap_fail_entry_timing.txt
"""
import datetime as dt
import large_gap_fail_after_10 as base


def trades(days, sym, start=600, end=690, fresh=False, confirm=1, retest=False):
    """Returns (date, R, pts, signal_minute, filled). Unfilled retests carry R = 0, filled False."""
    out, rng, pc, pd = [], [], None, None
    for d, bars in days.items():
        if len(bars) < 380:
            pc = None
            continue
        o, h, l = bars[0][1], max(b[2] for b in bars), min(b[3] for b in bars)
        A = sum(rng[-14:]) / 14 if len(rng) >= 14 else None
        ok = pc is not None and (dt.date.fromisoformat(d) - dt.date.fromisoformat(pd)).days <= 5
        if A and ok and abs((o - pc) / A) >= 0.50:
            g = 1 if o > pc else -1
            pre = [b for b in bars if b[0] < start]
            ext = max(b[2] for b in pre) if g > 0 else min(b[3] for b in pre)
            filled_gap = (min(b[3] for b in pre) <= pc) if g > 0 else (max(b[2] for b in pre) >= pc)
            c_exit = [b for b in bars if b[0] < 954][-1][4]
            beyond = lambda c: (c < o) if g > 0 else (c > o)
            if fresh and beyond(pre[-1][4]):
                filled_gap = True            # already through the open before the window → not a fresh cross
            run = 0
            for i, b in enumerate(bars):
                if b[0] < start:
                    continue
                if b[0] >= end or filled_gap:
                    break
                if (g > 0 and b[2] > ext) or (g < 0 and b[3] < ext):
                    break
                if (g > 0 and b[3] <= pc) or (g < 0 and b[2] >= pc):
                    break
                run = run + 1 if beyond(b[4]) else 0
                if run >= confirm:
                    dirn, e, j = -g, b[4], i + 1
                    stop = ext + 0.25 * g
                    if retest:
                        e = None
                        for k in range(i + 1, min(i + 16, len(bars))):
                            x = bars[k]
                            if (g > 0 and x[3] <= pc) or (g < 0 and x[2] >= pc):
                                break                       # gap filled before the retest
                            if (g > 0 and x[2] >= o) or (g < 0 and x[3] <= o):
                                e, j = o, k                 # limit at the open fills; same bar can still stop it
                                break
                        if e is None:
                            out.append((d, 0.0, 0.0, b[0], False))
                            break
                    risk = abs(stop - e)
                    res = None
                    for x in bars[j:]:
                        if x[0] >= 954:
                            break
                        if (dirn < 0 and x[2] >= stop) or (dirn > 0 and x[3] <= stop):
                            res = -risk
                            break
                        if (dirn < 0 and x[3] <= pc) or (dirn > 0 and x[2] >= pc):
                            res = abs(e - pc)
                            break
                    if res is None:
                        res = dirn * (c_exit - e)
                    net = res - base.COST[sym]
                    if risk > 0:
                        out.append((d, net / risk, net, b[0], True))
                    break
        rng.append(h - l)
        pc, pd = bars[-1][4], d
    return out


def show(name, xs, es):
    s = base.stats(xs)
    if not s:
        print(f"{name:<44} none")
        return
    er = [[x for x in xs if base.per(x[0]) == k] for k in range(3)]
    em = [(sum(x[1] for x in e) / len(e) if e else float('nan')) for e in er]
    ee = [[x for x in es if base.per(x[0]) == k] for k in range(3)]
    eme = [(sum(x[1] for x in e) / len(e) if e else float('nan')) for e in ee]
    ok = all(m > 0 for m in em) and s[2] >= 2.0 and all(len(e) >= 20 for e in er) and sum(m > 0 for m in eme) >= 2
    print(f"{name:<44} n {s[0]:4} {s[1]:+.3f} R t {s[2]:+.2f} {s[3]:+6.1f} pts win {s[4]:4.1f}% | "
          + "  ".join(f"{m:+.2f}R(n{len(e)})" for m, e in zip(em, er))
          + " | ES " + " ".join(f"{m:+.2f}" for m in eme) + ("   PASS" if ok else "   fail"))


if __name__ == "__main__":
    D = {s: base.load(s) for s in ("NQ", "ES")}
    T = lambda **k: tuple(trades(D[s], s, **k) for s in ("NQ", "ES"))
    print("ENTRY TIMING ON THE LARGE-GAP-FAIL LEAD. NQ periods 2010-19 | 2020-24 | 2025-26, then ES period means.")
    b = T()
    show("BASE (10:00-11:29, first close through)", *b)
    sl = lambda lo, hi: tuple([x for x in t if lo <= x[3] <= hi] for t in b)
    show("A1 signal on the 10:00 bar", *sl(600, 600))
    show("A2 signal 10:01-10:29", *sl(601, 629))
    show("A3 signal 10:30-11:29", *sl(630, 689))
    f = T(fresh=True)
    show("B  fresh cross (09:59 close on gap side)", *f)
    show("C1 window from 09:35", *T(start=575))
    show("C2 window from 09:45", *T(start=585))
    show("D1 signals to 10:29 only", *T(end=630))
    show("D2 signals to 12:59", *T(end=780))
    show("E1 five closes through the open", *T(confirm=5))
    r = T(retest=True)
    fl = tuple([x for x in t if x[4]] for t in r)
    show("F1 retest limit at the open, filled only", *fl)
    show("F2 retest, per signal (unfilled = 0)", *r)
    print(f"   retest fill rate NQ {100*len(fl[0])/len(r[0]):.0f}%  ES {100*len(fl[1])/len(r[1]):.0f}%")
    print("\nNQ fresh-cross trades since 2025:")
    for d, R, pts, m, _ in f[0]:
        if d >= "2025":
            print(f"  {d} {m//60:02d}:{m%60:02d} {R:+.2f} R {pts:+.1f} pts")
