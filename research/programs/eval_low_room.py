#!/usr/bin/env python3
"""eval_low_room.py — research/preregistered/2026-12-01_eval_low_room.md. Read-only research.
The live evaluation started from where the account stands (balance −$1,165.30, $834.70 of room, $4,165.30 to make): stop limit, size,
in-trade rules and banking. Shared code of eval_state_rules.py unchanged. → out/eval_low_room.txt"""
import os, statistics as S, numpy as np
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_state_rules.py').read()
src = src[:src.index("say('EVALUATION WITH DECISIONS")]
a = "exec(src[:src.index(\"say('EVALUATION\")]"; assert src.count(a) == 1
exec(src.replace("src = open(f'{PR}/eval_entry.py').read()", "src = open(f'{PR}/eval_entry.py').read(); PR_ = PR").replace("eval_state_rules.txt", "eval_low_room.txt"))
L.clear(); OUT = f'{PR}/out/eval_low_room.txt'
BAL0 = -1165.30

def ev(start, FL, v, bal0):
    """v: dict(cap, q ('room' = size to the room), rule, bank). → (1 / 0 / None, sessions, died on the first losing day)"""
    bal = bal0; floor = -ROOM; i0 = AIDX[start]; cap = v.get('cap', 30.0); rule = v.get('rule'); bank = v.get('bank'); lost = 0
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0
        for i in FL.byday.get(d, ())[:2]:
            r = FL.rows[i]; p = FL.P[i]
            if cap is not None and r.risk > cap: continue
            q = v.get('q', 20)
            if q == 'room':
                q = min(20, int((bal + day - floor - 50.0) // ((r.risk + COST + STOPSLIP) * 2.0)))
                if q < 1: continue
            usd = 2.0 * q
            if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
            else:
                need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP; lim = min(r.ft, need)
                if bank is not None and bal + day - floor < 1000.0: lim = min(lim, bank)
                f, why = one(FL, i, rule, lim, liq, need)
                pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and f <= liq + 1e-9 and liq > r.fs
            day += pnl
            if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1, 0
            if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
        if day < 0: lost += 1
        bal += day
        if bal <= floor: return 0, k - i0 + 1, int(lost == 1)
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None, 0
H = 40   # amendment 1: an attempt counts as a pass only when it passes within H sessions; every start is in the denominator
def run2(FL, v, bal0=BAL0):
    Rr = {s: ev(s, FL, v, bal0) for s in STARTS}
    def stat(lo, hi):
        x = [Rr[s] for s in STARTS if lo <= s <= hi]; ps = [a[1] for a in x if a[0] == 1 and a[1] <= H]
        dead = sum(1 for a in x if a[0] == 0 and a[1] <= H); n = max(1, len(x))
        return (len(ps) / n, S.median(ps) if ps else float('nan'), sum(a[2] for a in x) / n, dead / n, 1 - (len(ps) + dead) / n)
    o = {k: stat(*w) for k, w in PER.items()}; o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; return o

say('THE EVALUATION FROM WHERE THE ACCOUNT STANDS — balance −$1,165.30, room $834.70, $4,165.30 to make (Tradeify Growth 50K rules; NY flags; 1-minute paths)')
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv'); say(f'live list: {LV.parity()}')
def fresh(lo, hi):
    x = [ev(s, LV, {}, 0.0)[0] for s in STARTS if lo <= s <= hi]; x = [a for a in x if a is not None]; return 100 * sum(x) / max(1, len(x))
F0 = {k: fresh(*w) for k, w in PER.items()}; say(f"check, fresh start, live rule, finished attempts: MAIN {F0['MAIN']:.1f} % · RECENT {F0['RECENT']:.1f} % — must be 52 % / 48 %")
if not LV.valid or abs(F0['MAIN'] - 52) > 1.5 or abs(F0['RECENT'] - 48) > 1.5:
    say(); say('VERDICT: INVALID — the program does not reproduce the live rule from a fresh start (52 % / 48 %); nothing is judged'); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
BASE = run2(LV, {}); a0, b0 = BASE['MAIN'], BASE['RECENT']
HDR = f"{'variant':<52} | MAIN: passed ≤ 40 sessions, median sessions, dead ≤ 40, still open, dead on 1st losing day | RECENT the same | vs BASE | years ≥ BASE | rule"
def line(n, r, tail=''): a, b = r['MAIN'], r['RECENT']; return f"{n:<52} | {100*a[0]:4.0f}% {a[1]:5.1f} {100*a[3]:4.0f}% {100*a[4]:4.0f}% {100*a[2]:4.0f}% | {100*b[0]:4.0f}% {b[1]:5.1f} {100*b[3]:4.0f}% {100*b[4]:4.0f}% {100*b[2]:4.0f}% | {tail}"
say(); say(HDR); say(line('BASE: 20 MNQ, limit 30 (this morning\'s rule)', BASE))
VAR = [('A 20 MNQ, limit 40 (live since 09:57 ET)', dict(cap=40.0)), ('A 20 MNQ, limit 50', dict(cap=50.0)), ('A 20 MNQ, no limit', dict(cap=None)),
       ('B 10 MNQ, limit 30', dict(q=10)), ('B 10 MNQ, limit 40', dict(q=10, cap=40.0)), ('B 10 MNQ, no limit', dict(q=10, cap=None)),
       ('C size to the room, limit 30', dict(q='room')), ('C size to the room, limit 40', dict(q='room', cap=40.0)), ('C size to the room, no limit', dict(q='room', cap=None)),
       ('D limit 40, trail 1 R from the entry', dict(cap=40.0, rule=('clock_trail', 0, 1.0))), ('D limit 40, trail 0.5 R from the entry', dict(cap=40.0, rule=('clock_trail', 0, 0.5))),
       ('D limit 40, stalled 5 min after +1 R: trail 0.5 R', dict(cap=40.0, rule=('stall_trail', 5))), ('D limit 40, gave back half after +1 R: exit', dict(cap=40.0, rule=('giveback', 1.0))),
       ('D limit 40, at 50 % of the pass: lock half the peak', dict(cap=40.0, rule=('pass_lock', 0.5))), ('D limit 40, at 50 % of the pass: stop to entry', dict(cap=40.0, rule=('pass_be', 0.5))),
       ('E limit 40, room < $1,000: bank at +30 pts', dict(cap=40.0, bank=30.0)), ('E limit 40, room < $1,000: bank at +50 pts', dict(cap=40.0, bank=50.0))]
WIN = []
for n_, v_ in VAR:
    r = run2(LV, v_); da, db = 100 * (r['MAIN'][0] - a0[0]), 100 * (r['RECENT'][0] - b0[0]); yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027))
    ok = da >= 5 and db >= 5 and yrs >= 4
    if ok: WIN.append(n_)
    say(line(n_, r, f"{da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs | {'RECOMMENDED' if ok else 'no'}"))
say()
say(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of ' + str(len(VAR)) + ' — ' + '; '.join(WIN) if WIN else 'FAIL 0 of ' + str(len(VAR))} "
    f"(bar: +5 points on MAIN and RECENT against BASE from the low-room state, ≥ BASE in 4 of 5 start years)")
open(OUT, 'w').write('\n'.join(L) + '\n')
