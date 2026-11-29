#!/usr/bin/env python3
"""lucid_eval_pass_exit.py — research/preregistered/2026-11-29_lucid_eval_pass_exit.md. Read-only research.
Lucid Pro 50K evaluation on 2 NQ flags, each flag replayed minute by minute: the plan's exit vs closing the trade at the pass, with and
without a trail; the daily limit is checked inside the trade. → out/lucid_eval_pass_exit.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); PO = f'{PR}/out'; OUT = f'{PO}/lucid_eval_pass_exit.txt'
CACHE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/cache/NQ.csv'
ROOM, LOCK, TARGET, DLL, USD = 2000.0, 100.0, 3000.0, 1200.0, 40.0
L = []
def say(s=''): print(s, flush=True); L.append(s)

# ---------- bars, RTH, 2021-11 → ----------
B = pd.read_csv(CACHE, header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
B = B[B.t >= 1635724800]                                    # 2021-11-01 (NY wall-clock epochs)
B['m'] = (B.t % 86400) // 60; B = B[(B.m >= 570) & (B.m <= 955)]
dt = pd.to_datetime(B.t, unit='s'); B['d'] = (dt.dt.year * 10000 + dt.dt.month * 100 + dt.dt.day).astype(int); B = B[dt.dt.weekday < 5]
DAYS = {int(d): g[['m', 'o', 'h', 'l', 'c']].values for d, g in B.groupby('d')}
ALLS = sorted(d for d, a in DAYS.items() if len(a) >= 200); AIDX = {d: i for i, d in enumerate(ALLS)}

F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
F['date'] = F.date.astype(int); F = F[F.date.isin(DAYS)].reset_index(drop=True)
F['m0'] = F.hhmm.str.slice(0, 2).astype(int) * 60 + F.hhmm.str.slice(3, 5).astype(int); F['s'] = np.where(F.side == 'LONG', 1, -1)
F['risk'] = (F.entry - F.stop).abs()

def fav_path(row):
    """favourable-points path after the entry: [0, f1, f2, …] (f = side × (price − entry)); None when the entry cannot be found"""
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
            if out is None and s * (o - E) >= 0 and m == row.m0: out = [0.0] + [s * (q - E) for q in pp]   # opened through the trigger
            continue
        if m >= 955: out.append(s * (o - E)); break
        out += [s * (q - E) for q in pp]
    return out

def walk(P, fs, ft, need=None, liq=-1e9, trail=None):
    """→ (exit f, reason). Stops: the flag's stop, a trail, the daily-limit liquidation. Limits: target, pass-exit."""
    stop = max(fs, liq); best = 0.0; R = -fs
    for a, b in zip(P[:-1], P[1:]):
        if b < a:
            if a <= stop: return a, ('liq' if stop == liq and liq > fs else 'stop')
            if b <= stop: return stop, ('liq' if stop == liq and liq > fs else 'stop')
        elif b > a:
            lim = ft if need is None else min(ft, need)
            if a >= lim: return a, ('pass' if need is not None and lim == need else 'target')
            if b >= lim: return lim, ('pass' if need is not None and lim == need else 'target')
            best = max(best, b)
            if trail == 'T1' and best >= 30: stop = max(stop, 0.0)
            elif trail == 'T2' and best >= 30: stop = max(stop, best - 30)
            elif trail == 'T3' and best >= R: stop = max(stop, best - R)
    return P[-1], 'eod'

PATH = [fav_path(r) for r in F.itertuples()]
F['fs'] = F.s * (F.stop - F.entry); F['ft'] = F.s * (F.tgt - F.entry)
plain = [walk(p, r.fs, r.ft) if p else (None, 'nopath') for p, r in zip(PATH, F.itertuples())]
F['pf'] = [x[0] for x in plain]; F['pr'] = [x[1] for x in plain]
ok = F.pr != 'nopath'; same = (F.pr[ok] == F.reason[ok]).mean(); dmean = abs((F.pf[ok] - F.pts[ok]).mean())
say('LUCID PRO 50K EVALUATION — EXIT AT THE PASS, AND A TRAIL (2 NQ flags, skip stop > 30 pts, each flag replayed on 1-minute bars)')
say(f'parity of the plain rule vs the list, flags since 2021-11: {len(F)} flags · path found {int(ok.sum())} ({100*ok.mean():.1f} %) · same exit reason {100*same:.1f} % · '
    f'mean points replay {F.pf[ok].mean():+.2f} vs list {F.pts[ok].mean():+.2f} (difference {dmean:.2f})')
valid = same >= 0.95 and dmean <= 0.5
if not valid:
    say(); say(pd.crosstab(F.reason[ok], F.pr[ok]).to_string())
    say(); say('VERDICT: INVALID — the minute replay does not reproduce the list closely enough (need same reason ≥ 95 %, mean within 0.5 pt); no exit is judged')
    open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
