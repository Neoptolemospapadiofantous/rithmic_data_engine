#!/usr/bin/env python3
"""xsp_greeks.py — research/preregistered/2026-11-03_xsp_put_spread.md, Addendum A. Read-only, files only.

Greek P&L attribution + greek-managed rules for an XSP put credit spread, priced from VIX (same model as
xsp_put_spread.py). Output: research/programs/out/xsp_greeks.txt.
"""
import math, datetime as dt
from xsp_put_spread import DAYS, PX, VIX, rate, put, iv_at, spread_value, stats, line, ERAS

MULT = 100
# 20-day realised vol of SPX (annualised, in VIX points), known at that close
RV = {}
for i in range(20, len(DAYS)):
    r = [math.log(PX[DAYS[k]] / PX[DAYS[k - 1]]) for k in range(i - 19, i + 1)]
    m = sum(r) / 20
    RV[DAYS[i]] = math.sqrt(sum((x - m) ** 2 for x in r) / 19 * 252) * 100

def pos_value(S, Ks, Kl, T, r, v, m):
    """Short-spread position value in XSP dollars (negative = we owe)."""
    return -spread_value(S, Ks, Kl, T, r, v, m) / 10 * MULT

def greeks(S, Ks, Kl, T, r, v, m):
    h = S * 0.001; V = pos_value(S, Ks, Kl, T, r, v, m)
    up = pos_value(S + h, Ks, Kl, T, r, v, m); dn = pos_value(S - h, Ks, Kl, T, r, v, m)
    return {'V': V, 'delta': (up - dn) / (2 * h), 'gamma': (up - 2 * V + dn) / (h * h),
            'theta': pos_value(S, Ks, Kl, max(T - 1 / 365, 0), r, v, m) - V,   # $ per calendar day
            'vega': pos_value(S, Ks, Kl, T, r, v + 1, m) - V}                  # $ per VIX point

def run(rule, width=1, atm=0.90, skew=2.5, slipc=0.02, lo=None, hi=None, attr=None):
    m = {'atm': atm, 'skew': skew}; comm = 0.65; slip = slipc
    trades = []; pos = None
    for i, d in enumerate(DAYS):
        if (lo and d < lo) or (hi and d > hi): continue
        S = PX[d]; v = VIX[d]; r = rate[d]
        if pos:
            T = (pos['exp'] - d).days / 365
            if attr is not None:  # attribute today's model change to yesterday's greeks
                g = pos['g']; dS = S - pos['S1']; dd = (d - pos['d1']).days; dv = v - pos['v1']
                Vn = (-max(0.0, min(pos['Ks'] - S, pos['Ks'] - pos['Kl'])) / 10 * MULT if d >= pos['exp']
                      else pos_value(S, pos['Ks'], pos['Kl'], T, r, v, m))
                parts = {'delta': g['delta'] * dS, 'gamma': 0.5 * g['gamma'] * dS * dS, 'theta': g['theta'] * dd, 'vega': g['vega'] * dv}
                for k, x in parts.items(): attr[k] = attr.get(k, 0) + x
                attr['residual'] = attr.get('residual', 0) + (Vn - g['V']) - sum(parts.values())
            if d >= pos['exp']:
                val = max(0.0, min(pos['Ks'] - S, pos['Ks'] - pos['Kl'])) / 10
                pnl = (pos['credit'] - val) * MULT - 2 * comm
                if attr is not None: attr['costs'] = attr.get('costs', 0) - 2 * comm - 2 * slip * MULT
                trades.append((pos['d'], d, pnl, 'expiry', pos)); pos = None
            else:
                _, sd = put(S, pos['Ks'], T, r, iv_at(S, pos['Ks'], T, r, v, atm, skew))
                reason = None
                if rule in ('G1', 'G2', 'G3', 'G4') and abs(sd) >= 0.30: reason = 'delta'
                elif rule in ('G2', 'G4') and (pos['exp'] - d).days <= 21: reason = '21dte'
                if reason:
                    val = spread_value(S, pos['Ks'], pos['Kl'], T, r, v, m) / 10
                    paid = min(val + 2 * slip, float(width))
                    pnl = (pos['credit'] - paid) * MULT - 4 * comm
                    if attr is not None: attr['costs'] = attr.get('costs', 0) - 4 * comm - 4 * slip * MULT
                    trades.append((pos['d'], d, pnl, reason, pos)); pos = None
                else:
                    pos['g'] = greeks(S, pos['Ks'], pos['Kl'], T, r, v, m); pos['S1'], pos['d1'], pos['v1'] = S, d, v
            if pos: continue
        if rule in ('G3', 'G4') and not (d in RV and v > RV[d]): continue
        target = d + dt.timedelta(days=45)
        exp = next((x for x in DAYS[i:] if x >= target), None)
        if exp is None: break
        T = (exp - d).days / 365
        K = math.floor(S / 10) * 10; best = None
        while K > S * 0.5:
            _, de = put(S, K, T, r, iv_at(S, K, T, r, v, atm, skew))
            if best is None or abs(abs(de) - 0.15) < abs(abs(best[1]) - 0.15): best = (K, de)
            if abs(de) < 0.10: break
            K -= 10
        Ks = best[0]; Kl = Ks - 10 * width
        credit = spread_value(S, Ks, Kl, T, r, v, m) / 10 - 2 * slip
        if credit < 0.05: continue
        pos = {'d': d, 'exp': exp, 'Ks': Ks, 'Kl': Kl, 'credit': credit, 'S': S, 'vix': v,
               'g': greeks(S, Ks, Kl, T, r, v, m), 'S1': S, 'd1': d, 'v1': v}
    return trades

