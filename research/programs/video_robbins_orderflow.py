#!/usr/bin/env python3
"""video_robbins_orderflow.py — 2026-10-31, research/preregistered/2026-10-31_video_robbins_orderflow.md.

Tests the Robbins Cup champion's order-flow process (value structure → discount fib zone outside value → 5-min footprint
absorption + second failure + buy imbalance) on NQ: Databento MBO 2023-03 → 2026-03 and the collector's own ticks
2026-09-19 → 2026-10-30.

usage: video_robbins_orderflow.py FPDIR
  FPDIR/m*.{bars,levels,profile}.csv  (research/programs/fp_export.cpp, one per MBO month)
  FPDIR/coll.{bars,levels,profile}.csv (same format, from Postgres ticks — see the pre-registration)
  FPDIR/nq1m.csv                       epoch(ET wall clock),o,h,l,c,v — bars_1m NQ, for the trade simulation
Read-only. Prints the results table; numbers are quoted in the pre-registration's results section.
"""
import glob, os, sys, datetime as dt
from collections import defaultdict
import numpy as np, pandas as pd

D = sys.argv[1]
COST = 1.0
SEEDS = 500
rng = np.random.default_rng(20261031)


def load(kind):
    fs = sorted(glob.glob(f"{D}/m*.{kind}.csv")) + [f"{D}/coll.{kind}.csv"]
    out = []
    for f in fs:
        if os.path.getsize(f) == 0:
            continue
        x = pd.read_csv(f, header=None)
        x["src"] = "coll" if os.path.basename(f).startswith("coll") else "mbo"
        out.append(x)
    return pd.concat(out, ignore_index=True)


# ── 5-min bars (merge rows of one bar split across two month files) ─────────────
b = load("bars"); b.columns = ["date", "hhmm", "o", "h", "l", "c", "vol", "buy", "src"]
b = b.groupby(["date", "hhmm"], sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"),
                                               vol=("vol", "sum"), buy=("buy", "sum"), src=("src", "first")).reset_index()
b = b[b.vol > 0].reset_index(drop=True)

# ── RTH profiles → POC / VAL / VAH (70 %) ─────────────────────────────────────
p = load("profile"); p.columns = ["date", "price", "vol", "src"]
prof = {}
for d, g in p.groupby("date"):
    g = g.groupby("price").vol.sum().sort_index()
    pr, v = g.index.values, g.values.astype(float)
    if v.sum() < 1000:
        continue
    k = int(np.argmax(v)); lo = hi = k; acc = v[k]; tot = v.sum()
    while acc < 0.7 * tot and (lo > 0 or hi < len(v) - 1):
        up = v[hi + 1] if hi < len(v) - 1 else -1
        dn = v[lo - 1] if lo > 0 else -1
        if up >= dn: hi += 1; acc += up
        else: lo -= 1; acc += dn
    prof[d] = (pr[k], pr[lo], pr[hi])
rth_days = sorted(prof)

# ── footprint levels for 09:30–11:25 bars ──────────────────────────────────────
lv = load("levels"); lv.columns = ["date", "hhmm", "price", "buy", "sell", "src"]
lv = lv.groupby(["date", "hhmm", "price"], sort=True)[["buy", "sell"]].sum().reset_index()
feat = {}
for (d, hm), g in lv.groupby(["date", "hhmm"], sort=False):
    pr = g.price.values; bu = g.buy.values.astype(float); se = g.sell.values.astype(float)
    hi, lo = pr.max(), pr.min(); rngp = hi - lo
    tot = bu + se; vol = tot.sum()
    poc = pr[int(np.argmax(tot))]
    if rngp <= 0:
        feat[(d, hm)] = dict(vol=vol, dlow=0, dhigh=0, pocpos=0.5, bimb=0, simb=0); continue
    low3 = pr <= lo + rngp / 3; up3 = pr >= hi - rngp / 3
    sell_at = dict(zip(pr, se)); buy_at = dict(zip(pr, bu))
    mid = (hi + lo) / 2
    bimb = sum(1 for x, a in zip(pr, bu) if x >= mid and a >= 20 and a >= 4 * sell_at.get(round(x - 0.25, 2), 0.0))
    simb = sum(1 for x, s in zip(pr, se) if x <= mid and s >= 20 and s >= 4 * buy_at.get(round(x + 0.25, 2), 0.0))
    feat[(d, hm)] = dict(vol=vol, dlow=(bu[low3] - se[low3]).sum(), dhigh=(bu[up3] - se[up3]).sum(),
                         pocpos=(poc - lo) / rngp, bimb=bimb, simb=simb)

