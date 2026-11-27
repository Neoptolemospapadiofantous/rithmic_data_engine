#!/usr/bin/env python3
"""lucid_rules_check.py — 2026-11-02 (flex_policy_search amendment 7). Re-run the DP and fixed sizing plans on the ACTUAL day
sequences with Lucid Flex 50K rules as VERIFIED on Lucid's own help-centre pages 2026-11-02 (research/preregistered/
2026-11-01_flex_policy_search.md amendment 7): (1) the EOD max-loss limit LOCKS once the closing balance exceeds start + $2,100
(MLL fixed at start + $100 from then on, eval and funded); (2) the default-priced account carries a SOFT $1,200 daily loss limit
(positions closed, locked out for the day — not a breach); (3) default eval consistency is 40 % ($80.50 with code VAULT), 50 % is an
add-on ($90.30); (4) payout = 50 % of profit, min $500, cap $2,000 (the cap does not bind the first payout). Everything else as
modelled. Runs prop_dp.py first (same DP policy, solved on the old rules) and then evaluates every plan under each rule set.
usage: lucid_rules_check.py SCRATCH_FULL_REPORTS_DIR"""
import sys, statistics as st, numpy as np
exec(open('/home/theone/Desktop/rithmic_engine/research/programs/prop_dp.py').read())

LOCK_AT, LOCK_FLOOR = 2100.0, 100.0      # closing profit ≥ 2,100 → floor fixed at +100 (room = profit − 100, no longer trails)
def run_policy2(i0, policy, rules, H=H):
    """rules: dict(lock=bool, dll=$ or 0, cons=float, att=int). Returns ('paid'|'open'|'none', sessions)."""
    att = rules['att']; t = 0; cons = rules['cons']
    while att > 0 and t < H:
        att -= 1; p = 0.0; peak = 0.0; best = 0.0; phase = 'eval'; wins = 0; alive = True; locked = False
        while t < H and alive:
            d = SES[i0 + t]; pnl1, dip1 = DAYS[d]
            floor = (LOCK_FLOOR if locked else peak - TRAIL)
            room = p - floor
            k = policy(t, min(att, ATT), phase, p, min(room, TRAIL), best, wins)
            pnl, dip = k * pnl1, k * dip1
            if rules['dll'] and dip <= -rules['dll']: pnl = -rules['dll']; dip = max(dip, -rules['dll'])   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(pnl, −DLL), which kept recoveries)
            if room + dip <= 0: alive = False; t += 1; break
            p += pnl; peak = max(peak, p); best = max(best, pnl); t += 1
            if rules['lock'] and p >= LOCK_AT: locked = True
            if phase == 'eval':
                if p >= TARGET and best <= cons * p: phase = 'funded'; p = 0.0; peak = 0.0; wins = 0; locked = False
            else:
                wins = min(WINS, wins + (pnl >= WIN_DAY))
                if wins >= WINS and p >= MIN_PAY_PROFIT: return ('paid', t)
        if alive: return ('open', H)
    return ('none', H) if att == 0 else ('open', H)

def report2(name, policy, rules):
    out = []
    for lo, hi in ((20190101, 20241231), (20250101, 20991231)):
        starts = [i for i in range(20, len(SES) - H - 1, 5) if lo <= SES[i] <= hi]; Rs = [run_policy2(i, policy, rules) for i in starts]; n = len(Rs)
        paid = [r[1] for r in Rs if r[0] == 'paid']; w = lambda D: 100 * sum(1 for x in paid if x <= D) / n
        out.append(f"<=1mo {w(21):3.0f} <=2mo {w(42):3.0f} <=3mo {w(63):3.0f} | all gone {100*sum(r[0]=='none' for r in Rs)/n:3.0f}")
    print(f"{name:40} | 2019-24 (fit): {out[0]} | 2025-26: {out[1]}")

RULES = {
    'A as modelled (trail, no DLL, 50 %, 4 att)':      dict(lock=False, dll=0,    cons=0.5, att=4),
    'B + MLL lock at +2,100':                          dict(lock=True,  dll=0,    cons=0.5, att=4),
    'C + soft DLL 1,200 (default price)':              dict(lock=True,  dll=1200, cons=0.5, att=4),
    'D 40 % default, $80.50 → 5 attempts, lock, DLL':  dict(lock=True,  dll=1200, cons=0.4, att=5),
    'E 40 %, 4 attempts, lock, DLL':                   dict(lock=True,  dll=1200, cons=0.4, att=4),
    'F 50 % add-on $90.30 → 4 attempts, lock, no DLL': dict(lock=True,  dll=0,    cons=0.5, att=4),
}
print('\n\nLUCID FLEX 50K RULES AS VERIFIED 2026-11-02 — same policies, actual day sequences, 63-session horizon')
for rn, rules in RULES.items():
    print(f'\n{rn}')
    report2('  DP optimal sizing', dp_policy, rules)
    for ke, kf in ((4, 1), (6, 1), (4, 2)): report2(f'  fixed eval {ke} / funded {kf}', fixed(ke, kf), rules)
