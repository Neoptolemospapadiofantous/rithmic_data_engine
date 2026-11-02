# 2026-10-30 ny_e2e.py — end-to-end walk-forward validation of the NY trend book (founder: daily cap, best times, all positive-EV
# setups, prop-firm drawdown, trailing, entry confirmation). Reads ny_e2e.cpp's candidate trades (NQ + ES). Research only. Fixed before the run:
#  A  SELECTION, walk-forward by calendar year Y = 2015 … 2026 using ONLY years < Y: for every entry × slot keep the one (trend gate,
#     exit) with the best mean net per trade (n ≥ 40); trade it in Y if mean > 0 and t ≥ 1.5 ("if all have positive EV we do all").
#     Variant ES: also require the same cell's ES mean > 0 over years < Y.
#  B  DAILY RULES on the selected trades (1 unit each, NQ points at today's ATR, 1.5 pts cost): profit flatten +P (P none/50/100/150/250)
#     × loss flatten −L (none/100/150) × max open positions (1 / 3). Flatten fills exactly at the cap level when the bar touches it,
#     loss checked before profit inside a bar. After a flatten, no new trades that day.
#     The rule traded in year Y is the one with the best mean/stdev of DAILY P&L over years < Y (min 3 years) → "WF rule".
#  C  FILTERS judged on the out-of-sample trades: delta since 09:30, 5-min delta, book imbalance (2023-03+ only), developing POC side,
#     yesterday's value area (all years), VIX ≥ 20, news day. Agree vs against, by period. Description only — nothing is switched on here.
#  D  PROP: Lucid Pro 50K — eval target +$3,000, EOD trailing $2,000, daily loss $1,200 (flatten); funded: same trail, the floor locks
#     at $50,100 once the balance reaches $52,100, first payout when balance ≥ $52,600 and the best day ≤ 40 % of the profit since
#     funding. k MNQ per trade ($2 × k per point). Starts every 5th trading day of the out-of-sample period, eval up to 120 days,
#     funded up to 250 days.
import csv, os, sys, math, collections, statistics as st
from datetime import datetime, timezone, timedelta
SESS = os.environ.get('SESS', 'ny')   # 2026-10-30: same pipeline on asia (18:00-03:00 ET) / london (03:00-09:30 ET); bars window below
W0, W1 = {'ny': (570, 960), 'london': (180, 570)}.get(SESS, (0, 1439))
S = sys.argv[1]; ROOT = '/home/theone/Desktop/rithmic_engine'
# SYM=ES (2026-10-30, founder: "run ES in the NY session too"): ES is the traded market (its own walk-forward, ES bars, ES points at
# today's ES ATR, 0.5 pt cost) and NQ the confirmation market. Default NQ, unchanged.
SYM = os.environ.get('SYM', 'NQ'); SPEC = {'NQ': (307.0, 1.5), 'ES': (55.0, 0.5), 'BTCUSDT': (1314.0, 0.0)}
COSTPCT = float(os.environ.get('COSTPCT', '0'))   # 2026-10-30: cost as a fraction of the entry price per round trip (crypto); 0 = fixed points
SPEC['NQ'] = (307.0, float(os.environ.get('COSTNQ', '1.5')))   # 2026-10-30: cost stress test (NQ pts per round trip)
ANOW, COST = SPEC[SYM]; OTHER = 'ES' if SYM == 'NQ' else 'NQ'
if SYM == 'BTCUSDT': OTHER = 'BTCUSDT'   # no confirmation market for crypto (the same file is loaded twice)
LIMCOST = float(os.environ.get('LIMCOST', '1.0'))   # 2026-10-30: round-trip cost of a limit-entry trade (NQ pts) — limit in, market out

