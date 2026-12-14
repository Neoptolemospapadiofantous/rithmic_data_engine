#!/usr/bin/env python3
"""funded_flag_tilts.py — research/preregistered/2026-12-10_funded_flag_tilts.md. Read-only research. → out/funded_flag_tilts.txt
Lucid Pro 50K funded stage: the flag leg doubled or skipped by day state; everything else is the plan of 2026-11-29."""
import bisect, csv, datetime as dt, os, random, statistics
from prop_pipeline import LUCID_PRO_50K, lists, flag_days, book_days, net_pts, run_pipeline, summarize, PO, ROOT
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
OUT = f'{PO}/funded_flag_tilts.txt'
LN = []
def say(s=''): LN.append(s); print(s, flush=True)
def ymd(days): t = dt.date(1970, 1, 1) + dt.timedelta(days=int(days)); return t.year * 10000 + t.month * 100 + t.day

# ── day states (the definitions of flag_day_leads.py)
sess = {}
with open(f'{LIVE}/cache/NQ.csv') as f:
    for ln in f:
        p = ln.split(',')
        try: ep = int(p[0])
        except ValueError: continue
        tod = ep % 86400
        if tod < 34200 or tod >= 57600: continue
        d = ep // 86400; o, h, l, c = float(p[1]), float(p[2]), float(p[3]), float(p[4])
        s = sess.get(d)
        if s is None: sess[d] = [1, tod, o, h, l, c]
        else: s[0] += 1; s[3] = max(s[3], h); s[4] = min(s[4], l); s[5] = c
days = [(ymd(d), d, v[2], v[5], v[3] - v[4]) for d, v in sorted(sess.items()) if v[0] >= 350 and v[1] == 34200]
BELOW, LIM = {}, {}
rng_, closes, hist = [], [], []
for i, (y, d, o, c, r) in enumerate(days):
    if i > 0 and d - days[i - 1][1] > 7: rng_.clear()
    if len(rng_) >= 14 and i > 0:
        atr = sum(rng_[-14:]) / 14; pc = days[i - 1][3]; g = abs(o - pc)
        if len(closes) >= 51: BELOW[y] = pc < sum(closes[-51:-1]) / 50
        if len(hist) >= 250: LIM[y] = g < statistics.median(hist[-250:]) * atr
        hist.append(g / atr)
    rng_.append(r); closes.append(c)
def fred(name):
    ds, vs = [], []
    for r in csv.reader(open(f'{ROOT}/data/regime/fred_20261126/{name}.csv')):
        try: v = float(r[1])
        except (ValueError, IndexError): continue
        ds.append(int(r[0].replace('-', ''))); vs.append(v)
    return ds, vs
BAA = fred('BAA10Y')
def credit_wider(day):
    ds, vs = BAA; i = bisect.bisect_left(ds, day) - 1
    return i - 20 >= 0 and day <= ds[-1] + 10 and vs[i] - vs[i - 20] > 0
