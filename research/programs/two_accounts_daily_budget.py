#!/usr/bin/env python3
"""two_accounts_daily_budget.py — research/preregistered/2026-11-27_two_accounts_daily_budget.md. Up to two new Lucid Pro 50K evaluations a
day on the NY flags (no money limit; 10 evaluations / 5 funded alive at most), funded = all four at 1 MNQ each, 12 months per start."""
import os, datetime as dt, statistics as S, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/two_accounts_daily_budget.txt'; SMOKE = os.environ.get('SMOKE') == '1'
L = []
def say(s=''): print(s); L.append(s)
D = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100)
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
def wf(p): T = pd.read_csv(p); return pd.DataFrame({'date': T.date.astype(int), 'pts': T.gross_pts})
OTH = {'hold': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'cascade': wf(f'{C}/out_filled/reports/so_cascade__full.wf_trades.csv'),
       'weak': wf(f'{C}/out_filled/reports/weak_day_long__full.wf_trades.csv')}
def data(slip):
    fp = F.pts - 0.25 - 0.25 * slip - 0.25 * slip * (F.reason == 'stop'); fl = {}
    for d, x in zip(F.date.astype(int), fp): fl.setdefault(d, []).append(float(x))
    tot = (fp * 2).groupby(F.date.astype(int)).sum()
    for k in OTH: tot = tot.add(((OTH[k].pts - 0.25 - 0.50 * slip) * 2).groupby(OTH[k].date).sum(), fill_value=0)
    return fl, {int(d): float(u) for d, u in tot.items()}
SESS = sorted(d for d in set(F.date.astype(int)) | set().union(*[set(o.date) for o in OTH.values()]) if 20211126 <= d <= 20261105); IDX = {d: i for i, d in enumerate(SESS)}
ROOM, LOCK, TARGET, BUF, DLL = 2000.0, 100.0, 3000.0, 2100.0, 1200.0

def run_start(start, nq, fee, DAT):
    fl, book = DAT; i = IDX[start]; end = D(start) + dt.timedelta(days=365)
    ev = []      # [bal, floor, day, stopped, passed]
    wait = 0     # passed evaluations waiting for a funded slot
    fu = []      # [bal, floor, cyc, npay]
    spent = cash = 0.0; nev = nfund = npay = 0; first = None; low = 0.0; path = []
    while i < len(SESS) and D(SESS[i]) <= end:
        d = SESS[i]; i += 1; bought = 0
        for p in fl.get(d, ()):
            c = [a for a in ev if not a[3] and not a[4]]
            if c: a = max(c, key=lambda a: a[0])
            elif bought < 2 and len(ev) + wait < 10:
                a = [0.0, -ROOM, 0.0, False, False]; ev.append(a); bought += 1; nev += 1; spent += fee
            else: continue
            a[2] += p * 20 * nq
            if a[2] <= -DLL: a[2] = -DLL; a[3] = True
            elif a[0] + a[2] >= TARGET: a[4] = True
        keep = []
        for a in ev:
            a[0] += a[2]; a[2] = 0.0; a[3] = False
            if a[4]: wait += 1; continue
            if a[0] <= a[1]: continue
            a[1] = max(a[1], min(a[0] - ROOM, LOCK)); keep.append(a)
        ev = keep
        u = max(book.get(d, 0.0), -DLL); keep = []
        for a in fu:
            a[0] += u; a[2].append(u)
            if a[0] <= a[1]: continue
            a[1] = max(a[1], min(a[0] - ROOM, LOCK)); prof = sum(a[2])
            if a[0] > BUF and prof >= 500 and max(max(a[2]), 0.0) <= 0.40 * prof:
                amt = min(2000.0 if a[3] == 0 else 2500.0, a[0] - BUF)
                if amt >= 500:
                    a[0] -= amt; a[3] += 1; a[2] = []; cash += 0.9 * amt; npay += 1
                    if first is None: first = (D(d) - D(start)).days / 30.4
                    if a[3] >= 5: continue
            keep.append(a)
        fu = keep
        while wait > 0 and len(fu) < 5: fu.append([0.0, -ROOM, [], 0]); wait -= 1; nfund += 1   # trades from the next session
        low = min(low, cash - spent); path.append(((D(d) - D(start)).days / 30.4, cash - spent))
    net = cash - spent; back = None
    for m, v in reversed(path):
        if v <= 0: break
        back = m
    return dict(net=net, spent=spent, cash=cash, nev=nev, nfund=nfund, npay=npay, first=first, low=low, back=back)

