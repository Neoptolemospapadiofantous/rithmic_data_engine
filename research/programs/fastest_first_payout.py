#!/usr/bin/env python3
"""fastest_first_payout.py — research/preregistered/2026-11-27_fastest_first_payout.md. LucidPro 50K (one-day pass, 40 % rule on payouts) vs
LucidDaily 50K EOD (40 % rule in the evaluation, payouts any day): time to the first cash. SMOKE=1 prints counts only."""
import os, datetime as dt, statistics as S, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/fastest_first_payout.txt'; SMOKE = os.environ.get('SMOKE') == '1'
L = []
def say(s=''): print(s); L.append(s)
D = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100)
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
def wf(p): T = pd.read_csv(p); return pd.DataFrame({'date': T.date.astype(int), 'pts': T.gross_pts})
OTH = {'hold': wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'cascade': wf(f'{C}/out_filled/reports/so_cascade__full.wf_trades.csv'),
       'weak': wf(f'{C}/out_filled/reports/weak_day_long__full.wf_trades.csv')}
FOMC = {int(l) for l in open(f'{ROOT}/research/programs/inputs_calendar/fomc_days.txt') if l.strip()}
BOOKS = {'B all four 1/1/1/1': {'flags': 1, 'hold': 1, 'cascade': 1, 'weak': 1}, 'C all four 3/1/3/1': {'flags': 3, 'hold': 1, 'cascade': 3, 'weak': 1}, 'A flags 3 + 10:00 1': {'flags': 3, 'hold': 1}}
def data(slip, sz):
    fp = F.pts - 0.25 - 0.25 * slip - 0.25 * slip * (F.reason == 'stop'); fl = {}
    for d, x in zip(F.date.astype(int), fp): fl.setdefault(d, []).append(float(x))
    tot = (fp * 2 * sz['flags']).groupby(F.date.astype(int)).sum()
    for k in OTH:
        if k in sz: tot = tot.add(((OTH[k].pts - 0.25 - 0.50 * slip) * 2 * sz[k]).groupby(OTH[k].date).sum(), fill_value=0)
    return fl, {int(d): float(u) for d, u in tot.items()}
SESS = sorted(d for d in set(F.date.astype(int)) | set().union(*[set(o.date) for o in OTH.values()]) if 20211126 <= d <= 20261105); IDX = {d: i for i, d in enumerate(SESS)}
ROOM, LOCK, TARGET, BUF = 2000.0, 100.0, 3000.0, 2100.0
PLAN = {'PRO': dict(fee=103.2, dll=1200.0, ev_cons=0.0, pay='pro', news=False), 'DAILY': dict(fee=185.0, dll=0.0, ev_cons=0.40, pay='daily', news=True)}

def run_start(start, plan, nq, DAT):
    P = PLAN[plan]; fl, book = DAT; i = IDX[start]; end = D(start) + dt.timedelta(days=365); dll = P['dll']
    stage = None; bal = floor = 0.0; best = 0.0; cyc = []; npay = 0; spent = cash = 0.0; nev = 0; first = None; fees_first = None; ev_first = None
    while i < len(SESS) and D(SESS[i]) <= end:
        d = SESS[i]; i += 1
        if stage is None: stage = 'eval'; bal = 0.0; floor = -ROOM; best = 0.0; spent += P['fee']; nev += 1
        if P['news'] and d in FOMC: continue
        if stage == 'eval':
            day = 0.0; hit = False
            for p in fl.get(d, ()):
                day += p * 20 * nq
                if dll and day <= -dll: day = -dll; break
                if not P['ev_cons'] and bal + day >= TARGET: hit = True; break     # PRO: stop the day at the target
            bal += day; best = max(best, day)
            if bal <= floor: stage = None; continue
            if (hit or bal >= TARGET) and (not P['ev_cons'] or best <= P['ev_cons'] * bal):
                stage = 'fund'; bal = 0.0; floor = -ROOM; cyc = []; npay = 0; continue
            floor = max(floor, min(bal - ROOM, LOCK))
        else:
            u = book.get(d, 0.0)
            if dll: u = max(u, -dll)
            bal += u; cyc.append(u)
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - ROOM, LOCK)); amt = 0.0; close = False
            if P['pay'] == 'pro':
                prof = sum(cyc)
                if bal > BUF and prof >= 500 and max(max(cyc), 0.0) <= 0.40 * prof:
                    amt = min(2000.0 if npay == 0 else 2500.0, bal - BUF)
                    if amt < 500: amt = 0.0
            else:
                if bal >= BUF + 500: amt = bal - BUF
                close = u >= 8000.0
            if amt > 0:
                bal -= amt; npay += 1; cyc = []; cash += 0.9 * amt
                if first is None: first = (D(d) - D(start)).days / 30.4; fees_first = spent; ev_first = nev
                if P['pay'] == 'pro' and npay >= 5: close = True
            if close: stage = None
    return first, fees_first, ev_first, cash - spent