M10 = {int(r['date']): int(r['dir']) for r in csv.DictReader(open(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'))}
def skipset(p): return {int(x[:10].replace('-', '')) for x in open(f'{ROOT}/{p}') if x[:1].isdigit()}
FOMC, OPEX = skipset('config/skip_days/fomc.txt'), skipset('config/skip_days/opex_week.txt')

# ── the plan's account
L = lists(live=False); NET = list(net_pts(L, 'flags', 1)); FD = [int(x) for x in L['flags'].date]
RAW = [ln.strip().split(',') for ln in open(f'{PO}/flags_abkcfg_trades_filled.csv')]
RAW = [c for c in RAW if len(c) >= 12 and c[0].isdigit()]
assert len(RAW) == len(NET) and all(int(c[0]) == d for c, d in zip(RAW, FD)), 'flag rows do not line up with prop_pipeline.lists()'
FL = [dict(d=FD[i], net=float(NET[i]), sg=1 if RAW[i][2] == 'LONG' else -1, m=int(RAW[i][3][:2]) * 60 + int(RAW[i][3][3:])) for i in range(len(NET))]
for t in FL:
    t['cr'] = credit_wider(t['d']); t['m10'] = t['m'] >= 600 and M10.get(t['d']) == t['sg']; t['b50'] = bool(BELOW.get(t['d'], False))
    t['skip'] = t['d'] in FOMC or t['d'] in OPEX; t['live'] = bool(LIM.get(t['d'], False)) and not t['skip']
OTHER = book_days(L, {'hold': 2, 'cascade': 1, 'weak': 1, 'gapretest': 1}, 1)
EV = flag_days(L, 1)
ses = sorted(d for d in set(FD) | set(int(x) for k in ('hold', 'cascade', 'weak', 'gapretest') for x in L[k].date) if 20211126 <= d <= 20261105)
idx = {d: i for i, d in enumerate(ses)}; starts = [d for d in ses if d <= 20251105]
def book(w):                                   # w(trade) → micros of the funded flag leg for that flag
    b = dict(OTHER)
    for t in FL: b[t['d']] = b.get(t['d'], 0.0) + t['net'] * 2.0 * w(t)
    return b
def run(bk, sts): return [run_pipeline(s, ses, idx, EV, 40.0, bk, fee=50.0, budget=300.0) for s in sts]
A = [s for s in starts if s <= 20231231]; B = [s for s in starts if s >= 20240101]
def fig(bk):
    ra, rb = run(bk, A), run(bk, B); sa, sb, sall = summarize(ra), summarize(rb), summarize(ra + rb)
    return sa, sb, sall
VAR = [('BASE flags 1 MNQ', lambda t: 1, None),
       ('T1 double when credit is wider', lambda t: 2 if t['cr'] else 1, 'cr'),
       ('T2 double on a 10:00-signal flag', lambda t: 2 if t['m10'] else 1, 'm10'),
       ('T3 double below the 50-day average', lambda t: 2 if t['b50'] else 1, 'b50'),
       ('T4 double when T1 or T2', lambda t: 2 if (t['cr'] or t['m10']) else 1, 'cr|m10'),
       ('F1 no flags on Fed days / expiry week', lambda t: 0 if t['skip'] else 1, None),
       ('F2 only the live day filter\'s flags', lambda t: 1 if t['live'] else 0, None),
       ('C1 double every flag (reference)', lambda t: 2, None)]
say(__doc__.strip().splitlines()[0])
say(f'{len(FL)} flags · starts {len(starts)} ({len(A)} to 2023, {len(B)} from 2024) · funded book other legs: hold 2, cascade 1, weak 1, gap retest 1 MNQ')
inwin = [t for t in FL if 20211126 <= t['d'] <= 20261105]
say('share of flags 2021-11 → 2026-11: credit wider {:.0f} % · 10:00-signal flag {:.0f} % · below 50-day {:.0f} % · Fed / expiry week {:.0f} % · live filter keeps {:.0f} %'.format(
    *(100 * sum(1 for t in inwin if f(t)) / len(inwin) for f in (lambda t: t['cr'], lambda t: t['m10'], lambda t: t['b50'], lambda t: t['skip'], lambda t: t['live']))))
say()
say('variant                                 | A: cash <= 6 mo  median  12-mo net  below 0 | B: cash <= 6 mo  median  12-mo net  below 0 | all: <= 6 mo  net  evals | random tilts: net 95th pct | verdict')
base = None; npass = 0; rnd = random.Random(20261210); sub = starts[::5]
for name, w, key in VAR:
    sa, sb, sall = fig(book(w)); r95 = None
    if base is None: base = (sa, sb, sall)
    if key:
        k = sum(1 for t in FL if w(t) == 2); nets = []
        for _ in range(100):
            pick = set(rnd.sample(range(len(FL)), k)); b = dict(OTHER)
            for i, t in enumerate(FL): b[t['d']] = b.get(t['d'], 0.0) + t['net'] * 2.0 * (2 if i in pick else 1)
            nets.append(summarize(run(b, sub))['net'])
        nets.sort(); r95 = nets[94]; own = summarize(run(book(w), sub))['net']
    judged = name[:2] in ('T1', 'T2', 'T3', 'T4', 'F1', 'F2')
    ok = judged and sa['p6'] >= base[0]['p6'] + 0.05 and sb['p6'] >= base[1]['p6'] + 0.05 and sa['net'] >= base[0]['net'] and sb['net'] >= base[1]['net'] and (r95 is None or own > r95)
    npass += bool(ok)
    say(f'{name:39s} | {100*sa["p6"]:5.0f} %  {sa["med"]:5.1f}  ${sa["net"]:+8,.0f}  {100*sa["neg"]:4.0f} % | {100*sb["p6"]:5.0f} %  {sb["med"]:5.1f}  ${sb["net"]:+8,.0f}  {100*sb["neg"]:4.0f} % | {100*sall["p6"]:4.0f} %  ${sall["net"]:+7,.0f}  {sall["evals"]:.1f} | '
        + (f'own ${own:+,.0f} vs ${r95:+,.0f}' if r95 is not None else '—') + ' | ' + ('PASS' if ok else 'FAIL' if judged else 'reference'))
say()
say(f'check: BASE first cash within 6 months {100*base[2]["p6"]:.0f} % (A {100*base[0]["p6"]:.0f} % / B {100*base[1]["p6"]:.0f} %) — the plan of 2026-11-29 published 83 % (72 % / 96 %)')
say('All flags in these starts were seen before the registration. A pass earns a dry arm and a forward record; the funded config does not change from this run.')
say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 6 variants pass (bar: first cash within 6 months >= BASE + 5 points in both eras, 12-month net >= BASE in both, tilts above the 95th percentile of random tilts)')
open(OUT, 'w').write('\n'.join(LN) + '\n')
