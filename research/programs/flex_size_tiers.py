#!/usr/bin/env python3
"""flex_size_tiers.py — research/preregistered/2026-11-03_flex_size_tiers.md (account() copied from payout_levers_flex.py)
payout_levers_flex.py — research/preregistered/2026-11-03_payout_levers_flex.md. Read-only.
Lucid Flex 50K × multi book M (eval pair/cascade/weak at 3 MNQ, funded gap retest 0.75R at 2): accounts in parallel, withdrawal size,
funded size ladder, eval size. Same trade files, volatility sizing, Flex rules and edge shrinkage as head_to_head.py."""
import csv, statistics as st, bisect, datetime as dt
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
take = {int(r['date']) for r in csv.DictReader(open(f'{FULL}/gap_or_retest__full__meta_live.trades.csv')) if r['take'] == '1'}
def wft(path, one_r=False):
    T = {}
    for r in csv.DictReader(open(path)):
        d = int(r['date']); sp = float(r['stop_pts']); k = 307.0 / float(r['atr']); ent = int(float(r['entry_epoch']))
        net = float(r['net_pts']); mae = min(0.0, float(r['mae'])); mfe = max(0.0, float(r['mfe']))
        if one_r: net = sp - 1.0 if mfe >= sp else net; mae = max(mae, -sp)
        if d not in T or ent < T[d][0]: T[d] = [ent, net * k, mae * k, mfe * k]
    return T
