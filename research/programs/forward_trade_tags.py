#!/usr/bin/env python3
"""Tag every forward (dry-book) trade with the day's category — read-only (2026-11-18).

Why: research/gap_by_first_hour_2026-11-18.md. The history says a STRAIGHT first hour decides the NY
day whatever the gap does, and a choppy one decides nothing. This does not search for anything: it
labels the trades the dry books already took, so the forward record can be read by category.

Day labels (same definitions as behavior_sessions.cpp, NQ RTH, ATR = mean range of the previous 14 sessions):
  gap    small < 0.15 ATR · medium 0.15-0.5 · large > 0.5, and its direction
  path   first hour 09:30-10:29: straight (|move|/range >= 0.55 and |move| >= 0.25 ATR) · choppy (< 0.30) · middle
  vs gap first hour WITH / AGAINST the gap (gaps >= 0.15 ATR)
Watch labels (2026-11-18, docs/macro_plan_2026-11-18.md section 4; prior closes only, same definitions as regime_checks.py):
  hot week   the prior RTH close is > 3 % above the close 5 sessions before it
  a200+fear  the prior RTH close is above the mean of the last 200 full-session closes AND the prior VIX close >= 20
  NOTE bars_1m has no NQ bars 2026-03-19 -> 09-21, so until ~mid-2027 the 200 closes span that hole (it is 200 sessions, not 200 days).
Trade label: WITH or AGAINST the first hour's direction. The path is only known at 10:30, so for a trade
entered earlier the label describes the day it happened on, not something the trade could have used.

  python3 research/programs/forward_trade_tags.py [--since 2026-11-10] [--books lucidflex_abk]
  -> research/programs/out/forward_trade_tags.txt
"""
import argparse, collections, datetime as dt, os, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("--since", default="2026-11-10")
ap.add_argument("--books", default="lucidflex_abk", help="only account labels containing this text. Default = ONE account's three legs: abk / lucidflex_abk / etfeod_abk take the same trades at different sizes, so counting all three triples every trade")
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
start = (dt.date.fromisoformat(a.since) - dt.timedelta(days=45)).isoformat()
NY = "minute at time zone 'America/New_York'"
bars = collections.OrderedDict()
for d, m, o, h, l, c in q(f"select ({NY})::date, extract(hour from {NY})*60+extract(minute from {NY}), open, high, low, close from bars_1m "
                         f"where symbol='NQ' and minute >= '{start}' and ({NY})::time >= '09:30' and ({NY})::time < '16:00' order by minute"):
    bars.setdefault(d, []).append((int(float(m)), float(o), float(h), float(l), float(c)))
day, rng, pc = {}, [], None
for d, b in bars.items():
    full = len(b) >= 330 or d == max(bars)                     # today may still be open
    if len(b) < 60: pc = None; continue
    o, c = b[0][1], b[-1][4]; hi = max(x[2] for x in b); lo = min(x[3] for x in b)
    A = sum(rng[-14:]) / 14 if len(rng) >= 14 else None
    if full and len(b) >= 330: rng.append(hi - lo)
    fh = [x for x in b if x[0] < 630]
    if A and pc is not None and len(fh) >= 55:
        p = fh[-1][4]; r1 = max(x[2] for x in fh) - min(x[3] for x in fh)
        st, mv, gap = abs(p - o) / r1 if r1 else 0, abs(p - o) / A, (o - pc) / A
        path = "straight" if st >= 0.55 and mv >= 0.25 else "choppy" if st < 0.30 else "middle"
        size = "small" if abs(gap) < 0.15 else "medium" if abs(gap) < 0.5 else "large"
        fhd = 1 if p > o else -1
        day[d] = dict(path=path, gap=f"{size} {'up' if gap > 0 else 'down'}", vs="-" if abs(gap) < 0.15 else "with" if fhd * gap > 0 else "against",
                      fhd=fhd, gapv=gap)
    pc = c if len(b) >= 330 else None
# watch labels: daily RTH closes of full sessions (one cheap query), prior VIX close from data/regime/VIX_History.csv
cl = [(d, float(c)) for d, c in q(f"select d, c from (select ({NY})::date d, count(*) n, (array_agg(close order by minute desc))[1] c from bars_1m "
                                  f"where symbol='NQ' and minute >= '{(dt.date.fromisoformat(a.since) - dt.timedelta(days=560)).isoformat()}' "
                                  f"and ({NY})::time >= '09:30' and ({NY})::time < '16:00' group by 1) x where n >= 330 order by d")]
