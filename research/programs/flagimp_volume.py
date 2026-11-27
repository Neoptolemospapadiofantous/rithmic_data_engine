#!/usr/bin/env python3
"""flagimp_volume.py (2026-11-08, research/preregistered/2026-11-08_flagimp_volume.md) — judges the 6 volume gates on the arm D 1m flag.
Inputs: out/flagimp_volume/{base,V1..V6}.csv from flagimp_volume.cpp (GATE=...), data/edge_lab/cache/NQ.csv (entry-minute close for
the V4 random control). Output: out/flagimp_volume/report.txt.  Run from the repo root:  python3 research/programs/flagimp_volume.py"""
import math, random, sys
from collections import defaultdict
import numpy as np, pandas as pd

O = "research/programs/out/flagimp_volume"
COLS = ["date", "dir", "hhmm", "entry", "stop", "target", "exit", "pts", "reason", "mm", "pole_bars", "flag_bars",
        "pole_rv", "contract", "entry_rv", "day_rv", "p_pole_rv", "p_contract", "p_day_rv"]
COST, PV = 0.25, 20.0
PER = {"disc": (20100701, 20191231), "conf": (20200101, 20261131), "2025-26": (20250101, 20261131)}
YEARS = {"disc": 9.5, "conf": 6.85, "2025-26": 1.85}


def load(name):
    d = pd.read_csv(f"{O}/{name}.csv", header=None, names=COLS)
    d["usd"] = (d.pts - COST) * PV
    d["risk"] = (d.entry - d.stop).abs()
    d["R"] = (d.pts - COST) / d.risk
    return d


def per(d, p):
    a, b = PER[p]
    return d[(d.date >= a) & (d.date <= b)]


def tdays():   # every RTH trading day in the cache (days where neither run traded contribute 0 to nothing — excluded below)
    return None


def diff_stats(vd, bd, p):
    """per-day $ difference over days where either traded"""
    v, b = per(vd, p).groupby("date").usd.sum(), per(bd, p).groupby("date").usd.sum()
    idx = v.index.union(b.index)
    x = v.reindex(idx, fill_value=0) - b.reindex(idx, fill_value=0)
    n = len(x)
    sd = x.std(ddof=1)
    t = x.mean() / (sd / math.sqrt(n)) if sd > 0 else float("nan")
    return x.sum(), t, n


def summ(d, p):
    s = per(d, p)
    n = len(s)
    if n == 0:
        return "n 0"
    return (f"n {n:4d}  win {100*(s.pts > COST).mean():5.1f}%  ${s.usd.sum():9,.0f}  ${s.usd.sum()/YEARS[p]:8,.0f}/yr  "
            f"R/trade {s.R.mean():+.3f}")


def norm_sf(t):
    return 0.5 * math.erfc(t / math.sqrt(2))


out = []
P = out.append
base = load("base")
runs = {g: load(g) for g in ["V1", "V2", "V3", "V4", "V5", "V6"]}
DESC = {"V1": "POLE_RV >= 1.0", "V2": "POLE_RV >= 1.5", "V3": "CONTRACT <= 0.7", "V4": "scratch at entry-minute close if ENTRY_RV < 1.0",
        "V5": "DAY_RV >= 1.0", "V6": "POLE_RV >= 1.0 and CONTRACT <= 0.7"}
P("FLAG VOLUME GATES on arm D 1m (09:45-11:00 registrations), 1 NQ, cost 0.25 pt; dynamic replay (a refused flag frees later flags)")
P("diff = variant $ - baseline $ per day (days where either traded); t on those days\n")
for p in PER:
    P(f"BASELINE {p:8s} {summ(base, p)}")
P("")

# ---- static filter helpers (applied to the baseline trades) ----
def keep_mask(d, g, plac=False):
    pr, ct, dr = (d.p_pole_rv, d.p_contract, d.p_day_rv) if plac else (d.pole_rv, d.contract, d.day_rv)
    ge = lambda x, t: x.isna() | (x >= t)
    le = lambda x, t: x.isna() | (x <= t)
    return {"V1": ge(pr, 1.0), "V2": ge(pr, 1.5), "V3": le(ct, 0.7), "V5": ge(dr, 1.0), "V6": ge(pr, 1.0) & le(ct, 0.7)}[g]


def static_diff(d, keep, p):
    s = per(d, p)
    k = keep.loc[s.index]
    return -s.usd[~k].sum(), (~k).sum(), s.R[k].mean(), s.R[~k].mean()


