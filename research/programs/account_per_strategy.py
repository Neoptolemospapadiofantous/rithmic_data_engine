#!/usr/bin/env python3
"""account_per_strategy.py — research/preregistered/2026-11-04_account_per_strategy.md. Read-only.
Four Lucid Flex 50K accounts, one evaluation strategy each (pair / cascade / weak-day / gap retest / flags) vs Book M on all four,
on the audited model in final_audit_accounts.py (lucid50, real session clock)."""
import statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
import flag_funded as FF
RL = FA.RULES['lucid50']; CAL = FA.CAL
def flags_day(d, keep, risk=130):
    F, M = FF.FT[risk]; L = [(n - (1 - keep) * M[d // 10000], w - (1 - keep) * M[d // 10000]) for n, w in F.get(d, [])]
    if not L: return None
    run = worst = 0.0
    for n, w in L: worst = min(worst, run + w); run += n
    return run, min(worst, run)
def day_fn(name, size):
    if name == 'flags': return lambda d, keep: flags_day(d, keep)
    legs = {'M': ['pair', 'cascade', 'weak'], 'pair': ['pair'], 'cascade': ['cascade'], 'weak': ['weak'], 'gor': ['gor']}[name]
    return lambda d, keep: FA.trade(legs, d, size, keep)
def account(i0, end, keep, ev_fn, fu_fn):
    i, ev, first = i0, [], None
    for _ in range(4):
        if i >= end: break
        ev.append((i - i0, -FA.FEE)); bal = peak = FA.SZ; best = 0.0; days = 0; passed = False
        while i < end:
            x = ev_fn(CAL[i], keep); i += 1
            if x is None: continue
            dp, br = FA.day(x, bal, FA.LOCKED if peak > FA.LOCK_AT else peak - FA.MLL, RL['dll'])
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - FA.SZ
            if prof >= FA.TARGET and days >= RL['mind'] and best <= RL['cons'] * prof: passed = True; break
        if not passed: continue
        bal = peak = FA.SZ; locked = False; wins = 0; cyc = bal; npay = 0
        while i < end and npay < RL['maxpay']:
            x = fu_fn(CAL[i], keep); i += 1
            if x is None: continue
            dp, br = FA.day(x, bal, FA.LOCKED if locked else peak - FA.MLL, RL['dll'])
            if br: break
            bal += dp; peak = max(peak, bal); locked = locked or peak > FA.LOCK_AT; wins += dp >= 150
            if wins >= 5 and bal > cyc:
                amt = min(2000.0, 0.5 * (bal - FA.SZ))
                if amt >= 500:
                    bal -= amt; ev.append((i - i0, 0.9 * amt)); npay += 1; wins = 0; cyc = bal; locked = True
                    if first is None: first = i - i0
        if npay >= RL['maxpay']: break
    return ev, first
def run(lineup, own_funded, keep, lo, hi, H, step):
    starts = [i for i in range(0, len(CAL), step) if lo <= CAL[i] <= hi and i + 25 + H <= len(CAL)]
    res = []
    for i0 in starts:
        out = []
        for k, nm in enumerate(lineup):
            fu = (day_fn(nm, 2) if nm != 'M' else day_fn('gor', 2)) if own_funded else day_fn('gor', 2)
            out.append(account(i0 + 5 * k, i0 + H, keep, day_fn(nm, 3), fu))
        firsts = [None if f is None else f + 5 * k for k, (_, f) in enumerate(out)]
        res.append((firsts, sum(a for ev, _ in out for _, a in ev)))
    n = len(res); m = 21
    anyle = lambda mo: 100 * sum(any(f is not None and f <= m * mo for f in fs) for fs, _ in res) / n
    paid = [min(f for f in fs if f is not None) / m for fs, _ in res if any(f is not None for f in fs)]
    return (f'paid ≤3 mo {anyle(3):3.0f}%  ≤6 mo {anyle(6):3.0f}%  none {100 * sum(all(f is None for f in fs) for fs, _ in res) / n:3.0f}%  '
            f'first payout median {st.median(paid) if paid else float("nan"):4.1f} mo  net med ${st.median(v for _, v in res):+6.0f}  ({n})')
PER = (('2019-24', 20190101, 20241231, 252, 10), ('2025-26', 20250101, 20251031, 126, 5))
LINEUPS = [('M×4 (plan)', ['M'] * 4), ('S4  pair / cascade / weak / gap retest', ['pair', 'cascade', 'weak', 'gor']),
           ('S4F pair / cascade / weak / flags', ['pair', 'cascade', 'weak', 'flags'])]
if __name__ == '__main__':
    for keep in (0.5, 0.0):
        print(f'\n######## edge kept {int(keep * 100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, H, step in PER:
            print(f'== {g}')
            for nm, L in LINEUPS:
                for own in (False, True):
                    if nm.startswith('M×4') and own: continue
                    print(f'  {nm:40} funded {"own strategy" if own else "gap retest  "}  {run(L, own, keep, lo, hi, H, step)}', flush=True)
