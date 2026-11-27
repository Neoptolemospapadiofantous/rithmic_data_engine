#!/usr/bin/env python3
"""plan_addons.py — research/preregistered/2026-11-03_plan_addons.md. Read-only."""
import io, contextlib, csv, collections, statistics as st, numpy as np, datetime as dt
src = open('/home/theone/Desktop/rithmic_engine/research/programs/plan_tests_20261103.py').read().split("L50 = PRODUCTS['LFlex50']")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
L50 = PRODUCTS['LFlex50']
# overnight long in raw points per trading day (YYYYMMDD of the session it belongs to)
a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0, 1, 2, 3))
t = a[:, 0].astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
NIGHT = {}
ent = np.nonzero((mod >= 1080) & (mod <= 1084))[0]; seen = set()
for i in ent:
    c = int(day[i])
    if c in seen: continue
    seen.add(c); j = int(np.searchsorted(t, (c + 1) * 86400 + 450 * 60))
    if j >= len(t) or day[j] != c + 1 or mod[j] > 454: continue
    y = int((dt.date(1970, 1, 1) + dt.timedelta(days=c + 1)).strftime('%Y%m%d'))
    NIGHT[y] = (a[j, 1] - a[i, 1] - 1.5, min(0.0, a[i:j, 3].min() - a[i, 1]))
ES = {nm: {} for nm in ('es_cascade', 'es_gap_or_retest')}
for nm in ES:
    for r in csv.DictReader(open(f'{ROOT}/data/readiness/reports/{nm}__full.wf_trades.csv')):
        d = int(r['date'])
        if d not in ES[nm]: ES[nm][d] = (float(r['net_pts']), min(0.0, float(r['mae'])), max(0.0, float(r['mfe'])))
base_dt = day_trade
def window2(i0, P, qe, qf, H=252, att=4, night=False, es_eval=False, es_fund=False):
    i = i0; end = min(i0 + H, len(SES)); first = None; paid = 0.0; spent = 0.0; k = 0
    def trade(d, funded):
        tr = base_dt(d)
        if tr is None and ((es_eval and not funded) or (es_fund and funded)):
            for nm in ES:
                if d in ES[nm]: n_, m_, f_ = ES[nm][d]; return (nm, n_, m_, f_, 2.5)
        return tr
    while i < end and k < att:
        k += 1; spent += P['fee']
        bal = peak = P['start']; best = 0.0; days = 0; ok = False
        while i < end:
            tr = trade(SES[i], False); i += 1
            if not tr: continue
            p, dip = pnl_of(tr, qe, P)
            if bal + dip <= peak - P['dd']: break
            bal += p; best = max(best, p); peak = max(peak, bal); days += 1
            prof = bal - P['start']
            if prof >= P['target'] and best <= P['cons'] * prof and days >= P['min_days']: ok = True; break
        if not ok: continue
        bal = peak = P['start']; locked = False; wins = 0; c0 = bal
        while i < end:
            d = SES[i]; tr = trade(d, True); i += 1
            p, dip = (pnl_of(tr, qf, P, funded=True) if tr else (0.0, 0.0))
            if night and d in NIGHT:
                g, m = NIGHT[d]; dip = min(dip, 0.0) + m * PV; p += g * PV
            if not tr and not (night and d in NIGHT): continue
            floor = P['start'] + 100 if locked else peak - P['dd']
            if bal + dip <= floor: break
            bal += p; peak = max(peak, bal)
            if bal - P['start'] > P['lock']: locked = True
            wins += p >= P['win_day']
            if wins >= P['wins'] and bal - c0 > 0:
                amt = min(P['cap'], P['share'] * (bal - P['start']))
                if amt >= P['min_pay']:
                    bal -= amt; paid += amt * P['split']; first = first if first is not None else i - i0; wins = 0; c0 = bal; locked = True
    return first, paid, spent
g = globals(); g['window'] = window2
report('plan (reference, window2)', P=L50, qe=4, qf=1)
report('15: + overnight long 1 MNQ in funded', P=L50, qe=4, qf=1, night=True)
report('16: ES legs fill empty days, eval+funded', P=L50, qe=4, qf=1, es_eval=True, es_fund=True)
report('16b: ES legs fill empty days, eval only', P=L50, qe=4, qf=1, es_eval=True)
