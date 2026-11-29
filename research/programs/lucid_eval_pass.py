#!/usr/bin/env python3
"""lucid_eval_pass.py — research/preregistered/2026-11-29_lucid_eval_pass.md. Read-only research.
Lucid Pro 50K evaluation pass rate and speed: 2 NQ flags alone vs flags + the 10:00 hold / gap retest / cascade. → out/lucid_eval_pass.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); PO = f'{PR}/out'; OUT = f'{PO}/lucid_eval_pass.txt'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'
ROOM, LOCK, TARGET, DLL = 2000.0, 100.0, 3000.0, 1200.0
L = []
def say(s=''): print(s, flush=True); L.append(s)

F = pd.read_csv(f'{PO}/flags_abkcfg_trades_filled.csv', header=None).iloc[:, :12]
F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
FL = pd.DataFrame({'date': F.date.astype(int), 'm': F.hhmm.str.slice(0, 2).astype(int) * 60 + F.hhmm.str.slice(3, 5).astype(int),
                   'usd': (F.pts - 0.25 - 0.25 - 0.25 * (F.reason == 'stop')) * 40.0})
def leg(path):
    T = pd.read_csv(path); T = T[T.stop_pts > 0]
    return pd.DataFrame({'date': T.date.astype(int), 'm': (T.entry_epoch.astype(np.int64) % 86400) // 60,
                         'pts': T.gross_pts - 0.25 - 0.50, 'stop': T.stop_pts})
LEGS = {'hold': leg(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'), 'gap': leg(f'{C}/out_filled/reports/gap_or_retest__full.wf_trades.csv'),
        'cascade': leg(f'{C}/out_filled/reports/so_cascade__full.wf_trades.csv')}
def sized(k, risk):
    T = LEGS[k]; mnq = np.clip(np.round(risk / (T.stop * 2.0)), 1, 40)
    return pd.DataFrame({'date': T.date, 'm': T.m, 'usd': T.pts * 2.0 * mnq})
BOOKS = {'E0 flags 2 NQ only (plan)': {}, 'E1 + hold $600': {'hold': 600}, 'E2 + gap $600': {'gap': 600},
         'E3 + hold $600 + gap $600': {'hold': 600, 'gap': 600}, 'E4 + hold + gap + cascade $600': {'hold': 600, 'gap': 600, 'cascade': 600},
         'E5 + hold $300 + gap $300': {'hold': 300, 'gap': 300}}
SESS = sorted(set(FL.date) | set().union(*[set(t.date) for t in LEGS.values()])); SESS = [d for d in SESS if 20200101 <= d <= 20261105]
IDX = {d: i for i, d in enumerate(SESS)}
MAIN = [d for d in SESS if 20211126 <= d <= 20251105]; ERA1 = [d for d in MAIN if d <= 20231231]; ERA2 = [d for d in MAIN if d >= 20240101]
UNSEEN = [d for d in SESS if 20200102 <= d <= 20211125]

def day_lists(book):
    parts = [FL] + [sized(k, r) for k, r in book.items()]
    A = pd.concat(parts, ignore_index=True).sort_values(['date', 'm'], kind='stable')
    return {int(d): g.usd.tolist() for d, g in A.groupby('date')}

def evaluation(start, days):
    """→ ('pass'|'fail'|'open', sessions used, failed on a daily-limit day)"""
    bal = 0.0; floor = -ROOM
    for n, d in enumerate(SESS[IDX[start]:], 1):
        day = 0.0; hit = False
        for u in days.get(d, ()):
            day += u
            if day <= -DLL: day = -DLL; hit = True; break
            if bal + day >= TARGET: return 'pass', n, False
        bal += day
        if bal <= floor: return 'fail', n, hit
        floor = max(floor, min(bal - ROOM, LOCK))
    return 'open', None, False

def run(starts, days):
    r = [evaluation(s, days) for s in starts]; n = len(r)
    ps = [x[1] for x in r if x[0] == 'pass']; fl = [x for x in r if x[0] == 'fail']
    return dict(p=len(ps) / n, f=len(fl) / n, o=sum(1 for x in r if x[0] == 'open') / n, med=S.median(ps) if ps else float('nan'),
                q75=float(np.percentile(ps, 75)) if ps else float('nan'), dll=(sum(1 for x in fl if x[2]) / len(fl)) if fl else 0.0)

say('LUCID PRO 50K EVALUATION — PASS RATE AND SPEED (2 NQ flags alone vs flags + steadier trades; 1 tick slip; daily limit $1,200)')
say(f'starts: main {len(MAIN)} ({MAIN[0]} → {MAIN[-1]}; 2021-23 {len(ERA1)}, 2024-25 {len(ERA2)}) · unseen 2020-21 {len(UNSEEN)}')
res = {}; base = None
say(); say('book                              | pass  fail  open | median / p75 sessions to pass | evals per pass | cost per pass $50 / $103.20 | fails on a daily-limit day | 2021-23 | 2024-25 | unseen 2020-21')
for b, cfg in BOOKS.items():
    days = day_lists(cfg); m = run(MAIN, days); e1 = run(ERA1, days); e2 = run(ERA2, days); u = run(UNSEEN, days)
    epp = 1 / m['p'] if m['p'] > 0 else float('inf')
    say(f"{b:<33} | {100*m['p']:3.0f}% {100*m['f']:4.0f}% {100*m['o']:4.0f}% | {m['med']:5.0f} / {m['q75']:4.0f}                   | {epp:5.2f}          | "
        f"${50*epp:4.0f} / ${103.2*epp:4.0f}                | {100*m['dll']:3.0f} %                      | {100*e1['p']:3.0f}%    | {100*e2['p']:3.0f}%    | {100*u['p']:3.0f}%")
    cur = dict(m=m, e1=e1, e2=e2)
    if base is None: base = cur; continue
    c1 = m['p'] - base['m']['p'] >= 0.05; c2 = all(cur[k]['p'] - base[k]['p'] >= -0.03 for k in ('e1', 'e2')); c3 = m['med'] <= base['m']['med'] + 5
    res[b] = (c1, c2, c3)
say()
for b, (c1, c2, c3) in res.items():
    say(f"  {b:<33} 1 pass rate +≥5 pts {'ok' if c1 else 'NO'} · 2 no era −>3 pts {'ok' if c2 else 'NO'} · 3 not >5 sessions slower {'ok' if c3 else 'NO'} → {'PASS' if all((c1, c2, c3)) else 'FAIL'}")
ok = [b for b, v in res.items() if all(v)]
say(); say(f"VERDICT: {'PASS (' + ', '.join(ok) + ')' if ok else 'FAIL'} — {len(ok)} of {len(res)} evaluation books pass Lucid Pro 50K more often than 2 NQ flags alone")
open(OUT, 'w').write('\n'.join(L) + '\n')
