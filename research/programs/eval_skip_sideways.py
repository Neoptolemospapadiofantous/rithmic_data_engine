#!/usr/bin/env python3
"""eval_skip_sideways.py — research/preregistered/2026-11-30_eval_skip_sideways.md. Read-only research.
The live evaluation without the flags that form after a choppy / sideways morning. → out/eval_skip_sideways.txt"""
import os, statistics as S, numpy as np
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_entry.py').read(); exec(src[:src.index("say('EVALUATION")].replace("os.makedirs(OD, exist_ok=True)", ""))
L.clear(); OUT = f'{PR}/out/eval_skip_sideways.txt'; RNG = np.random.default_rng(20261130)
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv')
RNGE = {d: float(a[:, 2].max() - a[:, 3].min()) for d, a in DAYS.items()}; ATR = {}
for i, d in enumerate(ALLS):
    if i >= 14: ATR[d] = float(np.mean([RNGE[x] for x in ALLS[i - 14:i]]))
def feats(r):
    a = DAYS[r.date]; b = a[a[:, 0] < r.m0]; op = a[0, 1]; mv = r.s * (r.entry - op)
    hi = max(float(b[:, 2].max()), r.entry) if len(b) else r.entry; lo = min(float(b[:, 3].min()), r.entry) if len(b) else r.entry
    return (mv / (hi - lo) if hi > lo else 1.0), ((hi - lo) / ATR[r.date] if r.date in ATR else 9.9)
FT = [feats(r) for r in LV.rows]; CH = np.array([f[0] < 0.5 for f in FT]); SW = np.array([f[1] < 0.30 for f in FT]); LATE = np.array([r.m0 >= 630 for r in LV.rows])
def evaluation(start, skip):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0; n = 0
        for i in LV.byday.get(d, ()):
            if n >= 2: break
            if skip is not None and skip[i]: continue
            n += 1; r = LV.rows[i]; p = LV.P[i]
            if r.risk > 30: continue
            usd = 40.0
            if p is None: pnl = (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd; liqd = False
            else:
                need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP
                f, why, _ = walk(p, max(r.fs, liq), min(r.ft, need)); pnl = (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and liq > r.fs
            day += pnl
            if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1
            if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; break
        bal += day
        if bal <= floor: return 0, k - i0 + 1
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
STARTS = [d for d in ALLS if 20211126 <= d <= 20260930]; PER = {'MAIN': (20211126, 20251031), 'RECENT': (20251103, 20260930)}
def run(skip):
    Rr = {s: evaluation(s, skip) for s in STARTS}
    def stat(lo, hi):
        x = [Rr[s] for s in STARTS if lo <= s <= hi and Rr[s][0] is not None]; ps = [a[1] for a in x if a[0] == 1]
        return (len(ps) / max(1, len(x)), S.median(ps) if ps else float('nan'))
    o = {k: stat(*v) for k, v in PER.items()}; o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; return o
say('EVALUATION WITHOUT THE FLAGS OF A CHOPPY / SIDEWAYS MORNING (Tradeify Growth 50K rules; 1-minute bars)')
BASE = run(None); a0, b0 = BASE['MAIN'], BASE['RECENT']
say(f'LIVE: MAIN {100*a0[0]:.1f} % (median {a0[1]:.0f} sessions) · RECENT {100*b0[0]:.1f} % (median {b0[1]:.0f}) — 2026-11-30: 52 % / 48 %')
if not LV.valid or abs(100 * a0[0] - 52) > 1.5 or abs(100 * b0[0] - 48) > 1.5:
    say(); say('VERDICT: INVALID — the program does not reproduce the live rule; nothing is judged'); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
tk = np.array([r.risk <= 30 and p is not None for r, p in zip(LV.rows, LV.P)])
def pf(mask):
    x = np.array([walk(p, r.fs, r.ft)[0] - COST for r, p, m in zip(LV.rows, LV.P, mask & tk) if m]); return f'{len(x)} flags, {x.mean():+.1f} pts a flag, {100*(x >= 50).mean():.0f} % end ≥ +50 pts' if len(x) else 'none'
say('per flag under the live rule: from 10:30 after a sideways morning — ' + pf(LATE & SW) + ' · from 10:30 otherwise — ' + pf(LATE & ~SW) + ' · before 10:30 — ' + pf(~LATE))
say(); say('variant                              | MAIN pass, median sessions | RECENT | vs LIVE (MAIN / RECENT) | years ≥ LIVE | rule'); WIN = []
for n, skip in (('skip choppy flags', CH), ('skip choppy flags from 10:30', CH & LATE), ('skip sideways flags from 10:30', SW & LATE), ('skip every flag from 10:30', LATE), ('skip choppy + sideways from 10:30', CH & SW & LATE)):
    r = run(skip); a, b = r['MAIN'], r['RECENT']; da, db = 100 * (a[0] - a0[0]), 100 * (b[0] - b0[0]); yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027)); tw = ''
    c1 = da >= 5 and db >= 5; c4 = True
    if c1:
        lo, hi = PER['MAIN']; rates = []
        for _ in range(100):
            pick = np.zeros(len(skip), dtype=bool); pick[RNG.choice(len(skip), int(skip.sum()), replace=False)] = True
            x = [evaluation(s, pick)[0] for s in STARTS if lo <= s <= hi]; x = [v for v in x if v is not None]; rates.append(sum(x) / len(x))
        pct = 100 * float(np.mean(np.array(rates) <= a[0])); c4 = pct >= 95; tw = f' · vs random {pct:.0f}th pct'
    ok = c1 and a[1] <= a0[1] + 5 and b[1] <= b0[1] + 5 and yrs >= 4 and c4
    if ok: WIN.append(n)
    say(f"{n:<36} | {100*a[0]:4.0f}% {a[1]:5.1f} | {100*b[0]:4.0f}% {b[1]:5.1f} | {da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs{tw} | {'RECOMMENDED' if ok else 'no'} · skips {100*skip[tk].mean():.0f} % of flags")
say(); say(f"VERDICT: {'PASS (' + '; '.join(WIN) + ')' if WIN else 'FAIL'} — {len(WIN)} of 5 skip rules beat the live evaluation rule on every check")
open(OUT, 'w').write('\n'.join(L) + '\n')
