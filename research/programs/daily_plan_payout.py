#!/usr/bin/env python3
"""daily_plan_payout.py — 2026-11-01 (founder: "show me how long it will take for us to get a payout on the daily plan").
Time from evaluation start to the FIRST payout for the plan in config/tradeify_pd25k_config.json: the 10:00 path × direction pair at
1R (gap side OR momentum side, one entry a day, same direction), flat 2 MNQ, plus the 1-MNQ presence trade (10-pt stop / target) on
every other session, on Tradeify Select Daily 25K rules (as in daily25_sim.py: eval target $1,500, EOD trail $1,000 — breached intraday
on the trades' MAE —, DLL $500 soft, 40 % best-day consistency, ≥ 3 trading days; funded: same trail, payout any day the balance is
≥ start + $1,100, amount 2 × cycle profit capped $600, min $250). Starts every 5th session; each start followed 12 months.
usage: daily_plan_payout.py MOM.wf_trades.csv GAP.wf_trades.csv [PRES.csv]   (PRES: date,pts,mae,mfe,… per day, 1 MNQ)
Also: the same account re-bought after a failure (chain of ≤ 4), and the gap retest 25K alternative when TS_TRADES is set
(a meta .trades.csv with take flags; env GOR_WF = its wf_trades.csv)."""
import csv, os, sys, collections, statistics as st, numpy as np, datetime as dt
ROOT = '/home/theone/Desktop/rithmic_engine'
a = np.loadtxt(f'{ROOT}/data/edge_lab/cache/NQ.csv', delimiter=',', usecols=(0,)); t = a.astype(np.int64); day = t // 86400; mod = (t % 86400) // 60
ymd = lambda d: int((dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).strftime('%Y%m%d'))
cnt = collections.Counter(int(d) for d, m in zip(day, mod) if 570 <= m < 960)
SES = sorted(ymd(d) for d, n in cnt.items() if n >= 350 and ymd(d) >= 20110101)
P = dict(start=25000, target=1500, dd=1000, dll=500, cons=0.40, min_days=3, buffer=1100, pay_mult=2, cap=600, min_pay=250)
PV = 2.0   # $ per point per MNQ

def load_1r(path):
    """2R walk-forward trades → the 1R version: a trade whose MFE reached the stop distance took +1R (net of the 1-pt cost); else its own result."""
    T = {}
    for r in csv.DictReader(open(path)):
        d = int(r['date']); sp = float(r['stop_pts']); mfe = float(r['mfe']); net = float(r['net_pts']); mae = min(0.0, float(r['mae']))
        pts = sp - 1.0 if mfe >= sp else net
        T[d] = (int(r['dir']), pts, max(mae, -sp), sp)
    return T
MOM, GAP = load_1r(sys.argv[1]), load_1r(sys.argv[2])
PAIR = dict(GAP)                       # pd_source both: one entry when either side qualifies (same direction on shared days)
for d, x in MOM.items(): PAIR.setdefault(d, x)
PRES = {}
if len(sys.argv) > 3:
    for row in csv.reader(open(sys.argv[3])):
        try: PRES[int(row[0])] = (float(row[1]), min(0.0, float(row[2])))
        except Exception: pass
def day_pnl(d, qty, pres):
    """($ P&L, $ worst intraday dip) of session d."""
    if d in PAIR:
        _, pts, mae, _ = PAIR[d]; return pts * PV * qty, mae * PV * qty
    if pres and d in PRES: return PRES[d][0] * PV, PRES[d][1] * PV
    return 0.0, 0.0

def account(i0, qty, pres, horizon):
    """One account from session index i0: ('fail'|'blown'|'paid'|'open', sessions to the end state, sessions to the first payout)."""
    bal = peak = P['start']; best = 0.0; days = 0; i = i0
    while i < len(SES) and i - i0 < horizon:
        pnl, dip = day_pnl(SES[i], qty, pres)
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('fail', i - i0, None)
        bal += pnl; best = max(best, pnl); peak = max(peak, bal); days += pnl != 0; i += 1
        if bal - P['start'] >= P['target'] and best <= P['cons'] * (bal - P['start']) and days >= P['min_days']: break
    else: return ('open', i - i0, None)
    if bal - P['start'] < P['target']: return ('open', i - i0, None)
    bal = peak = P['start']; cyc = 0.0; j = i
    while j < len(SES) and j - i0 < horizon:
        pnl, dip = day_pnl(SES[j], qty, pres)
        if dip <= -P['dll']: pnl = -P['dll']   # 2026-11-03 DLL fix: the executor flattens at −DLL (was max(p, −DLL), which kept recoveries)
        if bal + dip <= peak - P['dd']: return ('blown', j - i0, None)
        bal += pnl; cyc += pnl; peak = max(peak, bal); j += 1
        if bal >= P['start'] + P['buffer'] and cyc > 0:
            amt = min(P['cap'], P['pay_mult'] * cyc, bal - (P['start'] + P['buffer']))
            if amt >= P['min_pay']: return ('paid', j - i0, j - i0)
    return ('open', j - i0, None)

