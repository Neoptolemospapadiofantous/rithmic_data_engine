#!/usr/bin/env python3
"""eval_trail_chop.py — research/preregistered/2026-11-30_eval_trail_chop.md. Read-only research.
The live evaluation with a trailing stop only on weak-momentum (MO) or choppy-morning (CH) flags. → out/eval_trail_chop.txt"""
import os, statistics as S, numpy as np
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_entry.py').read(); exec(src[:src.index("say('EVALUATION")].replace("os.makedirs(OD, exist_ok=True)", ""))
st = open(f'{PR}/eval_trail.py').read(); exec(st[st.index('def trail_walk'):st.index('def evaluation')])
L.clear(); OUT = f'{PR}/out/eval_trail_chop.txt'
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv')
RNGE = {d: float(a[:, 2].max() - a[:, 3].min()) for d, a in DAYS.items()}; ATR = {}
for i, d in enumerate(ALLS):
    if i >= 14: ATR[d] = float(np.mean([RNGE[x] for x in ALLS[i - 14:i]]))
def feats(r):
    a = DAYS[r.date]; b = a[a[:, 0] < r.m0]; op = a[0, 1]; mv = r.s * (r.entry - op)
    hi = max(float(b[:, 2].max()), r.entry) if len(b) else r.entry; lo = min(float(b[:, 3].min()), r.entry) if len(b) else r.entry
    return (mv / ATR[r.date] if r.date in ATR else np.nan), (mv / (hi - lo) if hi > lo else np.nan)
FT = [feats(r) for r in LV.rows]; MO = np.array([f[0] < 0.26 for f in FT]); CH = np.array([f[1] < 0.5 for f in FT])
def evaluation(start, cond, kind):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0
        for i in LV.byday.get(d, ())[:2]:
            r = LV.rows[i]; p = LV.P[i]
            if r.risk > 30: continue
            usd = 40.0
            if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
            else:
                need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP
                if cond is None or not cond[i]: f, why, _ = walk(p, max(r.fs, liq), min(r.ft, need))
                else: f, why = trail_walk(p, LV.M[i], r.fs, min(r.ft, need), kind, liq)
                pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and f <= liq + 1e-9 and liq > r.fs
            day += pnl
            if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1
            if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
        bal += day
        if bal <= floor: return 0, k - i0 + 1
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
STARTS = [d for d in ALLS if 20211126 <= d <= 20260930]; PER = {'MAIN': (20211126, 20251031), 'RECENT': (20251103, 20260930)}
def run(cond, kind):
    Rr = {s: evaluation(s, cond, kind) for s in STARTS}
    def stat(lo, hi):
        x = [Rr[s] for s in STARTS if lo <= s <= hi and Rr[s][0] is not None]; ps = [a[1] for a in x if a[0] == 1]
        return (len(ps) / max(1, len(x)), S.median(ps) if ps else float('nan'))
    o = {k: stat(*v) for k, v in PER.items()}; o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; return o
say('EVALUATION — TRAILING STOP ONLY ON WEAK-MOMENTUM (MO) OR CHOPPY-MORNING (CH) FLAGS (Tradeify Growth 50K rules; 1-minute bars)')
BASE = run(None, None); a0, b0 = BASE['MAIN'], BASE['RECENT']
say(f'LIVE: MAIN {100*a0[0]:.1f} % (median {a0[1]:.0f} sessions) · RECENT {100*b0[0]:.1f} % (median {b0[1]:.0f}) — 2026-11-30: 52 % / 48 %')
if not LV.valid or abs(100 * a0[0] - 52) > 1.5 or abs(100 * b0[0] - 48) > 1.5:
    say(); say('VERDICT: INVALID — the program does not reproduce the live rule (52 % / 48 %); nothing is judged'); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
tk = np.array([r.risk <= 30 for r in LV.rows]); say(f'taken flags: weak / mid momentum (MO) {100*MO[tk].mean():.0f} % · choppy morning (CH) {100*CH[tk].mean():.0f} %')
say('per flag under the LIVE rule (net pts · share reaching the target): ' + ' · '.join(
    f"{nm} {np.mean([walk(p, r.fs, r.ft)[0] - COST for r, p, c in zip(LV.rows, LV.P, cond) if c == v and r.risk <= 30 and p is not None]):+.1f} pts, {100*np.mean([walk(p, r.fs, r.ft)[1] == 'target' for r, p, c in zip(LV.rows, LV.P, cond) if c == v and r.risk <= 30 and p is not None]):.0f} %"
    for nm, cond, v in (('strong momentum', MO, False), ('weak / mid momentum', MO, True), ('directional morning', CH, False), ('choppy morning', CH, True))))
say(); say('variant                          | MAIN pass, median sessions | RECENT | vs LIVE (MAIN / RECENT) | years ≥ LIVE | rule'); WIN = []
TN = {'A': 'trail 0.5 R', 'B': 'trail 1 R', 'D': 'at +2 R trail 1 R'}
for cn, cond in (('MO', MO), ('CH', CH)):
    for k in 'ABD':
        n = f'{cn}-{k} {TN[k]}'; r = run(cond, k); a, b = r['MAIN'], r['RECENT']; da, db = 100 * (a[0] - a0[0]), 100 * (b[0] - b0[0]); yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027))
        ok = da >= 5 and db >= 5 and a[1] <= a0[1] + 5 and b[1] <= b0[1] + 5 and yrs >= 4
        if ok: WIN.append(n)
        say(f"{n:<32} | {100*a[0]:4.0f}% {a[1]:5.1f} | {100*b[0]:4.0f}% {b[1]:5.1f} | {da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs | {'RECOMMENDED' if ok else 'no'}")
say(); say(f"VERDICT: {'PASS (' + '; '.join(WIN) + ')' if WIN else 'FAIL'} — {len(WIN)} of 6 conditional trailing rules beat the live evaluation rule (≥ +5 points MAIN and RECENT, median sessions, 4 of 5 years)")
open(OUT, 'w').write('\n'.join(L) + '\n')
