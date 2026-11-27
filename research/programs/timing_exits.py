#!/usr/bin/env python3
"""Entry time, exits/trails, random twins and session types on the nine surviving edges.
Pre-registered: research/preregistered/2026-11-13_timing_exits_sessions.md
Usage: python3 timing_exits.py [REPORTS_DIR] [CACHE_DIR] > out/timing_exits.txt
"""
import csv, os, sys, datetime as dt, random
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REP = sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/data/edge_lab/reports"
CACHE = sys.argv[2] if len(sys.argv) > 2 else f"{ROOT}/data/edge_lab/cache"
VIXF = f"{ROOT}/data/regime/VIX_History.csv"

# id, market, baseline target in R from the variant index (params are expanded in alphabetical key order,
# last key fastest — edge_lab.hpp grid() over a std::map), baseline break-even flag
def tgt_fixed(r): return lambda var: r
def tgt_casc(var): return [2.0, 3.0][(var // 3) % 2]          # k1, k2, rr, stopk
EDGES = [
    ("gap_or_retest", "NQ", tgt_fixed(2.0), lambda v: False),
    ("gap_breakout", "NQ", tgt_fixed(2.0), lambda v: False),
    ("cascade_noon", "NQ", tgt_casc, lambda v: False),
    ("so_cascade", "NQ", tgt_casc, lambda v: False),
    ("es_cascade", "ES", tgt_casc, lambda v: False),
    ("es_gap_or_retest", "ES", tgt_fixed(2.0), lambda v: False),
    ("weak_day_long", "NQ", tgt_fixed(0.0), lambda v: False),
    ("monday_long", "NQ", tgt_fixed(0.0), lambda v: False),
    ("hold_m1_1000", "NQ", tgt_fixed(50.0), lambda v: v // 2 == 1),   # b, s
]
ERAS = [("2010-18", 2010, 2018), ("2019-22", 2019, 2022), ("2023-24", 2023, 2024), ("2025-26 look", 2025, 2026)]
DEC = ERAS[:3]
VARIANTS = ["base", "V0 hold", "V1 1R", "V2 2R", "V3 3R", "V4 60m", "V5 120m", "V6 BE1R",
            "V7 tr.25", "V8 tr.5", "V9 tr1.0", "V10 1Rtr"]
NTWIN = 3
rng = random.Random(20261113)


def load_bars(sym):
    df = pd.read_csv(f"{CACHE}/{sym}.csv", header=None, usecols=[0, 1, 2, 3, 4], names=["t", "o", "h", "l", "c"])
    return (df.t.values.astype(np.int64), df.o.values.astype(float), df.h.values.astype(float),
            df.l.values.astype(float), df.c.values.astype(float))


def daily_table(B):
    t, o, h, l, c = B
    sec = t % 86400
    rth = (sec >= 9 * 3600 + 1800) & (sec < 16 * 3600)
    d = (t // 86400)[rth]
    df = pd.DataFrame({"d": d, "o": o[rth], "h": h[rth], "l": l[rth], "c": c[rth]})
    g = df.groupby("d").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
    g["rng"] = g.h - g.l
    g["atr"] = g.rng.rolling(14).mean().shift(1)                     # prior 14 sessions
    g["pc"] = g.c.shift(1)
    g["gap"] = (g.o - g.pc) / g.atr
    eff = (g.c - g.o).abs() / g.rng.replace(0, np.nan)
    g["type"] = np.where(eff >= 0.6, "trend", np.where(eff <= 0.3, "range", "normal"))
    g["ptype"] = g.type.shift(1)
    g["atr_up"] = g.atr > g.atr.shift(20)
    g["rng_atr"] = g.rng / g.atr
    return g


def load_vix():
    v = {}
    for r in csv.DictReader(open(VIXF)):
        m, dd, y = r["DATE"].split("/")
        v[dt.date(int(y), int(m), int(dd))] = float(r["CLOSE"])
    return v


def sim(B, i0, i_end, d, entry, stop, R, atr, mode, tgtR=0.0, be=False, mins=0, trail=0.0):
    """One trade from bar i0 (fill at open[i0]) to the open of bar i_end. Returns gross points."""
    _, o, h, l, c = B
    if i_end <= i0:
        return 0.0
    hi = (h[i0:i_end] - entry) * d if d > 0 else (entry - l[i0:i_end])
    lo = (l[i0:i_end] - entry) * d if d > 0 else (entry - h[i0:i_end])
    op = (o[i0:i_end] - entry) * d
    n = len(hi)
    end_val = (o[i_end] - entry) * d
    if mode == "time":
        n = min(n, mins)
        end_val = (o[i0 + n] - entry) * d if i0 + n < len(o) else (c[i0 + n - 1] - entry) * d
        hi, lo, op = hi[:n], lo[:n], op[:n]
    level = np.full(n, -stop if stop > 0 else -np.inf)
    peak_prev = np.concatenate([[0.0], np.maximum.accumulate(hi)[:-1]]) if n else np.zeros(0)
    if be and R > 0:
        level = np.where(peak_prev >= R, np.maximum(level, 0.0), level)
    if trail > 0:
        level = np.maximum(level, peak_prev - trail)
    if mode == "rtrail" and R > 0:
        level = np.where(peak_prev >= R, np.maximum(level, peak_prev - R), level)
    hit_s = np.nonzero(lo <= level)[0]
    tp = tgtR * R if (tgtR > 0 and R > 0) else np.inf
    hit_t = np.nonzero(hi >= tp)[0] if np.isfinite(tp) else np.zeros(0, dtype=int)
    js = hit_s[0] if len(hit_s) else n
    jt = hit_t[0] if len(hit_t) else n
    if js <= jt and js < n:                                           # stop first in a shared bar
        return min(op[js], level[js])                                 # a bar opening through the level fills at its open
    if jt < n:
        return tp
    return end_val


def run_variant(B, i0, i_end, d, entry, stop, R, atr, v, base_t, base_be):
    if v == "base":
        return sim(B, i0, i_end, d, entry, stop, R, atr, "std", tgtR=base_t, be=base_be)
    if v == "V0 hold":
        return sim(B, i0, i_end, d, entry, stop, R, atr, "std")
    if v in ("V1 1R", "V2 2R", "V3 3R"):
        return sim(B, i0, i_end, d, entry, stop, R, atr, "std", tgtR=float(v[3]))
    if v == "V4 60m":
        return sim(B, i0, i_end, d, entry, stop, R, atr, "time", mins=60)
    if v == "V5 120m":
        return sim(B, i0, i_end, d, entry, stop, R, atr, "time", mins=120)
    if v == "V6 BE1R":
        return sim(B, i0, i_end, d, entry, stop, R, atr, "std", be=True)
    if v.startswith("V7") or v.startswith("V8") or v.startswith("V9"):
        k = {"V7": 0.25, "V8": 0.5, "V9": 1.0}[v[:2]]
        return sim(B, i0, i_end, d, entry, stop, R, atr, "std", trail=k * atr)
    if v == "V10 1Rtr":
        return sim(B, i0, i_end, d, entry, stop, R, atr, "rtrail")
    raise ValueError(v)


def idx_at(t, ts):
    i = np.searchsorted(t, ts)
    return i if i < len(t) and t[i] == ts else -1


def era_of(y, eras):
    for name, a, b in eras:
        if a <= y <= b:
            return name
    return None


def fmt_eras(vals, eras=ERAS, n=None):
    out = []
    for name, _, _ in eras:
        a = vals.get(name, [])
        out.append(f"{np.mean(a):+7.2f}(n{len(a):4d})" if len(a) else "      -       ")
    return " ".join(out)


def main():
    vix = load_vix()
    bars, days = {}, {}
    for s in ("NQ", "ES"):
        bars[s] = load_bars(s)
        days[s] = daily_table(bars[s])
    print("ENTRY TIME / EXITS / TRAILS / RANDOM TWINS / SESSION TYPES — nine surviving edges, walk-forward trades")
    print("pre-registered research/preregistered/2026-11-13_timing_exits_sessions.md; net pts per trade per era "
          + " / ".join(e[0] for e in ERAS) + "; decisions use the first three only\n")
    summary = []
    for eid, sym, tfun, befun in EDGES:
        B = bars[sym]; t = B[0]; D = days[sym]
        dkeys = D.index.values
        rows = list(csv.DictReader(open(f"{REP}/{eid}.wf_trades.csv")))
        res = {v: {} for v in VARIANTS}; twin = {v: {} for v in VARIANTS}
        file_net = {}; chk_err = []
        bucket = {}; bucket_tw = {}
        cats = {}
        for r in rows:
            e = int(r["entry_epoch"]); x = int(r["exit_epoch"]); d = int(r["dir"])
            y = int(r["date"][:4]); era = era_of(y, ERAS)
            if era is None:
                continue
            cost = float(r["gross_pts"]) - float(r["net_pts"])
            stop = float(r["stop_pts"]); atr = float(r["atr"]); var = int(r["var"])
            i0 = idx_at(t, e)
            day = e // 86400
            flat_ts = day * 86400 + 15 * 3600 + 55 * 60
            i_end = np.searchsorted(t, flat_ts)
            if i0 < 0 or i_end <= i0 or i_end >= len(t):
                continue
            entry = B[1][i0]
            R = stop if stop > 0 else 0.25 * atr
            bt, bb = tfun(var), befun(var)
            file_net.setdefault(era, []).append(float(r["net_pts"]))
            vals = {}
            for v in VARIANTS:
                g = run_variant(B, i0, i_end, d, entry, stop, R, atr, v, bt, bb)
                vals[v] = g - cost
                res[v].setdefault(era, []).append(g - cost)
            chk_err.append(abs((vals["base"] + cost) - float(r["gross_pts"])))
            # twins: same clock time on other sessions within ±40, never the same day
            pos = np.searchsorted(dkeys, day)
            my_atr = D.atr.iloc[pos] if pos < len(dkeys) and dkeys[pos] == day else np.nan
            tw_vals = {v: [] for v in VARIANTS}
            cands = [k for k in range(max(0, pos - 40), min(len(dkeys), pos + 41)) if k != pos]
            rng.shuffle(cands)
            got = 0
            for k in cands:
                if got >= NTWIN:
                    break
                td = dkeys[k]; ta = D.atr.iloc[k]
                j0 = idx_at(t, td * 86400 + (e % 86400))
                je = np.searchsorted(t, td * 86400 + 15 * 3600 + 55 * 60)
                if j0 < 0 or je <= j0 or je >= len(t) or not np.isfinite(ta) or not np.isfinite(my_atr) or my_atr <= 0:
                    continue
                sc = ta / my_atr
                ts_ = stop * sc; ta_ = atr * sc; tR = R * sc
                for v in VARIANTS:
                    tw_vals[v].append(run_variant(B, j0, je, d, B[1][j0], ts_, tR, ta_, v, bt, bb) - cost)
                got += 1
            if got:
                for v in VARIANTS:
                    twin[v].setdefault(era, []).append(float(np.mean(tw_vals[v])))
            # A. entry half-hour (on the spec's own exit = file net)
            sec = e % 86400
            hh = f"{sec // 3600:02d}:{(sec % 3600) // 1800 * 30:02d}"
            bucket.setdefault(hh, {}).setdefault(era, []).append(float(r["net_pts"]))
            if got:
                bucket_tw.setdefault(hh, {}).setdefault(era, []).append(float(np.mean(tw_vals["base"])))
            # D. session categories
            if pos < len(dkeys) and dkeys[pos] == day:
                row = D.iloc[pos]
                gap = row.gap
                prev = dt.date(1970, 1, 1) + dt.timedelta(days=int(dkeys[pos - 1])) if pos > 0 else None
                pv = vix.get(prev) if prev else None
                labels = {
                    "gap/ATR": None if not np.isfinite(gap) else ("|g|<0.10" if abs(gap) < 0.10 else "|g|0.10-0.30" if abs(gap) < 0.30 else "|g|>=0.30"),
                    "gap side": None if not np.isfinite(gap) else ("with trade" if gap * d > 0 else "against"),
                    "prior VIX": None if pv is None else ("<15" if pv < 15 else "15-20" if pv < 20 else ">=20"),
                    "prior day": row.ptype if isinstance(row.ptype, str) else None,
                    "ATR trend": "rising" if row.atr_up else "falling",
                    "weekday": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][dt.date(int(r["date"][:4]), int(r["date"][4:6]), int(r["date"][6:])).weekday()],
                    "TODAY type (after close)": row.type,
                    "TODAY range/ATR (after close)": None if not np.isfinite(row.rng_atr) else ("<0.8" if row.rng_atr < 0.8 else "0.8-1.2" if row.rng_atr < 1.2 else ">=1.2"),
                }
                for cat, lab in labels.items():
                    if lab is not None:
                        cats.setdefault(cat, {}).setdefault(lab, {}).setdefault(era, []).append(float(r["net_pts"]))
        # ---------- report ----------
        print("=" * 118)
        n_all = sum(len(a) for a in file_net.values())
        print(f"{eid} ({sym})  trades {n_all}   re-sim check: median |base − file gross| = {np.median(chk_err):.2f} pts, "
              f"{np.mean(np.array(chk_err) < 0.5) * 100:.0f} % within 0.5")
        print(f"  file net (spec exit)       {fmt_eras(file_net)}")
        print("  B/C. exits — real | twin (other days, same clock) | real − twin;  ✓ = adopt rule met")
        base_edge = {era: np.mean(res['base'][era]) - np.mean(twin['base'][era]) for era, _, _ in DEC
                     if res['base'].get(era) and twin['base'].get(era)}
        for v in VARIANTS:
            edge = {era: np.mean(res[v][era]) - np.mean(twin[v][era]) for era, _, _ in ERAS
                    if res[v].get(era) and twin[v].get(era)}
            better = v != "base" and all(np.mean(res[v][e]) > np.mean(res["base"][e]) for e, _, _ in DEC if res[v].get(e))
            beats = v != "base" and all(edge.get(e, -1e9) > base_edge.get(e, 1e9) for e, _, _ in DEC)
            mark = "✓" if better and beats else ("(1)" if better else "")
            eds = " ".join(f"{edge.get(e, float('nan')):+6.2f}" for e, _, _ in ERAS)
            print(f"   {v:9s} {fmt_eras(res[v])} | twin {' '.join(f'{np.mean(twin[v][e]):+6.2f}' if twin[v].get(e) else '   -  ' for e,_,_ in ERAS)} | edge {eds} {mark}")
            if v != "base" and better and beats:
                summary.append(f"{eid}: exit {v} meets the adopt rule")
        print("  A. entry half-hour (spec exit): real | real − twin")
        for hh in sorted(bucket):
            vals = bucket[hh]; tw = bucket_tw.get(hh, {})
            ed = " ".join(f"{np.mean(vals[e]) - np.mean(tw[e]):+6.2f}" if vals.get(e) and tw.get(e) else "   -  " for e, _, _ in ERAS)
            skip = all(vals.get(e) and len(vals[e]) >= 30 and np.mean(vals[e]) < 0 and tw.get(e) and np.mean(vals[e]) < np.mean(tw[e]) for e, _, _ in DEC)
            print(f"   {hh}   {fmt_eras(vals)} | edge {ed} {'SKIP rule met' if skip else ''}")
            if skip:
                summary.append(f"{eid}: entry bucket {hh} meets the skip rule")
        print("  D. session categories (spec exit, net/trade)")
        for cat in cats:
            for lab in sorted(cats[cat]):
                vals = cats[cat][lab]
                skip = not cat.startswith("TODAY") and all(vals.get(e) and len(vals[e]) >= 30 and np.mean(vals[e]) < 0 for e, _, _ in DEC)
                print(f"   {cat:30s} {lab:12s} {fmt_eras(vals)} {'SKIP rule met' if skip else ''}")
                if skip:
                    summary.append(f"{eid}: skip {cat} = {lab}")
        print()
    print("=" * 118)
    print("RULE PASSES (pre-registered):")
    for s in summary or ["none"]:
        print("  " + s)


if __name__ == "__main__":
    main()
