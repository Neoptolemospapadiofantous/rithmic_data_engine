#!/usr/bin/env python3
"""plan_tests_20261103.py — research/preregistered/2026-11-03_four_plan_tests.md. Read-only."""
import csv, collections, statistics as st, numpy as np, datetime as dt, math, bisect
ROOT = '/home/theone/Desktop/rithmic_engine'
FULL = '/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/e2af19c1-fedd-5ee0-bbbb-4c7b1badefd1/scratchpad/full/reports'
# ---- legs, as book_payout_25k.py, with MFE kept
src = open(f'{ROOT}/research/programs/book_payout_25k.py').read().split("def wf(")[0].replace("R = sys.argv[1]", f"R = '{FULL}'")
exec(src)
def wf(path, one_r=False, take=None, last_hm=None):
    T = collections.defaultdict(list)
    for r in csv.DictReader(open(path)):
        d = int(r['date']); sp = float(r['stop_pts']); mfe = float(r['mfe']); net = float(r['net_pts']); mae = min(0.0, float(r['mae']))
        if take is not None and d not in take: continue
        if last_hm is not None and ((int(float(r['entry_epoch'])) % 86400) // 60) > last_hm: continue
        if one_r: net = sp - 1.0 if mfe >= sp else net; mae = max(mae, -sp)
        T[d].append((net, mae, max(0.0, mfe)))
    return T
take = {int(r['date']) for r in csv.DictReader(open(f'{R}/gap_or_retest__full__meta_live.trades.csv')) if r['take'] == '1'}
mom, gap = wf(f'{R}/pdm_mom__full.wf_trades.csv', True), wf(f'{R}/pdm_gap__full.wf_trades.csv', True)
pair = collections.defaultdict(list)
for d in set(mom) | set(gap): pair[d] = gap[d] if d in gap else mom[d]
gor = wf(f'{ROOT}/data/readiness/reports/gap_or_retest__full.wf_trades.csv', take=take, last_hm=11 * 60 + 35)
eu = wf(f'{R}/eu_close_cont__full.wf_trades.csv'); eu = collections.defaultdict(list, {d: v for d, v in eu.items() if vix_chg1(d) < 0.03})
flag = wf(f'{R}/fr_vwd__full.wf_trades.csv'); weak = wf(f'{ROOT}/data/readiness/reports/weak_day_long__full.wf_trades.csv')
LEGS = {'weak': weak, 'gor': gor, 'pair': pair, 'eu': eu, 'flag': flag}; ORDER = ['weak', 'gor', 'pair', 'eu', 'flag']
GAPLEGS = {'gor', 'pair'}

# ---- roll days: Monday + Tuesday after the third Friday of Mar/Jun/Sep/Dec
ROLL = set()
for y in range(2010, 2027):
    for m in (3, 6, 9, 12):
        d1 = dt.date(y, m, 1); fri = d1 + dt.timedelta(days=(4 - d1.weekday()) % 7 + 14)
        for k in (3, 4): ROLL.add(int((fri + dt.timedelta(days=k)).strftime('%Y%m%d')))

def day_trade(d, drop_roll=False):
    """first leg to fire that day -> (leg, net pts, mae pts, mfe pts, unit mult)"""
    for nm in ORDER:
        if drop_roll and nm in GAPLEGS and d in ROLL: continue
        v = LEGS[nm].get(d)
        if v: net, mae, mfe = v[0]; return nm, net, mae, mfe, (2 if nm == 'pair' else 1)
    return None

PRODUCTS = {
 'LFlex50': dict(start=50000, target=3000, dd=2000, cons=0.5, min_days=2, dll=1200, lock=2100, win_day=150, wins=5, share=0.5, cap=2000, min_pay=500, split=0.9, fee=90.30),
 'LFlex25': dict(start=25000, target=1250, dd=1000, cons=0.5, min_days=2, dll=600, lock=1100, win_day=100, wins=5, share=0.5, cap=1000, min_pay=500, split=0.9, fee=60.0),
}
COSTP = 1.5
def pnl_of(tr, q, P, fund_stop=None, eval_cap=None, funded=False):
    nm, net, mae, mfe, mult = tr; qq = q * mult
    p = net * PV * qq; dip = mae * PV * qq
    if funded and fund_stop is not None:
        T = fund_stop + COSTP * PV * qq
        if mfe * PV * qq >= T and p > 0: p = fund_stop        # closed once the day qualifies (winners only — conservative)
    if not funded and eval_cap is not None and p > eval_cap: p = eval_cap    # needs MFE >= cap, true for any winner above it
    if P['dll'] and dip <= -P['dll']: p = -P['dll']; dip = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
    return p, dip

def window(i0, P, qe, qf, H=252, att=4, fund_stop=None, eval_cap=None, drop_roll=False):
    i = i0; end = min(i0 + H, len(SES)); first = None; paid = 0.0; spent = 0.0; a = 0
    while i < end and a < att:
        a += 1; spent += P['fee']
        bal = peak = P['start']; best = 0.0; days = 0; ok = False
        while i < end:
            tr = day_trade(SES[i], drop_roll); i += 1
            if not tr: continue
            p, dip = pnl_of(tr, qe, P, eval_cap=eval_cap)
            if bal + dip <= peak - P['dd']: break
            bal += p; best = max(best, p); peak = max(peak, bal); days += 1
            prof = bal - P['start']
            if prof >= P['target'] and best <= P['cons'] * prof and days >= P['min_days']: ok = True; break
        if not ok: continue
        bal = peak = P['start']; locked = False; wins = 0; c0 = bal
        while i < end:
            tr = day_trade(SES[i], drop_roll); i += 1
            if not tr: continue
            p, dip = pnl_of(tr, qf, P, fund_stop=fund_stop, funded=True)
            floor = P['start'] + 100 if locked else peak - P['dd']
            if bal + dip <= floor: break
            bal += p; peak = max(peak, bal)
            if bal - P['start'] > P['lock']: locked = True
            wins += p >= P['win_day']
            if wins >= P['wins'] and bal - c0 > 0:
                amt = min(P['cap'], P['share'] * (bal - P['start']))
                if amt >= P['min_pay']:
                    bal -= amt; paid += amt * P['split']; first = first if first is not None else i - i0
                    wins = 0; c0 = bal; locked = True
    return first, paid, spent

def report(label, **kw):
    out = []
    for g, lo, hi in (('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20251031)):
        R_ = [window(i, **kw) for i in range(20, len(SES), 5) if lo <= SES[i] <= hi]; n = len(R_)
        f = [r[0] for r in R_]
        out.append((g, 100 * sum(x is not None and x <= 42 for x in f) / n, 100 * sum(x is not None and x <= 63 for x in f) / n,
                    100 * sum(x is not None and x <= 126 for x in f) / n, 100 * sum(r[1] == 0 for r in R_) / n, st.mean(r[1] - r[2] for r in R_)))
    print(f'{label:44} ' + ' | '.join(f'{g}: ≤2mo {a:3.0f} ≤3mo {b:3.0f} ≤6mo {c:3.0f} nothing {d:3.0f} EV {e:+5.0f}' for g, a, b, c, d, e in out), flush=True)
    return out

L50 = PRODUCTS['LFlex50']
print('== BASELINE: the plan on Lucid Flex 50K (eval 4/leg, funded 1/leg, 4 attempts); % of starts paid within N months; "nothing" = no payout in 12 mo')
base = report('plan, LFlex50 4/1', P=L50, qe=4, qf=1)
print('\n== T1 funded day stop (P2) / eval day cap (P1)')
for fs in (150, 300): report(f'funded: close at +${fs} once the day qualifies', P=L50, qe=4, qf=1, fund_stop=fs)
for fs in (150, 300): report(f'funded 2/leg + close at +${fs}', P=L50, qe=4, qf=2, fund_stop=fs)
report('funded 2/leg, no stop (reference)', P=L50, qe=4, qf=2)
for ec in (1500, 1200): report(f'eval day cap +${ec}', P=L50, qe=4, qf=1, eval_cap=ec)

print('\n== T2 cascade_noon / mom_scan_3_pb: wf expectancy (R) under three cost views (wf = dates ≤ 2024; holdout 2025+)')
for idea, path in (('cascade_noon', f'{ROOT}/data/readiness/reports/cascade_noon__full.wf_trades.csv'),
                   ('mom_scan_3_pb', f'{ROOT}/data/readiness/all/reports/mom_scan_3_pb__full.wf_trades.csv'),
                   ('hw_gap_or_retest_rr075_s1', f'{ROOT}/data/readiness/all/reports/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')):
    rows = list(csv.DictReader(open(path)))
    for view, cf in (('as written (1.0 pt)', lambda r: float(r['gross_pts']) - float(r['net_pts'])), ('1.5 pt flat (live)', lambda r: 1.5),
                     ('ATR units 1.5×ATR/307', lambda r: 1.5 * float(r['atr']) / 307.0)):
        for grp, ok in (('wf ≤2024', lambda d: d <= 20241231), ('holdout', lambda d: d >= 20250101)):
            Rr = np.array([(float(r['gross_pts']) - cf(r)) / float(r['stop_pts']) for r in rows if ok(int(r['date']))])
            if len(Rr) < 3: continue
            e = [((float(r['gross_pts']) - cf(r)) / float(r['stop_pts'])) for r in rows if int(r['date']) <= 20181231]
            g = Rr[Rr > 0].sum() / -Rr[Rr < 0].sum()
            print(f'  {idea:27} {view:22} {grp:9} n {len(Rr):5}  exp {Rr.mean():+.4f} R  t {Rr.mean() / (Rr.std(ddof=1) / math.sqrt(len(Rr))):+.2f}  PF {g:.3f}'
                  + (f'  (2010-18 {np.mean(e):+.4f})' if grp == 'wf ≤2024' else ''))

print('\n== T3 contract-roll days (Mon+Tue after quarterly expiry Friday)')
for nm in ('gor', 'pair'):
    on = [v[0][0] for d, v in LEGS[nm].items() if d in ROLL and v]; off = [v[0][0] for d, v in LEGS[nm].items() if d not in ROLL and v]
    print(f'  {nm:5} roll-day trades {len(on):4} mean {st.mean(on) if on else float("nan"):+6.2f} pts | other days {len(off):5} mean {st.mean(off):+6.2f} pts')
rows = list(csv.DictReader(open(f'{ROOT}/data/readiness/all/reports/hw_gap_or_retest_rr075_s1__full.wf_trades.csv')))
for lab, keep in (('all wf days', lambda d: True), ('roll days dropped', lambda d: d not in ROLL)):
    Rr = np.array([float(r['net_pts']) / float(r['stop_pts']) for r in rows if int(r['date']) <= 20241231 and keep(int(r['date']))])
    print(f'  funded gap retest rr075 {lab:18}: n {len(Rr)}  exp {Rr.mean():+.4f} R (R2 bar 0.08)  t {Rr.mean() / (Rr.std(ddof=1) / math.sqrt(len(Rr))):+.2f}')
report('plan, gap legs skip roll days', P=L50, qe=4, qf=1, drop_roll=True)

print('\n== T4 the plan on Lucid Flex 25K (rules partly ASSUMED, see pre-registration)')
for qe in (1, 2, 3, 4): report(f'LFlex25 eval {qe}/leg, funded 1', P=PRODUCTS['LFlex25'], qe=qe, qf=1)
report('LFlex25 eval 2, funded 1, close at +$100', P=PRODUCTS['LFlex25'], qe=2, qf=1, fund_stop=100)