# ---- V4 control: entry-minute close of each baseline trade ----
dates = set(base.date)
bars = pd.read_csv("data/edge_lab/cache/NQ.csv", header=None, usecols=[0, 2, 3, 4], names=["ep", "h", "l", "c"])
dt = pd.to_datetime(bars.ep, unit="s")
bars["date"] = dt.dt.strftime("%Y%m%d").astype(int)
bars["hhmm"] = dt.dt.strftime("%H:%M")
bars = bars[bars.date.isin(dates)].set_index(["date", "hhmm"])
j = base.join(bars, on=["date", "hhmm"])
sgn = np.where(j.dir == "LONG", 1, -1)
openclose = np.where(sgn > 0, (j.l > j.stop) & (j.h < j.target), (j.h < j.stop) & (j.l > j.target))
base["elig"] = openclose
base["scr_pts"] = sgn * (j.c - j.entry)
v4scr = base.elig & base.entry_rv.notna() & (base.entry_rv < 1.0)

pvals = {}
rows = {}
for g, vd in runs.items():
    P(f"=== {g}: {DESC[g]}")
    for p in PER:
        tot, t, n = diff_stats(vd, base, p)
        P(f"  {p:8s} {summ(vd, p)}   diff ${tot:+9,.0f} (${tot/YEARS[p]:+7,.0f}/yr)  t {t:+.2f} on {n} days")
        rows[(g, p)] = (tot, t)
    if g != "V4":
        for p in PER:
            sd, nsk, rk, rs = static_diff(base, keep_mask(base, g), p)
            pd_, pn, prk, prs = static_diff(base, keep_mask(base, g, True), p)
            P(f"  static {p:8s} skips {nsk:3d}: diff ${sd:+8,.0f}  kept R {rk:+.3f} vs skipped R {rs:+.3f} | PLACEBO (prior day) skips {pn:3d}: "
              f"diff ${pd_:+8,.0f}  kept {prk:+.3f} vs skipped {prs:+.3f}")
            rows[(g, p, "plac")] = pd_
            rows[(g, p, "stat")] = sd
    else:
        rng = random.Random(20261108)
        for p in PER:
            a, b = PER[p]
            s = base[(base.date >= a) & (base.date <= b)]
            el = s[s.elig & s.entry_rv.notna()]
            sc = s[v4scr.loc[s.index]]
            sd = ((sc.scr_pts - sc.pts) * PV).sum()
            k = len(sc)
            draws = []
            idx = list(el.index)
            for _ in range(200):
                pick = rng.sample(idx, k) if k <= len(idx) else idx
                draws.append(((el.loc[pick].scr_pts - el.loc[pick].pts) * PV).sum())
            draws = np.array(draws)
            P(f"  static {p:8s} scratches {k}/{len(el)} eligible: diff ${sd:+8,.0f} | RANDOM scratch same rate: mean ${draws.mean():+8,.0f} "
              f"(5-95% {np.percentile(draws,5):+,.0f} .. {np.percentile(draws,95):+,.0f}); variant beats {100*(draws < sd).mean():.0f}% of draws")
            rows[(g, p, "plac")] = draws.mean()
            rows[(g, p, "stat")] = sd
    pvals[g] = norm_sf(rows[(g, "conf")][1]) if not math.isnan(rows[(g, "conf")][1]) else 1.0
    P("")

# Holm across 6 (one-sided, confirmation)
order = sorted(pvals, key=pvals.get)
holm = {}
m = len(order)
run = 0
for i, g in enumerate(order):
    run = max(run, min(1.0, (m - i) * pvals[g]))
    holm[g] = run
P("VERDICTS (PASS = diff > 0 both periods AND (conf t >= 2 or Holm p < 0.05) AND conf static diff beats its control)")
for g in runs:
    dd, td = rows[(g, "disc")]
    dc, tcf = rows[(g, "conf")]
    ctrl_ok = rows[(g, "conf", "stat")] > rows[(g, "conf", "plac")]
    ok = dd > 0 and dc > 0 and (tcf >= 2 or holm[g] < 0.05) and ctrl_ok
    P(f"  {g}: disc diff ${dd:+,.0f} (t {td:+.2f}) | conf diff ${dc:+,.0f} (t {tcf:+.2f}, one-sided p {pvals[g]:.3f}, Holm {holm[g]:.3f}) | "
      f"beats control in conf: {ctrl_ok} -> {'PASS' if ok else 'FAIL'}")

txt = "\n".join(out)
open(f"{O}/report.txt", "w").write(txt + "\n")
print(txt)
