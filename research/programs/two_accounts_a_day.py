#!/usr/bin/env python3
"""two_accounts_a_day.py — research/preregistered/2026-11-27_two_accounts_a_day.md. Four readings of "2 evaluation accounts a day" on Lucid Pro
50K against one account; funded = all four at 1 MNQ each; 12-month horizon, $300 out of pocket at most. SMOKE=1 prints counts only."""
import os, datetime as dt, statistics as S, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/two_accounts_a_day.txt'; SMOKE = os.environ.get('SMOKE') == '1'
L = []
def say(s=''): print(s); L.append(s)
D = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100); I = lambda d: d.year * 10000 + d.month * 100 + d.day

F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
def wf(p): T = pd.read_csv(p); return pd.DataFrame({'date': T.date.astype(int), 'pts': T.gross_pts})
OTH = {'hold': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'cascade': wf(f'{C}/out_filled/reports/so_cascade__full.wf_trades.csv'),
       'weak': wf(f'{C}/out_filled/reports/weak_day_long__full.wf_trades.csv')}
OV = []   # (trading date, window order, pts gross)
for o, w in enumerate(('asia', 'china', 'london', 'pre', '0830')):
    X = pd.read_csv(f'{PO}/sess_trail_5y/{w}.csv', header=None)
    for d, p in zip(X[0].astype(int), X[9].astype(float)):
        OV.append((I(D(d) + dt.timedelta(days=1)) if w in ('asia', 'china') else d, o, p))
OV.sort(key=lambda x: (x[0], x[1]))

def data(slip):
    fp = F.pts - 0.25 - 0.25 * slip - 0.25 * slip * (F.reason == 'stop'); fl = {}
    for d, x in zip(F.date.astype(int), fp): fl.setdefault(d, []).append(float(x))
    ov = {}
    for d, _, p in OV: ov.setdefault(d, []).append(p - 0.25 - 0.50 * slip)
    tot = (fp * 2).groupby(F.date.astype(int)).sum()
    for k in OTH: tot = tot.add(((OTH[k].pts - 0.25 - 0.50 * slip) * 2).groupby(OTH[k].date).sum(), fill_value=0)
    return fl, ov, {int(d): float(u) for d, u in tot.items()}
SESS = sorted(d for d in set(F.date.astype(int)) | {x[0] for x in OV} | set().union(*[set(o.date) for o in OTH.values()]) if 20211126 <= d <= 20261125)
IDX = {d: i for i, d in enumerate(SESS)}
ROOM, LOCK, TARGET, BUF, DLL, BUDGET = 2000.0, 100.0, 3000.0, 2100.0, 1200.0, 300.0

class Acct:
    __slots__ = ('stage', 'bal', 'floor', 'cyc', 'npay', 'day', 'stopped', 'passed')
    def __init__(s): s.stage = 'eval'; s.bal = 0.0; s.floor = -ROOM; s.cyc = []; s.npay = 0; s.day = 0.0; s.stopped = False; s.passed = False
    def take(s, usd):                       # one evaluation trade; returns False when the account cannot take more today
        if s.stopped or s.passed: return False
        s.day += usd
        if s.day <= -DLL: s.day = -DLL; s.stopped = True
        elif s.bal + s.day >= TARGET: s.passed = True
        return True
    def close_eval_day(s):                  # → 'pass' | 'fail' | None
        s.bal += s.day; p = s.passed; s.day = 0.0; s.stopped = False; s.passed = False
        if p: return 'pass'
        if s.bal <= s.floor: return 'fail'
        s.floor = max(s.floor, min(s.bal - ROOM, LOCK)); return None
    def fund_day(s, u):                     # → ('breach' | 'closed' | None, cash paid)
        u = max(u, -DLL); s.bal += u; s.cyc.append(u)
        if s.bal <= s.floor: return 'breach', 0.0
        s.floor = max(s.floor, min(s.bal - ROOM, LOCK)); prof = sum(s.cyc)
        if s.bal > BUF and prof >= 500 and max(max(s.cyc), 0.0) <= 0.40 * prof:
            amt = min(2000.0 if s.npay == 0 else 2500.0, s.bal - BUF)
            if amt >= 500:
                s.bal -= amt; s.npay += 1; s.cyc = []
                return ('closed' if s.npay >= 5 else None), 0.9 * amt
        return None, 0.0

def run_start(start, variant, nq, fee, DAT):
    fl, ov, book = DAT; i = IDX[start]; end = D(start) + dt.timedelta(days=365)
    spent = 0.0; cash = 0.0; first = None; evals = 0; pays = 0
    nl = 1 if variant in ('V0', 'V2') else 2; lanes = [None] * nl; pool = []    # V2 uses `pool` (≤ 2 alive) instead of lanes
    def buy():
        nonlocal spent, evals
        if spent - cash + fee > BUDGET + 1e-9: return None
        spent += fee; evals += 1; return Acct()
    while i < len(SESS) and D(SESS[i]) <= end:
        d = SESS[i]; i += 1; flags = fl.get(d, ()); alive = pool if variant == 'V2' else lanes
        if variant == 'V2':
            if not pool:
                a = buy()
                if a: pool.append(a)
        else:
            for k in range(nl):
                if lanes[k] is None: lanes[k] = buy()
        ev = [a for a in alive if a is not None and a.stage == 'eval']
        if variant in ('V0', 'V4'):
            for a in ev:
                for p in flags: a.take(p * 20 * nq)
        elif variant == 'V1':
            for k in range(nl):
                a = lanes[k]
                if a is not None and a.stage == 'eval' and len(flags) > k: a.take(flags[k] * 20 * nq)
        elif variant == 'V3':
            a = lanes[0]
            if a is not None and a.stage == 'eval':
                for p in ov.get(d, ()): a.take(p * 20 * 4)
            a = lanes[1]
            if a is not None and a.stage == 'eval':
                for p in flags: a.take(p * 20 * 2)
        elif variant == 'V2':
            for p in flags:
                ev = sorted([a for a in pool if a.stage == 'eval' and not a.stopped and not a.passed], key=lambda a: -a.bal)
                if not ev and len(pool) < 2:
                    a = buy()
                    if a: pool.append(a); ev = [a]
                if ev: ev[0].take(p * 20 * nq)
        u = book.get(d, 0.0)
        for k, a in enumerate(list(alive)):
            if a is None: continue
            if a.stage == 'eval':
                r = a.close_eval_day()
                if r == 'pass': a.stage = 'fund'; a.bal = 0.0; a.floor = -ROOM; a.cyc = []; a.npay = 0
                elif r == 'fail':
                    if variant == 'V2': pool.remove(a)
                    else: lanes[k] = None
            else:
                r, c = a.fund_day(u)
                if c > 0:
                    cash += c; pays += 1
                    if first is None: first = (D(d) - D(start)).days / 30.4
                if r in ('breach', 'closed'):
                    if variant == 'V2': pool.remove(a)
                    else: lanes[k] = None
    return first, cash - spent, evals, pays

