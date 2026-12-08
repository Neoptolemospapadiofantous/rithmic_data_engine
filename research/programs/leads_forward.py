#!/usr/bin/env python3
"""leads_forward.py — research/preregistered/2026-12-08_leads_forward.md. Read-only research, run nightly (leads-forward.timer).
Forward record, sessions after 2026-12-08 only: (1) STRAIGHT-30 tag on new flags, (2) ALT funded book against the plan, (3) gap retest watch.
→ data/leads_forward/{flags.csv,books.csv,report.md}"""
import os, datetime as dt, numpy as np, pandas as pd
from scipy import stats
PR = os.path.dirname(os.path.abspath(__file__)); START = 20261208
src = open(f'{PR}/calm_ema_flags.py').read(); exec(src[:src.index("say('# Flags taken while")])     # F, bars, measures(), build(), classify()
from prop_pipeline import lists, book_days
OD = f'{ROOT}/data/leads_forward'; os.makedirs(OD, exist_ok=True); R_ = []
def out(s=''): R_.append(s)

# 1 — the tag
rows = {}
for W in (30, 90):
    d = classify(build(W), 'STRAIGHT', 'hi'); rows[W] = d[d.date > START][['date', 'R', 'STRAIGHT', 'calm']]
fw = rows[30].rename(columns={'STRAIGHT': 'straight30', 'calm': 'class30'}).reset_index(drop=True)
fw['straight90'] = rows[90].STRAIGHT.values[:len(fw)] if len(rows[90]) == len(fw) else np.nan
fw['class90'] = rows[90].calm.values[:len(fw)] if len(rows[90]) == len(fw) else np.nan
fw.to_csv(f'{OD}/flags.csv', index=False)
out(f'# Forward record of the 2026-12-08 leads — written {dt.datetime.now():%Y-%m-%d %H:%M}; lists end {int(F.date.max())}; counted from {START + 1}')
out('\n## 1. Straight 30-minute path before a flag')
a, b = fw[fw.class30 == 1].R, fw[fw.class30 == 0].R
out(f'flags since the start: {len(fw)} · STRAIGHT {len(a)} (mean {a.mean() if len(a) else float("nan"):+.2f} R, total {a.sum():+.1f} R) · REST {len(b)} (mean {b.mean() if len(b) else float("nan"):+.2f} R, total {b.sum():+.1f} R)')
if len(a) >= 40:
    tt = stats.ttest_ind(a, b, equal_var=False); p = tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2
    ok = a.mean() > 0 and a.mean() > b.mean() and p < 0.10
    out(f'JUDGED (40 STRAIGHT flags reached): difference {a.mean() - b.mean():+.2f} R, p {p:.3f} → {"PASS" if ok else "CLOSED"}')
else: out(f'not judged yet: {len(a)} of 40 STRAIGHT flags')

# 2 — the books
L = lists(live=True)
PLAN = {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 1, 'gapretest': 1}; ALT = {'flags': 1, 'hold': 2, 'cascade': 1, 'weak': 2, 'gapretest': 2, 'es_hold': 1, 'es_gapretest': 2}
bp, ba = pd.Series(book_days(L, PLAN, 1)), pd.Series(book_days(L, ALT, 1))
bk = pd.DataFrame({'plan': bp, 'alt': ba}).fillna(0.0).sort_index(); bk = bk[bk.index > START]; bk.index.name = 'date'; bk.to_csv(f'{OD}/books.csv')
def run_(s): e = s.cumsum(); return float((e - e.cummax().clip(lower=0)).min()) if len(s) else 0.0
out('\n## 2. ALT funded book against the plan (micros; judged once on 2027-12-08)')
out(f'days {len(bk)} · PLAN total ${bk.plan.sum():+,.0f} (worst run ${run_(bk.plan):,.0f}) · ALT total ${bk.alt.sum():+,.0f} (worst run ${run_(bk.alt):,.0f}) · ALT − PLAN ${bk.alt.sum() - bk.plan.sum():+,.0f}')
if dt.date.today() >= dt.date(2027, 12, 8):
    ok = bk.alt.sum() - bk.plan.sum() >= 2000 and run_(bk.alt) >= -2000
    out(f'JUDGED: {"PASS" if ok else "CLOSED"}')

# 3 — the watch
g = L['gapretest']; g = g.assign(net=g.pts - 0.75); lastd = int(g.date.max()); lo = lastd - 10000
r12 = g[g.date > lo].net.sum()
out('\n## 3. Gap retest, rolling 12 months')
out(f'{lo} → {lastd}: {int((g.date > lo).sum())} trades, net {r12:+.0f} points' + ('  ← UNDER +500: fading' if r12 < 500 else ''))
open(f'{OD}/report.md', 'w').write('\n'.join(R_) + '\n'); print('\n'.join(R_))
