#!/usr/bin/env python3
"""pass_big_fund_small.py — research/preregistered/2026-11-27_pass_big_fund_small.md. Lucid Pro 50K pipeline: evaluation on the NY flags at
a big size, funded account on a small book, $300 budget, first payout. SMOKE=1 prints counts only."""
import os, datetime as dt, statistics as S, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/pass_big_fund_small.txt'; SMOKE = os.environ.get('SMOKE') == '1'
L = []
def say(s=''): print(s); L.append(s)
D = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100)

F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
def wf(p): T = pd.read_csv(p); return pd.DataFrame({'date': T.date.astype(int), 'pts': T.gross_pts})
OTH = {'hold': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'cascade': wf(f'{C}/out_filled/reports/so_cascade__full.wf_trades.csv'),
       'weak': wf(f'{C}/out_filled/reports/weak_day_long__full.wf_trades.csv')}

def flag_pts(slip):      # net points per flag trade: $5 cost (0.25 pt) + slip ticks on the entry, + slip ticks more when the exit is a stop
    return F.pts - 0.25 - 0.25 * slip - 0.25 * slip * (F.reason == 'stop')
def oth_pts(k, slip): return OTH[k].pts - 0.25 - 0.50 * slip

def flag_days(slip):     # [(date, [points per trade in order])]
    p = flag_pts(slip); out = {}
    for d, x in zip(F.date.astype(int), p): out.setdefault(d, []).append(float(x))
    return out
def book_days(sz, slip):  # {date: closed $ of the day} for a funded book in MNQ, before the daily loss limit
    tot = pd.Series(dtype=float)
    if 'flags' in sz: tot = tot.add((flag_pts(slip) * 2 * sz['flags']).groupby(F.date.astype(int)).sum(), fill_value=0)
    for k in ('hold', 'cascade', 'weak'):
        if k in sz: tot = tot.add((oth_pts(k, slip) * 2 * sz[k]).groupby(OTH[k].date).sum(), fill_value=0)
    return {int(d): float(u) for d, u in tot.items()}

SESS = sorted(set(F.date.astype(int)) | set().union(*[set(o.date) for o in OTH.values()]))   # every session any list traded
SESS = [d for d in SESS if 20200101 <= d <= 20261105]; IDX = {d: i for i, d in enumerate(SESS)}
ROOM, LOCK, TARGET, BUF, DLL = 2000.0, 100.0, 3000.0, 2100.0, 1200.0

def pipeline(start, ev_trades, ev_usd_per_pt, ev_book, fund, fee, budget=300.0):
    """ev_trades: {date: [pts…]} traded at ev_usd_per_pt $ a point (trade-level evaluation), or ev_book {date: $} (control: the evaluation
    trades the funded book, day-level). fund: {date: $}. Returns (paid, months, fees, evals, payout$)."""
    i = IDX[start]; end = D(start) + dt.timedelta(days=365); spent = 0.0; evals = 0; stage = None; bal = floor = 0.0; cyc = []
    while i < len(SESS) and D(SESS[i]) <= end:
        d = SESS[i]; i += 1
        if stage is None:
            if spent + fee > budget + 1e-9: return False, None, spent, evals, 0.0
            spent += fee; evals += 1; stage = 'eval'; bal = 0.0; floor = -ROOM
        if stage == 'eval':
            day = 0.0; passed = False
            if ev_trades is not None:
                for p in ev_trades.get(d, ()):
                    day += p * ev_usd_per_pt
                    if day <= -DLL: day = -DLL; break
                    if bal + day >= TARGET: passed = True; break
            else:
                day = max(ev_book.get(d, 0.0), -DLL); passed = bal + day >= TARGET
            bal += day
            if passed: stage = 'fund'; bal = 0.0; floor = -ROOM; cyc = []; continue
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - ROOM, LOCK))
        else:
            u = max(fund.get(d, 0.0), -DLL); bal += u; cyc.append(u)
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - ROOM, LOCK)); prof = sum(cyc)
            if bal > BUF and prof >= 500 and max(max(cyc), 0.0) <= 0.40 * prof:
                amt = min(2000.0, bal - BUF)
                if amt >= 500: return True, (D(d) - D(start)).days / 30.4, spent, evals, amt
    return False, None, spent, evals, 0.0

