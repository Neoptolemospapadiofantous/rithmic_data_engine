#!/usr/bin/env python3
"""hold_double_size.py — research/preregistered/2026-11-27_hold_double_size.md. The NQ 10:00 hold at 1 / 2 / 3 MNQ in the funded book, on pipeline starts
not used before (2020-01 → 2021-11) and on the seen window."""
import os, datetime as dt, statistics as S, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/out_filled/reports'; OUT = f'{PO}/hold_double_size.txt'; L = []
def say(s=''): print(s); L.append(s)
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
def wf(p): T = pd.read_csv(p); return pd.DataFrame({'date': T.date.astype(int), 'pts': T.gross_pts})
HOLD = wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'); CASC = wf(f'{C}/so_cascade__full.wf_trades.csv'); WEAK = wf(f'{C}/weak_day_long__full.wf_trades.csv')
def data(slip, w):
    fp = F.pts - 0.25 - 0.25 * slip - 0.25 * slip * (F.reason == 'stop'); fl = {}
    for d, x in zip(F.date.astype(int), fp): fl.setdefault(d, []).append(float(x))
    tot = (fp * 2).groupby(F.date.astype(int)).sum()
    for T, m in ((CASC, 1), (WEAK, 1), (HOLD, w)): tot = tot.add(((T.pts - 0.25 - 0.50 * slip) * 2 * m).groupby(T.date).sum(), fill_value=0)
    return fl, {int(d): float(u) for d, u in tot.items()}
SESS = sorted(d for d in set(F.date.astype(int)) | set(HOLD.date) | set(CASC.date) | set(WEAK.date) if 20200102 <= d <= 20261105); IDX = {d: i for i, d in enumerate(SESS)}
D = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100)
def run_start(start, fl, bk):
    i = IDX[start]; end = D(start) + dt.timedelta(days=365); stage = None; bal = floor = 0.0; cyc = []; npay = 0; spent = cash = 0.0; nev = 0; first = None
    while i < len(SESS) and D(SESS[i]) <= end:
        d = SESS[i]; i += 1
        if stage is None: stage = 'eval'; bal = 0.0; floor = -2000.0; spent += 103.2; nev += 1
        if stage == 'eval':
            day = 0.0; hit = False
            for p in fl.get(d, ()):
                day += p * 40.0
                if day <= -1200: day = -1200.0; break
                if bal + day >= 3000: hit = True; break
            bal += day
            if hit: stage = 'fund'; bal = 0.0; floor = -2000.0; cyc = []; npay = 0; continue
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - 2000, 100.0))
        else:
            u = max(bk.get(d, 0.0), -1200.0); bal += u; cyc.append(u)
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - 2000, 100.0)); prof = sum(cyc)
            if bal > 2100 and prof >= 500 and max(max(cyc), 0.0) <= 0.40 * prof:
                amt = min(2000.0 if npay == 0 else 2500.0, bal - 2100)
                if amt >= 500:
                    bal -= amt; npay += 1; cyc = []; cash += 0.9 * amt
                    if first is None: first = (D(d) - D(start)).days / 30.4
                    if npay >= 5: stage = None
    return first, cash - spent, nev
UNSEEN = [d for d in SESS if d <= 20211125]; MAIN = [d for d in SESS if 20211126 <= d <= 20251105]
def stats(starts, slip, w):
    fl, bk = data(slip, w); r = [run_start(s, fl, bk) for s in starts]; n = len(r); t = [x[0] for x in r if x[0] is not None]
    return dict(p3=sum(1 for x in t if x <= 3) / n, p6=sum(1 for x in t if x <= 6) / n, never=1 - len(t) / n, med=S.median(t) if t else float('nan'), net=sum(x[1] for x in r) / n, neg=sum(1 for x in r if x[1] < 0) / n, ev=sum(x[2] for x in r) / n)
def line(tag, x): return f'  {tag:<28} first cash ≤3 mo {100*x["p3"]:3.0f}% · ≤6 mo {100*x["p6"]:3.0f}% · never {100*x["never"]:3.0f}% · median {x["med"]:4.1f} mo · evaluations {x["ev"]:.1f} · 12-month net ${x["net"]:+,.0f} · below zero {100*x["neg"]:.0f}%'
say(__doc__.strip().splitlines()[0]); R = {}
for lab, starts in (('UNSEEN starts 2020-01-02 → 2021-11-25', UNSEEN), ('SEEN starts 2021-11-26 → 2025-11-05', MAIN)):
    say(); say(f'{lab} ({len(starts)} starts)')
    for w, nm in ((1, 'BASE 10:00 at 1 MNQ'), (2, 'DOUBLE 10:00 at 2 MNQ'), (3, 'TRIPLE 10:00 at 3 MNQ')):
        for slip in (1, 2): R[(lab[:4], w, slip)] = stats(starts, slip, w); say(line(f'{nm}, {slip} tick{"s" if slip > 1 else ""}', R[(lab[:4], w, slip)]))
b1, d1, b2, d2 = R[('UNSE', 1, 1)], R[('UNSE', 2, 1)], R[('UNSE', 1, 2)], R[('UNSE', 2, 2)]
c1 = d1['p6'] >= b1['p6']; c2 = d1['net'] >= b1['net']; c3 = d1['neg'] <= b1['neg'] + 0.02; c4 = d2['p6'] >= b2['p6'] and d2['net'] >= b2['net']; ok = c1 and c2 and c3 and c4
say(); say(f'checks on the unseen starts: 1 first cash ≤6 mo {"ok" if c1 else "NO"} ({100*(d1["p6"]-b1["p6"]):+.0f} pts) · 2 net {"ok" if c2 else "NO"} (${d1["net"]-b1["net"]:+,.0f}) · 3 losing starts {"ok" if c3 else "NO"} ({100*(d1["neg"]-b1["neg"]):+.0f} pts) · 4 at 2 ticks {"ok" if c4 else "NO"} ({100*(d2["p6"]-b2["p6"]):+.0f} pts, ${d2["net"]-b2["net"]:+,.0f})')
say(); say(f'VERDICT: {"PASS" if ok else "FAIL"} — the 10:00 trade at double size is {"CONFIRMED" if ok else "NOT CONFIRMED"} on the unseen starts')
open(OUT, 'w').write('\n'.join(L) + '\n')
