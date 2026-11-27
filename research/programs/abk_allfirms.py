#!/usr/bin/env python3
"""abk_allfirms.py — 2026-11-10 (founder: "check all other prop firms. do a final revision on how we can proceed and launch").
Research only. Same engine as abk_monthly_firms.py (MODE=path: minute-by-minute combined open loss), plus the remaining Rithmic firms
from a 2026-11-10 rules sweep (mostly third-party propfirmmap.com pages "updated Nov 2026" — every row below needs checkout confirmation):
  tradeday_qp_50k   TradeDay Quick Pay EOD 50K $175: $3,000 / $2,000, eval 5 days 30 %; funded withdraw any positive balance, 1 day,
                    $250 min, 50/50 split below $4k net (modelled 50/50 throughout — conservative)
  tpt_pro_50k       Take Profit Trader 50K $170 + $130 PRO: $3,000 / $2,000 EOD, 3 days, 50 % eval consistency; PRO: $2,000 buffer
                    then withdraw any day, 80 %, no consistency (PRO drawdown is intraday — the path mode is the intraday test)
  bulenox_50k       Bulenox Opt 2 50K $175 + $148: $3,000 / $2,500 EOD, DLL $1,100; funded reserve ASSUMED $2,600, 40 %, min $1,000, 90 %
  etf_eod_50k       Elite Trader Funding 1-step EOD 50K $347 + $87: $3,000 / $2,000, DLL $1,100, 5 days; 8 days ≥ $250 per payout, cap $3,000
  ffn_max_50k       Funded Futures Network MAX 50K $178 + $120: $3,000 / $2,000, DLL $1,250, 5 days 40 %; funded 40 %, 80 %, min $500
  phidias_fund_50k* Phidias Fundamental 50K: $4,000 / $2,500 EOD, 3 days; payout ≥ $52,600 down to $50,100, 10 days ≥ $150, 30 %, cap $2,000,
                    80 % — * fully automated trading banned on this program
Fees per plan below (eval price per attempt + activation per pass). Earn2Trade (bots banned), Alpha / FundedNext / Top One / MFFU (no
Rithmic), Tick Tick (site down), Aqua (no reliable rules) are not simulated. No futures firm except Phidias E2L pays cash on passing.
"""
import os
os.environ['MODE'] = 'path'
src = open('/home/theone/Desktop/rithmic_engine/research/programs/abk_monthly_firms.py').read().split("out = []")[0]
src = src.replace("        if not passed: continue\n", "        if not passed: continue\n        PASSES[0] += 1\n")
PASSES = [0]
exec(src)
NEW = [
 ("tradeday_qp_50k",  50000,2000,100,0,   1,  1,250, 0,   1.0,[99999],True, 0,   0,  250,5,3000,0.30,5,0,   0.5,0),
 ("tpt_pro_50k",      50000,2000,0,  0,   0,  0,0,   0,   0,  [99999],True, 2000,100,0,  5,3000,0.50,3,0,   0.8,0),
 ("bulenox_50k",      50000,2500,100,1100,0,  0,0,   0.40,0,  [1500,2000,2500,3000],False,2600,100,1000,5,3000,0,1,1100,0.9,0),
 ("etf_eod_50k",      50000,2000,100,1100,250,8,0,   0,   0.5,[3000],False,0,   0,  250,5,3000,0,  5,1100,1.0,0),
 ("ffn_max_50k",      50000,2000,100,1250,0,  0,0,   0.40,0.5,[3000],False,0,   0,  500,5,3000,0.40,5,1250,0.8,0),
 ("phidias_fund_50k*",50000,2500,100,0,   150,10,0,  0.30,0,  [2000],False,0,   0,  2500,10,4000,0,3,0,  0.8,50100),
]
PRICE = {"tradeday_qp_50k": (175, 0), "tpt_pro_50k": (170, 130), "bulenox_50k": (175, 148), "etf_eod_50k": (347, 87),
         "ffn_max_50k": (178, 120), "phidias_fund_50k*": (150, 149),
         # existing plans, eval price + activation (2026-11 promo/list as recorded in project memory; Tradeify/Lucid no activation)
         "lucid_flex_50k": (80.5, 0), "lucid_pro_50k": (103.2, 0), "select_flex_50k": (116, 0), "select_daily_50k": (116, 0),
         "select_flex_150k": (300, 0), "growth_50k": (145, 0)}
def run(p, c, lo, hi):
    PASSES[0] = 0; x = books[c][(books[c].index >= lo) & (books[c].index <= hi)]; wx = wbooks[c][(wbooks[c].index >= lo) & (wbooks[c].index <= hi)]
    ev, bl, pays = sim(p, x, wx); months = sorted(set(x.index // 100)); yrs = len(x) / 252; pm = set(d // 100 for d, _ in pays)
    pr, act = PRICE[p[0]]; gap = run_ = 0
    for m in months: run_ = 0 if m in pm else run_ + 1; gap = max(gap, run_)
    return dict(pm=100 * len(pm) / len(months), pays=len(pays) / yrs, blows=bl / yrs, net=(sum(a for _, a in pays) - ev * pr - PASSES[0] * act) / yrs, gap=gap)
plans = NEW + [p for p in PL if p[0] in PRICE]
rows = []
for p in plans:
    cand = [c for c in books if c[0] + c[1] + c[2] <= p[15] * 10]
    best = max(cand, key=lambda c: (lambda z: (z['pm'], -z['blows'], z['net']))(run(p, c, *P['2010-19'])))
    rows.append((p[0], best, {k: run(p, best, *P[k]) for k in P}))
rows.sort(key=lambda r: -r[2]['2020-26']['pm'])
L = [__doc__.strip().splitlines()[0], 'MODE path; size chosen on 2010-19 (months paid, fewest blowups, net); fees = eval price per attempt + activation per pass; * = bots banned', '']
L.append(f'{"plan":18s} {"flags/W/K":9s} ' + ' | '.join(f'{k}: {"%mo":>4s} {"pay/yr":>6s} {"blow/yr":>7s} {"net$/yr":>8s} {"gap":>3s}' for k in P))
for n, c, z in rows:
    L.append(f'{n:18s} {"%d/%d/%d" % c:9s} ' + ' | '.join(f'{k}: {z[k]["pm"]:3.0f}% {z[k]["pays"]:6.1f} {z[k]["blows"]:7.1f} {z[k]["net"]:+8.0f} {z[k]["gap"]:3d}' for k in P))
open(f'{OUT}/abk_allfirms.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