MAIN = [d for d in SESS if d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
say('TWO EVALUATIONS A DAY, NO MONEY LIMIT — Lucid Pro 50K, NY flags in the evaluation, funded = all four at 1 MNQ each, 12 months per start')
say(f'starts {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}; → 2023 {len(ERA1)}, 2024-25 {len(ERA2)}) · flag days a year ≈ {F[(F.date >= 20211126)].date.nunique() / 4.95:.0f} · flags a year ≈ {len(F[F.date >= 20211126]) / 4.95:.0f}')
if SMOKE: open(OUT + '.smoke', 'w').write('\n'.join(L) + '\n'); raise SystemExit
DAT = {s: data(s) for s in (1, 2)}
def stats(starts, nq, fee, slip):
    r = [run_start(s, nq, fee, DAT[slip]) for s in starts]; n = len(r); m = lambda k: sum(x[k] for x in r) / n
    lows = sorted(x['low'] for x in r); fm = [x['first'] for x in r if x['first'] is not None]; bk = [x['back'] for x in r if x['back'] is not None]
    return dict(net=m('net'), spent=m('spent'), cash=m('cash'), nev=m('nev'), nfund=m('nfund'), npay=m('npay'), neg=sum(1 for x in r if x['net'] < 0) / n,
                lowmed=lows[n // 2], low10=lows[n // 10], first=S.median(fm) if fm else float('nan'), nofirst=1 - len(fm) / n, back=S.median(bk) if bk else float('nan'), noback=1 - len(bk) / n,
                netmed=S.median(x['net'] for x in r), net10=sorted(x['net'] for x in r)[n // 10], net90=sorted(x['net'] for x in r)[9 * n // 10])
BASE = {50.0: 3900.0, 103.2: 2584.0}; npass = 0; names = []
for nq in (4, 2):
    say(); say(f'EVALUATION AT {nq} NQ'); X = {}
    for fee in (50.0, 103.2):
        x = X[fee] = stats(MAIN, nq, fee, 1)
        say(f'  fee ${fee:g}: evaluations bought {x["nev"]:.0f} (fees ${x["spent"]:,.0f}) · funded accounts {x["nfund"]:.1f} · payouts {x["npay"]:.1f} (cash ${x["cash"]:,.0f}) · 12-month net mean ${x["net"]:+,.0f}, median ${x["netmed"]:+,.0f}, worst 10 % ${x["net10"]:+,.0f}, best 10 % ${x["net90"]:+,.0f}')
        say(f'             ends below zero {100*x["neg"]:.0f}% · deepest out of pocket: median ${x["lowmed"]:,.0f}, worst 10 % ${x["low10"]:,.0f} · first cash median {x["first"]:.1f} months (never {100*x["nofirst"]:.0f}%) · above zero for good from month {x["back"]:.1f} (never {100*x["noback"]:.0f}%)')
    e1 = stats(ERA1, nq, 103.2, 1); e2 = stats(ERA2, nq, 103.2, 1); s2 = stats(MAIN, nq, 103.2, 2)
    say(f'  fee $103.20 by era: starts → 2023 net ${e1["net"]:+,.0f} (below zero {100*e1["neg"]:.0f}%, {e1["nev"]:.0f} evaluations) · starts 2024-25 net ${e2["net"]:+,.0f} (below zero {100*e2["neg"]:.0f}%, {e2["nev"]:.0f} evaluations) · 2 ticks: net ${s2["net"]:+,.0f} (below zero {100*s2["neg"]:.0f}%)')
    c1 = X[50.0]['net'] > BASE[50.0] and X[103.2]['net'] > BASE[103.2]; c2 = X[50.0]['neg'] <= 0.25 and X[103.2]['neg'] <= 0.45; c3 = e1['net'] > 0 and e2['net'] > 0; c4 = s2['net'] > 0
    ok = c1 and c2 and c3 and c4; npass += ok; names += [f'{nq} NQ'] if ok else []
    say(f'  checks: 1 beats one account at both fees {"ok" if c1 else "NO"} · 2 losing starts within limits {"ok" if c2 else "NO"} · 3 both eras > 0 {"ok" if c3 else "NO"} · 4 2 ticks > 0 {"ok" if c4 else "NO"} → {"PASS" if ok else "FAIL"}')
say(); say(f'VERDICT: {"PASS" if npass else "FAIL"} — {npass} of 2 evaluation sizes pass all four checks' + (' (' + ', '.join(names) + ')' if names else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
