#!/usr/bin/env python3
"""eval_flags_m10_seq.py — research/preregistered/2026-11-30_eval_flags_m10_seq.md. Read-only research.
The live evaluation's flags plus the 10:00 momentum trade, one position at a time, two (or three) trades a day. → out/eval_flags_m10_seq.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__))
src = open(f'{PR}/eval_entry.py').read(); exec(src[:src.index("say('EVALUATION")].replace("os.makedirs(OD, exist_ok=True)", ""))
L.clear(); OUT = f'{PR}/out/eval_flags_m10_seq.txt'
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv')
H = pd.read_csv(f'{LIVE}/reports/hold_m1_1000.wf_trades.csv'); H = H[(H.stop_pts > 0) & H.date.isin(DAYS)]
MOM = {}; rep = []; lst = []
for r in H.itertuples():
    a = DAYS[int(r.date)]; m0 = int((int(r.entry_epoch) % 86400) // 60); m1 = int((int(r.exit_epoch) % 86400) // 60); b = a[(a[:, 0] >= m0) & (a[:, 0] <= m1)]
    if not len(b) or b[0, 0] != m0: continue
    E = b[0, 1]; s = int(r.dir); v = [0.0]; mm = [m0]
    for bar in b:
        m, o, h, l, c = bar
        if m >= 955 and m > m0: v.append(s * (o - E)); mm.append(int(m)); break      # a 15:55 exit is the bar's open; an earlier exit (stop / the list's own) happens inside its bar
        for q in ([o, l, h, c] if c >= o else [o, h, l, c]): v.append(s * (q - E)); mm.append(int(m))
    P = np.array(v); M = np.array(mm); MOM[int(r.date)] = (P, M, -float(r.stop_pts)); f, why, _ = walk(P, -float(r.stop_pts), 1e9); rep.append(f); lst.append(r.gross_pts)
def evaluation(start, risk, maxn):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0; last_exit = -1; halted = False; ev = [(LV.rows[i].m0, 0, i) for i in LV.byday.get(d, ())[:2]]
        if risk and d in MOM: ev.append((600, -1, -1))                      # at 10:00 the momentum trade is looked at before a flag of the same minute
        nfl = 0; ntot = 0
        for m0, _, i in sorted(ev):
            if halted or m0 <= last_exit: continue
            if i >= 0:
                if ntot >= (2 if maxn == 2 else 3) or nfl >= 2: continue
                r = LV.rows[i]; p = LV.P[i]; nfl += 1; ntot += 1
                if r.risk > 30 or p is None: continue
                usd = 40.0; P, M, st, ft = p, LV.M[i], r.fs, r.ft
            else:
                if ntot >= maxn: continue
                P, M, st = MOM[d]; ft = 1e9; ntot += 1; usd = 2.0 * int(min(40, max(1, round(risk / (-st * 2.0)))))
            need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP; stop = max(st, liq)
            f, why, ix = walk(P, stop, min(ft, need)); last_exit = int(M[ix]); day += (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd
            if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1
            if day <= -DLL + 1e-6 or (why == 'stop' and liq > st): day = min(day, -DLL) if (why == 'stop' and liq > st) else day; halted = True
        bal += day
        if bal <= floor: return 0, k - i0 + 1
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None
STARTS = [d for d in ALLS if 20211126 <= d <= 20260930]; PER = {'MAIN': (20211126, 20251031), 'RECENT': (20251103, 20260930)}
def run(risk, maxn):
    Rr = {s: evaluation(s, risk, maxn) for s in STARTS}
    def stat(lo, hi):
        x = [Rr[s] for s in STARTS if lo <= s <= hi and Rr[s][0] is not None]; ps = [a[1] for a in x if a[0] == 1]
        return (len(ps) / max(1, len(x)), S.median(ps) if ps else float('nan'))
    o = {k: stat(*v) for k, v in PER.items()}; o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; return o
say('EVALUATION — FLAGS + THE 10:00 MOMENTUM TRADE, ONE POSITION AT A TIME (Tradeify Growth 50K rules; 1-minute bars)')
BASE = run(0, 2); a0, b0 = BASE['MAIN'], BASE['RECENT']
say(f'LIVE: MAIN {100*a0[0]:.1f} % (median {a0[1]:.0f} sessions) · RECENT {100*b0[0]:.1f} % (median {b0[1]:.0f}) — 2026-11-30: 52 % / 48 %')
dm = abs(np.mean(rep) - np.mean(lst))
say(f'the 10:00 trade: {len(rep)} trades since 2021-11 ({len(rep)/5.0:.0f} a year) · replayed {np.mean(rep):+.1f} pts vs list {np.mean(lst):+.1f} (difference {dm:.2f}) · median stop {np.median([-x[2] for x in MOM.values()]):.0f} pts')
if not LV.valid or abs(100 * a0[0] - 52) > 1.5 or abs(100 * b0[0] - 48) > 1.5 or dm > 1.0:
    say(); say('VERDICT: INVALID — the live rule or the 10:00 trade is not reproduced; nothing is judged'); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
say(); say('variant                          | MAIN pass, median sessions | RECENT | vs LIVE (MAIN / RECENT) | years ≥ LIVE | rule'); WIN = []
for n, risk, maxn in (('M300-2 $300 risk, 2 trades a day', 300, 2), ('M600-2 $600 risk, 2 trades a day', 600, 2), ('M300-3 $300 risk, 3 trades a day', 300, 3), ('M600-3 $600 risk, 3 trades a day', 600, 3)):
    r = run(risk, maxn); a, b = r['MAIN'], r['RECENT']; da, db = 100 * (a[0] - a0[0]), 100 * (b[0] - b0[0]); yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027))
    ok = da >= 5 and db >= 5 and a[1] <= a0[1] + 5 and b[1] <= b0[1] + 5 and yrs >= 4
    if ok: WIN.append(n)
    say(f"{n:<32} | {100*a[0]:4.0f}% {a[1]:5.1f} | {100*b[0]:4.0f}% {b[1]:5.1f} | {da:+4.1f} / {db:+4.1f} | {yrs}/5 yrs | {'RECOMMENDED' if ok else 'no'}")
say(); say(f"VERDICT: {'PASS (' + '; '.join(WIN) + ')' if WIN else 'FAIL'} — {len(WIN)} of 4 arrangements beat the live evaluation rule (≥ +5 points MAIN and RECENT, median sessions, 4 of 5 years)")
open(OUT, 'w').write('\n'.join(L) + '\n')