pair = {**wft(f'{FULL}/pdm_mom__full.wf_trades.csv', True), **wft(f'{FULL}/pdm_gap__full.wf_trades.csv', True)}
ORIG = {'pair': pair, 'cascade': wft(f'{RR}/so_cascade__full.wf_trades.csv'), 'weak': wft(f'{RR}/weak_day_long__full.wf_trades.csv'),
        'gor075': wft(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')}
LEG = {}
YM = {k: {y: st.mean(v[1] for d, v in L.items() if d // 10000 == y) for y in {d // 10000 for d in L}} for k, L in ORIG.items()}
def shrink(keep):
    for k, L in ORIG.items(): LEG[k] = {d: [v[0], v[1] - (1 - keep) * YM[k][d // 10000], v[2], v[3]] for d, v in L.items()}
shrink(1.0)
SES = sorted(set().union(*[set(L) for L in ORIG.values()]))
F = dict(start=50000, dd=2000, target=3000, econs=0.5, emin=2, dll=1200, lock_at=2100, wday=150, cap=2000, pmin=500, split=0.9,
         fee=90.30, budget=361.2)
def pick(legs, d):
    c = [(v[0], v, q) for k, q in legs if (v := LEG[k].get(d))]
    if not c: return None
    c.sort(key=lambda x: x[0]); return c[0][1], c[0][2]

def account(i0, eq=3, fq=2, frac=0.5, ladder=None, H=252):
    """One account slot from session i0 for H sessions. Returns cash events [(session offset, +paid / −fee)]."""
    i = i0; end = min(i0 + H, len(SES)); spent = 0.0; ev = []
    E = [('pair', eq), ('cascade', eq), ('weak', eq)]
    while i < end and spent + F['fee'] <= F['budget'] + 1e-6:
        spent += F['fee']; ev.append((i - i0, -F['fee'])); bal = peak = F['start']; best = 0.0; days = 0; ok = False
        while i < end:
            x = pick(E, SES[i]); i += 1
            if not x: continue
            (_, net, mae, mfe), q = x; p = net * 2 * q; dip = mae * 2 * q
            if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
            if bal + dip <= peak - F['dd']: break
            bal += p; peak = max(peak, bal); best = max(best, p); days += 1; prof = bal - F['start']
            if prof >= F['target'] and days >= F['emin'] and best <= F['econs'] * prof: ok = True; break
        if not ok: continue
        bal = peak = F['start']; locked = False; wins = 0; cyc0 = bal; npay = 0
        while i < end:
            q = fq
            if ladder == 'buffer' and bal - F['start'] >= 1000: q = fq + 1
            if ladder == 'paid' and npay >= 1: q = fq + 1
            x = pick([('gor075', q)], SES[i]); i += 1
            if not x: continue
            (_, net, mae, mfe), q = x; p = net * 2 * q; dip = mae * 2 * q
            if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
            floor = F['start'] + 100 if locked else peak - F['dd']
            if bal + dip <= floor: break
            bal += p; peak = max(peak, bal); locked = locked or bal - F['start'] > F['lock_at']
            wins += p >= F['wday']
            if wins >= 5 and bal - cyc0 > 0:
                amt = min(F['cap'], frac * (bal - F['start']))
                if amt >= F['pmin']:
                    bal -= amt; ev.append((i - i0, amt * F['split'])); npay += 1; wins = 0; cyc0 = bal; locked = True
    return ev

def single_stats(starts, **kw):
    R = [account(i, **kw) for i in starts]
    paid = [sum(a for _, a in e if a > 0) for e in R]; fees = [-sum(a for _, a in e if a < 0) for e in R]
    first = [min([t for t, a in e if a > 0], default=None) for e in R]
    n = len(R)
    return dict(le3=100 * sum(f is not None and f <= 63 for f in first) / n, never=100 * sum(p == 0 for p in paid) / n,
                ev=st.mean(p - f for p, f in zip(paid, fees)), paid=st.mean(paid), pays=st.mean(sum(1 for _, a in e if a > 0) for e in R))

def portfolio(starts, N, gap, H=252, **kw):
    """N account slots, slot k starts gap*k sessions after the portfolio start; 12 months from the portfolio start."""
    out = []
    for i0 in starts:
        if i0 + H > len(SES): continue
        ev = []
        for k in range(N): ev += [(t + gap * k, a) for t, a in account(i0 + gap * k, H=H - gap * k, **kw)]
        ev.sort(); cum = 0.0; worst = 0.0
        for t, a in ev: cum += a; worst = min(worst, cum)
        months = len({t // 21 for t, a in ev if a > 0})
        first = min([t for t, a in ev if a > 0], default=None)
        out.append(dict(net=cum, paid=sum(a for _, a in ev if a > 0), fees=-sum(a for _, a in ev if a < 0), worst=worst, months=months,
                        le3=first is not None and first <= 63))
    n = len(out)
    return dict(n=n, net=st.mean(o['net'] for o in out), med=st.median(o['net'] for o in out), paid=st.mean(o['paid'] for o in out),
                fees=st.mean(o['fees'] for o in out), worst=st.mean(o['worst'] for o in out),
                worst10=sorted(o['worst'] for o in out)[n // 10], months=st.mean(o['months'] for o in out),
                le3=100 * sum(o['le3'] for o in out) / n, lose=100 * sum(o['net'] < 0 for o in out) / n)

PER = (('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20251031))
def starts_of(lo, hi): return [i for i in range(0, len(SES), 5) if lo <= SES[i] <= hi]
TIERS = {'50K': (dict(start=50000, dd=2000, target=3000, dll=1200, lock_at=2100, wday=150, cap=2000, fee=90.30), [(3, 2)]),
         '100K': (dict(start=100000, dd=3000, target=6000, dll=2400, lock_at=3100, wday=200, cap=2500, fee=180.0), [(5, 3), (5, 4), (6, 3), (6, 4)]),
         '150K': (dict(start=150000, dd=4500, target=9000, dll=3600, lock_at=4600, wday=250, cap=3000, fee=270.0), [(8, 5), (8, 6), (9, 5), (9, 6)])}
BASE = dict(F)
print('per account slot, 12 months: ≤3mo % / never % / EV $ / EV per $ fee / fees $')
for keep in (1.0, 0.5):
    shrink(keep); print(f'\n==== edge kept {int(keep*100)} %')
    for tn, (rules, sizes) in TIERS.items():
        F.clear(); F.update(BASE); F.update(rules); F['budget'] = 4 * F['fee']
        for eq, fq in sizes:
            row = []
            for g, lo, hi in PER:
                R = [account(i, eq=eq, fq=fq) for i in starts_of(lo, hi)]
                paid = [sum(a for _, a in e if a > 0) for e in R]; fees = [-sum(a for _, a in e if a < 0) for e in R]
                first = [min([t for t, a in e if a > 0], default=None) for e in R]; n = len(R)
                ev = st.mean(p - f for p, f in zip(paid, fees)); mf = st.mean(fees)
                row.append(f"{g}: {100*sum(x is not None and x <= 63 for x in first)/n:3.0f} / {100*sum(p == 0 for p in paid)/n:3.0f} / {ev:+6.0f} / {ev/mf:+5.2f} / {mf:4.0f}")
            print(f'  {tn:5} eval {eq} funded {fq}: ' + ' | '.join(row), flush=True)