BOOKS = {'A flags 3 + 10:00 1': {'flags': 3, 'hold': 1}, 'B all four 1/1/1/1': {'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1},
         'C all four 3/1/3/1': {'flags': 3, 'hold': 1, 'cascade': 3, 'weak': 1}, 'D flags 3 only': {'flags': 3}}
MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
UNSEEN = [d for d in SESS if 20200102 <= d <= 20211125]

def run(starts, book, slip, fee, ev_nq=2, control=False):
    fund = book_days(BOOKS[book], slip)
    r = [pipeline(s, None if control else flag_days(slip), ev_nq * 20.0, fund if control else None, fund, fee) for s in starts]
    n = len(r); p6 = sum(1 for x in r if x[0] and x[1] <= 6) / n; p12 = sum(1 for x in r if x[0]) / n
    net = [1800.0 * x[4] / 2000.0 - x[2] if x[0] else -x[2] for x in r]
    mo = [x[1] for x in r if x[0]]
    return dict(n=n, p6=p6, p12=p12, net=sum(net) / n, bust=sum(1 for x in r if not x[0]) / n, med=S.median(mo) if mo else float('nan'), ev=sum(x[3] for x in r) / n)

say('PASS BIG, FUND SMALL — Lucid Pro 50K, evaluation on the NY flags (deployed target), $300 budget, stop at the first payout')
say(f'starts: main {len(MAIN)} sessions ({MAIN[0]} → {MAIN[-1]}; era1 {len(ERA1)}, era2 {len(ERA2)}) · unseen 2020-21 {len(UNSEEN)} · flag trades {len(F)} · stop exits {int((F.reason == "stop").sum())}')
if SMOKE:
    for k, o in OTH.items(): say(f'  {k}: {len(o)} trades {int(o.date.min())} → {int(o.date.max())}')
    open(OUT + '.smoke', 'w').write('\n'.join(L) + '\n'); raise SystemExit

def row(lab, x): return f'  {lab:<34} paid ≤6 mo {100*x["p6"]:3.0f}% · paid ≤12 mo {100*x["p12"]:3.0f}% · not paid {100*x["bust"]:3.0f}% · median months {x["med"]:4.1f} · evaluations bought {x["ev"]:.1f} · mean net ${x["net"]:+6.0f}'
res = {}
for b in BOOKS:
    say(); say(b + ' — evaluation at 2 NQ')
    m = {(s, f): run(MAIN, b, s, f) for s in (0, 1, 2) for f in (50.0, 103.2)}
    for s in (0, 1, 2):
        for f in (50.0, 103.2): say(row(f'S{s} fee ${f:g}', m[(s, f)]))
    e1 = run(ERA1, b, 1, 50.0); e2 = run(ERA2, b, 1, 50.0); c = run(MAIN, b, 1, 50.0, control=True)
    say(row('S1 $50 starts → 2023', e1)); say(row('S1 $50 starts 2024-25', e2)); say(row('S1 $50 CONTROL eval at funded size', c))
    r1 = m[(1, 50.0)]['p6'] >= 0.50; r2 = m[(1, 50.0)]['net'] > 0 and m[(1, 103.2)]['net'] > 0
    r3 = min(e1['p6'], e2['p6']) >= 0.35 and min(e1['net'], e2['net']) > 0; r4 = m[(1, 50.0)]['p6'] - c['p6'] >= 0.10; r5 = m[(2, 50.0)]['net'] > 0
    res[b] = (r1, r2, r3, r4, r5)
    say(f'  checks: 1 paid ≤6 mo ≥ 50 % {"ok" if r1 else "NO"} · 2 net > 0 at both fees {"ok" if r2 else "NO"} · 3 both eras {"ok" if r3 else "NO"} · 4 beats control by ≥ 10 pts {"ok" if r4 else "NO"} ({100*(m[(1,50.0)]["p6"]-c["p6"]):+.0f}) · 5 S2 net > 0 {"ok" if r5 else "NO"} → {"PASS" if all(res[b]) else "FAIL"}')
    say('  no verdict: ' + ' | '.join(f'eval {q} NQ: paid ≤6 mo {100*x["p6"]:.0f}% net ${x["net"]:+.0f}' for q in (1, 4) for x in [run(MAIN, b, 1, 50.0, ev_nq=q)])
        + f' | fee $80: paid ≤6 mo {100*run(MAIN, b, 1, 80.0)["p6"]:.0f}% net ${run(MAIN, b, 1, 80.0)["net"]:+.0f}')
    say(row('no verdict: unseen starts 2020-21', run(UNSEEN, b, 1, 50.0)))
npass = sum(all(v) for v in res.values())
say(); say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of {len(res)} funded books pass all five checks' + (' (' + ', '.join(k for k, v in res.items() if all(v)) + ')' if npass else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
