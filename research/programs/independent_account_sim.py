#!/usr/bin/env python3
"""Independent account simulator — flags-only book on a "Lucid Flex 50K".

Written WITHOUT reading the existing simulator (abk_monthly_firms.py /
abk_allfirms.py); it is a second, unanchored implementation used to
cross-check that one.

Inputs (read-only):
  research/programs/out/flags_abkcfg_trades.csv   one row per flag trade
  data/edge_lab/cache/NQ.csv                      1-minute NQ bars, epoch =
                                                  New-York wall-clock seconds
Output:
  research/programs/out/independent_account_sim.txt

Method
  1. Each trade is walked through the 1-minute bars from its entry minute until
     its stop or target price trades, or 15:55 New York.  That gives the exit
     minute and the worst open loss in points (capped at the stop distance,
     since the stop closes the position).  The realised points are the CSV's
     `pts` column, never recomputed.
  2. Dollars per trade = pts x $2 x contracts - $0.50 x contracts.
  3. The account is run trade by trade.  The floor is tested against the
     balance INCLUDING the worst open loss of the open trade.
  4. Evaluation -> funded -> payouts, per the constants below.

Optional: DAILY_CSV=<file with "YYYYMMDD,usd[,worst_open_usd]" rows> replaces
steps 1-2 with a ready-made daily P&L (used to feed this simulator the existing
engine's rescaled P&L and so separate rule differences from data differences).
"""
import calendar
import csv
import datetime as dt
import os
import sys

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TRADES_CSV = os.path.join(REPO, "research/programs/out/flags_abkcfg_trades.csv")
BARS_CSV = os.path.join(REPO, "data/edge_lab/cache/NQ.csv")
OUT_TXT = os.path.join(REPO, "research/programs/out/independent_account_sim.txt")

# ---- the trade book --------------------------------------------------------
CONTRACTS = int(os.environ.get("CONTRACTS", "3"))  # MNQ per flag trade
USD_PER_POINT = 2.0                # one MNQ
COST_PER_CONTRACT = 0.50           # $5 per NQ round trip = $0.50 per MNQ
FLAT_MINUTE = 15 * 60 + 55         # 15:55 New York: everything is closed

# ---- Lucid Flex 50K, as the firm describes it -------------------------------
START_BALANCE = 50_000.0
EVAL_TARGET = 3_000.0              # profit target
TRAIL = 2_000.0                    # end-of-day trailing drawdown
EVAL_MIN_DAYS = 2                  # minimum trading days
EVAL_CONSISTENCY = 0.50            # best day <= 50 % of total profit at the pass
EVAL_FEE = 80.50                   # per attempt
FUNDED_LOCK_TRIGGER = 52_100.0     # end-of-day balance that locks the floor
FUNDED_LOCK_FLOOR = 50_100.0       # ... at this level
PAYOUT_WIN_DAYS = 5                # winning days since the last payout
PAYOUT_WIN_DAY_USD = 150.0         # a winning day is >= this
PAYOUT_SHARE_OF_PROFIT = 0.50      # payout = 50 % of profit above start
PAYOUT_CAP = 2_000.0
PAYOUT_MIN = 500.0
TRADER_SPLIT = 0.90
# No daily loss limit.  No funded activation fee is described, so none charged.

PERIODS = [("2010-07..2019-12", 20100701, 20191231),
           ("2020-01..2026-11", 20200101, 20261130),
           ("2025-01..2026-11", 20250101, 20261130)]
# The bar file (and so the trade list) has nothing 2026-03-20 -> 2026-09-18.
GAP_MONTHS = {(2026, m) for m in (4, 5, 6, 7, 8)}   # months with no data at all


# ---- step 1: exit minute and worst open loss per trade ----------------------
def load_bars():
    cache = os.environ.get("BARS_NPY")
    if cache and os.path.exists(cache):
        return np.load(cache)
    return np.loadtxt(BARS_CSV, delimiter=",", usecols=(0, 1, 2, 3, 4))