mfe = np.array([max(p) if p else np.nan for p in PATH])
# MFE before the plain exit: recompute up to the exit point
def mfe_before(p, r):
    if not p: return np.nan
    best = 0.0
    for a, b in zip(p[:-1], p[1:]):
        if b < a and (a <= r.fs or b <= r.fs): break
        if b > a:
            if b >= r.ft: best = max(best, r.ft); break
            best = max(best, b)
    return best
F['mfe'] = [mfe_before(p, r) for p, r in zip(PATH, F.itertuples())]
T = F[(F.risk <= 30) & ok]
say('flags taken (stop ≤ 30 pts) by list exit · how many were at least +75 points ahead before that exit:')
for k, g in T.groupby('reason'): say(f'  {k:<7} {len(g):4d} flags · reached +75 pts open: {int((g.mfe >= 75).sum()):3d} ({100*(g.mfe >= 75).mean():.1f} %) · reached +37.5: {int((g.mfe >= 37.5).sum())}')

BYDAY = {}
for i, r in enumerate(F.itertuples()):
    if r.risk <= 30: BYDAY.setdefault(r.date, []).append(i)
FL = list(F.itertuples())
def evaluation(start, mode):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for d in ALLS[i0:]:
        day = 0.0
        for i in BYDAY.get(d, ()):
            r = FL[i]; p = PATH[i]
            if p is None:                                         # no minute path: the list's closed result
                pnl = (r.pts - 0.5 - 0.25 * (r.reason == 'stop')) * USD; liqd = False
            else:
                need = None if mode == 'A' else (TARGET - bal - day) / USD + 0.5
                liq = (-DLL - day) / USD + 0.75
                f, why = walk(p, r.fs, r.ft, need, liq, None if mode in ('A', 'B') else mode)
                pnl = (f - 0.5 - (0.25 if why in ('stop', 'liq') else 0.0)) * USD; liqd = why == 'liq'
            day += pnl
            if bal + day >= TARGET - 1e-6: return 1, AIDX[d] - i0 + 1, False
            if day <= -DLL + 1e-6 or liqd: day = max(day, -DLL) if not liqd else -DLL; break
        bal += day
        if bal <= floor: return 0, None, False
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None, False
def run(starts, mode):
    r = [evaluation(s, mode) for s in starts]; done = [x for x in r if x[0] is not None]; ps = [x[1] for x in done if x[0] == 1]
    return dict(p=len(ps) / len(done), med=S.median(ps) if ps else float('nan'), q75=float(np.percentile(ps, 75)) if ps else float('nan'))
MAIN = [d for d in ALLS if 20211126 <= d <= 20251105]; RECENT = [d for d in ALLS if 20250102 <= d <= 20260930]
NAMES = {'A': 'A the plan (target 2 × pole)', 'B': 'B + exit at the pass', 'T1': 'T1 B + stop to entry at +30 pts', 'T2': 'T2 B + trail 30 pts after +30', 'T3': 'T3 B + trail 1 R after +1 R'}
say(); say(f'starts: MAIN {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}) · RECENT {len(RECENT)} ({RECENT[0]} → {RECENT[-1]}; ≈ 4-6 independent windows)')
say('exit                              | MAIN pass  median / p75 sessions  evals per pass | RECENT pass  median  evals per pass')
R = {}
for k in NAMES:
    R[k] = (run(MAIN, k), run(RECENT, k)); a, b = R[k]
    say(f"{NAMES[k]:<33} | {100*a['p']:4.0f}%      {a['med']:3.0f} / {a['q75']:3.0f}               {1/a['p']:.2f}           | {100*b['p']:4.0f}%        {b['med']:3.0f}     {1/b['p']:.2f}")
say(); say('pass rate by start year: ' + ' · '.join(NAMES[k].split(' ')[0] for k in NAMES))
for y in range(2021, 2027):
    st = [d for d in ALLS if d // 10000 == y and 20211126 <= d <= 20260930]
    if st: say(f'  {y} ({len(st):3d} starts): ' + ' · '.join(f"{100*run(st, k)['p']:3.0f}%" for k in NAMES))
say(); win = []
for k in list(NAMES)[1:]:
    a, b = R[k]; a0, b0 = R['A']; c1 = a['p'] - a0['p'] >= 0.03 and b['p'] - b0['p'] >= 0.03; c2 = a['med'] <= a0['med'] + 5
    if c1 and c2: win.append(NAMES[k])
    say(f"  {NAMES[k]:<33} pass rate vs A: MAIN {100*(a['p']-a0['p']):+.0f} pts · RECENT {100*(b['p']-b0['p']):+.0f} pts {'ok' if c1 else 'NO'} · speed {'ok' if c2 else 'NO'} → {'PASS' if c1 and c2 else 'FAIL'}")
say(); say(f"VERDICT: {'PASS (' + '; '.join(win) + ')' if win else 'FAIL'} — {len(win)} of 4 exits pass the Lucid Pro 50K evaluation more often than the plan's exit")
open(OUT, 'w').write('\n'.join(L) + '\n')