def chain(i0, qty, pres, horizon, max_accts):
    """Re-buy after a failed eval or a blown funded account, up to max_accts, within the horizon."""
    used = 0; off = 0
    while used < max_accts and off < horizon:
        r = account(i0 + off, qty, pres, horizon - off); used += 1
        if r[0] == 'paid': return ('paid', off + r[1], used)
        if r[0] == 'open': return ('open', horizon, used)
        off += max(1, r[1])
    return ('none', horizon, used)

def report(title, qty, pres, max_accts=1):
    H = 252
    print(f'\n{title}')
    print(f"{'starts':10} {'n':>5} {'1 mo':>5} {'2 mo':>5} {'3 mo':>5} {'4 mo':>5} {'6 mo':>5} {'9 mo':>5} {'12 mo':>5} | {'eval fail':>9} {'blown':>6} {'open':>5} | {'median (paid)':>13} {'accts':>5}")
    for label, lo, hi in (('2011-26', 20110101, 20991231), ('2019-26', 20190101, 20991231), ('2025-26', 20250101, 20991231)):
        starts = [k for k in range(20, len(SES) - 1, 5) if lo <= SES[k] <= hi and (pres is False or SES[k] >= min(PRES) if PRES else True)]
        if pres and PRES: starts = [k for k in starts if SES[k] >= min(PRES)]
        R = [chain(k, qty, pres, H, max_accts) if max_accts > 1 else account(k, qty, pres, H) for k in starts]
        n = len(R)
        if n == 0: continue
        paid = [r[1] for r in R if r[0] == 'paid']
        within = lambda D: 100.0 * sum(1 for p in paid if p <= D) / n
        fail = 100.0 * sum(1 for r in R if r[0] == 'fail') / n; blown = 100.0 * sum(1 for r in R if r[0] in ('blown', 'none')) / n; open_ = 100.0 * sum(1 for r in R if r[0] == 'open') / n
        accts = st.mean(r[2] for r in R) if max_accts > 1 else 1
        print(f"{label:10} {n:5} {within(21):5.0f} {within(42):5.0f} {within(63):5.0f} {within(84):5.0f} {within(126):5.0f} {within(189):5.0f} {within(252):5.0f} | {fail:9.0f} {blown:6.0f} {open_:5.0f} | {st.median(paid) if paid else float('nan'):10.0f} ses {accts:5.1f}")

print(f'sessions {SES[0]} → {SES[-1]} ({len(SES)}); pair trades {len(PAIR)} (mom {len(MOM)}, gap {len(GAP)}), presence days {len(PRES)}; 21 sessions ≈ 1 month; % of starts paid within …')
report('A. THE PLAN: 10:00 pair 1R, 2 MNQ flat, WITHOUT the presence trade — one account', 2, False)
if PRES: report('B. THE PLAN as configured: + the 1-MNQ presence trade every other session (2020+ only, where the presence file exists)', 2, True)
report('C. The plan, re-buying the account after a failure (chain of up to 4 accounts, 12 months)', 2, False, 4)
report('D. The pair at 1 MNQ (half size) — one account', 1, False)
if os.environ.get('GOR_WF') and os.environ.get('TS_TRADES'):
    take = {int(r['date']) for r in csv.DictReader(open(os.environ['TS_TRADES'])) if r['take'] == '1'}
    G = {}
    for r in csv.DictReader(open(os.environ['GOR_WF'])):
        d = int(r['date']); e = int(float(r['entry_epoch'])); hm = (e % 86400) // 60
        if d in take and hm <= 11 * 60 + 35: G[d] = (int(r['dir']), float(r['net_pts']), min(0.0, float(r['mae'])), float(r['stop_pts']))
    PAIR.clear(); PAIR.update(G)
    report(f'E. ALTERNATIVE: gap retest 2R, retests by 11:30 + take/skip model, 1 MNQ ({len(G)} trades) — one account', 1, False)
    report('F. The same, chain of up to 4 accounts', 1, False, 4)
