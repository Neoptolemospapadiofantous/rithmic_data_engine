#!/usr/bin/env python3
"""eval_trail.py — research/preregistered/2026-11-30_eval_trail.md. Read-only research.
The live evaluation (Tradeify Growth 50K rules) with a trailing stop on each flag: five rules. → out/eval_trail.txt"""
import os, statistics as S, numpy as np
PR = os.path.dirname(os.path.abspath(__file__)); OUT = f'{PR}/out/eval_trail.txt'
src = open(f'{PR}/eval_entry.py').read()                       # bars, paths, the list and the walk of eval_entry.py (everything above its report)
exec(src[:src.index("say('EVALUATION")].replace("os.makedirs(OD, exist_ok=True)", ""))
L.clear(); OUT = f'{PR}/out/eval_trail.txt'   # the exec above set OUT to eval_entry's
def trail_walk(P, M, fs, lim, kind, floor_stop):
    """→ favourable points at the exit, reason. P, M: points and their minutes from the entry (no exit). fs < 0 the initial stop, R = −fs."""
    R = -fs; stop = max(fs, floor_stop); best = 0.0; armed = False; n = len(P); i = 1
    if stop >= 0: return 0.0, 'stop'
    while i < n:
        j = i
        while j < n and M[j] == M[i]: j += 1                    # points i..j-1 = one minute
        for k in range(i, j):
            v = P[k]
            if v >= lim: return lim, 'target'
            if v <= stop: return (v if (k == i and i > 1 and M[i] != M[i - 1] and j - i == 4) else stop), 'stop'   # a bar opening through the stop fills at its open
        best = max(best, float(P[i:j].max())); cl = P[j - 1]
        if kind == 'A': stop = max(stop, best - 0.5 * R)
        elif kind == 'B': stop = max(stop, best - 1.0 * R)
        elif kind == 'C':
            armed = armed or cl >= R
            if armed: stop = max(stop, best - 0.5 * R)
        elif kind == 'D':
            armed = armed or cl >= 2 * R
            if armed: stop = max(stop, best - 1.0 * R)
        elif kind == 'E':
            armed = armed or cl >= R
            if armed: stop = max(stop, 0.0)
        i = j
    return float(P[-1]), 'eod'
def evaluation(start, FL, kind):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0
        for i in FL.byday.get(d, ())[:2]:
            r = FL.rows[i]; p = FL.P[i]
            if r.risk > 30: continue
            usd = 40.0
            if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
            else:
                need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP
                if kind == 'LIVE': f, why, _ = walk(p, max(r.fs, liq), min(r.ft, need))
                else: f, why = trail_walk(p, FL.M[i], r.fs, min(r.ft, need), kind, liq)
                pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and f <= liq + 1e-9 and liq > r.fs
            day += pnl
            if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1
            if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
        bal += day
        if bal <= floor: return 0, k - i0 + 1
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
STARTS = [d for d in ALLS if 20211126 <= d <= 20260930]; PER = {'MAIN': (20211126, 20251031), 'RECENT': (20251103, 20260930)}
def run(FL, kind):
    Rr = {s: evaluation(s, FL, kind) for s in STARTS}
    def stat(lo, hi):
        x = [Rr[s] for s in STARTS if lo <= s <= hi and Rr[s][0] is not None]; ps = [a[1] for a in x if a[0] == 1]
        return (len(ps) / max(1, len(x)), S.median(ps) if ps else float('nan'))
    o = {k: stat(*v) for k, v in PER.items()}; o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; return o
say('EVALUATION WITH A TRAILING STOP (Tradeify Growth 50K rules; NY flags with the pass exit; 1-minute bars, the stop moved after each completed bar)')
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv'); say(f'live list: {LV.parity()}')
BASE = run(LV, 'LIVE'); a0, b0 = BASE['MAIN'], BASE['RECENT']
say(f'LIVE: MAIN {100*a0[0]:.1f} % (median {a0[1]:.0f} sessions) · RECENT {100*b0[0]:.1f} % (median {b0[1]:.0f}) — 2026-11-30: 52 % / 48 %')
if not LV.valid or abs(100 * a0[0] - 52) > 1.5 or abs(100 * b0[0] - 48) > 1.5:
    say(); say('VERDICT: INVALID — the program does not reproduce the live rule (52 % / 48 %); nothing is judged'); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
NAMES = {'A': 'TR-A trail 0.5 R from the entry', 'B': 'TR-B trail 1 R', 'C': 'TR-C at +1 R: trail 0.5 R', 'D': 'TR-D at +2 R: trail 1 R', 'E': 'TR-E at +1 R: stop to entry'}
say(); say('per flag (taken flags, stop ≤ 30 pts, no account): net points · winners · share ending ≥ +50 pts')
def perflag(kind):
    o = []
    for nm, (lo, hi) in PER.items():
        x = []
        for r, p, m in zip(LV.rows, LV.P, LV.M):
            if not (lo <= r.date <= hi) or r.risk > 30 or p is None: continue
            f, why = (walk(p, r.fs, r.ft)[:2] if kind == 'LIVE' else trail_walk(p, m, r.fs, r.ft, kind, -1e9)); x.append(f - COST - (STOPSLIP if why == 'stop' else 0.0))
        x = np.array(x); o.append(f'{nm} {x.mean():+5.1f} pts · {100*(x > 0).mean():3.0f} % · {100*(x >= 50).mean():3.0f} %')
    return ' | '.join(o)
say(f"{'LIVE no trail':<32} | {perflag('LIVE')}")
for k, n in NAMES.items(): say(f'{n:<32} | {perflag(k)}')
say(); say('variant                          | MAIN pass, median sessions | RECENT | vs LIVE (MAIN / RECENT) | years ≥ LIVE | rule'); WIN = []
for k, n in NAMES.items():
    r = run(LV, k); a, b = r['MAIN'], r['RECENT']; da, db = 100 * (a[0] - a0[0]), 100 * (b[0] - b0[0]); yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027))
    ok = da >= 5 and db >= 5 and a[1] <= a0[1] + 5 and b[1] <= b0[1] + 5 and yrs >= 4
    if ok: WIN.append(n)
    say(f"{n:<32} | {100*a[0]:4.0f}% {a[1]:5.1f} | {100*b[0]:4.0f}% {b[1]:5.1f} | {da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs | {'RECOMMENDED' if ok else 'no'}")
say(); say(f"VERDICT: {'PASS (' + '; '.join(WIN) + ')' if WIN else 'FAIL'} — {len(WIN)} of {len(NAMES)} trailing rules beat the live evaluation rule (≥ +5 points MAIN and RECENT, median sessions, 4 of 5 years)")
open(OUT, 'w').write('\n'.join(L) + '\n')
