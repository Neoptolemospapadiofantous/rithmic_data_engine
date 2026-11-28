#!/usr/bin/env python3
"""funded_consistency_caps.py — research/preregistered/2026-11-27_funded_consistency_caps.md. Read-only. → out/funded_consistency_caps.txt
Lucid Pro 50K: evaluation on the flags' own exits at 2 NQ; funded book (4 legs, 1 MNQ each) with calmer exits for the 40 % consistency rule:
day profit caps, static stop without a target, wide 4 R / 6 R targets."""
import os, sys, io, contextlib, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SE = {'__name__': 'static_exits_lib', '__file__': f'{HERE}/static_exits_our_setups.py'}        # the registered re-simulation code, definitions only (everything before its report)
with contextlib.redirect_stdout(io.StringIO()): exec(open(f'{HERE}/static_exits_our_setups.py').read().split('\nsay(__doc__')[0], SE)
from prop_pipeline import LUCID_PRO_50K, lists, flag_days, book_days, run_pipeline, summarize, net_pts, LEG, PO
OUT = f'{PO}/funded_consistency_caps.txt'; L = []
def say(s=''): L.append(s); print(s, flush=True)
LL = lists(live=False); E = SE['load'](); static = SE['static']; fl = flag_days(LL, 1)
sess = sorted(d for d in set(LL['flags'].date) | set(LL['hold'].date) | set(LL['cascade'].date) | set(LL['weak'].date) if 20211126 <= d <= 20261105)
idx = {d: i for i, d in enumerate(sess)}; starts = [d for d in sess if d <= 20251105]
def own(leg): return (net_pts(LL, leg, 1) * LEG[leg][0]).groupby(LL[leg].date).sum()
def stat(leg, f, k): X = static(E[leg], f, k); return (X.net * 2.0).groupby(X.date).sum()
def book(parts, cap=None):
    tot = pd.Series(dtype=float)
    for p in parts: tot = tot.add(p, fill_value=0)
    return {int(d): float(min(u, cap) if cap else u) for d, u in tot.items()}
OWN = {leg: own(leg) for leg in ('flags', 'hold', 'cascade', 'weak')}; base = list(OWN.values())
ROWS = [('A own exits (baseline)', book(base), LUCID_PRO_50K), ('A0 rule off (ceiling, not real)', book(base), dict(LUCID_PRO_50K, cons=1e9))]
ROWS += [(f'B day cap ${c:,}' + (' *' if c == 600 else ''), book(base, c), LUCID_PRO_50K) for c in (200, 300, 400, 600, 1000)]
C = [stat('flags', 0.10, None), OWN['hold'], stat('cascade', 0.20, None), OWN['weak']]
ROWS += [('C static stop, no target', book(C), LUCID_PRO_50K)]
ROWS += [(f'D static stop + {k:.0f} R target', book([stat('flags', 0.10, k), OWN['hold'], stat('cascade', 0.20, k), OWN['weak']]), LUCID_PRO_50K) for k in (4.0, 6.0)]
ROWS += [('E = C + $600 day cap', book(C, 600), LUCID_PRO_50K)]

def blocked(bk):                                                # baseline, one long funded account: payout-eligible days stopped only by the consistency rule
    p = LUCID_PRO_50K; bal = 0.0; cyc = []; n_ok = n_blk = 0
    for d in sess:
        u = max(bk.get(d, 0.0), -p['dll']); bal += u; cyc.append(u); prof = sum(cyc)
        if bal > p['buffer'] and prof >= p['min_profit'] and min(p['cap1'], bal - p['buffer']) >= p['min_pay']:
            if max(max(cyc), 0.0) <= p['cons'] * prof: n_ok += 1; bal -= min(p['capn'], bal - p['buffer']); cyc = []
            else: n_blk += 1
    return n_ok, n_blk
say(__doc__.strip().splitlines()[0]); say(); ok_, blk = blocked(ROWS[0][1])
say(f'baseline book, one account never closed, {sess[0]} → {sess[-1]}: {ok_} payouts; {blk} days were payout-ready except for the consistency rule')
ds = pd.Series(ROWS[0][1]); ds = ds[(ds.index >= 20211126)]; say(f'baseline book day $: mean {ds.mean():+.0f} · median {ds.median():+.0f} · 95th {ds.quantile(.95):+.0f} · 99th {ds.quantile(.99):+.0f} · max {ds.max():+.0f} · days above $600: {100 * (ds > 600).mean():.1f}% carrying {100 * ds[ds > 600].sum() / ds.sum():.0f}% of the total')
say(); say(f'{len(starts)} starts · evaluation flags own exits at 2 NQ · $300 budget')
say('funded book                      | first payout, fee $50: ≤3mo ≤6mo ≤12mo  med | full 12 months: payouts   net | fee $103.20: ≤6mo  net(full)'); RES = {}
for lab, bk, plan in ROWS:
    def run(fee, first): return summarize([run_pipeline(s_, sess, idx, fl, 40.0, bk, plan=plan, fee=fee, budget=300.0, months=12, stop_at_first=first) for s_ in starts])
    a, b, c, d = run(50.0, True), run(50.0, False), run(103.2, True), run(103.2, False); RES[lab] = (a, b)
    say(f'{lab:<33}| {100 * a["p3"]:>21.0f}% {100 * a["p6"]:>4.0f}% {100 * (1 - a["never"]):>4.0f}% {a["med"]:>5.1f} | {b["payouts"]:>23.2f} {b["net"]:>+6.0f} | {100 * c["p6"]:>17.0f}% {d["net"]:>+6.0f}')
A = RES[ROWS[0][0]]; A0 = RES[ROWS[1][0]]; P = RES['B day cap $600 *']
def beats(r): return 100 * (r[0]['p6'] - A[0]['p6']) >= 5 and r[1]['net'] > A[1]['net']
leads = [lab for lab, r in RES.items() if lab not in (ROWS[0][0], ROWS[1][0], 'B day cap $600 *') and beats(r)]
say(); say(f'ceiling: rule off {100 * A0[0]["p6"]:.0f}% vs {100 * A[0]["p6"]:.0f}% paid ≤ 6 months, full-year net ${A0[1]["net"]:+,.0f} vs ${A[1]["net"]:+,.0f} · primary {100 * P[0]["p6"]:.0f}%, ${P[1]["net"]:+,.0f} · other rows beating the baseline: {leads if leads else "none"}')
say(); say(f'VERDICT: {"PASS" if beats(P) else "FAIL"} — funded-stage profit caps / static exits for the Lucid Pro 50K consistency rule (primary: $600 day cap on the 4-leg book at 1 MNQ)')
open(OUT, 'w').write('\n'.join(L) + '\n')