MAIN = [d for d in SESS if d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
say('FASTEST FIRST PAYOUT — LucidPro 50K (one-day pass, 40 % rule on payouts) vs LucidDaily 50K EOD (40 % rule in the evaluation, payouts any day)')
say(f'starts {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}; → 2023 {len(ERA1)}, 2024-25 {len(ERA2)}) · FOMC days in the window {sum(1 for d in SESS if d in FOMC)} of {len(SESS)} sessions')
if SMOKE: open(OUT + '.smoke', 'w').write('\n'.join(L) + '\n'); raise SystemExit
def stats(starts, plan, nq, DAT):
    r = [run_start(s, plan, nq, DAT) for s in starts]; n = len(r); t = [x[0] for x in r if x[0] is not None]
    p = lambda m: sum(1 for x in t if x <= m) / n
    return dict(p1=p(1), p2=p(2), p3=p(3), p6=p(6), never=1 - len(t) / n, med=S.median(t) if t else float('nan'), fees=sum(x[1] for x in r if x[1] is not None) / max(1, len(t)),
                ev=sum(x[2] for x in r if x[2] is not None) / max(1, len(t)), net=sum(x[3] for x in r) / n, neg=sum(1 for x in r if x[3] < 0) / n)
def line(tag, x): return f'  {tag:<26} first cash ≤1 mo {100*x["p1"]:3.0f}% · ≤2 {100*x["p2"]:3.0f}% · ≤3 {100*x["p3"]:3.0f}% · ≤6 {100*x["p6"]:3.0f}% · never {100*x["never"]:3.0f}% · median {x["med"]:4.1f} mo · evaluations before it {x["ev"]:.1f} (fees ${x["fees"]:,.0f}) · 12-month net ${x["net"]:+,.0f} · below zero {100*x["neg"]:.0f}%'
faster = []; ncell = 0
for b, sz in BOOKS.items():
    D1 = data(1, sz); D2 = data(2, sz); say(); say(f'FUNDED BOOK {b}')
    pro = stats(MAIN, 'PRO', 2, D1); pe1 = stats(ERA1, 'PRO', 2, D1); pe2 = stats(ERA2, 'PRO', 2, D1); ps2 = stats(MAIN, 'PRO', 2, D2)
    say(line('PRO eval 2 NQ', pro)); say(line('   starts → 2023', pe1)); say(line('   starts 2024-25', pe2)); say(line('   2 ticks', ps2))
    for nq in (1, 2):
        x = stats(MAIN, 'DAILY', nq, D1); e1 = stats(ERA1, 'DAILY', nq, D1); e2 = stats(ERA2, 'DAILY', nq, D1); s2 = stats(MAIN, 'DAILY', nq, D2); ncell += 1
        say(line(f'DAILY eval {nq} NQ', x)); say(line('   starts → 2023', e1)); say(line('   starts 2024-25', e2)); say(line('   2 ticks', s2))
        c1 = x['p3'] >= pro['p3'] + 0.10; c2 = x['med'] <= pro['med'] - 1.0; c3 = e1['p3'] >= pe1['p3'] and e2['p3'] >= pe2['p3']; c4 = s2['p3'] >= ps2['p3'] + 0.05; c5 = x['fees'] <= 600
        ok = c1 and c2 and c3 and c4 and c5
        if ok: faster.append(f'{b}, DAILY eval {nq} NQ')
        say(f'   DAILY vs PRO: 1 ≤3 mo +10 pts {"ok" if c1 else "NO"} ({100*(x["p3"]-pro["p3"]):+.0f}) · 2 median −1 mo {"ok" if c2 else "NO"} ({x["med"]-pro["med"]:+.1f}) · 3 both eras {"ok" if c3 else "NO"} ({100*(e1["p3"]-pe1["p3"]):+.0f} / {100*(e2["p3"]-pe2["p3"]):+.0f}) · 4 2 ticks {"ok" if c4 else "NO"} ({100*(s2["p3"]-ps2["p3"]):+.0f}) · 5 fees ≤ $600 {"ok" if c5 else "NO"} → {"DAILY FASTER" if ok else "NOT FASTER"}')
say(); say(f'VERDICT: {"PASS" if faster else "FAIL"} — DAILY is faster than PRO in {len(faster)} of {ncell} comparisons' + (': ' + '; '.join(faster) if faster else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