# ── 1-min bars for the simulation ──────────────────────────────────────────────
m = pd.read_csv(f"{D}/nq1m.csv", header=None, names=["t", "o", "h", "l", "c", "v"])
m["date"] = pd.to_datetime(m.t, unit="s").dt.strftime("%Y%m%d").astype(int)
m["mins"] = (m.t % 86400) // 60
m1 = {d: g[["mins", "o", "h", "l", "c"]].values for d, g in m[(m.mins >= 570) & (m.mins < 960)].groupby("date")}


def sim(d, entry_min, side, stopd, R):
    """Enter at the open of minute entry_min (ET minutes), stop stopd points, target R×stopd, flat 11:30.
    Stop before target inside a bar; a bar opening through the stop fills at its open. Returns (pts net, exit_min)."""
    a = m1.get(d)
    if a is None: return None
    idx = np.searchsorted(a[:, 0], entry_min)
    if idx >= len(a) or a[idx, 0] != entry_min: return None
    e = a[idx, 1]; st = e - side * stopd; tg = e + side * R * stopd
    for j in range(idx, len(a)):
        mn, o, h, l, c = a[j]
        if mn >= 690:  # 11:30 → out at that minute's open
            return side * (o - e) - COST, mn
        if j > idx and (side > 0 and o <= st or side < 0 and o >= st): return side * (o - e) - COST, mn
        if side > 0 and l <= st or side < 0 and h >= st: return -stopd - COST, mn
        if side > 0 and h >= tg or side < 0 and l <= tg: return R * stopd - COST, mn
    return side * (a[-1][4] - e) - COST, 960


def hm2min(hm): return hm // 100 * 60 + hm % 100


# ── per-session context ────────────────────────────────────────────────────────
b["key"] = b.date * 10000 + b.hhmm
bi = {(r.date, r.hhmm): i for i, r in enumerate(b[["date", "hhmm"]].itertuples(index=False))}
B = b[["o", "h", "l", "c", "vol"]].values


def third_fridays(y0, y1):
    out = []
    for y in range(y0, y1 + 1):
        for mo in (3, 6, 9, 12):
            d0 = dt.date(y, mo, 1); f = d0 + dt.timedelta(days=(4 - d0.weekday()) % 7 + 14)
            out.append(int(f.strftime("%Y%m%d")))
    return out


ROLLS = third_fridays(2023, 2026)
# RTH range for ATR14 and the 20-session opening-volume median
rth = b[(b.hhmm >= 930) & (b.hhmm < 1600)].groupby("date").agg(h=("h", "max"), l=("l", "min"))
rng_by_day = (rth.h - rth.l).to_dict()
openvol = b[(b.hhmm >= 930) & (b.hhmm <= 1055)].groupby("date").vol.median().to_dict()

