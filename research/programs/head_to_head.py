#!/usr/bin/env python3
"""head_to_head.py — research/preregistered/2026-11-03_head_to_head.md. Read-only."""
import csv, statistics as st, bisect, datetime as dt
ROOT = '/home/theone/Desktop/rithmic_engine'; A = f'{ROOT}/data/readiness/all/reports'; RR = f'{ROOT}/data/readiness/reports'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
VIX = {}
for r in csv.DictReader(open(f'{ROOT}/data/regime/VIX_History.csv')):
    try: VIX[int(dt.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y%m%d'))] = float(r['CLOSE'])
    except Exception: pass
vd = sorted(VIX)
def vchg(d):
    i = bisect.bisect_left(vd, d) - 1
    return VIX[vd[i]] / VIX[vd[i - 1]] - 1 if i >= 1 else 0.0
take = {int(r['date']) for r in csv.DictReader(open(f'{FULL}/gap_or_retest__full__meta_live.trades.csv')) if r['take'] == '1'}
def wft(path, one_r=False, keep=None, last_hm=None):
    T = {}
    for r in csv.DictReader(open(path)):
        d = int(r['date']); sp = float(r['stop_pts']); k = 307.0 / float(r['atr']); ent = int(float(r['entry_epoch']))
        if keep is not None and not keep(d): continue
        if last_hm is not None and (ent % 86400) // 60 > last_hm: continue
        net = float(r['net_pts']); mae = min(0.0, float(r['mae'])); mfe = max(0.0, float(r['mfe']))
        if one_r: net = sp - 1.0 if mfe >= sp else net; mae = max(mae, -sp)
        if d not in T or ent < T[d][0]: T[d] = [ent, net * k, mae * k, mfe * k]
    return T
pair = {**wft(f'{FULL}/pdm_mom__full.wf_trades.csv', True), **wft(f'{FULL}/pdm_gap__full.wf_trades.csv', True)}
LEG = {'weak': wft(f'{RR}/weak_day_long__full.wf_trades.csv'), 'gor': wft(f'{RR}/gap_or_retest__full.wf_trades.csv', keep=lambda d: d in take, last_hm=695),
       'pair': pair, 'eu': wft(f'{FULL}/eu_close_cont__full.wf_trades.csv', keep=lambda d: vchg(d) < 0.03), 'flag': wft(f'{FULL}/fr_vwd__full.wf_trades.csv'),
       'cascade': wft(f'{RR}/so_cascade__full.wf_trades.csv'), 'gor075': wft(f'{A}/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')}
ORIG = {k: {d: list(v) for d, v in L.items()} for k, L in LEG.items()}
YM = {k: {y: st.mean(v[1] for d, v in L.items() if d // 10000 == y) for y in {d // 10000 for d in L}} for k, L in ORIG.items()}
def shrink(keep):
    for k, L in ORIG.items(): LEG[k] = {d: [v[0], v[1] - (1 - keep) * YM[k][d // 10000], v[2], v[3]] for d, v in L.items()}
SES = sorted(set().union(*[set(L) for L in LEG.values()]))
BOOKS = {'L': dict(eval=[('weak', 4), ('gor', 4), ('pair', 8), ('eu', 4), ('flag', 4)], fund=[('weak', 1), ('gor', 1), ('pair', 2), ('eu', 1), ('flag', 1)], by_time=False),
         'M': dict(eval=[('pair', 4), ('cascade', 4), ('weak', 4)], fund=[('gor075', 2)], by_time=True)}
FIRMS = {'Lucid Flex 50K': dict(start=50000, dd=2000, target=3000, econs=0.5, emin=2, dll=1200, lock_at=2100, wday=150, mbal=0, cons=0, cap=2000, pmin=500, split=0.9, fee=90.30, budget=361.2, lock_on_pay=True),
         'Tradeify Growth 25K': dict(start=25000, dd=1000, target=1500, econs=0, emin=1, dll=600, lock_at=1100, wday=100, mbal=1500, cons=0.35, cap=1000, pmin=250, split=1.0, fee=59.0, budget=300.0, lock_on_pay=False)}
def pick(spec, d):
    c = [(v[0], i, v, q) for i, (k, q) in enumerate(spec) if (v := LEG[k].get(d))]
    if not c: return None
    c.sort(key=(lambda x: x[0]) if BOOKS_CUR['by_time'] else (lambda x: x[1]))
    _, _, v, q = c[0]; return v, q
def window(i0, F, H=252):
    i = i0; end = min(i0 + H, len(SES)); spent = paid = 0.0; first = None
    while i < end and spent + F['fee'] <= F['budget'] + 1e-6:
        spent += F['fee']; bal = peak = F['start']; best = 0.0; days = 0; ok = False
        while i < end:
            x = pick(BOOKS_CUR['eval'], SES[i]); i += 1
            if not x: continue
            (_, net, mae, mfe), q = x; p = net * 2 * q; dip = mae * 2 * q
            if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
            if bal + dip <= peak - F['dd']: break
            bal += p; peak = max(peak, bal); best = max(best, p); days += 1; prof = bal - F['start']
            if prof >= F['target'] and days >= F['emin'] and (not F['econs'] or best <= F['econs'] * prof): ok = True; break
        if not ok: continue
        bal = peak = F['start']; locked = False; wins = 0; cb = 0.0; c0 = bal
        while i < end:
            x = pick(BOOKS_CUR['fund'], SES[i]); i += 1
            if not x: continue
            (_, net, mae, mfe), q = x; p = net * 2 * q; dip = mae * 2 * q
            if dip <= -F['dll']: p = -F['dll']; dip = -F['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
            floor = F['start'] + 100 if locked else peak - F['dd']
            if bal + dip <= floor: break
            bal += p; peak = max(peak, bal); locked = locked or bal - F['start'] > F['lock_at']
            wins += p >= F['wday']; cb = max(cb, p); cyc = bal - c0
            if wins >= 5 and cyc > 0 and bal - F['start'] >= F['mbal'] and (not F['cons'] or cb <= F['cons'] * cyc):
                amt = min(F['cap'], 0.5 * (bal - F['start']))
                if amt >= F['pmin']:
                    bal -= amt; paid += amt * F['split']; first = first if first is not None else i - i0; wins = 0; cb = 0.0; c0 = bal
                    locked = locked or F['lock_on_pay']
    return first, paid, spent
print('volatility-sized trades; % of starts (every 5th session); never = no payout in 12 months; EV = paid − fees per start')
for keep in (1.0, 0.5, 0.34):
    shrink(keep); print(f'\n== edge kept {int(keep*100)} %')
    for fn, F in FIRMS.items():
        for bn, B in BOOKS.items():
            BOOKS_CUR = B; out = []
            for g, lo, hi in (('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20251031)):
                R = [window(i, F) for i in range(0, len(SES), 5) if lo <= SES[i] <= hi]; n = len(R); f = [r[0] for r in R]
                out.append(f'{g}: ≤3mo {100*sum(x is not None and x <= 63 for x in f)/n:3.0f} ≤6mo {100*sum(x is not None and x <= 126 for x in f)/n:3.0f} never {100*sum(r[1]==0 for r in R)/n:3.0f} EV {st.mean(r[1]-r[2] for r in R):+5.0f}')
            print(f'  {fn:20} book {bn}: ' + ' | '.join(out), flush=True)
