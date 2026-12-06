#!/usr/bin/env python3
"""eval_from_962.py — research/preregistered/2026-12-06_eval_from_962.md. Read-only research.
The live evaluation started from the account's state on 2026-12-06 (balance −$220.00, level −$1,182.20, room $962.20): day filter,
second-flag rules, stop limits. Shared code of eval_low_room.py unchanged. → out/eval_from_962.txt"""
import os, calendar, datetime as dt, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__))
src2 = open(f'{PR}/eval_low_room.py').read()
src2 = src2[:src2.index("say('THE EVALUATION FROM WHERE")]
assert src2.count('eval_low_room.txt') >= 1
exec(src2.replace('eval_low_room.txt', 'eval_from_962.txt').replace("PR = os.path.dirname(os.path.abspath(__file__))", ""))
L.clear(); OUT = f'{PR}/out/eval_from_962.txt'
BAL0, FLOOR0 = -220.00, -1182.20

def ev3(start, FL, v, bal0=BAL0, floor0=FLOOR0):
    bal = bal0; floor = floor0; i0 = AIDX[start]; cap = v.get('cap', 40.0); days = v.get('days'); lost = 0
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0; n = 0
        if days is None or d in days:
            for i in FL.byday.get(d, ())[:2]:
                r = FL.rows[i]; p = FL.P[i]; n += 1
                if cap is not None and r.risk > cap: continue
                usd = 40.0
                if (v.get('fit') == 'all' or (v.get('fit') == 'second' and n == 2)) and (r.risk + COST + STOPSLIP) * usd > bal + day - floor - 50.0: continue
                if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
                else:
                    need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP; lim = min(r.ft, need)
                    f, why = one(FL, i, None, lim, liq, need)
                    pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and f <= liq + 1e-9 and liq > r.fs
                day += pnl
                if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1, 0
                if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
                if v.get('noloss2') and pnl < 0: break
        if day < 0: lost += 1
        bal += day
        if bal <= floor: return 0, k - i0 + 1, int(lost == 1)
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None, 0

def run3(FL, v, **kw):
    Rr = {s: ev3(s, FL, v, **kw) for s in STARTS}
    def stat(lo, hi):
        x = [Rr[s] for s in STARTS if lo <= s <= hi]; ps = [a[1] for a in x if a[0] == 1 and a[1] <= H]
        dead = sum(1 for a in x if a[0] == 0 and a[1] <= H); n = max(1, len(x))
        return (len(ps) / n, S.median(ps) if ps else float('nan'), sum(a[2] for a in x) / n, dead / n, 1 - (len(ps) + dead) / n)
    o = {k: stat(*w) for k, w in PER.items()}; o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; return o

say('THE EVALUATION FROM $962 OF ROOM — balance −$220.00, level −$1,182.20, $3,220.00 to make (NY flags, 20 MNQ, 1-minute paths)')
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv'); say(f'live list: {LV.parity()}')
def fresh(lo, hi):
    x = [ev3(s, LV, dict(cap=30.0), 0.0, -ROOM)[0] for s in STARTS if lo <= s <= hi]; x = [a for a in x if a is not None]; return 100 * sum(x) / max(1, len(x))
F0 = {k: fresh(*w) for k, w in PER.items()}; say(f"check, fresh start, 30-point rule, finished attempts: MAIN {F0['MAIN']:.1f} % · RECENT {F0['RECENT']:.1f} % — must be 52 % / 48 %")
if not LV.valid or abs(F0['MAIN'] - 52) > 1.5 or abs(F0['RECENT'] - 48) > 1.5:
    say(); say('VERDICT: INVALID — the program does not reproduce the live rule from a fresh start (52 % / 48 %); nothing is judged'); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit

# day features (eval_abc.py definitions)
X = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c']); X = X[X.t >= 1598918400]
X['m'] = (X.t % 86400) // 60; X['dd'] = X.t // 86400; R = X[(X.m >= 570) & (X.m <= 959)]; g = R.groupby('dd')
SN = pd.DataFrame({'open': g.o.first(), 'high': g.h.max(), 'low': g.l.min(), 'close': g.c.last(), 'n': g.o.size()})
SN['d'] = [int((dt.date(1970, 1, 1) + dt.timedelta(days=int(x))).strftime('%Y%m%d')) for x in SN.index]
SN = SN[[dt.date(d // 10000, d // 100 % 100, d % 100).weekday() < 5 for d in SN.d]]; SN = SN[SN.n >= 200].set_index('d')
SN['gap'] = SN.open - SN.close.shift(1); SN['atr'] = (SN.high - SN.low).rolling(14).mean().shift(1)
SN['gapx'] = SN.gap.abs() / SN.atr; SN['gapx_med'] = SN.gapx.rolling(250).median().shift(1)
def opex_week(d):
    x = dt.date(d // 10000, d // 100 % 100, d % 100); fr = [w[calendar.FRIDAY] for w in calendar.monthcalendar(x.year, x.month) if w[calendar.FRIDAY]][2]
    f = dt.date(x.year, x.month, fr); return f - dt.timedelta(days=4) <= x <= f
FD = sorted(LV.byday)
small = {d for d in FD if d in SN.index and SN.gapx[d] < SN.gapx_med[d]}; noex = {d for d in FD if not opex_week(d)}

BASE = run3(LV, {}); a0, b0 = BASE['MAIN'], BASE['RECENT']
HDR = f"{'variant':<58} | MAIN: passed ≤ 40 sessions, median sessions, dead ≤ 40, still open, dead on 1st losing day | RECENT the same | vs BASE | years ≥ BASE | rule"
def line(n, r, tail=''): a, b = r['MAIN'], r['RECENT']; return f"{n:<58} | {100*a[0]:4.0f}% {a[1]:5.1f} {100*a[3]:4.0f}% {100*a[4]:4.0f}% {100*a[2]:4.0f}% | {100*b[0]:4.0f}% {b[1]:5.1f} {100*b[3]:4.0f}% {100*b[4]:4.0f}% {100*b[2]:4.0f}% | {tail}"
say(); say(HDR); say(line('BASE: 20 MNQ, limit 40, at most 2 flags (live tonight)', BASE))
VAR = [(f'1a small gap AND not expiry week ({100*len(small & noex)/len(FD):.0f} % of flag days)', dict(days=small & noex)),
       (f'1b small-gap days only ({100*len(small)/len(FD):.0f} %)', dict(days=small)), (f'1c not expiry week only ({100*len(noex)/len(FD):.0f} %)', dict(days=noex)),
       ('3a no second flag after a losing first flag', dict(noloss2=True)), ('3b second flag only when its stop fits the room', dict(fit='second')),
       ('4a skip a stop over 21 points', dict(cap=21.0)), ('4b skip a stop over 23 points', dict(cap=23.0)), ('4c every flag must fit the room left', dict(fit='all'))]
rng = np.random.default_rng(20261206); WIN = []
for n_, v_ in VAR:
    r = run3(LV, v_); da, db = 100 * (r['MAIN'][0] - a0[0]), 100 * (r['RECENT'][0] - b0[0]); yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027))
    ok = da >= 5 and db >= 5 and yrs >= 4; tw = ''
    if 'days' in v_:
        m = []
        for _ in range(200):
            ds = set(rng.choice(FD, len(v_['days']), replace=False).tolist()); q = run3(LV, dict(days=ds)); m.append((q['MAIN'][0] + q['RECENT'][0]) / 2)
        p95 = float(np.percentile(m, 95)); mine = (r['MAIN'][0] + r['RECENT'][0]) / 2; ok = ok and mine > p95
        tw = f" | random day sets: mean {100*np.mean(m):.0f} %, 95th pct {100*p95:.0f} %, this {100*mine:.0f} %"
    if ok: WIN.append(n_)
    say(line(n_, r, f"{da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs | {'RECOMMENDED' if ok else 'no'}{tw}"))
say(); say('by start year, passed within 40 sessions: ' + ' · '.join(f"{y} {100*BASE['yr'][y]:.0f} %" for y in range(2022, 2027)) + '  (BASE)')
say()
say(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of ' + str(len(VAR)) + ' — ' + '; '.join(WIN) if WIN else 'FAIL 0 of ' + str(len(VAR))} "
    f"(bar: +5 points on MAIN and RECENT against BASE from $962 of room, ≥ BASE in 4 of 5 start years, day filters above random)")
open(OUT, 'w').write('\n'.join(L) + '\n')
