#!/usr/bin/env python3
"""compare.py — the proved Lean rules (PropRules.lean, run by .lake/build/bin/oracle) against two other implementations of the same
account, day by day: (1) REF = the plain-Python chain used for the 2026-11-26 Lucid Pro numbers, (2) CPP = src/paper/payout_sim.hpp
(plan lucid_pro_50k) through cpp_oracle.cpp. Inputs: the two real day lists in fixtures/ and seeded random day lists.
(3) LIB = research/programs/prop_pipeline.py events(), the library new research programs import.
Prints one line per (input, pair) with the number of days whose event differs, and the first differences. Exit 1 on a LEAN vs REF
difference (they implement the same rules). LEAN vs CPP differences are reported, not failed: payout_sim.hpp does not model the
cycle's $500 minimum profit (its own comment) — the Lean side is run with that minimum set to 1 cent for this pair.
usage: compare.py CPP_ORACLE_BIN"""
import random, subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); LEAN = os.path.join(HERE, ".lake/build/bin/oracle"); CPP = sys.argv[1]
sys.path.insert(0, os.path.join(HERE, "..", "..", "programs"))
import prop_pipeline as PP          # the shared research library (research/programs/prop_pipeline.py) — its events() must equal the proved rules
PLAN_C = {k: (v * 100 if k in ("room", "lock", "target", "buffer", "min_pay", "min_profit", "cap1", "capn") else v) for k, v in PP.LUCID_PRO_50K.items()}
def lib(days):                      # run in integer cents so every comparison is exact
    ev, paid = PP.events([float(u) for u in days], PLAN_C); return [(i, n, int(round(a))) for i, n, a in ev], int(round(paid))

MUTANT = os.environ.get("MUTANT", "")   # self-test: a deliberately wrong REF must be caught

def ref(days, room=200000, lock=10000, target=300000, buf=210000, caps=(200000, 250000), minpay=50000, minprofit=50000):
    ev = []; st = 'eval'; bal = 0; floor = -room; cyc = []; npay = 0; paid = 0
    for i, u in enumerate(days):
        bal += u
        if st == 'eval':
            if bal <= floor: ev.append((i, 'evalFail', 0)); bal = 0; floor = -room; continue
            if bal >= target: ev.append((i, 'evalPass', 0)); st = 'fund'; bal = 0; floor = -room; cyc = []; npay = 0; continue
            floor = min(max(floor, bal - room), lock)
        else:
            cyc.append(u)
            if bal <= floor - (1 if MUTANT == "breach" else 0): ev.append((i, 'breach', 0)); st = 'eval'; bal = 0; floor = -room; continue
            floor = min(max(floor, bal - room), lock); prof = sum(cyc)
            if bal > buf and prof >= minprofit and max(cyc) * 100 <= (41 if MUTANT == "cons41" else 40) * prof:
                amt = min(caps[0 if MUTANT == "cap" else min(npay, 1)], bal - buf)
                if amt >= minpay: bal -= amt; paid += amt; npay += 1; cyc = []; ev.append((i, 'payout', amt))
    return ev, paid

def lean(days, minprofit=None):
    out = subprocess.run([LEAN] + ([str(minprofit)] if minprofit is not None else []), input="\n".join(map(str, days)) + "\n",
                         capture_output=True, text=True, check=True).stdout.split("\n")
    ev = []; paid = 0
    for l in out:
        f = l.split()
        if not f: continue
        if f[0] == 'END': paid = int(f[5]); assert int(f[4]) == int(f[2]) + int(f[5]) + int(f[6]), "ledger"
        else: ev.append((int(f[0]), f[1], int(f[2])))
    return ev, paid

def cpp(days):
    out = subprocess.run([CPP], input="\n".join(map(str, days)) + "\n", capture_output=True, text=True, check=True).stdout.split("\n")
    ev = []; paid = 0
    for l in out:
        f = l.split()
        if not f: continue
        if f[0] == 'END': paid = int(f[2])
        else: ev.append((int(f[0]), f[1]))
    return ev, paid

def rand_days(seed, n):
    """Regimes of 20-80 days, each with its own win rate, win size and loss size, so evaluations fail and pass, funded accounts
    breach, and payouts are both allowed and blocked by the 40 % rule many times per list."""
    r = random.Random(seed); d = []
    while len(d) < n:
        pw = r.uniform(0.10, 0.55); win = r.choice((10000, 30000, 60000, 150000)); loss = r.choice((10000, 30000, 60000, 120000))
        for _ in range(r.randint(20, 80)):
            u = int(r.expovariate(1.0 / win)) + 1 if r.random() < pw else -r.randint(1, loss)
            d.append(max(u, -120000))
    return d[:n]

inputs = []
for f in ("deployed_1nq_days.txt", "trail05r_1nq_days.txt"):
    inputs.append((f, [int(l.split()[1]) for l in open(os.path.join(HERE, "fixtures", f)) if not l.startswith("#")]))
for seed in range(1, 21): inputs.append(("random seed %d" % seed, rand_days(seed, 20000)))
# whole-$100 days: balances land EXACTLY on the breach line, the target, the buffer and the minimum payout (the ≤ / < edges)
for seed in range(21, 31): inputs.append(("round seed %d" % seed, [u // 10000 * 10000 for u in rand_days(seed, 20000)]))
import collections; kinds = collections.Counter(); bad = 0; tot = {"LEAN vs REF": [0, 0], "LEAN vs CPP": [0, 0]}
for name, days in inputs:
    le, lp = lean(days); re_, rp = ref(days)
    d1 = sorted(set(le) ^ set(re_))
    be, bp = lib(days); d3 = sorted(set(le) ^ set(be)); tot.setdefault("LEAN vs LIB (prop_pipeline.py)", [0, 0]); tot["LEAN vs LIB (prop_pipeline.py)"][0] += len(d3); tot["LEAN vs LIB (prop_pipeline.py)"][1] += len(le)
    if d3 or bp != lp:
        bad = 1; print("%-24s LEAN vs LIB: %d different, paid %d vs %d" % (name, len(d3), lp, bp))
        for x in d3[:4]: print("     LIB  ", x)
    l1, l1p = lean(days, 1); ce, cp = cpp(days)
    d2 = sorted(set((i, e) for i, e, _ in l1) ^ set(ce))
    kinds.update(e for _, e, _ in le); tot["LEAN vs REF"][0] += len(d1); tot["LEAN vs REF"][1] += len(le); tot["LEAN vs CPP"][0] += len(d2); tot["LEAN vs CPP"][1] += len(l1)
    if d1 or lp != rp: bad = 1
    if name.endswith(".txt") or d1 or d2 or lp != rp or l1p != cp:
        print("%-24s days %6d | events %5d | LEAN vs REF: %d different, paid %d vs %d | LEAN(min profit 1c) vs CPP: %d different, paid %d vs %d"
              % (name, len(days), len(le), len(d1), lp, rp, len(d2), l1p, cp))
        for x in d1[:4]: print("     REF  ", x)
        for x in d2[:4]: print("     CPP  ", x)
for k, (d, n) in tot.items(): print("%s: %d differing events out of %d, over %d inputs" % (k, d, n, len(inputs)))
print("events by kind (Lean):", dict(kinds))
print("RESULT:", "FAIL" if bad else "OK")
sys.exit(bad)
