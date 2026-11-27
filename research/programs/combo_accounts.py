#!/usr/bin/env python3
"""combo_accounts.py — research/preregistered/2026-11-05_combo_accounts.md. Read-only."""
import os, io, csv, runpy, contextlib, datetime as dt, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = '/home/theone/Desktop/rithmic_engine'
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(HERE, 'flag_round3.py'))
YR = G['G']['YR']
T, D, ATR, keep, trade, path, cpts = (G[k] for k in ('T', 'D', 'ATR', 'keep', 'trade', 'path', 'cpts'))
FIRST = G['FIRST']
out = []
def P(s=''): print(s); out.append(s)
BM = {}
for f in ('pdm_gap', 'pdm_mom', 'so_cascade', 'weak_day_long'):
    for r in csv.DictReader(open(f'{ROOT}/data/readiness/all/reports/{f}__full.wf_trades.csv')):
        d = pd.Timestamp(r['date']).value // 10 ** 9 // 86400; en = int(float(r['entry_epoch'])); ex = int(float(r['exit_epoch']))
        atr = float(r['atr']); stop = float(r['stop_pts']); unit = stop if stop > 0 else 0.25 * atr
        g = float(r['gross_pts']); stopped = stop > 0 and g <= -0.95 * stop
        R = (g - (1.36 + (0.5 if stopped else 0)) * atr / 400) / unit; mae = abs(float(r['mae'])) / unit
        x = dict(d=d, i=(en % 86400) // 60 - 570, x=(ex % 86400) // 60 - 570, r=R, mae=mae, src=f)
        if d not in BM or x['i'] < BM[d]['i']: BM[d] = x
FL = {}
for t in T:
    if keep(t, True, True): x = trade(t, 0.10, 1.0); FL.setdefault(t['d'], []).append(x)
COMBO = {}
for d in set(BM) | set(FL):
    b = BM.get(d); L = [b] if b else []
    for x in FL.get(d, []):
        if b and b['i'] <= x['i'] <= b['x']: continue
        L.append(x)
    COMBO[d] = sorted(L, key=lambda z: z['i'])
BOOKS = {'FLAGS (P3)': FL, 'BOOK M': {d: [x] for d, x in BM.items()}, 'COMBO': COMBO}
ALLS = sorted(d for d in D if d in ATR); date = {d: dt.date(1970, 1, 1) + dt.timedelta(days=int(d)) for d in ALLS}
S0 = [k for k, d in enumerate(ALLS) if YR[d] >= 2019]
P('BOOK stats 2019-26 (net R at today\'s cost)')
for n, B in BOOKS.items():
    r = np.array([x['r'] for d, L in B.items() if d in YR and YR[d] >= 2019 for x in L]); yrs = 7.8
    days = sum(1 for d, L in B.items() if d in YR and YR[d] >= 2019 and L)
    c = Lm = 0
    for v in r: c = c + 1 if v <= 0 else 0; Lm = max(Lm, c)
    P(f'  {n:12} trades {len(r):5d} ({len(r) / yrs:4.0f}/yr on {days / yrs:4.0f} days/yr)  {r.mean():+.3f} R/trade  win {(r > 0).mean() * 100:3.0f}%  {r.sum() / yrs:5.1f} R/yr  longest losing streak {Lm}')
PLN = {
    'Tradeify': dict(start=50000.0, dd=2000.0, lock=100.0, target=3000.0, cons=0.40, min_days=3, fee=85.0, kind='flex', win_day=150.0, win_days=5, share=0.5, cap=2500.0, minp=250.0, split=1.0),
    'Lucid': dict(start=50000.0, dd=2000.0, lock=100.0, target=3000.0, cons=0.0, min_days=1, fee=50.0, kind='buffer', buf=2100.0, minp=500.0, fcons=0.40, cap1=2000.0, cap=2500.0, split=0.9),
}
def new(Pn): return dict(state='eval', bal=Pn['start'], peak=Pn['start'], best=0.0, days=0, wins=0, cyc0=Pn['start'], cbest=0.0, npay=0)
def floor(a, Pn): return min(a['peak'] - Pn['dd'], Pn['start'] + Pn['lock'])
def risk_of(a, Pn, mode): return 165.0 if mode == 'fixed' else min(400.0, max(60.0, (a['bal'] - floor(a, Pn)) / 12))
def book_day(a, Pn, L, mode):
    pnl = dip = 0.0
    for x in L:
        rk = risk_of(a, Pn, mode); dip = min(dip, pnl - x['mae'] * rk); pnl += x['r'] * rk
    return pnl, min(dip, pnl)
def sprint_day(a, Pn, d):
    t = FIRST.get(d)
    if t is None: return 0.0, 0.0
    fl = floor(a, Pn); rk = min(1800.0, a['bal'] - fl - 100)
    if rk < 200: return -1e9, -1e9
    s = max(t['s'], 0.10 * t['atr']); need = Pn['target'] - (a['bal'] - Pn['start']); k = need / rk + cpts(d, s, False) / s
    p, st, m, x = path(d, t['i'], t['dr'], t['e'], s, k * s); R = (p - cpts(d, s, st)) / s
    return R * rk, min(-m / s * rk, R * rk)
def step(a, Pn, d, B, mode, pays, k, sprint=False):
    if a['state'] == 'eval':
        pnl, dip = sprint_day(a, Pn, d) if sprint else book_day(a, Pn, B.get(d, []), mode)
        if a['bal'] + dip <= floor(a, Pn): a['state'] = 'fail'; return
        a['bal'] += pnl; a['peak'] = max(a['peak'], a['bal']); a['best'] = max(a['best'], pnl); a['days'] += pnl != 0
        prof = a['bal'] - Pn['start']
        if prof >= Pn['target'] and (Pn['cons'] == 0 or a['best'] <= Pn['cons'] * prof) and a['days'] >= Pn['min_days']:
            a.update(state='funded', bal=Pn['start'], peak=Pn['start'], cyc0=Pn['start'], cbest=0.0, wins=0, npay=0)
        return
    if a['state'] != 'funded': return
    pnl, dip = book_day(a, Pn, B.get(d, []), mode)
    if a['bal'] + dip <= floor(a, Pn): a['state'] = 'blown'; return
    a['bal'] += pnl; a['peak'] = max(a['peak'], a['bal']); a['cbest'] = max(a['cbest'], pnl)
    if Pn['kind'] == 'flex':
        a['wins'] += pnl >= Pn['win_day']; prof = a['bal'] - Pn['start']
        if a['wins'] >= Pn['win_days'] and prof * Pn['share'] >= Pn['minp']:
            amt = min(Pn['cap'], prof * Pn['share']); pays.append((k, amt * Pn['split'])); a['bal'] -= amt; a['wins'] = 0; a['npay'] += 1
    else:
        wd = a['bal'] - (Pn['start'] + Pn['buf']); cyc = a['bal'] - a['cyc0']
        if wd >= Pn['minp'] and a['cbest'] <= Pn['fcons'] * max(cyc, 1e-9):
            amt = min(Pn['cap1'] if a['npay'] == 0 else Pn['cap'], wd); pays.append((k, amt * Pn['split'])); a['bal'] -= amt
            a['npay'] += 1; a['cyc0'] = a['bal']; a['cbest'] = 0.0
P('\n(1) SINGLE ACCOUNT clocks — started every 2nd session 2019 → 2026-10, horizon 252 sessions')
P(f'  {"plan · book · sizing · path":46} | paid ≤3mo ≤6mo never | blown/fail | median sessions to 1st pay')
for pn, Pn in PLN.items():
    for bn, B in BOOKS.items():
        for mode in ('room/12', 'fixed'):
            for ph in ('funded', 'full'):
                R = []
                for s0 in S0[:-30:2]:
                    a = new(Pn)
                    if ph == 'funded': a.update(state='funded')
                    pays = []; st = None
                    for k in range(s0, min(s0 + 252, len(ALLS))):
                        step(a, Pn, ALLS[k], B, mode, pays, k)
                        if pays: st = k - s0; break
                        if a['state'] in ('fail', 'blown'): break
                    R.append((st, a['state']))
                N = len(R); f = lambda m: sum(1 for s, _ in R if s is not None and s < m) / N * 100
                bl = sum(1 for s, stt in R if s is None and stt in ('fail', 'blown')) / N * 100
                ps = [s for s, _ in R if s is not None]
                P(f'  {pn + " · " + bn + " · " + mode + " · " + ph:46} | {f(63):6.0f}% {f(126):3.0f}% {100 - f(10 ** 9):4.0f}% | {bl:8.0f}%  | {np.median(ps) if ps else float("nan"):5.0f}')
P('\n(2) PIPELINES — a new evaluation every Monday while < 5 open, all accounts on the same book, 126 sessions, starts every 20 sessions')
P(f'  {"plan · book · eval":40} | bought passed blown | 1st pay ≤3mo ≤6mo | paid after 6 mo (median / p75) | NET median (p25 / p75) | losing')
for pn, Pn in PLN.items():
    for bn, B in BOOKS.items():
        for sprint in ((False, True) if pn == 'Lucid' else (False,)):
            res = []
            for s0 in S0[::20]:
                if s0 + 126 >= len(ALLS): break
                accts = []; pays = []; fees = 0.0; bought = passed = blown = 0
                for k in range(s0, s0 + 126):
                    d = ALLS[k]
                    if date[d].weekday() == 0 and sum(a['state'] in ('eval', 'funded') for a in accts) < 5:
                        accts.append(new(Pn)); fees += Pn['fee']; bought += 1
                    for a in accts:
                        was = a['state']; step(a, Pn, d, B, 'room/12', pays, k, sprint=sprint)
                        passed += was == 'eval' and a['state'] == 'funded'; blown += was == 'funded' and a['state'] == 'blown'
                first = min((kk - s0 for kk, _ in pays), default=None)
                res.append(dict(b=bought, p=passed, bl=blown, f=first, p6=sum(x for _, x in pays), fee=fees))
            R = pd.DataFrame(res); net = R.p6 - R.fee
            lab = f'{pn} · {bn} · {"sprint" if sprint else "book"}'
            P(f'  {lab:40} | {R.b.median():6.0f} {R.p.median():6.0f} {R.bl.median():5.0f} | {np.mean([x is not None and x < 63 for x in R.f]) * 100:9.0f}% {R.f.notna().mean() * 100:4.0f}% | ${R.p6.median():7,.0f} / ${R.p6.quantile(.75):7,.0f}       | ${net.median():7,.0f} (${net.quantile(.25):,.0f} / ${net.quantile(.75):,.0f}) | {(net < 0).mean() * 100:4.0f}%')
open(f'{HERE}/out/combo_accounts.txt', 'w').write('\n'.join(out) + '\n')
