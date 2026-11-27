#!/usr/bin/env python3
"""Drawdown reduction on the book of the nine surviving edges.
Pre-registered: research/preregistered/2026-11-13_drawdown.md
Usage: python3 drawdown_book.py > out/drawdown_book.txt
"""
import csv, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing_exits as T  # noqa: E402

PV = {"NQ": 2.0, "ES": 5.0}
MOMENTUM = {"gap_or_retest", "gap_breakout", "cascade_noon", "so_cascade", "hold_m1_1000", "es_gap_or_retest", "es_cascade"}
ERAS = [("2010-18", 2010, 2018), ("2019-22", 2019, 2022), ("2023-24", 2023, 2024), ("2025-26 look", 2025, 2026)]
DEC = ERAS[:3]


def load_trades():
    tr = []
    for eid, sym, _, _ in T.EDGES:
        for r in csv.DictReader(open(f"{T.REP}/{eid}.wf_trades.csv")):
            stop = float(r["stop_pts"]); atr = float(r["atr"])
            tr.append(dict(edge=eid, sym=sym, date=r["date"], y=int(r["date"][:4]), e=int(r["entry_epoch"]),
                           x=int(r["exit_epoch"]), usd=float(r["net_pts"]) * PV[sym],
                           risk=(stop if stop > 0 else 0.25 * atr) * PV[sym]))
    tr.sort(key=lambda t: (t["e"], t["edge"]))
    return tr


def run(trades, edges=None, one_mom=False, one_pos=False, day_stop=None, const_risk=None, brake=None):
    """Returns a list of (date, $) for the trades taken, in entry order."""
    taken = []
    open_until = {}              # market -> exit epoch of the open trade
    mom_day = set()
    day_closed = {}              # date -> list of (exit epoch, $) for taken trades
    peak = eq = 0.0
    pending = []                 # (exit epoch, $) not yet realised
    for t in trades:
        still = []
        for xe, u in pending:
            if xe <= t["e"]:
                eq += u; peak = max(peak, eq)
            else:
                still.append((xe, u))
        pending = still
        if edges is not None and t["edge"] not in edges:
            continue
        if one_mom and t["edge"] in MOMENTUM and t["date"] in mom_day:
            continue
        if one_pos and open_until.get(t["sym"], 0) > t["e"]:
            continue
        if day_stop is not None:
            real = sum(u for xe, u in day_closed.get(t["date"], []) if xe <= t["e"])
            if real <= day_stop:
                continue
        units = 1.0
        if const_risk is not None:
            units = const_risk / t["risk"] if t["risk"] > 0 else 1.0
        if brake is not None and peak - eq > brake:
            units *= 0.5
        usd = t["usd"] * units
        taken.append((t["date"], t["y"], usd))
        pending.append((t["x"], usd))         # realised at its exit
        open_until[t["sym"]] = max(open_until.get(t["sym"], 0), t["x"])
        if t["edge"] in MOMENTUM:
            mom_day.add(t["date"])
        day_closed.setdefault(t["date"], []).append((t["x"], usd))
    return taken


def metrics(taken, a, b):
    rows = [(d, u) for d, y, u in taken if a <= y <= b]
    if not rows:
        return None
    s = pd.Series([u for _, u in rows], index=pd.to_datetime([d for d, _ in rows], format="%Y%m%d"))
    daily = s.groupby(level=0).sum()
    eq = daily.cumsum()
    mdd = float((eq.cummax().clip(lower=0) - eq).max())
    mdd = max(mdd, float(-eq.min()) if eq.min() < 0 else 0.0)
    years = max((daily.index.max() - daily.index.min()).days / 365.25, 0.5)
    yr = float(daily.sum() / years)
    m = daily.groupby(daily.index.to_period("M")).sum()
    return dict(yr=yr, mdd=mdd, ratio=yr / mdd if mdd > 0 else np.inf, worst_m=float(m.min()),
                pos_m=float((m > 0).mean() * 100), n=len(rows))


def main():
    out = print
    trades = load_trades()
    # B1: rank edges by $/maxDD on 2010-22 only
    score = {}
    for eid, *_ in T.EDGES:
        m = metrics(run(trades, edges={eid}), 2010, 2022)
        score[eid] = m["ratio"] if m else -1
    worst3 = sorted(score, key=score.get)[:3]
    keep = {e for e in score if e not in worst3}
    # B5 K: mean units 2019-24 = 1
    risks = [t["risk"] for t in trades if 2019 <= t["y"] <= 2024]
    K = 1.0 / np.mean([1.0 / r for r in risks if r > 0])
    V = [
        ("B0 all nine", dict()),
        (f"B1 drop {','.join(worst3)}", dict(edges=keep)),
        ("B2 one momentum/day", dict(one_mom=True)),
        ("B3 one pos/market", dict(one_pos=True)),
        ("B4 day stop -$300", dict(day_stop=-300)),
        ("B4b day stop -$500", dict(day_stop=-500)),
        ("B5 const $ risk", dict(const_risk=K)),
        ("B6 DD brake $3k", dict(brake=3000)),
        ("B7 B3+B5", dict(one_pos=True, const_risk=K)),
        ("B8 B3+B5+B6", dict(one_pos=True, const_risk=K, brake=3000)),
    ]
    out("DRAWDOWN — book of the nine surviving edges, 1 micro per trade (pre-registered 2026-11-13_drawdown.md)")
    out(f"B1 ranking $/maxDD 2010-22: " + ", ".join(f"{e} {score[e]:.2f}" for e in sorted(score, key=score.get)))
    out(f"B5 K = ${K:.0f} risk per trade (mean units 2019-24 = 1)\n")
    hdr = "  ".join(f"{e[0]:>32s}" for e in ERAS)
    out(f"{'variant':28s}  {hdr}")
    out(f"{'':28s}  " + "  ".join(f"{'$/yr   maxDD  ratio  worstM  %M+':>32s}" for _ in ERAS))
    base = None
    res = {}
    for name, kw in V:
        tk = run(trades, **kw)
        ms = {e[0]: metrics(tk, e[1], e[2]) for e in ERAS}
        res[name] = ms
        if base is None:
            base = ms
        cells = []
        for e in ERAS:
            m = ms[e[0]]
            cells.append(f"{m['yr']:7,.0f} {m['mdd']:6,.0f} {m['ratio']:5.2f} {m['worst_m']:7,.0f} {m['pos_m']:3.0f}" if m else f"{'-':>32s}")
        ok = name != "B0 all nine" and all(ms[e[0]]["ratio"] > base[e[0]]["ratio"] and ms[e[0]]["mdd"] < base[e[0]]["mdd"] for e in DEC)
        out(f"{name:28s}  " + "  ".join(f"{c:>32s}" for c in cells) + ("  ✓ ADOPT RULE MET" if ok else ""))
    out("\nNotes: the B6 brake and B4 day stop see only trades already exited at the new entry. B5 sizes are fractional")
    out("(research measure); on an account round to whole micros. Drawdown = closed-trade daily equity (intraday open loss not included).")


if __name__ == "__main__":
    main()
