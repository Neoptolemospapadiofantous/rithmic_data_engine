#!/usr/bin/env python3
"""lucid_eval_second_flag.py — research/preregistered/2026-11-29_lucid_eval_second_flag.md. Read-only research.
Lucid Pro 50K evaluation, 2 NQ flags with the pass exit: is the second flag of the day worth taking after the first one lost / won?
lucid_eval_pass_exit.py's code is executed unchanged up to its account loop. → out/lucid_eval_second_flag.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); PO = f'{PR}/out'; OUT = f'{PO}/lucid_eval_second_flag.txt'
src = open(f'{PR}/lucid_eval_pass_exit.py').read().split('BYDAY = {}')[0]
ns = {'__file__': f'{PR}/lucid_eval_pass_exit.py'}
exec(compile(src, 'lucid_eval_pass_exit.py[replay code]', 'exec'), ns)
F, PATH, walk, DAYS, ALLS, AIDX, L = ns['F'], ns['PATH'], ns['walk'], ns['DAYS'], ns['ALLS'], ns['AIDX'], ns['L']
ROOM, LOCK, TARGET, DLL, USD = ns['ROOM'], ns['LOCK'], ns['TARGET'], ns['DLL'], ns['USD']
def say(s=''): print(s, flush=True); L.append(s)
BYDAY = {}
for i, r in enumerate(F.itertuples()):
    if r.risk <= 30: BYDAY.setdefault(r.date, []).append(i)
FL = list(F.itertuples())
def evaluation(start, rule):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for d in ALLS[i0:]:
        day = 0.0; first = None
        for n, i in enumerate(BYDAY.get(d, ())):
            if n >= 1 and (rule == 'R3' or (rule == 'R1' and first < 0) or (rule == 'R2' and first > 0)): break
            r = FL[i]; p = PATH[i]
            if p is None: pnl = (r.pts - 0.5 - 0.25 * (r.reason == 'stop')) * USD; liqd = False
            else:
                need = (TARGET - bal - day) / USD + 0.5; liq = (-DLL - day) / USD + 0.75
                f, why = walk(p, r.fs, r.ft, need, liq, None)
                pnl = (f - 0.5 - (0.25 if why in ('stop', 'liq') else 0.0)) * USD; liqd = why == 'liq'
            if first is None: first = pnl
            day += pnl
            if bal + day >= TARGET - 1e-6: return 1, AIDX[d] - i0 + 1
            if day <= -DLL + 1e-6 or liqd: day = max(day, -DLL) if not liqd else -DLL; break
        bal += day
        if bal <= floor: return 0, None
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
def run(starts, rule):
    r = [evaluation(s, rule) for s in starts]; done = [x for x in r if x[0] is not None]; ps = [x[1] for x in done if x[0] == 1]
    return dict(p=len(ps) / len(done), med=S.median(ps) if ps else float('nan'))
NAMES = {'B': 'B the plan: up to 2 flags a day', 'R1': 'R1 no second flag after a loss', 'R2': 'R2 no second flag after a win', 'R3': 'R3 one flag a day'}
MAIN = [d for d in ALLS if 20211126 <= d <= 20251105]; RECENT = [d for d in ALLS if 20250102 <= d <= 20260930]
say(); say('LUCID PRO 50K EVALUATION — THE SECOND FLAG AFTER THE FIRST ONE\'S RESULT (2 NQ, skip stop > 30 pts, exit at the pass)')

# no verdict: the second flag on the full list, net of $5 + 1 tick each way (+1 more on a stop)
A = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]
A.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
A['net'] = A.pts - 0.5 - 0.25 * (A.reason == 'stop'); A['R'] = A.net / (A.entry - A.stop).abs().clip(lower=0.25); A['n'] = A.groupby('date').cumcount()
first = A[A.n == 0].set_index('date').net; sec = A[A.n == 1].copy(); sec['first'] = sec.date.map(first)
say('the second flag of the day, full list (no verdict) — net R, net points, winners, count:')
for p, (lo, hi) in {'2010-19': (20100101, 20191231), '2020-24': (20200101, 20241231), '2025-26': (20250101, 20261231)}.items():
    w = sec[(sec.date >= lo) & (sec.date <= hi)]; f1 = A[(A.n == 0) & (A.date >= lo) & (A.date <= hi)]; bits = [f'first flag {f1.R.mean():+.2f} R ({f1.net.mean():+.1f} pts, win {100*(f1.net > 0).mean():.0f} %, n {len(f1)})']
    for lab, g in (('after a LOSS', w[w['first'] < 0]), ('after a WIN', w[w['first'] > 0])):
        bits.append(f'second {lab} {g.R.mean():+.2f} R ({g.net.mean():+.1f} pts, win {100*(g.net > 0).mean():.0f} %, n {len(g)})')
    say(f'  {p}: ' + ' · '.join(bits))
say(); say(f'starts: MAIN {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}) · RECENT {len(RECENT)} ({RECENT[0]} → {RECENT[-1]})')
say('arm                               | MAIN pass  median sessions | RECENT pass  median')
R = {}
for k in NAMES:
    R[k] = (run(MAIN, k), run(RECENT, k)); a, b = R[k]
    say(f"{NAMES[k]:<33} | {100*a['p']:4.0f}%      {a['med']:3.0f}           | {100*b['p']:4.0f}%        {b['med']:3.0f}")
say(); say('pass rate by start year: ' + ' · '.join(NAMES))
for y in range(2021, 2027):
    st = [d for d in ALLS if d // 10000 == y and 20211126 <= d <= 20260930]
    if st: say(f'  {y} ({len(st):3d} starts): ' + ' · '.join(f"{100*run(st, k)['p']:3.0f}%" for k in NAMES))
say(); win = []
for k in list(NAMES)[1:]:
    a, b = R[k]; a0, b0 = R['B']; c1 = a['p'] - a0['p'] >= 0.03 and b['p'] - b0['p'] >= 0.03; c2 = a['med'] <= a0['med'] + 5
    if c1 and c2: win.append(NAMES[k])
    say(f"  {NAMES[k]:<33} pass rate vs B: MAIN {100*(a['p']-a0['p']):+.0f} pts · RECENT {100*(b['p']-b0['p']):+.0f} pts {'ok' if c1 else 'NO'} · speed {'ok' if c2 else 'NO'} → {'PASS' if c1 and c2 else 'FAIL'}")
say(); say(f"VERDICT: {'PASS (' + '; '.join(win) + ')' if win else 'FAIL'} — {len(win)} of 3 second-flag rules pass the Lucid Pro 50K evaluation more often than the plan")
open(OUT, 'w').write('\n'.join(L) + '\n')
