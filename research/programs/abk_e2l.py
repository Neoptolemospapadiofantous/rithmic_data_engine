#!/usr/bin/env python3
"""abk_e2l.py — 2026-11-09 (founder: "with all the information find the best set up for us to run on an account and get monthly
payout"). Research only.

Phidias Express-to-Live (phidiaspropfirm.com/rules, read 2026-11-09): STATIC drawdown, no daily loss limit, no consistency, no
minimum days; passing pays a fixed bonus on "Switch to Live" (+ a LIVE account credit, NOT counted here — conservative).
    size   target  static DD  CASH bonus (phidiaspropfirm.com/express-to-live 2026-11-09; the live-account credit is NOT counted)
    25K    1,500   500        1,000   fee/attempt = shown price + CASH activation: $55.40 + $83
    50K    2,500   650        1,850   $144.60 + $149
    100K   3,500   800        2,700   $180 + $149
    150K   4,500   1,000      3,500   $225 + $169   (list prices $277 / $723 / $900 / $1,125 — the 80 % offer may end)
    Up to 5 accounts at once (the page).
One evaluation at a time; pass → bonus → the next evaluation; breach → the next evaluation. The breach is tested on the minute-by-minute
combined open loss (abk_monthly_firms.py MODE=path), the target on the closed balance. ABK legs at today's ATR, $5 cost unscaled.
A "payout" here = a passed evaluation's bonus. Size grid flags 0-6 × weak-day 0-2 × cascade 0-3 MNQ; chosen on 2010-19 by months with a
bonus, then net; checked on 2020-26 and 2025-26. Also: the same legs on an OWN account, withdrawing each positive month's gain.
OPEN: Phidias's bot rule names Fundamental / Premium ("no robots … only semi-automated") and is silent on E2L — confirm in writing.
"""
import os, itertools, numpy as np
os.environ['MODE'] = 'path'
exec(open('/home/theone/Desktop/rithmic_engine/research/programs/abk_monthly_firms.py').read().split("out = []")[0])
E2L = {'25K': (1500, 500, 1000, 138), '50K': (2500, 650, 1850, 294), '100K': (3500, 800, 2700, 329), '150K': (4500, 1000, 3500, 394)}
def e2l(spec, x, wx):
    tgt, dd, bonus, cost = spec; vals = x.values; wv = wx.values; days = x.index.values; N = len(vals); i = 0; att = 0; wins = []
    while i < N:
        att += 1; bal = 0.0
        while i < N:
            v = vals[i]; w = min(wv[i], v); d = days[i]; i += 1
            if bal + w <= -dd: break
            bal += v
            if bal >= tgt: wins.append((d, bonus)); break
    return att, wins
def sc_(spec, s, ws, lo, hi):
    x = s[(s.index >= lo) & (s.index <= hi)]; wx = ws[(ws.index >= lo) & (ws.index <= hi)]; months = sorted(set(x.index // 100)); yrs = len(x) / 252
    att, wins = e2l(spec, x, wx); pm = set(d // 100 for d, _ in wins); gap = run = 0
    for m in months: run = 0 if m in pm else run + 1; gap = max(gap, run)
    # the first 12 months from every 5th session: bonuses and net
    F12 = []
    for o in range(0, len(x) - 252, 5):
        a, w = e2l(spec, x.iloc[o:o + 252], wx.iloc[o:o + 252]); F12.append((len(w), sum(b for _, b in w) - a * spec[3]))
    F12 = np.array(F12)
    return dict(pm=100 * len(pm) / len(months), n=len(wins) / yrs, att=att / yrs, net=(sum(b for _, b in wins) - att * spec[3]) / yrs, gap=gap,
                y1n=np.median(F12[:, 0]), y1z=100 * (F12[:, 0] == 0).mean(), y1net=np.median(F12[:, 1]), y1lose=100 * (F12[:, 1] < 0).mean())
grid = [c for c in itertools.product(range(0, 7), range(0, 3), range(0, 4)) if sum(c) > 0]
pw = {}
for c in grid:
    if c not in books: books[c] = book(*c); wbooks[c] = pworst(*c)
lines = [__doc__.strip().splitlines()[0], '']
BE = []
hdr = f'{"plan":9s} {"flags/W/K":9s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"bonus/yr":>8s} {"tries/yr":>8s} {"net$/yr":>8s} {"gap":>3s} {"yr1 n":>5s} {"yr1 0":>5s} {"yr1 net":>7s} {"yr1 lose":>8s}' for k in P)
lines.append(hdr)
for name, spec in E2L.items():
    best = max(grid, key=lambda c: (lambda z: (z['pm'], z['net']))(sc_(spec, books[c], wbooks[c], *P['2010-19'])))
    z = {k: sc_(spec, books[best], wbooks[best], *P[k]) for k in P}
    BE.append(f'E2L {name}: break-even fee per attempt = bonus × passes ÷ attempts = ' + ' / '.join(f'${spec[2] * z[k]["n"] / z[k]["att"]:.0f}' for k in P) + ' (2010-19 / 2020-26 / 2025-26) vs ${:.0f} assumed'.format(spec[3]))
    lines.append(f'E2L {name:5s} {"%d/%d/%d" % best:9s} ' + ' | '.join(f'{k}: {z[k]["pm"]:3.0f}% {z[k]["n"]:8.1f} {z[k]["att"]:8.1f} {z[k]["net"]:+8.0f} {z[k]["gap"]:3d} {z[k]["y1n"]:5.0f} {z[k]["y1z"]:4.0f}% {z[k]["y1net"]:+7.0f} {z[k]["y1lose"]:7.0f}%' for k in P))
lines += [''] + BE + ['', 'OWN ACCOUNT, withdraw each positive month (worst drawdown = minute-path worst within the period):']
for c in ((1, 1, 1), (3, 1, 3), (5, 1, 3), (10, 2, 1)):
    s = books[c]; row = []
    for k, (lo, hi) in P.items():
        x = s[(s.index >= lo) & (s.index <= hi)]; mo = x.groupby(x.index // 100).sum(); eq = x.cumsum()
        row.append(f'{k}: {100 * (mo > 0).mean():3.0f}% months +, avg month {mo.mean():+6.0f}, $/yr {x.sum() / (len(x) / 252):+7.0f}, DD {(eq.cummax() - eq).max():6.0f}')
    lines.append(f'  {"%d/%d/%d" % c:9s} ' + ' | '.join(row))
open(f'{OUT}/abk_e2l.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
