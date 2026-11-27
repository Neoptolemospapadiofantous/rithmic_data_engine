#!/usr/bin/env python3
"""strict_plan.py — research/preregistered/2026-11-03_strict_plan.md. Read-only."""
import io, contextlib, csv, collections
src = open('/home/theone/Desktop/rithmic_engine/research/programs/plan_tests_20261103.py').read().split("L50 = PRODUCTS['LFlex50']")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
L50 = PRODUCTS['LFlex50']; A = f'{ROOT}/data/readiness/all/reports'
def wft(path, one_r=False, take=None, last_hm=None):
    T = {}
    for r in csv.DictReader(open(path)):
        d = int(r['date']); sp = float(r['stop_pts']); mfe = max(0.0, float(r['mfe'])); net = float(r['net_pts']); mae = min(0.0, float(r['mae']))
        if take is not None and d not in take: continue
        ent = int(float(r['entry_epoch']))
        if last_hm is not None and (ent % 86400) // 60 > last_hm: continue
        if one_r: net = sp - 1.0 if mfe >= sp else net; mae = max(mae, -sp)
        if d not in T or ent < T[d][0]: T[d] = (ent, net, mae, mfe)
    return T
STRICT = {'gor_eff': wft(f'{A}/gap_or_retest_eff__full.wf_trades.csv'), 'cascade': wft(f'{A}/cascade_orb5_beyond__full.wf_trades.csv'),
          '10am': wft(f'{A}/m1_10am_wide__full.wf_trades.csv')}
CUR = {'weak': wft(f'{ROOT}/data/readiness/reports/weak_day_long__full.wf_trades.csv'),
       'gor': wft(f'{ROOT}/data/readiness/reports/gap_or_retest__full.wf_trades.csv', take=take, last_hm=11 * 60 + 35),
       'pair': {**wft(f'{R}/pdm_mom__full.wf_trades.csv', True), **wft(f'{R}/pdm_gap__full.wf_trades.csv', True)},
       'eu': {d: v for d, v in wft(f'{R}/eu_close_cont__full.wf_trades.csv').items() if vix_chg1(d) < 0.03},
       'flag': wft(f'{R}/fr_vwd__full.wf_trades.csv')}
for nm, L in list(STRICT.items()) + list(CUR.items()):
    v = [x[1] for d, x in L.items() if 20190101 <= d <= 20241231]; w = [x[1] for d, x in L.items() if d >= 20250101]
    print(f'  leg {nm:8} days {len(L):5}  2019-24 {sum(v)/max(1,len(v)):+6.2f} pts/trade (n {len(v)})  2025-26 {sum(w)/max(1,len(w)):+6.2f} (n {len(w)})')
def make(book, by_time):
    def dt_(d, drop_roll=False):
        c = [(x[0], nm, x) for nm, L in book.items() if (x := L.get(d))]
        if not c: return None
        if by_time: c.sort()
        e, nm, x = c[0]
        return nm, x[1], x[2], x[3], (2 if nm == 'pair' else 1)
    return dt_
g = globals()
for lab, book, bt in (('current plan, priority order', {k: CUR[k] for k in ORDER}, False), ('current plan, earliest entry', CUR, True),
                      ('STRICT plan (gor_eff + cascade + 10am), earliest entry', STRICT, True),
                      ('strict + current gap retest instead of gor_eff', {'gor': CUR['gor'], 'cascade': STRICT['cascade'], '10am': STRICT['10am']}, True)):
    g['day_trade'] = make(book, bt)
    report(lab[:44], P=L50, qe=4, qf=1)
