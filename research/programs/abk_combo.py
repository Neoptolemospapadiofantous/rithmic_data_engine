#!/usr/bin/env python3
"""abk_combo.py — 2026-11-10. Research only. Months with at least one payout when two or three accounts at DIFFERENT firms run the same
ABK book side by side (same direction everywhere — no hedging), each restarting with a new evaluation after a breach. Plans and sizes
from out/abk_allfirms.txt (Lucid Flex 50K 3/1/3, Elite Trader Funding EOD 50K 2/1/2, Tradeify Select Flex 150K 5/3/3); MODE path."""
src = open('/home/theone/Desktop/rithmic_engine/research/programs/abk_allfirms.py').read().split("plans = NEW")[0]
exec(src)
PLN = {p[0]: p for p in NEW + PL}
PICK = {'lucid_flex_50k': (3, 1, 3), 'etf_eod_50k': (2, 1, 2), 'select_flex_150k': (5, 3, 3)}
def pays(n, lo, hi):
    c = PICK[n]; PASSES[0] = 0; x = books[c][(books[c].index >= lo) & (books[c].index <= hi)]; wx = wbooks[c][(wbooks[c].index >= lo) & (wbooks[c].index <= hi)]
    ev, bl, pp = sim(PLN[n], x, wx); pr, act = PRICE[n]
    return pp, ev * pr + PASSES[0] * act, sorted(set(x.index // 100)), len(x) / 252
L = [__doc__.strip().splitlines()[0], '']
for combo in (('lucid_flex_50k',), ('etf_eod_50k',), ('lucid_flex_50k', 'etf_eod_50k'), ('lucid_flex_50k', 'etf_eod_50k', 'select_flex_150k')):
    row = []
    for k, (lo, hi) in P.items():
        pm = set(); cash = cost = 0.0
        for n in combo:
            pp, cst, months, yrs = pays(n, lo, hi); pm |= set(d // 100 for d, _ in pp); cash += sum(a for _, a in pp); cost += cst
        gap = run = 0
        for m in months: run = 0 if m in pm else run + 1; gap = max(gap, run)
        row.append(f'{k}: {100 * len(pm) / len(months):3.0f}% months paid, gap {gap:2d}, net {(cash - cost) / yrs:+7.0f}/yr, fees {cost / yrs:5.0f}/yr')
    L.append(' + '.join(combo)); L += ['    ' + r for r in row]
open(f'{OUT}/abk_combo.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
