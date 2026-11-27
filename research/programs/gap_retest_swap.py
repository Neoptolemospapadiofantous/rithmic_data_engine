#!/usr/bin/env python3
"""gap_retest_swap.py — research/preregistered/2026-11-27_gap_retest_swap.md. Funded book with the gap retest instead of cascade + weak-day long:
unseen 2011-19 profit per drawdown, the Lucid Pro pipeline 2021-25, and the 2020-26 drawdown. SMOKE=1 prints counts only."""
import os, datetime as dt, statistics as S, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/out_filled/reports'; OUT = f'{PO}/gap_retest_swap.txt'; SMOKE = os.environ.get('SMOKE') == '1'
L = []
def say(s=''): print(s); L.append(s)
D = lambda x: dt.date(x // 10000, x // 100 % 100, x % 100)
F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
def wf(p): T = pd.read_csv(p); return pd.DataFrame({'date': T.date.astype(int), 'pts': T.gross_pts})
LEG = {'hold': (wf(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 2.0, 0.25), 'cascade': (wf(f'{C}/so_cascade__full.wf_trades.csv'), 2.0, 0.25),
       'weak': (wf(f'{C}/weak_day_long__full.wf_trades.csv'), 2.0, 0.25), 'gapretest': (wf(f'{C}/gap_or_retest__full.wf_trades.csv'), 2.0, 0.25),
       'es_gapretest': (wf(f'{C}/es_gap_or_retest__full.wf_trades.csv'), 5.0, 0.10)}
BOOKS = {'BASE flags + 10:00 + cascade + weak-day': ('hold', 'cascade', 'weak'), 'S1 flags + 10:00 + gap retest': ('hold', 'gapretest'),
         'S2 flags + 10:00 + gap retest + ES gap retest': ('hold', 'gapretest', 'es_gapretest')}
def flag_pts(slip): return F.pts - 0.25 - 0.25 * slip - 0.25 * slip * (F.reason == 'stop')
def book_daily(keys, slip, mult=1.0):     # $ per day, 1 micro a leg × mult
    tot = (flag_pts(slip) * 2.0).groupby(F.date.astype(int)).sum()
    for k in keys:
        t, pv, cost = LEG[k]; tot = tot.add(((t.pts - cost - 0.50 * slip) * pv).groupby(t.date).sum(), fill_value=0)
    return (tot * mult).sort_index()
def flag_days(slip):
    fl = {}
    for d, x in zip(F.date.astype(int), flag_pts(slip)): fl.setdefault(d, []).append(float(x))
    return fl
def maxdd(s): e = s.cumsum(); return float((e.cummax() - e).max())
ALLD = sorted(set(F.date.astype(int)) | set().union(*[set(t.date) for t, _, _ in LEG.values()]))
SESS = [d for d in ALLD if 20211126 <= d <= 20261105]; IDX = {d: i for i, d in enumerate(SESS)}
ROOM, LOCK, TARGET, BUF, DLL, FEE = 2000.0, 100.0, 3000.0, 2100.0, 1200.0, 103.2

def run_start(start, fl, book):
    i = IDX[start]; end = D(start) + dt.timedelta(days=365); stage = None; bal = floor = 0.0; cyc = []; npay = 0; spent = cash = 0.0; nev = 0; first = None
    while i < len(SESS) and D(SESS[i]) <= end:
        d = SESS[i]; i += 1
        if stage is None: stage = 'eval'; bal = 0.0; floor = -ROOM; spent += FEE; nev += 1
        if stage == 'eval':
            day = 0.0; hit = False
            for p in fl.get(d, ()):
                day += p * 40.0                       # 2 NQ
                if day <= -DLL: day = -DLL; break
                if bal + day >= TARGET: hit = True; break
            bal += day
            if hit: stage = 'fund'; bal = 0.0; floor = -ROOM; cyc = []; npay = 0; continue
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - ROOM, LOCK))
        else:
            u = max(book.get(d, 0.0), -DLL); bal += u; cyc.append(u)
            if bal <= floor: stage = None; continue
            floor = max(floor, min(bal - ROOM, LOCK)); prof = sum(cyc)
            if bal > BUF and prof >= 500 and max(max(cyc), 0.0) <= 0.40 * prof:
                amt = min(2000.0 if npay == 0 else 2500.0, bal - BUF)
                if amt >= 500:
                    bal -= amt; npay += 1; cyc = []; cash += 0.9 * amt
                    if first is None: first = (D(d) - D(start)).days / 30.4
                    if npay >= 5: stage = None
    return first, cash - spent, nev