vix = []
try:
    for ln in open(os.path.join(root, "data", "regime", "VIX_History.csv")):
        r = ln.strip().split(",")
        try: vix.append((dt.datetime.strptime(r[0], "%m/%d/%Y").date().isoformat(), float(r[4])))
        except (ValueError, IndexError): pass
except OSError: pass
vix.sort()
for d in day:
    prev = [c for x, c in cl if x < d]; pv = [v for x, v in vix if x < d]
    day[d]["hot"] = (100 * (prev[-1] - prev[-6]) / prev[-6] > 3) if len(prev) >= 6 else None
    day[d]["a2f"] = (prev[-1] > sum(prev[-200:]) / 200 and pv[-1] >= 20) if len(prev) >= 200 and pv else None
    day[d]["wk"] = 100 * (prev[-1] - prev[-6]) / prev[-6] if len(prev) >= 6 else None
    day[d]["vixp"] = pv[-1] if pv else None
yn = lambda v: "?" if v is None else "yes" if v else "no"
like = f"and account_label like '%{a.books}%'" if a.books else ""
tr = q(f"select account_label, trade_date, direction, (entry_time at time zone 'America/New_York')::time(0), round(pnl_usd::numeric,2), instrument "
       f"from live_trades where account_label like '%_dry' {like} and trade_date >= '{a.since}' "
       f"and (entry_time at time zone 'America/New_York')::time between '09:30' and '15:59' order by entry_time")
out = [f"Forward trades by day category — dry books{' matching ' + a.books if a.books else ''}, RTH entries since {a.since} (generated {dt.datetime.now():%Y-%m-%d %H:%M})", ""]
out.append("day         gap           first hour  vs gap   5-sess %  prior VIX  hot week  a200+fear")
for d in sorted(x for x in day if x >= a.since):
    w = "?" if day[d]["wk"] is None else f"{day[d]['wk']:+.1f}"; v = "?" if day[d]["vixp"] is None else f"{day[d]['vixp']:.1f}"
    out.append(f"{d}  {day[d]['gap']:<12}  {day[d]['path']:<10}  {day[d]['vs']:<7}  {w:>7}  {v:>9}  {yn(day[d]['hot']):<8}  {yn(day[d]['a2f'])}")
agg = collections.defaultdict(lambda: [0, 0.0, 0])
rows = []
for lab, d, dirn, t, pnl, ins in tr:
    if d not in day: continue
    s = 1 if dirn.strip().upper() in ("LONG", "BUY", "1", "L") else -1
    side = "with 1st hour" if s == day[d]["fhd"] else "against 1st hour"
    pnl = float(pnl); rows.append((d, t, lab, dirn, side, pnl))
    for k in ((f"path {day[d]['path']}",), (f"path {day[d]['path']}", side), (f"gap {day[d]['gap'].split()[0]}",), (("no gap (small)" if day[d]['vs'] == "-" else f"first hour {day[d]['vs']} the gap"),),
              (f"watch: hot week (5 sessions > +3 %) {yn(day[d]['hot'])}",), (f"watch: above 200-session avg + VIX >= 20 {yn(day[d]['a2f'])}",)):
        x = agg[" · ".join(k)]; x[0] += 1; x[1] += pnl; x[2] += pnl > 0
out += ["", f"{len(rows)} trades. Too few to judge anything below ~100 per row; this is a record, not a result.", "", f"{'category':<42}{'trades':>7}{'net $':>10}{'winners':>9}"]
for k in sorted(agg):
    n, p, w = agg[k]; out.append(f"{k:<42}{n:>7}{p:>10.0f}{100 * w / n:>8.0f}%")
out += ["", "trades:"] + [f"  {d} {t} {lab:<28} {dirn:<5} {side:<17} {pnl:>9.2f}" for d, t, lab, dirn, side, pnl in rows]
path = os.path.join(root, "research", "programs", "out", "forward_trade_tags.txt")
open(path, "w").write("\n".join(out) + "\n"); print("\n".join(out[:60])); print(f"\n-> {path}")
