#!/usr/bin/env python3
"""lucid_checkout_table.py — research/preregistered/2026-11-06_lucid_checkout_table.md. Read-only.
Decision table for buying Lucid Flex 50K accounts on the audited model (final_audit_accounts.py + account_per_strategy.account):
consistency 50 % add-on vs 40 % standard, DLL on/off, fee, and bot lineup. No strategy or parameter changes — the account loop below
is account_per_strategy.account with fee / consistency / min-days / DLL as arguments (checked event-for-event at the defaults)."""
import bisect, statistics as st, sys
sys.path.insert(0, '/home/theone/Desktop/rithmic_engine/research/programs')
import final_audit_accounts as FA
import account_per_strategy as A
import lineup_combos as LC
CAL = A.CAL; MAXPAY = A.RL['maxpay']

def account(i0, end, keep, ev_fn, fu_fn, fee, cons, mind, dll):
    """account_per_strategy.account, parameterised. Returns (events, first payout offset)."""
    i, ev, first = i0, [], None
    for _ in range(4):
        if i >= end: break
        ev.append((i - i0, -fee)); bal = peak = FA.SZ; best = 0.0; days = 0; passed = False
        while i < end:
            x = ev_fn(CAL[i], keep); i += 1
            if x is None: continue
            dp, br = FA.day(x, bal, FA.LOCKED if peak > FA.LOCK_AT else peak - FA.MLL, dll)
            if br: break
            bal += dp; peak = max(peak, bal); best = max(best, dp); days += 1; prof = bal - FA.SZ
            if prof >= FA.TARGET and days >= mind and best <= cons * prof: passed = True; break
        if not passed: continue
        bal = peak = FA.SZ; locked = False; wins = 0; cyc = bal; npay = 0
        while i < end and npay < MAXPAY:
            x = fu_fn(CAL[i], keep); i += 1
            if x is None: continue
            dp, br = FA.day(x, bal, FA.LOCKED if locked else peak - FA.MLL, dll)
            if br: break
            bal += dp; peak = max(peak, bal); locked = locked or peak > FA.LOCK_AT; wins += dp >= 150
            if wins >= 5 and bal > cyc:
                amt = min(2000.0, 0.5 * (bal - FA.SZ))
                if amt >= 500:
                    bal -= amt; ev.append((i - i0, 0.9 * amt)); npay += 1; wins = 0; cyc = bal; locked = True
                    if first is None: first = i - i0
        if npay >= MAXPAY: break
    return ev, first

Mx, C, W, GOR, F = LC.Mx, LC.C, LC.W, LC.GOR, LC.F
LINEUPS = [('1   M', [(Mx, GOR)]),
           ('2   M · C', [(Mx, GOR), (C, GOR)]),
           ('L8  M · M · C · W', [(Mx, GOR), (Mx, GOR), (C, GOR), (W, GOR)]),
           ('L6  M · M · C · C', [(Mx, GOR), (Mx, GOR), (C, GOR), (C, GOR)]),
           ('L0  M · M · C · F (ref)', [(Mx, GOR), (Mx, GOR), (C, GOR), (F, GOR)])]
OPTS = [('50%+DLL', 0.5, 2, 1200.0, 90.20), ('50% noDLL', 0.5, 2, 0.0, 105.20),
        ('40%+DLL', 0.4, 3, 1200.0, 90.20), ('40% noDLL', 0.4, 3, 0.0, 105.20)]
REF_FEE = 45.15
GOR_END = bisect.bisect_right(CAL, 20260305)              # gap-retest data ends 2026-03-05
PER = (('2019-24', 20190101, 20241231, 252, 10), ('2025-26t', 20250101, 20251031, 126, 5))

def starts(lo, hi, H, step):
    return [i for i in range(0, len(CAL), step) if lo <= CAL[i] <= hi and i + 25 + H <= len(CAL) and i + 25 + H <= GOR_END]

def paths(lineup, keep, lo, hi, H, step, cons, mind, dll):
    """per start: (first payout offsets per slot, number of purchases, payout $) — fee-independent."""
    out = []
    for i0 in starts(lo, hi, H, step):
        acc = [account(i0 + 5 * k, i0 + H, keep, ev, fu, 1.0, cons, mind, dll) for k, (ev, fu) in enumerate(lineup)]
        firsts = [None if f is None else f + 5 * k for k, (_, f) in enumerate(acc)]
        nbuy = sum(1 for e, _ in acc for _, a in e if a < 0); pay = sum(a for e, _ in acc for _, a in e if a > 0)
        out.append((firsts, nbuy, pay))
    return out