if __name__ == '__main__':
    print(f'SPX {DAYS[0]} → {DAYS[-1]}. Entry: short put delta 0.15, 45 DTE, 1 spread at a time, checked at the close.\n')
    RULES = (('H0', 'hold to expiry'), ('G1', 'delta stop 0.30'), ('G2', 'delta stop + 21 DTE exit'),
             ('G3', 'delta stop + VIX > realised vol'), ('G4', 'G2 + VIX > realised vol'))
    for width, acct in ((1, 200), (10, 2500)):
        print(f'================ ${width} wide (max risk ≈ ${width*100}), account ${acct}')
        for rule, nm in RULES:
            s = stats(run(rule, width)); print(line(f'{rule} {nm}', s))
            ok_era = True
            for en, lo, hi in ERAS:
                se = stats(run(rule, width, lo=lo, hi=hi)); print('   ', line(en, se)); ok_era &= bool(se and se['net'] > 0)
            sp = stats(run(rule, width, atm=0.80, skew=1.5, slipc=0.03)); print('   ', line('pessimistic', sp))
            checks = [s['net'] > 0, ok_era, bool(sp and sp['net'] > 0), s['mdd'] <= acct / 2]
            print(f"    PASS: net {'✓' if checks[0] else '✗'}  eras {'✓' if checks[1] else '✗'}  pessimistic "
                  f"{'✓' if checks[2] else '✗'}  DD≤${acct//2} {'✓' if checks[3] else '✗'}  → {'PASS' if all(checks) else 'FAIL'}")
            if rule in ('H0', 'G2'):
                a = {}; run(rule, width, attr=a); tot = sum(a.values())
                print('    P&L by greek: ' + '  '.join(f"{k} ${a.get(k,0):+,.0f}" for k in ('theta', 'delta', 'gamma', 'vega', 'residual', 'costs'))
                      + f"  = ${tot:+,.0f}")
        print()

    print('== START-DATE LUCK (one spread at a time → which crashes you hold depends on the first entry day)')
    for width, rule in ((10, 'H0'), (10, 'G3'), (1, 'H0')):
        nets = []
        for off in range(0, 44, 2):
            nets.append(stats(run(rule, width, lo=DAYS[off]))['net'])
        nets.sort()
        print(f"${width} wide {rule}: 22 start days 2000-01-03 … +43 trading days → net min ${nets[0]:,.0f}  "
              f"median ${nets[len(nets)//2]:,.0f}  max ${nets[-1]:,.0f}  negative in {sum(n < 0 for n in nets)}/22")