# SPLITLEGS (2026-10-30 fix): the day cap / stop used to value an open split trade as if BOTH contracts were still on at the bar's
# extreme, so a runner at +150 pts was credited +150 per contract after the first contract had already left at 1R — every split-exit
# book result with a cap was overstated (~+9.4 vs a true ~+3.0 pts/session). Now the first leg is locked at its target once hit and
# the runner leg is floored at break-even. tg = the first target in raw points (0 = not a split exit, whole position valued as before).
def split_target(p, k):
    x = p['exit']; stp = float(p.get('stp') or 0)
    if x.startswith('P10'): return 10.0 / k
    if x.startswith('P15'): return 15.0 / k
    if x.startswith('P1R') or (x.startswith('K') and len(x) > 3): return stp
    return 0.0
def load(f, anow=None, cost=None):
    anow = anow or ANOW; cost = COST if cost is None else cost
    R = []
    with open(f) as fh:
        for p in csv.DictReader(fh):
            a = float(p['atr']); k = anow / a
            R.append(dict(cell=(p['entry'], p['gate'], p['slot'], p['exit']), d=int(p['date']), y=int(p['date']) // 10000, te=int(p['te']),
                          tx=int(p['tx']), dir=int(p['dir']), E=float(p['E']), xp=float(p['xp']), k=k, g=float(p['pts']) * k, net=float(p['pts']) * k - (COSTPCT * float(p['E']) * k if COSTPCT else (LIMCOST if p.get('lim') == '1' else cost)), lim=p.get('lim') == '1', c=(COSTPCT * float(p['E']) * k if COSTPCT else (LIMCOST if p.get('lim') == '1' else cost)),
                          dlt=int(p['dlt']), d5=int(p['d5']), bk=int(p['bk']), poc=int(p['poc']), va=int(p['va']), vix=float(p['vix']), news=int(p['news']), rv=float(p.get('rv') or 0), stp=float(p.get('stp') or 0), gp=int(p.get('gp') or 0), orr=int(p.get('or') or 0), on=int(p.get('on') or 0), gz=float(p.get('gz') or 0), tm=(int(p['te']) % 86400) // 60, tg=split_target(p, k)))
    return R
NQ = load(S + f'/e2e_{SYM.lower()}.csv'); ES = load(S + f'/e2e_{OTHER.lower()}.csv', *SPEC[OTHER])   # NQ = the traded market, ES = the confirmation market (names kept)
TOB = {}   # 2026-10-30: top-of-book imbalance per minute (bid size share, export of book_1m.avg_imbalance), field tb = agrees +1 / against −1 / none 0
if os.environ.get('TOBFILE'):
    for ln in open(os.environ['TOBFILE']):
        a, b = ln.split(','); TOB[int(a)] = float(b)
for r in NQ + ES:
    v = TOB.get(r['te']) if r in NQ else None; r['tb'] = 0 if v is None or v == 0.5 else (1 if (v - 0.5) * r['dir'] > 0 else -1)
FILTER = os.environ.get('FILTER')   # python expression on a trade row r: keep the trade when true (2026-10-30, entry confirmation as a veto)
if FILTER: NQ = [r for r in NQ if eval(FILTER)]; ES = [r for r in ES if eval(FILTER)]
WG1 = float(os.environ.get('WG1', '1'))   # 2026-10-30: size multiplier for trades whose trend gate is G1 (10:00 path + gap + slope); 1 = off
WEXPR = os.environ.get('WEXPR')   # 2026-10-30: python expression on r giving the size multiplier (overrides WG1), e.g. "1.5 if r['gp']==1 else 1"
for r in NQ: r['w'] = float(eval(WEXPR)) if WEXPR else (WG1 if r['cell'][1] == 'G1' else 1.0)
by_cell_year = collections.defaultdict(lambda: collections.defaultdict(list)); es_cy = collections.defaultdict(lambda: collections.defaultdict(list))
for r in NQ: by_cell_year[r['cell']][r['y']].append(r['net'])
for r in ES: es_cy[r['cell']][r['y']].append(r['net'])   # the confirmation market in its own points net of its own cost (2026-10-30: was the NQ cost)
YEARS = list(range(2015, 2027))

# SELALL=1 (2026-10-30, founder: "more winning trades a day"): keep the best exit for every entry × trend gate × slot (not only the
# best gate per entry × slot) — every positive-EV signal family trades. TMIN = the t-stat bar (default 1.5). The book never takes the
# same signal twice (same entry minute and side).
REENTRY = os.environ.get('REENTRY') == '1'   # 2026-10-30: after a +cap hit before 10:30 ET allow ONE more trade, path+gap (G1) cells only, no cap on it
MAXLOSS = int(os.environ.get('MAXLOSS', '0'))   # 2026-10-30: no new trades after this many losing trades in a day (0 = off)
SELALL = os.environ.get('SELALL') == '1'; TMIN = float(os.environ.get('TMIN', '1.5'))
def select(Y, need_es):
    groups = collections.defaultdict(list)
    for cell, yd in by_cell_year.items():
        v = [x for y, xs in yd.items() if y < Y for x in xs]
        if len(v) < 40: continue
        m = st.mean(v); sd = st.pstdev(v) or 1; t = m / (sd / math.sqrt(len(v)))
        groups[(cell[0], cell[1], cell[2]) if SELALL else (cell[0], cell[2])].append((m, t, cell))
    out = set()
    for g, lst in groups.items():
        m, t, cell = max(lst)
        if m > 0 and t >= TMIN:
            if need_es:
                e = [x for y, xs in es_cy[cell].items() if y < Y for x in xs]
                if not e or st.mean(e) <= 0: continue
            out.add(cell)
    return out

sel = {v: {Y: select(Y, v == 'ES') for Y in YEARS} for v in ('NQ', 'ES')}
print('SELECTED CELLS per year (entry, gate, slot, exit):')
for Y in YEARS: print(f'  {Y}: NQ {len(sel["NQ"][Y]):2d} {sorted(sel["NQ"][Y])}')
for Y in YEARS: print(f'  {Y}: +ES {len(sel["ES"][Y]):2d}')

# bars for NY days
days = sorted(set(r['d'] for r in NQ)); dset = set(days); bars = collections.defaultdict(list)
with open(ROOT + f'/data/edge_lab/cache/{SYM}.csv') as f:
    for line in f:
        p = line.split(','); t = int(p[0]); dt = datetime.fromtimestamp(t, timezone.utc); m = dt.hour * 60 + dt.minute
        if not (W0 <= m <= W1): continue
        dd = dt + timedelta(days=1) if (SESS == 'asia' and dt.hour >= 18) else dt     # Asia bars after 18:00 belong to the next trading day
        d = dd.year * 10000 + dd.month * 100 + dd.day
        if d in dset: bars[d].append((t, float(p[2]), float(p[3])))

def book(trades, P, L, maxpos, rec=None):
    P0 = P
    """daily P&L in points (1 unit per trade) and per-day list of trade nets; trades = selected rows."""
    byd = collections.defaultdict(list)
    for r in trades: byd[r['d']].append(r)
    res = {}
    for d, ts in byd.items():
        P = P0
        ts.sort(key=lambda r: r['te']); real = 0.0; opn = []; done = False; k = 0; taken = []; nloss = 0; reent = 0
        for (bt, h, l) in bars.get(d, []):
            while k < len(ts) and ts[k]['te'] < bt:
                r = ts[k]; k += 1
                if done and reent == 1 and not opn and r['cell'][1] == 'G1': reent = 2; done = False; P = 0   # the one extra trade
                if done or len(opn) >= maxpos: continue
                if any(q['te'] == r['te'] and q['dir'] == r['dir'] for q in opn): continue
                r['_a'] = False; opn.append(r); real -= r['c'] * r.get('w', 1.0); taken.append(r)
            still = []
            for r in opn:
                if r['tx'] == bt:
                    real += r['g'] * r.get('w', 1.0); nloss += (r['g'] - r['c']) < 0
                    if MAXLOSS and nloss >= MAXLOSS: done = True
                    if rec is not None: rec.append((r, r['tx'], (r['g'] - r['c']) * r.get('w', 1.0), 'exit'))
                else: still.append(r)
            opn = still
            if opn and not done:
                worst = 0.0; best = 0.0
                for r in opn:   # open value per contract; split trades value each leg (2026-10-30 fix, see SPLITLEGS below)
                    fav = r['dir'] * ((h if r['dir'] > 0 else l) - r['E']); adv = r['dir'] * ((l if r['dir'] > 0 else h) - r['E'])
                    if r.get('tg', 0) > 0:
                        if r.get('_a'): wv = (r['tg'] + max(adv, 0.0)) / 2; bv = (r['tg'] + fav) / 2
                        else:
                            wv = adv
                            if fav >= r['tg']: r['_a'] = True; bv = (r['tg'] + fav) / 2
                            else: bv = fav
                    else: wv = adv; bv = fav
                    worst += wv * r['k'] * r.get('w', 1.0); best += bv * r['k'] * r.get('w', 1.0)
                if L and real + worst <= -L:
                    if rec is not None and len(opn) == 1: rec.append((opn[0], bt, -L - (real + COST), f'day stop -{L}'))
                    real = -L; opn = []; done = True
                elif P and real + best >= P:
                    if rec is not None and len(opn) == 1: rec.append((opn[0], bt, P - (real + COST), f'day cap +{P}'))
                    real = P; opn = []; done = True
                    if REENTRY and reent == 0 and (bt % 86400) // 60 < 630: reent = 1
            if not done and ((P and real >= P) or (L and real <= -L)): done = True
        for r in opn:
            real += r['g'] * r.get('w', 1.0)
            if rec is not None: rec.append((r, r['tx'], (r['g'] - r['c']) * r.get('w', 1.0), 'exit'))
        if taken: res[d] = real
    return res

if os.environ.get('DUMP'):   # DUMP=P,L,maxpos[,file]: write the out-of-sample trades the NQ selection takes under that daily rule, then stop
    a = os.environ['DUMP'].split(','); rec = []; book(oos_trades('NQ') if 'oos_trades' in dir() else [r for r in NQ if r['y'] in sel['NQ'] and r['cell'] in sel['NQ'][r['y']]], int(a[0]), int(a[1]), int(a[2]), rec)
    with open(a[3], 'w') as f:
        f.write('date,entry_et,exit_et,entry,gate,slot,exit_rule,side,entry_px,pts_net,how,rv,dlt,d5,bk,stop_pts\n')
        for r, tx, pn, how in sorted(rec, key=lambda z: z[0]['te']):
            fm = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime('%H:%M')
            f.write(f"{r['d']},{fm(r['te'] + 60)},{fm(tx)},{r['cell'][0]},{r['cell'][1]},{r['cell'][2]},{r['cell'][3]},{'BUY' if r['dir'] > 0 else 'SELL'},{r['E']:.2f},{pn:.1f},{how},{r['rv']:.2f},{r['dlt']},{r['d5']},{r['bk']},{r['stp']:.2f}\n")
    sys.exit(0)
RULES = [(P, L, mp) for P in (0, 50, 100, 150, 250) for L in (0, 100, 150) for mp in (1, 3)]
def oos_trades(v):
    return [r for r in NQ if r['y'] in sel[v] and r['cell'] in sel[v][r['y']]]
def ins_trades(v, Y):   # what the year-Y selection would have traded in earlier years (to choose the daily rule)
    return [r for r in NQ if r['y'] < Y and r['cell'] in sel[v][Y]]

def period(d):
    y = d // 10000; return '2015-18' if y <= 2018 else '2019-22' if y <= 2022 else '2023-24' if y <= 2024 else '2025-26'
def summarize(res):
    v = list(res.values()); P = collections.defaultdict(list)
    for d, x in res.items(): P[period(d)].append(x)
    sd = st.pstdev(v) or 1
    return dict(days=len(v), yr=sum(v) / (len(set(d // 10000 for d in res)) or 1), mean=st.mean(v), win=100 * sum(x > 0 for x in v) / len(v),
                worst=min(v), sharpe=st.mean(v) / sd, per={k: st.mean(x) for k, x in P.items()})

print('\nB. OUT-OF-SAMPLE BOOK 2015-2026 by daily rule (points per unit at today\'s ATR; per = mean per trading day)')
daily = {}
for v in ('NQ', 'ES'):
    T = oos_trades(v); print(f'\n  selection {v}: {len(T)} candidate trades')
    print(f'  {"profit cap":>10s} {"loss cap":>8s} {"maxpos":>6s} {"days":>5s} {"pts/yr":>7s} {"/day":>6s} {"win%":>5s} {"worst":>6s} {"mean/sd":>7s}  2015-18 2019-22 2023-24 2025-26')
    for (P, L, mp) in RULES:
        res = book(T, P, L, mp); daily[(v, P, L, mp)] = res; s = summarize(res)
        print(f'  {P or "-":>10} {L or "-":>8} {mp:>6d} {s["days"]:5d} {s["yr"]:+7.0f} {s["mean"]:+6.2f} {s["win"]:5.0f} {s["worst"]:+6.0f} {s["sharpe"]:7.3f}  '
              + ' '.join(f'{s["per"].get(k, float("nan")):+7.2f}' for k in ('2015-18', '2019-22', '2023-24', '2025-26')))
    # walk-forward choice of the daily rule
    wf = {}; chosen = {}
    for Y in YEARS:
        if Y < 2018: continue
        Ti = ins_trades(v, Y); best = None
        for rule in RULES:
            r = book(Ti, *rule); x = list(r.values())
            if len(x) < 100: continue
            sc = st.mean(x) / (st.pstdev(x) or 1)
            if best is None or sc > best[0]: best = (sc, rule)
        if not best: continue
        chosen[Y] = best[1]; full = daily[(v,) + best[1]]
        wf.update({d: x for d, x in full.items() if d // 10000 == Y})
    s = summarize(wf); daily[(v, 'WF')] = wf
    print(f'  WF rule (chosen each year from earlier years, 2018-26): {dict(chosen)}')
    print(f'  {"WF":>10s} {"":>8s} {"":>6s} {s["days"]:5d} {s["yr"]:+7.0f} {s["mean"]:+6.2f} {s["win"]:5.0f} {s["worst"]:+6.0f} {s["sharpe"]:7.3f}  '
          + ' '.join(f'{s["per"].get(k, float("nan")):+7.2f}' for k in ('2015-18', '2019-22', '2023-24', '2025-26')))

print('\nC. FILTERS on the out-of-sample trades (selection NQ, every trade, no daily rule): mean net per trade agree vs against')
T = oos_trades('NQ')
def fsplit(name, key, good, bad, rows):
    for lab, sub in (('all', rows), ('2015-22', [r for r in rows if r['y'] <= 2022]), ('2023-24', [r for r in rows if 2023 <= r['y'] <= 2024]), ('2025-26', [r for r in rows if r['y'] >= 2025])):
        a = [r['net'] for r in sub if key(r) == good]; b = [r['net'] for r in sub if key(r) == bad]
        if len(a) >= 20 and len(b) >= 20:
            print(f'  {name:26s} {lab:8s} agree n {len(a):5d} {st.mean(a):+6.2f} win {100*sum(x>0 for x in a)/len(a):3.0f}% | against n {len(b):5d} {st.mean(b):+6.2f} win {100*sum(x>0 for x in b)/len(b):3.0f}%')
fsplit('delta since 09:30', lambda r: r['dlt'], 1, -1, T)
fsplit('delta last 5 min', lambda r: r['d5'], 1, -1, T)
fsplit('book imbalance', lambda r: r['bk'], 1, -1, T)
fsplit('developing POC side', lambda r: r['poc'], 1, -1, T)
fsplit('outside yday value area', lambda r: 1 if r['va'] == 1 else (0 if r['va'] in (0, -1) else 9), 1, 0, T)
fsplit('VIX >= 20', lambda r: r['vix'] >= 20, True, False, T)
fsplit('news day', lambda r: r['news'], 1, 0, T)
fsplit('delta+book both agree', lambda r: 1 if (r['dlt'] == 1 and r['bk'] == 1) else (-1 if r['dlt'] and r['bk'] else 0), 1, -1, T)

print('\nD. LUCID PRO 50K on the out-of-sample daily P&L (each trade k MNQ; daily $1,200 loss limit enforced as a flatten)')
def prop(res_by_k, k, start_idx, ds):
    # eval
    bal = 50000.0; peak = 50000.0; i = start_idx; n = 0
    while i < len(ds) and n < 120:
        bal += res_by_k.get(ds[i], 0.0); n += 1; i += 1
        if bal <= peak - 2000: return ('fail_eval', n, 0)
        peak = max(peak, bal)
        if bal >= 53000: break
    else:
        return ('timeout_eval', n, 0)
    # funded
    bal = 50000.0; peak = 50000.0; floor_lock = False; best = 0.0; m = 0
    while i < len(ds) and m < 250:
        x = res_by_k.get(ds[i], 0.0); bal += x; best = max(best, x); m += 1; i += 1
        floor = 50100.0 if floor_lock else peak - 2000
        if bal <= floor: return ('fail_funded', n, m)
        peak = max(peak, bal)
        if bal >= 52100: floor_lock = True
        if bal >= 52600 and best <= 0.4 * (bal - 50000): return ('paid', n, m)
    return ('timeout_funded', n, m)

for v, rule in (('NQ', 'WF'), ('NQ', (100, 150, 1)), ('NQ', (250, 150, 1)), ('NQ', (0, 0, 1)), ('NQ', (150, 100, 1)), ('NQ', (100, 100, 3)), ('ES', 'WF'), ('ES', (250, 150, 1)), ('ES', (150, 150, 1)), ('ES', (100, 100, 1)), ('ES', (0, 0, 1))):
    T = oos_trades(v); P, L, mp = (rule if rule != 'WF' else (None, None, None))
    for k in (2, 4, 6, 10):
        if rule == 'WF': base = daily[(v, 'WF')]; ds = sorted(base); res_k = {d: x * 2 * k for d, x in base.items()}; res_k = {d: max(x, -1200) for d, x in res_k.items()}
        else:
            Lk = min(L, 1200 / (2 * k)) if L else 1200 / (2 * k)
            base = book(T, P, Lk, mp); res_k = {d: x * 2 * k for d, x in base.items()}
            ds = sorted(d for d in base if d // 10000 >= 2018)
        allds = sorted(d for d in days if d // 10000 >= 2018)   # every trading day, P&L 0 when nothing traded
        outc = collections.Counter(); tpass = []; tpaid = []
        for s0 in range(0, len(allds) - 60, 5):
            o, n, m = prop(res_k, k, s0, allds); outc[o] += 1
            if o in ('paid', 'fail_funded', 'timeout_funded'): tpass.append(n)
            if o == 'paid': tpaid.append(n + m)
        tot = sum(outc.values()); passed = len(tpass)
        print(f'  {v} {str(rule):18s} {k:2d} MNQ | eval pass {100*passed/tot:4.0f}% (median {st.median(tpass) if tpass else 0:.0f} days) | first payout {100*outc["paid"]/tot:4.0f}% '
              f'(median {st.median(tpaid) if tpaid else 0:.0f} days from start) | eval fail {100*outc["fail_eval"]/tot:3.0f}% funded blown {100*outc["fail_funded"]/tot:3.0f}%')