MAIN = [d for d in SESS if d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
def stats(starts, variant, nq, fee, DAT):
    r = [run_start(s, variant, nq, fee, DAT) for s in starts]; n = len(r); mo = [x[0] for x in r if x[0] is not None]
    return dict(p6=sum(1 for x in r if x[0] is not None and x[0] <= 6) / n, med=S.median(mo) if mo else float('nan'), net=sum(x[1] for x in r) / n,
                neg=sum(1 for x in r if x[1] < 0) / n, ev=sum(x[2] for x in r) / n, pays=sum(x[3] for x in r) / n)

say('TWO EVALUATION ACCOUNTS A DAY — Lucid Pro 50K, funded = all four at 1 MNQ each, 12 months per start, at most $300 out of pocket')
say(f'starts {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}; → 2023 {len(ERA1)}, 2024-25 {len(ERA2)}) · NY flag trades {len(F)} · overnight trades {len(OV)} · days with a 2nd NY flag {int((F.groupby("date").size() >= 2).sum())} of {F.date.nunique()} flag days (all years)')
if SMOKE: open(OUT + '.smoke', 'w').write('\n'.join(L) + '\n'); raise SystemExit
DAT = {s: data(s) for s in (1, 2)}
CELLS = [('V0 one account, 2 NQ', 'V0', 2), ('V1 one flag per account, 2 NQ', 'V1', 2), ('V1 one flag per account, 4 NQ', 'V1', 4), ('V2 rebuy the same day, 2 NQ', 'V2', 2),
         ('V2 rebuy the same day, 4 NQ', 'V2', 4), ('V3 overnight 4 NQ + New York 2 NQ', 'V3', 2), ('V4 same trades on both, 2 NQ', 'V4', 2)]
R = {}
for lab, v, nq in CELLS:
    R[lab] = dict(a=stats(MAIN, v, nq, 50.0, DAT[1]), b=stats(MAIN, v, nq, 103.2, DAT[1]), e1=stats(ERA1, v, nq, 50.0, DAT[1]), e2=stats(ERA2, v, nq, 50.0, DAT[1]), s2=stats(MAIN, v, nq, 50.0, DAT[2]))
def line(tag, x): return f'  {tag:<22} first cash ≤6 mo {100*x["p6"]:3.0f}% · median months {x["med"]:4.1f} · evaluations {x["ev"]:4.1f} · payouts {x["pays"]:3.1f} · 12-month net ${x["net"]:+6.0f} · below zero {100*x["neg"]:3.0f}%'
base = R[CELLS[0][0]]; better = []
for lab, v, nq in CELLS:
    x = R[lab]; say(); say(lab)
    say(line('1 tick, fee $50', x['a'])); say(line('1 tick, fee $103.20', x['b'])); say(line('starts → 2023', x['e1'])); say(line('starts 2024-25', x['e2'])); say(line('2 ticks, fee $50', x['s2']))
    if v == 'V0': continue
    c1 = x['a']['p6'] >= base['a']['p6'] + 0.05 and x['a']['net'] > base['a']['net']; c2 = x['b']['net'] > base['b']['net']
    c3 = x['e1']['net'] > base['e1']['net'] and x['e2']['net'] > base['e2']['net']; c4 = x['a']['neg'] <= base['a']['neg'] + 0.05
    ok = c1 and c2 and c3 and c4
    if ok: better.append(lab + (' (candidate — overnight unverified)' if v == 'V3' else ''))
    say(f'  vs one account: 1 faster and richer at $50 {"ok" if c1 else "NO"} ({100*(x["a"]["p6"]-base["a"]["p6"]):+.0f} pts, ${x["a"]["net"]-base["a"]["net"]:+.0f}) · 2 richer at list price {"ok" if c2 else "NO"} (${x["b"]["net"]-base["b"]["net"]:+.0f}) · 3 both eras {"ok" if c3 else "NO"} (${x["e1"]["net"]-base["e1"]["net"]:+.0f} / ${x["e2"]["net"]-base["e2"]["net"]:+.0f}) · 4 not more losers {"ok" if c4 else "NO"} ({100*(x["a"]["neg"]-base["a"]["neg"]):+.0f} pts) → {"BETTER" if ok else "NOT BETTER"}')
say(); say(f'VERDICT: {"PASS" if better else "FAIL"} — {len(better)} of {len(CELLS)-1} two-account readings beat one account on all four checks' + (': ' + '; '.join(better) if better else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
