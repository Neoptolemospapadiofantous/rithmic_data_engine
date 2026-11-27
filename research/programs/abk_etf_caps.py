#!/usr/bin/env python3
"""abk_etf_caps.py — 2026-11-10: Elite Trader Funding EOD 50K re-checked against its own help page (read 2026-11-10,
elitetraderfunding.app/help/how-the-end-of-day-plan-works): payout caps per reward cycle $1,250 / $1,500 / $1,750 / $2,000
(the all-firms sweep assumed $3,000 flat), Active Trade Days 8 for cycle 1 then 10, ATD = ≥ $250 realised AND ≥ 30 % of the
best ATD (the 30 % part is NOT modelled — optimistic). Same engine as abk_allfirms.py, flags/W/K fixed at the launch pick 2/1/2.
Run with FLAGS_CSV=flags_abkcfg_trades.csv (the deployed config's own trades). Research only."""
import os
src = open('/home/theone/Desktop/rithmic_engine/research/programs/abk_allfirms.py').read().split("plans = NEW")[0]
exec(src)
base = [p for p in NEW + PL if p[0] == 'etf_eod_50k'][0]
def var(caps, wdays):
    q = list(base); q[10] = caps; q[6] = wdays; return tuple(q)
V = [('sweep (cap 3000, 8 days)', base),
     ('real caps, 8 days', var([1250, 1500, 1750, 2000], 8)),
     ('real caps, 10 days', var([1250, 1500, 1750, 2000], 10))]
c = (2, 1, 2)
if c not in books: books[c] = book(*c); wbooks[c] = pworst(*c)
L = [__doc__.strip().splitlines()[0], f'FLAGS_CSV={os.environ.get("FLAGS_CSV", "default")}', '']
L.append(f'{"variant":26s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"pay/yr":>6s} {"blow/yr":>7s} {"net$/yr":>8s} {"gap":>3s}' for k in P))
for n, p in V:
    z = {k: run(p, c, *P[k]) for k in P}
    L.append(f'{n:26s} ' + ' | '.join(f'{k}: {z[k]["pm"]:3.0f}% {z[k]["pays"]:6.1f} {z[k]["blows"]:7.1f} {z[k]["net"]:+8.0f} {z[k]["gap"]:3d}' for k in P))
open(f'{OUT}/abk_etf_caps.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
