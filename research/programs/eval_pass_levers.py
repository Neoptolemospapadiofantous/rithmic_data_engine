#!/usr/bin/env python3
"""eval_pass_levers.py — research/preregistered/2026-11-30_eval_pass_levers.md. Read-only research.
Levers on the pass rate of the live evaluation (Tradeify Growth 50K: NY flags, ≤ 2 a day, 20 MNQ, skip stop > 30 pts, exit at the pass,
day flatten −$1,100, $2,000 end-of-day trailing room). Each flag is replayed minute by minute (method of lucid_eval_pass_exit.py).
→ out/eval_pass_levers.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); OUT = f'{PR}/out/eval_pass_levers.txt'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
ROOM, LOCK, TARGET, DLL = 2000.0, 100.0, 3000.0, 1100.0
COST, STOPSLIP, PAD = 0.91 + 0.25, 0.25, 1.5      # points per flag: commission + entry tick; a stop exit; the pass price's margin
L = []
def say(s=''): print(s, flush=True); L.append(s)

B = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
B = B[B.t >= 1635724800]                                    # 2021-11-01 (NY wall-clock epochs)
B['m'] = (B.t % 86400) // 60; B = B[(B.m >= 570) & (B.m <= 955)]
dt = pd.to_datetime(B.t, unit='s'); B['d'] = (dt.dt.year * 10000 + dt.dt.month * 100 + dt.dt.day).astype(int); B = B[dt.dt.weekday < 5]
DAYS = {int(d): g[['m', 'o', 'h', 'l', 'c']].values for d, g in B.groupby('d')}
ALLS = sorted(d for d, a in DAYS.items() if len(a) >= 200); AIDX = {d: i for i, d in enumerate(ALLS)}

F = pd.read_csv(f'{LIVE}/flags_abkcfg_trades.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['date'] = F.date.astype(int); F = F[F.date.isin(DAYS)].reset_index(drop=True)
F['m0'] = F.hhmm.str.slice(0, 2).astype(int) * 60 + F.hhmm.str.slice(3, 5).astype(int); F['s'] = np.where(F.side == 'LONG', 1, -1)
F['risk'] = (F.entry - F.stop).abs()

def fav_path(row):
    a = DAYS[row.date]; s, E = row.s, row.entry; out = None
    for bar in a[a[:, 0] >= row.m0]:
        m, o, h, l, c = bar
        pp = [o, l, h, c] if c >= o else [o, h, l, c]
        if out is None:
            if m > row.m0 + 2: return None
            for i in range(3):
                x, y = pp[i], pp[i + 1]
                if s * (y - x) >= 0 and min(x, y) - 1e-9 <= E <= max(x, y) + 1e-9:
                    out = [0.0] + [s * (q - E) for q in pp[i + 1:]]; break
            if out is None and s * (o - E) >= 0 and m == row.m0: out = [0.0] + [s * (q - E) for q in pp]
            continue
        if m >= 955: out.append(s * (o - E)); break
        out += [s * (q - E) for q in pp]
    return out

def walk(P, fs, ft, need=None, liq=-1e9):
    stop = max(fs, liq)
    for a, b in zip(P[:-1], P[1:]):
        if b < a:
            if a <= stop: return a, ('liq' if stop == liq and liq > fs else 'stop')
            if b <= stop: return stop, ('liq' if stop == liq and liq > fs else 'stop')
        elif b > a:
            lim = ft if need is None else min(ft, need)
            if a >= lim: return a, 'target'
            if b >= lim: return lim, 'target'
    return P[-1], 'eod'

PATH = [fav_path(r) for r in F.itertuples()]
F['fs'] = F.s * (F.stop - F.entry); F['ft'] = F.s * (F.tgt - F.entry)
plain = [walk(p, r.fs, r.ft) if p else (None, 'nopath') for p, r in zip(PATH, F.itertuples())]
F['pf'] = [x[0] for x in plain]; F['pr'] = [x[1] for x in plain]
ok = F.pr != 'nopath'; same = (F.pr[ok] == F.reason[ok]).mean(); dmean = abs((F.pf[ok] - F.pts[ok]).mean())
say('LEVERS ON THE EVALUATION PASS RATE (Tradeify Growth 50K rules; NY flags with the pass exit; each flag replayed on 1-minute bars)')
say(f'parity of the plain rule vs the list, flags since 2021-11: {len(F)} flags · path found {int(ok.sum())} ({100*ok.mean():.1f} %) · same exit reason {100*same:.1f} % · '
    f'mean points replay {F.pf[ok].mean():+.2f} vs list {F.pts[ok].mean():+.2f} (difference {dmean:.2f})')
if not (same >= 0.95 and dmean <= 0.5):
    say(); say(pd.crosstab(F.reason[ok], F.pr[ok]).to_string())
    say(); say('VERDICT: INVALID — the minute replay does not reproduce the list closely enough (need same reason ≥ 95 %, mean within 0.5 pt); no lever is judged')
    open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit

FL = list(F.itertuples())
BYDAY = {}
for i, r in enumerate(FL): BYDAY.setdefault(r.date, []).append(i)
def mnq(v, r):
    """contracts (MNQ) this variant trades on flag r; 0 = skipped (a skipped flag still uses one of the day's two)"""
    if v == 'LIVE': return 20 if r.risk <= 30 else 0
    if v.startswith('CAP'): return 20 if r.risk <= float(v[3:]) else 0
    if v == 'W1100': return 20 if (r.risk <= 30 and r.m0 < 660) else 0
    if v == 'S10': return 10 if r.risk <= 30 else 0
    R = float(v[4:]); return int(max(1, min(20, R // (r.risk * 2.0))))
def evaluation(start, v):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for d in ALLS[i0:]:
        day = 0.0
        for i in BYDAY.get(d, ()):
            r = FL[i]; p = PATH[i]; q = mnq(v, r)
            if q <= 0: continue
            usd = 2.0 * q
            if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
            else:
                need = (TARGET - bal - day) / usd + PAD
                liq = (-DLL - day) / usd + COST + STOPSLIP
                f, why = walk(p, r.fs, r.ft, need, liq)
                pnl = (f - COST - (STOPSLIP if why in ('stop', 'liq') else 0.0)) * usd; liqd = why == 'liq'
            day += pnl
            if bal + day >= TARGET - 1e-6: return 1, AIDX[d] - i0 + 1
            if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
        bal += day
        if bal <= floor: return 0, None
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
def run(starts, v):
    r = [evaluation(s, v) for s in starts]; done = [x for x in r if x[0] is not None]; ps = [x[1] for x in done if x[0] == 1]
    return dict(n=len(done), p=len(ps) / max(1, len(done)), med=S.median(ps) if ps else float('nan'))
MAIN = [d for d in ALLS if 20211126 <= d <= 20251031]; RECENT = [d for d in ALLS if 20251103 <= d <= 20260930]
VAR = ['LIVE', 'CAP25', 'CAP20', 'CAP15', 'W1100', 'S10', 'RISK800', 'RISK600']
say(); say(f'starts: MAIN {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}) · RECENT {len(RECENT)} ({RECENT[0]} → {RECENT[-1]}; about 2-3 independent windows)')
for name, lo in (('MAIN', 20211126), ('RECENT', 20251103)):
    X = F[(F.date >= lo) & (F.date <= (20251031 if name == 'MAIN' else 20261231))]
    say(f'  {name}: flags {len(X)} · stop ≤ 30: {100*(X.risk <= 30).mean():.0f} % · ≤ 25: {100*(X.risk <= 25).mean():.0f} % · ≤ 20: {100*(X.risk <= 20).mean():.0f} % · ≤ 15: {100*(X.risk <= 15).mean():.0f} % · before 11:00: {100*(X.m0 < 660).mean():.0f} %')
say(); say('variant   | MAIN pass  median sessions | RECENT pass  median sessions | vs LIVE (MAIN / RECENT) | rule')
R = {v: (run(MAIN, v), run(RECENT, v)) for v in VAR}; a0, b0 = R['LIVE']; win = []
for v in VAR:
    a, b = R[v]; okv = v != 'LIVE' and a['p'] - a0['p'] >= 0.05 and b['p'] - b0['p'] >= 0.05 and a['med'] <= a0['med'] + 5
    if okv: win.append(v)
    say(f"{v:<9} | {100*a['p']:4.0f}%      {a['med']:5.1f}          | {100*b['p']:4.0f}%        {b['med']:5.1f}          | {100*(a['p']-a0['p']):+4.0f} / {100*(b['p']-b0['p']):+4.0f} pts          | {'—' if v == 'LIVE' else 'RECOMMENDED' if okv else 'no'}")
say(); say('pass rate by start year: ' + ' · '.join(VAR))
for y in range(2021, 2027):
    st = [d for d in ALLS if d // 10000 == y and 20211126 <= d <= 20260930]
    if st: say(f'  {y} ({len(st):3d} starts): ' + ' · '.join(f"{100*run(st, v)['p']:3.0f}%" for v in VAR))
say(); say(f"VERDICT: {'PASS (' + ', '.join(win) + ')' if win else 'FAIL'} — {len(win)} of {len(VAR) - 1} levers beat the live evaluation rule by 5 points on both MAIN and RECENT starts")
open(OUT, 'w').write('\n'.join(L) + '\n')