MAIN = [d for d in SESS if d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
def pipe(starts, keys, slip, mult=1.0):
    fl = flag_days(slip); bk = {int(d): float(u) for d, u in book_daily(keys, slip, mult).items()}
    r = [run_start(s, fl, bk) for s in starts]; n = len(r); t = [x[0] for x in r if x[0] is not None]
    return dict(p3=sum(1 for x in t if x <= 3) / n, p6=sum(1 for x in t if x <= 6) / n, never=1 - len(t) / n, med=S.median(t) if t else float('nan'),
                net=sum(x[1] for x in r) / n, neg=sum(1 for x in r if x[1] < 0) / n, ev=sum(x[2] for x in r) / n)
say('GAP RETEST SWAP — funded book with the gap retest instead of cascade + weak-day long (1 micro a leg; Lucid Pro 50K pipeline, evaluation on the NY flags at 2 NQ)')
say('trades: flags %d · ' % len(F) + ' · '.join(f'{k} {len(t)} ({int(t.date.min())} → {int(t.date.max())})' for k, (t, _, _) in LEG.items()) + f' · pipeline starts {len(MAIN)}')
if SMOKE: open(OUT + '.smoke', 'w').write('\n'.join(L) + '\n'); raise SystemExit
U = {}; DD = {}; P = {}
for b, keys in BOOKS.items():
    s = book_daily(keys, 1); u = s[(s.index >= 20110805) & (s.index <= 20191231)]; yr = u.groupby(u.index // 10000).sum()
    U[b] = dict(py=u.sum() / 8.41, dd=maxdd(u), green=(u > 0).mean(), posy=int((yr > 0).sum()), ny=len(yr))
    r = s[(s.index >= 20200101) & (s.index <= 20261105)]; DD[b] = (maxdd(r), r.sum() / 6.85, (r > 0).mean())
    P[b] = dict(a=pipe(MAIN, keys, 1), e1=pipe(ERA1, keys, 1), e2=pipe(ERA2, keys, 1), s2=pipe(MAIN, keys, 2), x2=pipe(MAIN, keys, 1, 2.0))
base = list(BOOKS)[0]; better = []
def pl(tag, x): return f'    {tag:<22} first cash ≤3 mo {100*x["p3"]:3.0f}% · ≤6 mo {100*x["p6"]:3.0f}% · never {100*x["never"]:3.0f}% · median {x["med"]:4.1f} mo · evaluations {x["ev"]:.1f} · 12-month net ${x["net"]:+,.0f} · below zero {100*x["neg"]:.0f}%'
for b in BOOKS:
    u = U[b]; say(); say(b)
    say(f'  U unseen 2011-08 → 2019: ${u["py"]:,.0f} a year · largest drawdown ${u["dd"]:,.0f} · ratio {u["py"]/u["dd"]:.2f} · winning days {100*u["green"]:.0f}% · positive years {u["posy"]} of {u["ny"]}')
    say(f'  D 2020 → 2026-11: largest drawdown ${DD[b][0]:,.0f} · ${DD[b][1]:,.0f} a year · ratio {DD[b][1]/DD[b][0]:.2f} · winning days {100*DD[b][2]:.0f}%')
    say('  P pipeline:'); say(pl('1 tick, 1 micro a leg', P[b]['a'])); say(pl('starts → 2023', P[b]['e1'])); say(pl('starts 2024-25', P[b]['e2'])); say(pl('2 ticks', P[b]['s2'])); say(pl('1 tick, 2 micros a leg', P[b]['x2']))
    if b == base: continue
    B = P[base]; X = P[b]
    c1 = u['py'] / u['dd'] > U[base]['py'] / U[base]['dd'] and u['py'] > 0; c2 = X['a']['p6'] >= B['a']['p6'] + 0.05 and X['a']['med'] <= B['a']['med']
    c3 = X['e1']['p6'] >= B['e1']['p6'] and X['e2']['p6'] >= B['e2']['p6']; c4 = DD[b][0] <= DD[base][0]; c5 = X['s2']['p6'] >= B['s2']['p6']
    ok = c1 and c2 and c3 and c4 and c5
    if ok: better.append(b)
    say(f'  vs BASE: 1 unseen ratio {"ok" if c1 else "NO"} ({u["py"]/u["dd"]:.2f} vs {U[base]["py"]/U[base]["dd"]:.2f}) · 2 faster {"ok" if c2 else "NO"} ({100*(X["a"]["p6"]-B["a"]["p6"]):+.0f} pts, {X["a"]["med"]-B["a"]["med"]:+.1f} mo) · 3 both eras {"ok" if c3 else "NO"} ({100*(X["e1"]["p6"]-B["e1"]["p6"]):+.0f} / {100*(X["e2"]["p6"]-B["e2"]["p6"]):+.0f}) · 4 drawdown {"ok" if c4 else "NO"} (${DD[b][0]:,.0f} vs ${DD[base][0]:,.0f}) · 5 2 ticks {"ok" if c5 else "NO"} ({100*(X["s2"]["p6"]-B["s2"]["p6"]):+.0f}) → {"BETTER" if ok else "NOT BETTER"}')
say(); say(f'VERDICT: {"PASS" if better else "FAIL"} — {len(better)} of 2 swaps are better than the current book on all five checks' + (': ' + '; '.join(better) if better else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
