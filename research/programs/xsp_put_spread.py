#!/usr/bin/env python3
"""xsp_put_spread.py — research/preregistered/2026-11-03_xsp_put_spread.md. Read-only, files only.

XSP put credit spread on a $200 account, priced from VIX (no real option prices), checked once a day at the close.
Output: research/programs/out/xsp_put_spread.txt (run: python3 research/programs/xsp_put_spread.py > that file).
"""
import csv, math, datetime as dt, itertools
ROOT = '/home/theone/Desktop/rithmic_engine'

SPX = []  # (date, close)
for r in csv.DictReader(open(f'{ROOT}/data/regime/SPX_yahoo.csv')):
    SPX.append((dt.date.fromisoformat(r['date']), float(r['close'])))
VIX = {dt.datetime.strptime(r['DATE'], '%m/%d/%Y').date(): float(r['CLOSE'])
       for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv'))}
TB = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/DTB3_fred.csv')):
    try: TB[dt.date.fromisoformat(r['observation_date'])] = float(r['DTB3']) / 100
    except ValueError: pass
DAYS = [d for d, _ in SPX if d in VIX]
PX = dict(SPX)
rate, last = {}, 0.0
for d in DAYS:
    last = TB.get(d, last); rate[d] = last
Q = 0.015  # dividend yield
MULT = 100

def ncdf(x): return 0.5 * math.erfc(-x / math.sqrt(2))

def put(S, K, T, r, iv):
    """Black-Scholes put (price, delta) on the index S, strike K, years T."""
    if T <= 0: return max(K - S, 0.0), (-1.0 if K > S else 0.0)
    F = S * math.exp((r - Q) * T); sd = iv * math.sqrt(T)
    d1 = (math.log(F / K) + 0.5 * sd * sd) / sd; d2 = d1 - sd
    disc = math.exp(-r * T)
    return disc * (K * ncdf(-d2) - F * ncdf(-d1)), -math.exp(-Q * T) * ncdf(-d1)

def iv_at(S, K, T, r, vix, atm_k, skew):
    atm = atm_k * vix / 100
    if T <= 0: return atm
    F = S * math.exp((r - Q) * T)
    sds = math.log(F / K) / (atm * math.sqrt(T))  # >0 for OTM puts
    return max(0.05, atm + skew / 100 * max(sds, 0.0))

def spread_value(S, Ks, Kl, T, r, vix, m):
    """Value of short-Ks / long-Kl put spread in SPX points (what it costs to buy back)."""
    ps, _ = put(S, Ks, T, r, iv_at(S, Ks, T, r, vix, m['atm'], m['skew']))
    pl, _ = put(S, Kl, T, r, iv_at(S, Kl, T, r, vix, m['atm'], m['skew']))
    return max(0.0, min(ps - pl, Ks - Kl))

def run(delta=0.15, dte=35, tp=0.5, stop=2.0, vixmin=13.0, atm=0.90, skew=2.5, costx=1.0, lo=None, hi=None, width=1, slipx=1.0):
    m = {'atm': atm, 'skew': skew}
    comm = 0.65 * costx      # $ per contract per leg per side
    slip = 0.03 * costx * slipx      # $ per share per leg per side (XSP dollars)
    trades = []; pos = None
    idx = [i for i, d in enumerate(DAYS) if (lo is None or d >= lo) and (hi is None or d <= hi)]
    for i in idx:
        d = DAYS[i]; S = PX[d]; v = VIX[d]; r = rate[d]
        if pos:
            T = (pos['exp'] - d).days / 365
            if d >= pos['exp']:
                val = max(0.0, min(pos['Ks'] - S, pos['Ks'] - pos['Kl'])) / 10  # XSP $/share, cash settled
                pnl = (pos['credit'] - val) * MULT - 2 * comm
                trades.append((pos['d'], d, pnl, 'expiry', pos)); pos = None
            else:
                val = spread_value(S, pos['Ks'], pos['Kl'], T, r, v, m) / 10
                reason = None
                if tp is not None and val <= (1 - tp) * pos['credit']: reason = 'take'
                elif stop is not None and val - pos['credit'] >= stop * pos['credit']: reason = 'stop'
                if reason:
                    paid = min(val + 2 * slip, float(width))
                    pnl = (pos['credit'] - paid) * MULT - 4 * comm
                    trades.append((pos['d'], d, pnl, reason, pos)); pos = None
            if pos: continue
        if v < vixmin: continue
        target = d + dt.timedelta(days=dte)
        exp = next((x for x in DAYS[i:] if x >= target), None)
        if exp is None: break
        T = (exp - d).days / 365
        best = None
        K = math.floor(S / 10) * 10
        while K > S * 0.5:
            _, de = put(S, K, T, r, iv_at(S, K, T, r, v, atm, skew))
            if best is None or abs(abs(de) - delta) < abs(abs(best[1]) - delta): best = (K, de)
            if abs(de) < delta - 0.05: break
            K -= 10
        Ks = best[0]; Kl = Ks - 10 * width
        credit = spread_value(S, Ks, Kl, T, r, v, m) / 10 - 2 * slip
        if credit < 0.05: continue  # a buyer will not pay less; skip
        pos = {'d': d, 'exp': exp, 'Ks': Ks, 'Kl': Kl, 'credit': credit, 'S': S, 'vix': v}
    return trades

def stats(trades):
    if not trades: return None
    pnl = [t[2] for t in trades]; eq = 0; peak = 0; mdd = 0; months = {}; years = {}
    for t in trades:
        eq += t[2]; peak = max(peak, eq); mdd = max(mdd, peak - eq)
        months[(t[1].year, t[1].month)] = months.get((t[1].year, t[1].month), 0) + t[2]
        years[t[1].year] = years.get(t[1].year, 0) + t[2]
    span = (trades[-1][1] - trades[0][0]).days / 365.25
    return {'n': len(pnl), 'net': sum(pnl), 'win': sum(p > 0 for p in pnl) / len(pnl), 'avg': sum(pnl) / len(pnl),
            'worst': min(pnl), 'mdd': mdd, 'peryr': sum(pnl) / span, 'credit': sum(t[4]['credit'] for t in trades) / len(trades) * MULT,
            'mpos': sum(v > 0 for v in months.values()) / len(months), 'years': years,
            'stops': sum(t[3] == 'stop' for t in trades), 'maxloss': sum(t[2] <= -80 for t in trades)}

def line(name, s):
    if not s: return f'{name:<34} no trades'
    return (f"{name:<34} n={s['n']:>4} net=${s['net']:>7.0f} /yr=${s['peryr']:>5.0f} win={s['win']:.0%} avg=${s['avg']:>5.1f} "
            f"credit=${s['credit']:>4.0f} worst=${s['worst']:>4.0f} maxDD=${s['mdd']:>4.0f} months+={s['mpos']:.0%} "
            f"stops={s['stops']} ≥$80 losses={s['maxloss']}")

ERAS = [('2000-09', dt.date(2000, 1, 1), dt.date(2009, 12, 31)), ('2010-18', dt.date(2010, 1, 1), dt.date(2018, 12, 31)),
        ('2019-26', dt.date(2019, 1, 1), dt.date(2026, 12, 31))]

if __name__ == '__main__':
    print(f'SPX {DAYS[0]} → {DAYS[-1]}, {len(DAYS)} days with VIX. 1 contract, $1-wide XSP put spread, max risk ≈ $100.\n')
    print('== BASE RULE (pre-registered: delta 0.15, 35 DTE, take 50 %, stop 2× credit, VIX ≥ 13)')
    base = run(); sb = stats(base); print(line('2000-2026', sb))
    era_ok = True
    for nm, lo, hi in ERAS:
        s = stats(run(lo=lo, hi=hi)); print(line(nm, s)); era_ok &= bool(s and s['net'] > 0)
    pess = stats(run(atm=0.80, skew=1.5, costx=1.5)); print(line('pessimistic (0.80×VIX, 1.5 skew, cost×1.5)', pess))
    print('\nBase by year:', '  '.join(f"{y}:{v:+.0f}" for y, v in sorted(sb['years'].items())))
    worst = sorted(base, key=lambda t: t[2])[:8]
    print('\nWorst 8 trades:')
    for t in worst:
        p = t[4]; print(f"  {t[0]} → {t[1]} {t[3]:<6} SPX {p['S']:.0f} short {p['Ks']/10:.0f}/{p['Kl']/10:.0f} VIX {p['vix']:.1f} "
                         f"credit ${p['credit']*MULT:.0f} pnl ${t[2]:.0f}")
    checks = [('net > 0 2000-2026', sb['net'] > 0), ('net > 0 every era', era_ok),
              ('max drawdown ≤ $150', sb['mdd'] <= 150), ('pessimistic net > 0', pess['net'] > 0)]
    print('\nPASS RULE:', '  '.join(f"{n}: {'PASS' if ok else 'FAIL'}" for n, ok in checks))
    print('VERDICT:', 'PASS' if all(ok for _, ok in checks) else 'FAIL')

    print('\n== SENSITIVITY GRID (2000-2026; reported, never used to pick)')
    for de, dte, tp, st, vm in itertools.product((0.10, 0.15, 0.20), (30, 45), (0.5, None), (2.0, None), (0.0, 13.0)):
        nm = f"d{de:.2f} {dte}d tp{'50' if tp else '--'} st{'2x' if st else '--'} vix≥{vm:.0f}"
        print(line(nm, stats(run(de, dte, tp, st, vm))))

    print('\n== DIAGNOSIS (not the verdict): is it the $200 size / costs, or no edge at all?')
    for nm, kw in (('$1 wide, ZERO costs', dict(costx=0)),
                   ('$1 wide, combo fill (slip 1c/leg)', dict(slipx=1/3)),
                   ('$5 wide ($500 risk), normal costs', dict(width=5)),
                   ('$5 wide, combo fill (slip 1c/leg)', dict(width=5, slipx=1/3)),
                   ('$10 wide ($1,000 risk), combo fill', dict(width=10, slipx=1/3)),
                   ('$10 wide, combo, hold to expiry, no stop', dict(width=10, slipx=1/3, tp=None, stop=None))):
        print(line(nm, stats(run(**kw))))
        for en, lo, hi in ERAS:
            print('   ', line(en, stats(run(lo=lo, hi=hi, **kw))))