rows = []   # candidate bars A (with everything needed to build every test)
for k, d in enumerate(rth_days):
    if k < 20 or (d, 930) not in bi: continue
    d1, d2 = rth_days[k - 1], rth_days[k - 2]
    span = (rth_days[k - 3], d)
    roll = any(span[0] < r <= span[1] for r in ROLLS)
    prevr = [rng_by_day[x] for x in rth_days[k - 14:k] if x in rng_by_day]
    if len(prevr) < 10: continue
    atr = float(np.mean(prevr))
    vmed = np.median([openvol[x] for x in rth_days[k - 20:k] if x in openvol])
    poc1, val1, vah1 = prof[d1]; poc2, val2, vah2 = prof[d2]
    env = 1 if (poc1 > poc2 and val1 > val2) else (-1 if (poc1 < poc2 and vah1 < vah2) else 0)
    if (d1, 930) not in bi: continue
    p0 = bi[(d1, 930)]
    for hm in range(930, 1100, 5):
        if hm % 100 >= 60: continue
        if (d, hm) not in bi: continue
        i = bi[(d, hm)]
        if i + 2 >= len(B) or b.date[i + 1] != d or b.date[i + 2] != d: continue
        fa, fb_ = feat.get((d, hm)), feat.get((d, b.hhmm[i + 1]))
        if fa is None or fb_ is None: continue
        oA, hA, lA, cA, vA = B[i]; oB, hB, lB, cB, _ = B[i + 1]; eo = B[i + 2][0]
        entry_min = hm2min(b.hhmm[i + 2]); entryA = hm2min(b.hhmm[i + 1])
        # absorption A, confirmation B
        aL = cA > oA and fa["dlow"] <= -0.056 * fa["vol"] and fa["pocpos"] <= 1 / 3
        aS = cA < oA and fa["dhigh"] >= 0.060 * fa["vol"] and fa["pocpos"] >= 2 / 3
        bL = aL and lB > lA and lB < oB and cB > oB and fb_["bimb"] >= 1
        bS = aS and hB < hA and hB > oB and cB < oB and fb_["simb"] >= 1
        # location (swing over prior-session 09:30 → bar before A)
        W = B[p0:i]
        locL = locS = False
        if len(W) > 3:
            hi_i = int(np.argmax(W[:, 1])); H = W[hi_i, 1]; L = W[:hi_i + 1, 2].min(); R_ = H - L
            if R_ >= 0.5 * atr:
                z0, z1 = H - 0.886 * R_, H - 0.705 * R_
                closes = np.r_[W[hi_i + 1:, 3], cA, cB]
                locL = z0 <= lA <= z1 and z1 < val1 and (closes >= z0).all()
            lo_i = int(np.argmin(W[:, 2])); L2 = W[lo_i, 2]; H2 = W[:lo_i + 1, 1].max(); R2 = H2 - L2
            if R2 >= 0.5 * atr:
                z0, z1 = L2 + 0.705 * R2, L2 + 0.886 * R2
                closes = np.r_[W[lo_i + 1:, 3], cA, cB]
                locS = z0 <= hA <= z1 and z0 > vah1 and (closes <= z1).all()
        rows.append(dict(date=d, hm=hm, roll=roll, env=env, atr=atr, volok=vA >= 0.5 * vmed,
                         aL=aL, aS=aS, bL=bL, bS=bS, locL=locL, locS=locS,
                         lA=lA, hA=hA, lB=lB, hB=hB, cA=cA, entry_min=entry_min, entryA=entryA,
                         src=b.src[i]))
C = pd.DataFrame(rows)
print(f"sessions with context: {C.date.nunique()}, candidate bars {len(C)}; "
      f"A long {C.aL.sum()} short {C.aS.sum()}; A+B long {C.bL.sum()} short {C.bS.sum()}; "
      f"loc long {C.locL.sum()} short {C.locS.sum()}")


def period(d):
    return "disc" if d < 20250101 else ("conf" if d < 20260901 else "coll")


def build(test, R):
    """Signals for one test → list of (date, entry_min, side, stopd). One position at a time per session."""
    sig = []
    for d, g in C.groupby("date"):
        busy_until = -1; n = 0; losses = 0
        for r in g.itertuples(index=False):
            side = 0
            if test == "R8":
                if r.aL: side, stp, em = 1, r.lA - 0.25, r.entryA
                elif r.aS: side, stp, em = -1, r.hA + 0.25, r.entryA
            elif test == "R7":
                if r.locL and r.env > 0: side, stp, em = 1, r.lA - 0.25, r.entryA
                elif r.locS and r.env < 0: side, stp, em = -1, r.hA + 0.25, r.entryA
            else:
                if r.bL: side, stp, em = 1, r.lB - 0.25, r.entry_min
                elif r.bS: side, stp, em = -1, r.hB + 0.25, r.entry_min
                if side and test in ("R3", "R4", "R5", "R6"):
                    if not (r.locL if side > 0 else r.locS): side = 0
                    if side and r.roll: side = 0
                    if side and test in ("R4", "R5", "R6") and r.env != side: side = 0
                if side and test in ("R2", "R5", "R6") and not r.volok: side = 0
            if test in ("R7",) and side and r.roll: side = 0
            if not side or em < busy_until: continue
            if test == "R6" and (n >= 3 or losses >= 2): continue
            # entry price is the open of minute em; stop distance from it
            a = m1.get(d)
            if a is None: continue
            ix = np.searchsorted(a[:, 0], em)
            if ix >= len(a) or a[ix, 0] != em: continue
            e = a[ix, 1]; stopd = max(side * (e - stp), 4.0)
            if side * (e - stp) <= 0: continue
            res = sim(d, em, side, stopd, R)
            if res is None: continue
            pts, xm = res
            sig.append((d, em, side, stopd, pts, xm))
            busy_until = xm; n += 1
            losses = losses + 1 if pts < 0 else 0
    return pd.DataFrame(sig, columns=["date", "em", "side", "stopd", "pts", "xm"])


