#!/usr/bin/env python3
"""account_size_sim.py — research/preregistered/2026-11-11_account_size_sim.md. Read-only research.
Topstep vs Lucid Flex at 50K / 100K / 150K with the 12-leg mix: first-payout odds, a 12-month run per account slot (re-buys, blow-ups,
payouts), accounts needed for $300/day, net after eval fees. → out/account_size_sim.txt"""
import sys, numpy as np
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import payout_in_a_month as PM
OUT = '/home/theone/Desktop/rithmic_engine/research/programs/out/account_size_sim.txt'
# name, start, trail, lock, dll, win_min, win_days, min_profit, cons, share, cap, intraday, buffer, pmult, min_pay, eval_tgt, eval_cons,
# eval_min_days, eval_dll, cash_split, fee
PLANS = [
    ('Topstep 50K',    50000, 2000, 0,   0, 150, 5, 0, 0, 0.5, 5000, False, 0, 0, 0,   3000, 0.50, 1, 0, 0.9, 49),
    ('Topstep 100K',  100000, 3000, 0,   0, 150, 5, 0, 0, 0.5, 5000, False, 0, 0, 0,   6000, 0.50, 1, 0, 0.9, 99),
    ('Topstep 150K',  150000, 4500, 0,   0, 150, 5, 0, 0, 0.5, 5000, False, 0, 0, 0,   9000, 0.50, 1, 0, 0.9, 149),
    ('Lucid Flex 50K',  50000, 2000, 100, 0, 150, 5, 0, 0, 0.5, 2000, False, 0, 0, 500, 3000, 0.50, 2, 0, 0.9, 80),
    ('Lucid Flex 100K',100000, 3000, 100, 0, 200, 5, 0, 0, 0.5, 2500, False, 0, 0, 500, 6000, 0.50, 2, 0, 0.9, 140),
    ('Lucid Flex 150K',150000, 4500, 100, 0, 250, 5, 0, 0, 0.5, 3000, False, 0, 0, 500, 9000, 0.50, 2, 0, 0.9, 200),
]
L = []
def say(s=''): L.append(s); print(s, flush=True)


def year_run(pl, ev, fu, s0, H=252):
    """one account slot for H sessions: eval → funded (pay out repeatedly) → blow → re-buy. → (evals, blows, cash, paid months set, first pay)"""
    (_, start, dd, lockA, dll, wmin, wneed, minp, cons, share, cap, intra, buf, pmult, minpay, _, _, _, _, cash_split, _) = pl
    i = s0; end = s0 + H; evals = blows = 0; cash = 0.0; months = set(); first = None
    while i < end:
        evals += 1
        res, used = PM.run_eval(pl, *ev, i, end - i); i += used
        if res is not True:
            if res is None: break
            continue
        # funded: repeated payouts until breach or the horizon
        bal = peak = start; floor = start - dd; lock = start + lockA; wins = 0; best = cyc = 0.0; npay = 0
        pn, mae = fu
        while i < end:
            dp = pn[i]; worst = min(mae[i], dp); i += 1
            if bal + worst <= floor: blows += 1; break
            bal += dp
            if dp >= wmin: wins += 1
            cyc += dp; best = max(best, dp); peak = max(peak, bal); floor = max(floor, min(peak - dd, lock))
            prof = bal - start
            if wins >= wneed and prof > 0 and (npay == 0 or cyc > 0):
                amt = min(cap, share * prof)
                if amt >= max(minpay, 1):
                    bal -= amt; cash += amt * cash_split; npay += 1; months.add((i - s0) // 21)
                    if first is None: first = i - s0
                    wins = 0; best = 0; cyc = 0; peak = bal
    return evals, blows, cash, len(months), first


def main():
    dk, p, mx = PM.series()
    s_all = np.flatnonzero(dk >= 20200101)[0]
    say('12-leg mix (size 1.0 = $300/day 2020-24); funded size 0.15 × trail/2,000, eval 2× funded; starts 2020-01 … 2025-11, every 3rd session')
    say('plan             funded s  first payout ≤40 / ≤60  | per slot per 12 months: evals  blow-ups  cash   months paid | $/month  net/yr after fees | slots for $300/day | 2025-26 starts: ≤60, cash/yr')
    for pl in PLANS:
        sf = 0.15 * pl[2] / 2000; se = 2 * sf
        ev = (p * se, p * se); fu = (p * sf, p * sf)
        r40 = r60 = n = 0; E = B = C = Mo = 0.0; nn = 0; rec = []; rec60 = 0; nrec = 0
        for s0 in range(s_all, len(p) - 260, 3):
            t, e, c, _ = PM.first_payout(pl, ev, fu, s0, 60)
            n += 1; r40 += t is not None and t <= 40; r60 += t is not None
            ev_, bl, cash, mo, first = year_run(pl, ev, fu, s0)
            E += ev_; B += bl; C += cash; Mo += mo; nn += 1
            if dk[s0] >= 20250101: nrec += 1; rec60 += t is not None; rec.append(cash)
        E /= nn; B /= nn; C /= nn; Mo /= nn
        per_month = C / 12; fees = E * pl[-1]; net = C - fees
        slots = 300 * 21 / per_month if per_month > 0 else float('inf')
        say(f'{pl[0]:16s} {sf:5.2f}     {100 * r40 / n:4.1f}% / {100 * r60 / n:4.1f}%          | {E:5.1f}  {B:7.2f}  ${C:7,.0f}  {Mo:4.1f}      | ${per_month:6,.0f}  ${net:+8,.0f}          | {slots:5.1f}              | '
            f'{100 * rec60 / max(nrec, 1):4.1f}%, ${np.mean(rec) if rec else 0:,.0f}')
    open(OUT, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