def pct(v, q):
    v = sorted(v); return v[min(len(v) - 1, int(q * len(v)))]

def metrics(P, fee):
    n, m = len(P), 21
    le = lambda mo: 100 * sum(any(f is not None and f <= m * mo for f in fs) for fs, _, _ in P) / n
    none = 100 * sum(all(f is None for f in fs) for fs, _, _ in P) / n
    paid = [min(f for f in fs if f is not None) / m for fs, _, _ in P if any(f is not None for f in fs)]
    nets = [pay - fee * nb for _, nb, pay in P]; spend = st.mean(fee * nb for _, nb, _ in P)
    return dict(n=n, le3=le(3), le6=le(6), none=none, med=st.median(paid) if paid else float('nan'), net_med=st.median(nets),
                net_mean=st.mean(nets), net_p10=pct(nets, 0.10), spend=spend, per100=(100 - none) / (spend / 100),
                buys=st.mean(nb for _, nb, _ in P))

def selfcheck():
    """the parameterised loop must equal account_per_strategy.account at lucid50 / $45.15 on every start of both periods."""
    for _, lo, hi, H, step in PER:
        for _, L in LINEUPS:
            for i0 in starts(lo, hi, H, step):
                for k, (ev, fu) in enumerate(L):
                    for keep in (0.5, 0.0):
                        a = A.account(i0 + 5 * k, i0 + H, keep, ev, fu)
                        b = account(i0 + 5 * k, i0 + H, keep, ev, fu, FA.FEE, A.RL['cons'], A.RL['mind'], A.RL['dll'])
                        if a != b: sys.exit(f'SELF-CHECK FAILED at start {CAL[i0]} slot {k} keep {keep}')
    print('self-check: parameterised loop == account_per_strategy.account at lucid50 / $45.15 on every start (both periods, both edges)')

if __name__ == '__main__':
    assert FA.FEE == 45.15 and A.RL['cons'] == 0.5 and A.RL['mind'] == 2 and A.RL['dll'] == 1200
    selfcheck()
    for g, lo, hi, H, step in PER:
        s = starts(lo, hi, H, step)
        print(f'{g}: {len(s)} starts {CAL[s[0]]}..{CAL[s[-1]]}, horizon {H} sessions ({H / 21:.0f} mo); last window ends '
              f'{CAL[s[-1] + H]} (gap-retest data ends 2026-03-05)')
    R = {}
    for keep in (0.5, 0.0):
        print(f'\n######## edge kept {int(keep * 100)} %' + ('  (zero-edge control)' if keep == 0 else ''))
        for g, lo, hi, H, step in PER:
            print(f'== {g}   (fee in $; net = 90 % payouts − all purchases; per$100 = P(paid in horizon) per $100 of fees)')
            print(f'  {"lineup":24} {"option":10} {"fee":>6} {"≤3mo":>5} {"≤6mo":>5} {"never":>6} {"1st mo":>6} {"buys":>5} '
                  f'{"spend":>6} {"net med":>8} {"net mean":>9} {"net p10":>8} {"per$100":>7}  | @$45.15 med/mean')
            for nm, L in LINEUPS:
                for on, cons, mind, dll, fee in OPTS:
                    P = paths(L, keep, lo, hi, H, step, cons, mind, dll)
                    r = R[(nm, on, keep, g)] = metrics(P, fee); r0 = metrics(P, REF_FEE)
                    print(f'  {nm:24} {on:10} {fee:6.2f} {r["le3"]:4.0f}% {r["le6"]:4.0f}% {r["none"]:5.0f}% {r["med"]:6.1f} '
                          f'{r["buys"]:5.2f} {r["spend"]:6.0f} {r["net_med"]:+8.0f} {r["net_mean"]:+9.0f} {r["net_p10"]:+8.0f} '
                          f'{r["per100"]:7.1f}  | {r0["net_med"]:+6.0f} / {r0["net_mean"]:+6.0f}  ({r["n"]})', flush=True)
    print('\nLUCK SHARE = P(paid in horizon) at 0 % edge ÷ at 50 % edge (and P(paid) 0 % / 50 %)')
    for g, *_ in PER:
        print(f'== {g}')
        for nm, _ in LINEUPS:
            row = []
            for on, *_ in OPTS:
                p0, p5 = 100 - R[(nm, on, 0.0, g)]['none'], 100 - R[(nm, on, 0.5, g)]['none']
                row.append(f'{on} {p0:3.0f}/{p5:3.0f} = {p0 / p5 if p5 else float("nan"):4.2f}')
            print(f'  {nm:24} ' + '   '.join(row))
