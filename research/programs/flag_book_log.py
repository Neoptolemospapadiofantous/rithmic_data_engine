#!/usr/bin/env python3
"""flag_book_log.py — research/preregistered/2026-11-18_flag_book_forward.md. Read-only on Postgres.
The order book in the minute before every forward flag (one book: lucidflex_abk_flags_dry), logged to
data/flags_forward/book_log.csv (rebuilt whole each run) and summarised in research/programs/out/flag_book_log.txt.
Judged ONCE at 100 flags with the fixed split; before that the table is a count, not a result.

  python3 research/programs/flag_book_log.py [--book lucidflex_abk_flags_dry] [--since 2026-11-10]
"""
import argparse, csv, datetime as dt, os, random, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("--book", default="lucidflex_abk_flags_dry"); ap.add_argument("--since", default="2026-11-10")
a = ap.parse_args()
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env = dict(os.environ)
for ln in open(os.path.join(root, ".env")):
    if "=" in ln and not ln.lstrip().startswith("#"):
        k, v = ln.strip().split("=", 1); env.setdefault(k, v.strip('"').strip("'"))
env["PGPASSWORD"] = env.get("PG_PASSWORD", "")
def q(sql):
    r = subprocess.run(["psql", "-h", env.get("PG_HOST", "localhost"), "-p", env.get("PG_PORT", "5432"), "-U", env.get("PG_USER", "rithmic_user"),
                        "-d", env.get("PG_DB", "rithmic"), "-Atq", "-F", "|", "-v", "ON_ERROR_STOP=1", "-c",
                        "set default_transaction_read_only=on; " + sql], capture_output=True, text=True, env=env)
    if r.returncode: sys.exit(r.stderr)
    return [ln.split("|") for ln in r.stdout.splitlines() if ln]

SPLIT = {"IMB": -0.0009, "dIMB": 0.0008, "AGG": 0.4988}     # book_lead discovery medians (2023-03 → 2024-12), fixed
NEED, SIDE_MIN, COST = 100, 30, 0.25
NY = "AT TIME ZONE 'America/New_York'"
tr = q(f"select to_char(date_trunc('minute', entry_time {NY}), 'YYYY-MM-DD HH24:MI'), direction, entry_price, sl_price, pnl_points, exit_reason "
       f"from live_trades where account_label = '{a.book}' and trade_date >= '{a.since}' and exit_time is not null order by entry_time")
rows = []
if tr:
    lo = min(t[0] for t in tr)[:10]
    book = {m: (float(i), int(n), float(s)) for m, i, n, s in q(
        f"select to_char(minute {NY}, 'YYYY-MM-DD HH24:MI'), avg_imbalance, quotes, avg_spread_pts from book_1m "
        f"where symbol = 'NQ' and minute >= '{lo}'::date - 1 and avg_imbalance is not null")}
    bars = {m: (float(b), float(v)) for m, b, v in q(
        f"select to_char(minute {NY}, 'YYYY-MM-DD HH24:MI'), buy_volume, volume from bars_1m where symbol = 'NQ' and minute >= '{lo}'::date - 1")}
    fmt = "%Y-%m-%d %H:%M"; back = lambda m, k: (dt.datetime.strptime(m, fmt) - dt.timedelta(minutes=k)).strftime(fmt)
    for m, dirn, e, sl, pts, why in tr:
        s = 1 if dirn.strip().upper().startswith(("L", "B")) else -1
        e, sl, pts = float(e), float(sl), float(pts); risk = abs(e - sl)
        b1, b6 = book.get(back(m, 1)), book.get(back(m, 6))
        imb = s * (b1[0] - 0.5) if b1 else None
        dimb = imb - s * (b6[0] - 0.5) if b1 and b6 else None
        w = [bars[back(m, k)] for k in range(1, 6) if back(m, k) in bars]
        bv, v = sum(x[0] for x in w), sum(x[1] for x in w)
        agg = None if len(w) < 3 or v <= 0 or bv <= 0 else (bv / v if s > 0 else 1 - bv / v)
        rows.append(dict(entry_minute_et=m, side="LONG" if s > 0 else "SHORT", entry=e, stop=sl, pts=pts, exit=why,
                         net_r=round((pts - COST) / risk, 4) if risk > 0 else None,
                         IMB=None if imb is None else round(imb, 5), dIMB=None if dimb is None else round(dimb, 5),
                         AGG=None if agg is None else round(agg, 4), quotes=b1[1] if b1 else None, spread_pts=round(b1[2], 3) if b1 else None))
cols = ["entry_minute_et", "side", "entry", "stop", "pts", "exit", "net_r", "IMB", "dIMB", "AGG", "quotes", "spread_pts"]
outd = os.path.join(root, "data", "flags_forward"); os.makedirs(outd, exist_ok=True)
tmp = os.path.join(outd, "book_log.csv.tmp")
with open(tmp, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
os.replace(tmp, os.path.join(outd, "book_log.csv"))

ok = [r for r in rows if r["IMB"] is not None and r["net_r"] is not None]
judged = len(ok) >= NEED
L = [f"order book at the flag break — {a.book} since {a.since}: {len(rows)} flags, {len(ok)} with a book reading → {len(ok)} of {NEED} "
     f"({'JUDGED below' if judged else 'not judged — a count, not a result'})"]
def table(name, final):
    d = [r for r in rows if r[name] is not None and r["net_r"] is not None]; cut = SPLIT[name]
    hi = [r["net_r"] for r in d if r[name] >= cut]; lo_ = [r["net_r"] for r in d if r[name] < cut]
    mean = lambda x: sum(x) / len(x) if x else float("nan")
    s = f"  {name:4s} split {cut:+.4f}: at/above n {len(hi):3d} {mean(hi):+.2f} R | below n {len(lo_):3d} {mean(lo_):+.2f} R"
    if hi and lo_: s += f" | above − below {mean(hi) - mean(lo_):+.2f} R"
    if final and name == "IMB":
        allr = [r["net_r"] for r in d]; diff = mean(hi) - mean(lo_); rng = random.Random(20261118); k = len(hi); n = 0
        for _ in range(5000):
            rng.shuffle(allr); n += (sum(allr[:k]) / k - sum(allr[k:]) / (len(allr) - k)) >= diff
        p = n / 5000; good = diff >= 0.15 and p < 0.05 and len(hi) >= SIDE_MIN and len(lo_) >= SIDE_MIN
        s += f" | one-sided p {p:.3f} → VERDICT {'PASS' if good else 'FAIL'} (needs ≥ +0.15 R, p < 0.05, ≥ {SIDE_MIN} per side)"
    return s
if ok:
    L.append(table("IMB", judged) + ("" if judged else "   [hypothesis: at/above is better]"))
    L.append(table("dIMB", False) + "   [descriptive]"); L.append(table("AGG", False) + "   [descriptive]")
    for r in rows[-6:]:
        f_ = lambda x, p: "–" if x is None else f"{x:+.{p}f}"
        L.append(f"    {r['entry_minute_et']} {r['side']:5s} net {f_(r['net_r'], 2)} R · IMB {f_(r['IMB'], 4)} · dIMB {f_(r['dIMB'], 4)} · AGG {f_(r['AGG'], 3)} · {r['exit']}")
txt = "\n".join(L)
open(os.path.join(root, "research", "programs", "out", "flag_book_log.txt"), "w").write(txt + "\n"); print(txt)
