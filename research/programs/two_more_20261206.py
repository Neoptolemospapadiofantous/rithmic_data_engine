#!/usr/bin/env python3
"""two_more_20261206.py — research/preregistered/2026-12-06_two_more.md. Read-only research.
A: the evaluation on the 2-minute chart with the day filter. B: the day filter on the funded book's flags. → out/two_more_20261206.txt"""
import os
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_abc.py').read()
src = src[:src.index("say(); say('A — ACCOUNT LEVEL')")]
for a, b in (("out/eval_abc.txt'", "out/two_more_20261206.txt'"), ("out/eval_abc'", "out/two_more_20261206'"),
             ("EVALUATION PASS RATE — GROUPS A, B, C", "TWO MORE TESTS, 2026-12-06")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(src)
import prop_pipeline as PP

def opexw(d): return opex_week(d)
ok = lambda d: d in SN.index and SN.gapx.get(d, np.nan) < SN.gapx_med.get(d, np.nan) and not opexw(d)
FILT = {d for d in ALLS if ok(d)}
say(); say(f'day filter (small gap AND not expiry week): {len(FILT)} of {len(ALLS)} sessions since 2021-11')

say(); say('TEST A — the evaluation with the day filter: 1-minute against 2-minute flags')
T2 = FlagList(replay('tf2', {'wf_tfs': '2'})); T12 = FlagList(replay('tf12', {'wf_tfs': '1,2'}))
say(f'2-minute list: {T2.parity()}'); say(f'1 + 2-minute list: {T12.parity()}')
B = run(LV, {'days': FILT})
def row(nm, r, base=None):
    a, b = r['MAIN'], r['RECENT']; t = ''
    if base is not None:
        da, db = 100 * (a[0] - base['MAIN'][0]), 100 * (b[0] - base['RECENT'][0]); yrs = sum(r['yr'][y] >= base['yr'][y] - 1e-9 for y in range(2022, 2027))
        good = da >= 5 and db >= 5 and yrs >= 4; t = f' | vs BASE {da:+.0f} / {db:+.0f} | {yrs}/5 yrs | {"RECOMMENDED" if good else "no"}'
    say(f"{nm:<44} | MAIN {100*a[0]:3.0f}% median {a[1]:.0f} | RECENT {100*b[0]:3.0f}% median {b[1]:.0f}{t}")
    return base is not None and 'RECOMMENDED' in t
row('BASE 1-minute flags, filter days', B)
wins = []
for nm, FL in (('A1 2-minute flags, filter days', T2), ('A2 1 + 2-minute flags, filter days', T12)):
    if not FL.valid: say(f'{nm}: INVALID list'); continue
    if row(nm, run(FL, {'days': FILT}), B): wins.append(nm)
say('for reference, no filter: ' + ' · '.join(f"{n} {100*run(F_, {})['MAIN'][0]:.0f}% / {100*run(F_, {})['RECENT'][0]:.0f}%" for n, F_ in (('1-minute', LV), ('2-minute', T2))))

say(); say('TEST B — the funded book (flags 1 MNQ + 10:00 hold 1 MNQ): flags on every day against flags on filter days only')
Ls = PP.lists(live=True); fl = Ls['flags'].assign(net=PP.net_pts(Ls, 'flags').values); ho = Ls['hold'].assign(net=PP.net_pts(Ls, 'hold').values)
def book(days_ok, lo, hi):
    f = fl[(fl.date >= lo) & (fl.date <= hi)]; f = f[[days_ok(int(d)) for d in f.date]]; h = ho[(ho.date >= lo) & (ho.date <= hi)]
    x = pd.concat([f.groupby('date').net.sum() * 2.0, h.groupby('date').net.sum() * 2.0], axis=1).fillna(0.0).sum(axis=1).sort_index()
    c = x.cumsum(); dd = float((c.cummax().clip(lower=0) - c).max()); yrs = max(0.5, (ymd(hi) - ymd(lo)).days / 365.25)
    return x.sum() / yrs, dd, float(x.min()), len(f)
okB = True
for lo, hi, nm in ((20211126, 20240430, '2021-11 → 2024-04'), (20240501, 20261231, '2024-05 → 2026-12')):
    a = book(lambda d: True, lo, hi); b = book(lambda d: d in FILT, lo, hi)
    say(f"{nm}: every day ${a[0]:,.0f}/yr, worst drawdown ${a[1]:,.0f}, worst day ${a[2]:,.0f}, {a[3]} flags | filter days ${b[0]:,.0f}/yr, worst drawdown ${b[1]:,.0f}, worst day ${b[2]:,.0f}, {b[3]} flags")
    okB = okB and b[0] >= a[0] and b[1] <= a[1]
if okB: wins.append('B day filter on the funded flags')
say(f"B: {'RECOMMENDED' if okB else 'no'}")
say(); say(f"VERDICT: {'PASS ' + str(len(wins)) + ' of 3 — ' + '; '.join(wins) if wins else 'FAIL 0 of 3'} — 2-minute chart with the day filter; day filter on the funded flags")
open(OUT, 'w').write('\n'.join(L) + '\n')