def load_trades(bars):
    """-> list of dicts: day, entry_min, exit_min, pts, mae_pts (>= 0)."""
    ep = bars[:, 0].astype(np.int64)
    hi, lo = bars[:, 2], bars[:, 3]
    out, stats = [], dict(n=0, reason_mismatch=0, no_bar=0)
    for r in csv.reader(open(TRADES_CSV)):
        day = int(r[0])
        long_ = r[2] == "LONG"
        hh, mm = r[3].split(":")
        entry_min = int(hh) * 60 + int(mm)
        entry, stop, target, pts, reason = float(r[4]), float(r[5]), float(r[6]), float(r[9]), r[11]
        d = dt.datetime.strptime(r[0], "%Y%m%d")
        day0 = calendar.timegm(d.timetuple())
        i = int(np.searchsorted(ep, day0 + entry_min * 60))
        stop_dist = abs(entry - stop)
        mae, exit_min, found = 0.0, FLAT_MINUTE, None
        if i >= len(ep) or ep[i] // 86400 != day0 // 86400:
            stats["no_bar"] += 1
        while i < len(ep) and ep[i] < day0 + FLAT_MINUTE * 60:
            adverse = (entry - lo[i]) if long_ else (hi[i] - entry)
            mae = max(mae, adverse)
            hit_stop = (lo[i] <= stop) if long_ else (hi[i] >= stop)
            hit_tgt = (hi[i] >= target) if long_ else (lo[i] <= target)
            if hit_stop or hit_tgt:
                # both in one bar: the stop is assumed first (conservative)
                found = "stop" if hit_stop else "target"
                exit_min = int((ep[i] - day0) // 60)
                break
            i += 1
        if found is None:
            found = "eod"
        if found != reason:
            stats["reason_mismatch"] += 1
            if reason == "stop":       # the list says stopped: full stop distance
                mae = stop_dist
        mae = min(mae, stop_dist)
        if reason == "stop":
            mae = max(mae, -pts)
        stats["n"] += 1
        out.append(dict(day=day, entry_min=entry_min, exit_min=exit_min, pts=pts, mae=mae))
    out.sort(key=lambda t: (t["day"], t["entry_min"]))
    return out, stats


def to_days(trades):
    """-> {day: [(realised_usd, worst_open_usd <= 0), ...] in time order}."""
    days = {}
    for t in trades:
        usd = t["pts"] * USD_PER_POINT * CONTRACTS - COST_PER_CONTRACT * CONTRACTS
        worst = -t["mae"] * USD_PER_POINT * CONTRACTS - COST_PER_CONTRACT * CONTRACTS
        days.setdefault(t["day"], []).append((usd, min(worst, usd, 0.0)))
    return days


def load_daily_csv(path):
    days = {}
    for r in csv.reader(open(path)):
        usd = float(r[1])
        worst = float(r[2]) if len(r) > 2 and r[2] != "" else min(usd, 0.0)
        days.setdefault(int(r[0]), []).append((usd, min(worst, usd, 0.0)))
    return days


# ---- step 3-4: the account ---------------------------------------------------
def simulate(days, d0, d1):
    """Run evaluation -> funded -> payouts over the trade days in [d0, d1]."""
    cal = [d for d in sorted(days) if d0 <= d <= d1]
    ev = dict(evals=0, passes=0, eval_fails=0, funded_blown=0, payouts=0,
              paid=0.0, fees=0.0, payout_months=set(), payout_days=[])
    phase = None                      # None -> buy an evaluation on this day
    for d in cal:
        if phase is None:
            phase = "eval"
            ev["evals"] += 1
            ev["fees"] += EVAL_FEE
            bal, floor = START_BALANCE, START_BALANCE - TRAIL
            day_pnls = []
        day_start, dead = bal, False
        for usd, worst in days[d]:
            if bal + worst <= floor:  # open loss touches the floor: account closed
                dead = True
                break
            bal += usd
            if bal <= floor:
                dead = True
                break
        if dead:
            if phase == "eval":
                ev["eval_fails"] += 1
            else:
                ev["funded_blown"] += 1
            phase = None              # a new evaluation starts on the next trade day
            continue
        day_pnl = bal - day_start
        # ---- end of day ----
        if phase == "eval":
            day_pnls.append(day_pnl)
            floor = max(floor, bal - TRAIL)
            profit = bal - START_BALANCE
            if (profit >= EVAL_TARGET and len(day_pnls) >= EVAL_MIN_DAYS
                    and max(day_pnls) <= EVAL_CONSISTENCY * profit):
                ev["passes"] += 1
                phase = "funded"      # fresh account from the next trade day
                bal, floor = START_BALANCE, START_BALANCE - TRAIL
                locked, win_days = False, 0
        else:
            if not locked:
                if bal >= FUNDED_LOCK_TRIGGER:
                    locked, floor = True, FUNDED_LOCK_FLOOR
                else:
                    floor = max(floor, bal - TRAIL)
            if day_pnl >= PAYOUT_WIN_DAY_USD:
                win_days += 1
            if win_days >= PAYOUT_WIN_DAYS:
                gross = min(PAYOUT_CAP, PAYOUT_SHARE_OF_PROFIT * (bal - START_BALANCE))
                if gross >= PAYOUT_MIN:
                    bal -= gross
                    win_days = 0
                    ev["payouts"] += 1
                    ev["paid"] += gross * TRADER_SPLIT
                    ev["payout_months"].add((d // 10000, d // 100 % 100))
                    ev["payout_days"].append(d)
    ev["open_at_end"] = phase
    return ev


def months_between(d0, d1, last_data_day):
    y, m = d0 // 10000, d0 // 100 % 100
    end = min(d1, last_data_day)
    out = []
    while (y, m) <= (end // 10000, end // 100 % 100):
        if (y, m) not in GAP_MONTHS:
            out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def report(days, title):
    last = max(days)
    lines = [title, ""]
    hdr = ("period", "years", "evals/yr", "pass %", "blown/yr", "payouts/yr",
           "months paid %", "net $/yr", "longest dry (mo)", "evals", "passes", "payouts")
    lines.append("  ".join(f"{h:>16}" for h in hdr))
    for name, d0, d1 in PERIODS:
        ev = simulate(days, d0, d1)
        months = months_between(d0, d1, last)
        years = len(months) / 12.0
        paid = [mo in ev["payout_months"] for mo in months]
        dry = run = 0
        for p in paid:
            run = 0 if p else run + 1
            dry = max(dry, run)
        decided = ev["passes"] + ev["eval_fails"]
        net = ev["paid"] - ev["fees"]
        row = (name, f"{years:.2f}", f"{ev['evals'] / years:.2f}",
               f"{100 * ev['passes'] / decided:.1f}" if decided else "-",
               f"{ev['funded_blown'] / years:.2f}", f"{ev['payouts'] / years:.2f}",
               f"{100 * sum(paid) / len(months):.1f}", f"{net / years:,.0f}", str(dry),
               str(ev["evals"]), str(ev["passes"]), str(ev["payouts"]))
        lines.append("  ".join(f"{c:>16}" for c in row))
    return lines


def main():
    daily_csv = os.environ.get("DAILY_CSV")
    if daily_csv:
        days = load_daily_csv(daily_csv)
        lines = report(days, f"Independent simulator on supplied daily P&L: {daily_csv}")
        print("\n".join(lines))
        return
    bars = load_bars()
    trades, stats = load_trades(bars)
    days = to_days(trades)
    overlap = sum(1 for a, b in zip(trades, trades[1:])
                  if a["day"] == b["day"] and b["entry_min"] < a["exit_min"])
    tot = sum(u for v in days.values() for u, _ in v)
    lines = report(days, f"Independent account simulator — flags only, {CONTRACTS} MNQ, Lucid Flex 50K")
    lines += ["",
              f"trades {stats['n']}, trade days {len(days)}, total ${tot:,.0f} at {CONTRACTS} MNQ after cost",
              f"bar walk: exit reason differs from the CSV on {stats['reason_mismatch']} trades "
              f"(1-minute bars cannot order stop/target inside one bar; CSV pts are used either way), "
              f"{stats['no_bar']} trades without an entry bar, "
              f"{overlap} trades entered before the previous one's bar-walk exit",
              "",
              "Rules: start 50,000; eval target +3,000, EOD trailing 2,000 tested against balance incl. open loss,",
              "min 2 trading days, best day <= 50 % of profit at the pass, fee 80.50 per attempt, restart next trade day;",
              "funded: fresh 50,000, EOD trailing 2,000 locking at 50,100 once EOD balance >= 52,100;",
              "payout after 5 days of >= $150 since the last payout = min(2,000, 50 % of profit above 50,000), min 500,",
              "trader keeps 90 %, balance drops by the gross payout; funded breach -> new evaluation next trade day.",
              "Policy choices (not firm rules): every listed trade is taken, the pass is checked at the end of the day,",
              "the payout is requested at the first end of day it is allowed, months with no data (2026-04..08) are",
              "left out of the year count and the month counts; pass % = passes / decided evaluations.",
              "Each period is an independent run that starts with a new evaluation on its first trade day."]
    text = "\n".join(lines) + "\n"
    if not os.environ.get("NO_WRITE"):
        open(OUT_TXT, "w").write(text)
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
