#!/usr/bin/env python3
"""speed_frontier.py — DESCRIPTION, no verdict (2026-11-27; founder: "nah it has to be faster"). → out/speed_frontier.txt
Lucid Pro 50K, evaluation = flags own exits at 2 NQ (or 1 / 3 NQ), funded book = our four legs at a size multiple; how fast can the first payout
be made by adding size and fee budget, and what it costs. 895 starts 2021-11-26 → 2025-11-05, 12 months, stop at the first payout, $50 fee, 1 tick.
The best row is picked on the same history it is measured on: read it as a ceiling, not a forecast."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prop_pipeline import lists, flag_days, book_days, run_pipeline, summarize, PO
OUT = f'{PO}/speed_frontier.txt'; L = []
def say(s=''): L.append(s); print(s, flush=True)
LL = lists(live=False); fl = flag_days(LL, 1)
sess = sorted(d for d in set(LL['flags'].date) | set(LL['hold'].date) | set(LL['cascade'].date) | set(LL['weak'].date) if 20211126 <= d <= 20261105)
idx = {d: i for i, d in enumerate(sess)}; starts = [d for d in sess if d <= 20251105]
say(__doc__.strip().splitlines()[0]); say()
say('eval size · funded book (flags/10:00/cascade/weak MNQ) · budget | paid ≤1mo ≤2mo ≤3mo ≤6mo ≤12mo  median | evals bought  fees paid  net at first payout | starts 2024-25: ≤3mo')
rows = []
for ev_nq in (1, 2, 3):
    for bk in ((1, 1, 1, 1), (1, 2, 1, 1), (2, 2, 2, 2), (3, 1, 3, 1), (2, 4, 2, 0), (3, 3, 3, 3), (3, 6, 3, 0), (5, 5, 5, 5)):
        book = book_days(LL, dict(zip(('flags', 'hold', 'cascade', 'weak'), bk)), 1)
        for budget in (300.0, 600.0, 1000.0):
            R = [run_pipeline(s_, sess, idx, fl, 20.0 * ev_nq, book, fee=50.0, budget=budget, months=12, stop_at_first=True) for s_ in starts]; n = len(R)
            sh = lambda m, RR=R: 100 * sum(1 for r in RR if r['first'] is not None and r['first'] <= m) / len(RR); s = summarize(R)
            late = [r for r, s_ in zip(R, starts) if s_ >= 20240101]; l3 = 100 * sum(1 for r in late if r['first'] is not None and r['first'] <= 3) / len(late)
            rows.append((sh(3), f'{ev_nq} NQ · {"/".join(map(str, bk)):<8} · ${budget:>5,.0f} | {sh(1):>8.0f}% {sh(2):>4.0f}% {sh(3):>4.0f}% {sh(6):>4.0f}% {sh(12):>5.0f}% {s["med"]:>7.1f} | {s["evals"]:>12.1f} {sum(r["fees"] for r in R) / n:>10.0f} {s["net"]:>+22.0f} | {l3:>19.0f}%'))
for _, r in rows: say(r)
say(); say('top 5 by paid within 3 months:'); [say('  ' + r) for _, r in sorted(rows, key=lambda x: -x[0])[:5]]
open(OUT, 'w').write('\n'.join(L) + '\n')
