#!/usr/bin/env python3
"""eval_state_rules.py — research/preregistered/2026-11-30_eval_state_rules.md. Read-only research.
The live evaluation (Tradeify Growth 50K rules) with decisions taken while the flag trade is open: stalling, giving back, slow start,
failed break, losing VWAP, the clock, distance to the pass. → out/eval_state_rules.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_entry.py').read()                       # bars, paths, the list and the walk of eval_entry.py (everything above its report)
exec(src[:src.index("say('EVALUATION")].replace("os.makedirs(OD, exist_ok=True)", ""))
L.clear(); OUT = f'{PR}/out/eval_state_rules.txt'             # the exec above set OUT to eval_entry's

# session VWAP from 09:30, per day: minutes and VWAP after each completed bar
V = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(6), names=['t', 'o', 'h', 'l', 'c', 'v'])
V = V[V.t >= 1635724800]; V['m'] = (V.t % 86400) // 60; V = V[(V.m >= 570) & (V.m <= 955)]
dv = pd.to_datetime(V.t, unit='s'); V['d'] = (dv.dt.year * 10000 + dv.dt.month * 100 + dv.dt.day).astype(int)
V['pv'] = (V.h + V.l + V.c) / 3 * V.v; VW = {}
for d, g in V.groupby('d'):
    if int(d) in DAYS: cv = g.v.cumsum().values; VW[int(d)] = (g.m.values, np.where(cv > 0, g.pv.cumsum().values / np.maximum(cv, 1e-9), g.c.values))
del V
def vwap_at(d, m):
    mm, vv = VW[d]; i = np.searchsorted(mm, m, side='right') - 1; return vv[i] if i >= 0 else np.nan

def state_walk(P, M, fs, lim, rule, floor_stop, need, vfav):
    """→ favourable points at the exit, reason. P, M: points and their minutes from the entry (no exit). fs < 0 the flag stop, R = −fs.
    need: points the account needs at the entry (rule 7). vfav(m): session VWAP after minute m, in favourable points from the entry."""
    kind = rule[0]; R = -fs; stop = max(fs, floor_stop); best = 0.0; n = len(P); i = 1; m_ent = M[0]; m_high = m_ent
    armed = False; out_next = False; checked = False
    if stop >= 0: return 0.0, 'stop'
    vw_ok = True
    if kind == 'vwap': v0 = vfav(m_ent - 1); vw_ok = (v0 == v0) and v0 <= 0      # entry above VWAP (long) / below (short)
    while i < n:
        j = i
        while j < n and M[j] == M[i]: j += 1                    # points i..j-1 = one minute
        if out_next: return float(P[i]), 'stop'                 # market exit at this bar's open
        for k in range(i, j):
            v = P[k]
            if v >= lim: return lim, 'target'
            if v <= stop: return (v if (k == i and i > 1 and M[i] != M[i - 1] and j - i == 4) else stop), 'stop'   # a bar opening through the stop fills at its open
        hi = float(P[i:j].max()); cl = float(P[j - 1]); mnow = int(M[i]); el = mnow - m_ent
        if hi > best + 1e-9: best = hi; m_high = mnow
        if kind == 'stall_exit':
            if best >= R and mnow - m_high >= rule[1]: out_next = True
        elif kind == 'stall_trail':
            armed = armed or (best >= R and mnow - m_high >= rule[1])
            if armed: stop = max(stop, best - 0.5 * R)
        elif kind == 'giveback':
            if best >= rule[1] * R and cl <= 0.5 * best: out_next = True
        elif kind == 'slow':
            if not checked and el >= rule[1]:
                checked = True
                if best < 0.5 * R: out_next = True
        elif kind == 'close_half':
            if cl <= -0.5 * R: out_next = True
        elif kind == 'first_bar':
            if not checked:
                checked = True
                if cl < 0: out_next = True
        elif kind == 'vwap':
            if vw_ok and best >= rule[1] * R:
                vv = vfav(mnow)
                if vv == vv and cl < vv: out_next = True
        elif kind == 'clock_trail':
            if mnow >= rule[1]: stop = max(stop, best - rule[2] * R)
        elif kind == 'clock_cut':
            if not checked and mnow >= rule[1]:
                checked = True
                if cl < 0: out_next = True
        elif kind == 'pass_lock':
            armed = armed or cl >= rule[1] * need
            if armed: stop = max(stop, 0.5 * best)
        elif kind == 'pass_be':
            armed = armed or cl >= rule[1] * need
            if armed: stop = max(stop, 0.0)
        i = j
    return float(P[-1]), 'eod'

def one(FL, i, rule, lim, liq, need):
    r = FL.rows[i]; p = FL.P[i]
    if rule is None: f, why, _ = walk(p, max(r.fs, liq), lim); return f, why
    return state_walk(p, FL.M[i], r.fs, lim, rule, liq, need, lambda m: r.s * (vwap_at(r.date, m) - r.entry))
def evaluation(start, FL, rule):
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
                f, why = one(FL, i, rule, min(r.ft, need), liq, need)
                pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and f <= liq + 1e-9 and liq > r.fs
            day += pnl
            if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1
            if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
        bal += day
        if bal <= floor: return 0, k - i0 + 1
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
STARTS = [d for d in ALLS if 20211126 <= d <= 20260930]; PER = {'MAIN': (20211126, 20251031), 'RECENT': (20251103, 20260930)}
def run(FL, rule):
    Rr = {s: evaluation(s, FL, rule) for s in STARTS}
    def stat(lo, hi):
        x = [Rr[s] for s in STARTS if lo <= s <= hi and Rr[s][0] is not None]; ps = [a[1] for a in x if a[0] == 1]
        return (len(ps) / max(1, len(x)), S.median(ps) if ps else float('nan'))
    o = {k: stat(*v) for k, v in PER.items()}; o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; return o
say('EVALUATION WITH DECISIONS TAKEN WHILE THE TRADE IS OPEN (Tradeify Growth 50K rules; NY flags with the pass exit; rules read at each 1-minute close)')
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv'); say(f'live list: {LV.parity()}')
BASE = run(LV, None); a0, b0 = BASE['MAIN'], BASE['RECENT']
say(f'LIVE: MAIN {100*a0[0]:.1f} % (median {a0[1]:.0f} sessions) · RECENT {100*b0[0]:.1f} % (median {b0[1]:.0f}) — 2026-11-30: 52 % / 48 %')
if not LV.valid or abs(100 * a0[0] - 52) > 1.5 or abs(100 * b0[0] - 48) > 1.5:
    say(); say('VERDICT: INVALID — the program does not reproduce the live rule (52 % / 48 %); nothing is judged'); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
RULES = [('1 stalled 5 min after +1 R: exit', ('stall_exit', 5)), ('1 stalled 10 min after +1 R: exit', ('stall_exit', 10)),
         ('1 stalled 5 min after +1 R: trail 0.5 R', ('stall_trail', 5)), ('1 stalled 10 min after +1 R: trail 0.5 R', ('stall_trail', 10)),
         ('2 gave back half after +1 R: exit', ('giveback', 1.0)), ('2 gave back half after +2 R: exit', ('giveback', 2.0)),
         ('3 not +0.5 R within 5 min: exit', ('slow', 5)), ('3 not +0.5 R within 10 min: exit', ('slow', 10)),
         ('4 close at −0.5 R or worse: exit', ('close_half',)), ('4 entry bar closes below entry: exit', ('first_bar',)),
         ('5 close on the wrong side of VWAP: exit', ('vwap', 0.0)), ('5 the same, only after +1 R', ('vwap', 1.0)),
         ('6 open at 11:30: trail 0.5 R', ('clock_trail', 690, 0.5)), ('6 open at 11:30: trail 1 R', ('clock_trail', 690, 1.0)),
         ('6 open at 12:00: trail 1 R', ('clock_trail', 720, 1.0)), ('6 below entry at 11:30: exit', ('clock_cut', 690)),
         ('7 at 50 % of the pass: lock half the peak', ('pass_lock', 0.5)), ('7 at 75 % of the pass: lock half the peak', ('pass_lock', 0.75)),
         ('7 at 50 % of the pass: stop to entry', ('pass_be', 0.5))]
def perflag(rule):
    o = []
    for nm, (lo, hi) in PER.items():
        x = []
        for i, (r, p) in enumerate(zip(LV.rows, LV.P)):
            if not (lo <= r.date <= (20261127 if nm == 'RECENT' else hi)) or r.risk > 30 or p is None: continue
            f, why = one(LV, i, rule, r.ft, -1e9, 75.0 + PAD); x.append(f - COST - (STOPSLIP if why == 'stop' else 0.0))
        x = np.array(x); o.append(f'{nm} {x.mean():+5.1f} pts · {100*(x > 0).mean():3.0f} % · {100*(x >= 50).mean():3.0f} %')
    return ' | '.join(o)
say(); say('per flag (taken flags, stop ≤ 30 pts, no account, the flag\'s own target): net points · share positive · share ending ≥ +50 pts')
say(f"{'LIVE':<42} | {perflag(None)}")
for n_, r_ in RULES: say(f'{n_:<42} | {perflag(r_)}')
say(); say(f"{'variant':<42} | MAIN pass, median sessions | RECENT | vs LIVE (MAIN / RECENT) | years ≥ LIVE | rule")
WIN = []
for n_, r_ in RULES:
    r = run(LV, r_); a, b = r['MAIN'], r['RECENT']; da, db = 100 * (a[0] - a0[0]), 100 * (b[0] - b0[0])
    yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027))
    ok = da >= 5 and db >= 5 and a[1] <= a0[1] + 5 and b[1] <= b0[1] + 5 and yrs >= 4
    if ok: WIN.append(n_)
    say(f"{n_:<42} | {100*a[0]:4.0f}% {a[1]:5.1f} | {100*b[0]:4.0f}% {b[1]:5.1f} | {da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs | {'RECOMMENDED' if ok else 'no'}")
say()
say(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of ' + str(len(RULES)) + ' — ' + '; '.join(WIN) if WIN else 'FAIL 0 of ' + str(len(RULES))} "
    f"(bar: +5 points on MAIN and RECENT, median sessions ≤ LIVE + 5, ≥ LIVE in 4 of 5 start years)")
open(OUT, 'w').write('\n'.join(L) + '\n')