def stats(t):
    if len(t) == 0: return dict(n=0, wr=np.nan, pf=np.nan, ppt=np.nan, rpt=np.nan, net=0)
    w = t.pts[t.pts > 0].sum(); l_ = -t.pts[t.pts < 0].sum()
    return dict(n=len(t), wr=(t.pts > 0).mean() * 100, pf=w / l_ if l_ > 0 else np.inf, ppt=t.pts.mean(),
                rpt=(t.pts / t.stopd).mean(), net=t.pts.sum())


def controls(t, R):
    """Share of seeds the rule's net beats: random direction; random-time twin (same day, random entry minute on a 5-min
    boundary 09:40–11:05, the rule's side, same stop distance and R)."""
    if len(t) < 5: return np.nan, np.nan
    net = t.pts.sum()
    # random direction: re-simulate each trade with the opposite side once, then mix by coin flips
    opp = np.array([sim(r.date, r.em, -r.side, r.stopd, R)[0] for r in t.itertuples()])
    own = t.pts.values
    flips = rng.integers(0, 2, size=(SEEDS, len(t))).astype(bool)
    rd = np.where(flips, opp, own).sum(axis=1)
    beat_dir = (net > rd).mean()
    mins = [hm2min(h) for h in range(940, 1110, 5) if h % 100 < 60]
    tw = np.zeros(SEEDS)
    for r in t.itertuples():
        cache = {}
        for s in range(SEEDS):
            mn = mins[rng.integers(len(mins))]
            if mn not in cache:
                x = sim(r.date, mn, r.side, r.stopd, R); cache[mn] = x[0] if x else 0.0
            tw[s] += cache[mn]
    return beat_dir, (net > tw).mean()


print(f"\n{'test':4} {'R':>3} | {'period':5} {'n':>4} {'win%':>5} {'PF':>5} {'pts/tr':>7} {'R/tr':>6} {'net':>8} | "
      f"{'>dir':>5} {'>time':>5}")
summary = []
for test in ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"]:
    for R in (1.5, 2.0):
        t = build(test, R)
        t["per"] = t.date.map(period)
        for per in ("disc", "conf", "coll"):
            s = stats(t[t.per == per])
            bd = bt = np.nan
            if per == "disc": bd, bt = controls(t[t.per == per], R)
            print(f"{test:4} {R:>3} | {per:5} {s['n']:>4} {s['wr']:>5.1f} {s['pf']:>5.2f} {s['ppt']:>7.2f} {s['rpt']:>6.3f} "
                  f"{s['net']:>8.1f} | {bd:>5.2f} {bt:>5.2f}")
            summary.append(dict(test=test, R=R, per=per, **s, beat_dir=bd, beat_time=bt))
        # cost stress on discovery
        s15 = (t[t.per == "disc"].pts - 0.5)
        print(f"{'':4} {'':>3} | disc @1.5pt cost: pts/tr {s15.mean() if len(s15) else float('nan'):.2f}")
S = pd.DataFrame(summary)
S.to_csv(f"{D}/robbins_summary.csv", index=False)
d = S[S.per == "disc"]; c = S[S.per == "conf"].set_index(["test", "R"])
print("\nverdicts (pass = disc n≥30, net>0, PF≥1.1, >dir≥0.95, >time≥0.95, conf net>0):")
for r in d.itertuples():
    cn = c.loc[(r.test, r.R)].net
    ok = r.n >= 30 and r.net > 0 and r.pf >= 1.1 and r.beat_dir >= 0.95 and r.beat_time >= 0.95 and cn > 0
    why = [] if ok else [x for x, cond in [("n<30", r.n < 30), ("net≤0", r.net <= 0), ("PF<1.1", r.pf < 1.1),
                                          ("dir", not r.beat_dir >= 0.95), ("time", not r.beat_time >= 0.95),
                                          ("conf≤0", cn <= 0)] if cond]
    print(f"  {r.test} {r.R}R: {'PASS' if ok else 'FAIL ' + ' '.join(why)}")
