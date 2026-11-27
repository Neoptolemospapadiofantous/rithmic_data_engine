#!/usr/bin/env python3
"""More tests on the nine surviving edges: intraday state at entry, target plateau, cost stress, bootstrap of the money path.
Pre-registered: research/preregistered/2026-11-13_more_tests.md
Usage: python3 timing_more.py > out/timing_more.txt
"""
import csv, os, sys, random
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing_exits as T  # noqa: E402  (same bars, simulator, eras)

DEC = T.DEC
PV = {"NQ": 2.0, "ES": 5.0}           # $ per point on 1 MNQ / 1 MES
EXTRA = {"NQ": (1.0, 2.0), "ES": (0.25, 0.5)}
rng = np.random.default_rng(20261113)


def load_bars_v(sym):
    df = pd.read_csv(f"{T.CACHE}/{sym}.csv", header=None, usecols=[0, 1, 2, 3, 4, 5], names=["t", "o", "h", "l", "c", "v"])
    return (df.t.values.astype(np.int64), df.o.values.astype(float), df.h.values.astype(float),
            df.l.values.astype(float), df.c.values.astype(float), df.v.values.astype(float))


def eras_line(vals, eras=T.ERAS):
    return T.fmt_eras(vals, eras)


def main():
    out = print
    bars = {s: load_bars_v(s) for s in ("NQ", "ES")}
    out("MORE TESTS — intraday state at entry, target plateau, cost stress, bootstrap (pre-registered 2026-11-13_more_tests.md)")
    out("net pts per trade per era " + " / ".join(e[0] for e in T.ERAS) + "; decisions use the first three\n")
    passes = []
    daily = {}            # (edge) -> {date: $}
    for eid, sym, tfun, befun in T.EDGES:
        Bv = bars[sym]; B = Bv[:5]; t = B[0]
        rows = list(csv.DictReader(open(f"{T.REP}/{eid}.wf_trades.csv")))
        state = {}
        plateau = {k: {} for k in (2.0, 2.5, 3.0, 3.5, 4.0)}
        cost_x = {0: {}, 1: {}, 2: {}}
        all_net = {}
        dd = {}
        for r in rows:
            e = int(r["entry_epoch"]); d = int(r["dir"]); y = int(r["date"][:4])
            era = T.era_of(y, T.ERAS)
            if era is None:
                continue
            net = float(r["net_pts"]); cost = float(r["gross_pts"]) - net
            all_net.setdefault(era, []).append(net)
            for k, x in enumerate((0.0,) + EXTRA[sym]):
                cost_x[k].setdefault(era, []).append(net - x)
            if y >= 2019:
                dd[r["date"]] = dd.get(r["date"], 0.0) + net * PV[sym]
            i0 = T.idx_at(t, e)
            day = e // 86400
            iop = T.idx_at(t, day * 86400 + 9 * 3600 + 1800)
            i_end = np.searchsorted(t, day * 86400 + 15 * 3600 + 55 * 60)
            if i0 < 0 or i_end <= i0 or i_end >= len(t):
                continue
            stop = float(r["stop_pts"]); atr = float(r["atr"])
            # F. plateau (only the fixed-2R edges)
            if eid in ("gap_or_retest", "gap_breakout", "es_gap_or_retest"):
                entry = B[1][i0]
                for k in plateau:
                    g = T.sim(B, i0, i_end, d, entry, stop, stop, atr, "std", tgtR=k)
                    plateau[k].setdefault(era, []).append(g - cost)
            # E. state at entry (bars 09:30 .. entry-1), intraday entries only
            if iop >= 0 and i0 - iop >= 5:
                o930 = B[1][iop]; c = B[4][iop:i0]; h = B[2][iop:i0]; l = B[3][iop:i0]; v = Bv[5][iop:i0]
                px = c[-1]
                moves = np.abs(np.diff(np.concatenate([[o930], c]))).sum()
                eff = abs(px - o930) / moves if moves > 0 else 0.0
                rs = (h.max() - l.min()) / atr if atr > 0 else np.nan
                tp = (h + l + c) / 3
                vw = (tp * v).sum() / v.sum() if v.sum() > 0 else np.nan
                labels = {
                    "efficiency 09:30→entry": "<0.2" if eff < 0.2 else "0.2-0.4" if eff < 0.4 else ">=0.4",
                    "range so far / ATR": "<0.4" if rs < 0.4 else "0.4-0.7" if rs < 0.7 else ">=0.7",
                    "trade side of VWAP": "yes" if np.isfinite(vw) and (px - vw) * d > 0 else "no",
                    "move since open": "with" if (px - o930) * d > 0 else "against",
                }
                for cat, lab in labels.items():
                    state.setdefault(cat, {}).setdefault(lab, {}).setdefault(era, []).append(net)
        daily[eid] = dd
        out("=" * 118)
        out(f"{eid} ({sym})")
        out(f"  all trades                   {eras_line(all_net)}")
        if state:
            out("  E. state known at entry")
            for cat in state:
                for lab in sorted(state[cat]):
                    vals = state[cat][lab]
                    skip = all(vals.get(e) and len(vals[e]) >= 30 and np.mean(vals[e]) < 0 for e, _, _ in DEC)
                    keep = all(vals.get(e) and len(vals[e]) >= 30 and np.mean(vals[e]) > np.mean(all_net[e]) for e, _, _ in DEC)
                    mark = "SKIP rule met" if skip else ("KEEP-only candidate" if keep else "")
                    out(f"   {cat:24s} {lab:8s} {eras_line(vals)} {mark}")
                    if skip:
                        passes.append(f"{eid}: skip {cat} {lab}")
                    if keep:
                        passes.append(f"{eid}: keep-only candidate {cat} {lab}")
        if plateau[2.0]:
            out("  F. target plateau (same stop)")
            for k in sorted(plateau):
                out(f"   {k:3.1f}R                       {eras_line(plateau[k])}")
            up = [k for k in (2.5, 3.0, 3.5) if all(np.mean(plateau[k][e]) >= np.mean(plateau[2.0][e]) for e, _, _ in DEC)]
            out(f"   targets at/above 2R in all three eras: {up or 'none'}")
            passes.append(f"{eid}: plateau {up or 'none'}")
        out("  G. cost stress (net per trade)")
        for k, x in enumerate((0.0,) + EXTRA[sym]):
            vals = cost_x[k]
            ok = all(vals.get(e) and np.mean(vals[e]) > 0 for e in ("2019-22", "2023-24"))
            out(f"   +{x:4.2f} pts                  {eras_line(vals)} {'survives 2019-24' if ok else 'FAILS 2019-24'}")
        out()
    # H. bootstrap of monthly P&L, 1 micro per trade, 2019+
    out("=" * 118)
    out("H. money path, 1 micro per trade (MNQ $2/pt, MES $5/pt), trades 2019-01 → end, monthly block bootstrap 5,000×")
    out(f"   {'edge':18s} {'months':>6s} {'median $/yr':>11s} {'5th pct $/yr':>12s} {'P(losing yr)':>12s} {'median maxDD':>12s} {'95th maxDD':>10s}")
    book = {}
    for eid, dd in daily.items():
        for k, v in dd.items():
            book[k] = book.get(k, 0.0) + v
    for name, dd in list(daily.items()) + [("BOOK (all nine)", book)]:
        if not dd:
            continue
        s = pd.Series(dd)
        s.index = pd.to_datetime(s.index, format="%Y%m%d")
        months = pd.period_range(s.index.min(), s.index.max(), freq="M")
        m = s.groupby(s.index.to_period("M")).sum().reindex(months, fill_value=0.0)
        days_by_m = {p: s[s.index.to_period("M") == p].values for p in months}
        mv = m.values; n = len(mv)
        yr, p_lose, dds = [], [], []
        keys = list(months)
        for _ in range(5000):
            pick = rng.integers(0, n, 12)
            yr.append(mv[pick].sum())
            path = np.concatenate([days_by_m[keys[j]] for j in rng.integers(0, n, n)] or [np.zeros(1)])
            eq = np.cumsum(path)
            dds.append((np.maximum.accumulate(np.concatenate([[0], eq]))[1:] - eq).max() if len(eq) else 0)
        yr = np.array(yr); dds = np.array(dds)
        out(f"   {name:18s} {n:6d} {np.median(yr):11,.0f} {np.percentile(yr, 5):12,.0f} {np.mean(yr < 0) * 100:11.1f}% "
            f"{np.median(dds):12,.0f} {np.percentile(dds, 95):10,.0f}")
    out("   (max drawdown is over a path as long as the real 2019+ history; the book sums trades — overlapping same-market")
    out("    positions on one account are NOT netted, so the book row is an upper bound on size)")
    out()
    out("RULE OUTCOMES:")
    for p in passes or ["none"]:
        out("  " + p)


if __name__ == "__main__":
    main()
