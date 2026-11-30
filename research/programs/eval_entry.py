#!/usr/bin/env python3
"""eval_entry.py — research/preregistered/2026-11-30_eval_entry.md. Read-only research.
"It went our way but got stopped out": how far winners dip first (T1), a wider stop at the same $ risk (T2), re-entry after a stop (T3),
the second break only (T4) — on the live evaluation's pass rate (Tradeify Growth 50K rules). → out/eval_entry.txt"""
import datetime as dt, json, os, subprocess, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(PR)); OUT = f'{PR}/out/eval_entry.txt'; OD = f'{PR}/out/eval_entry'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'; BIN = f'{ROOT}/build-exp/wick_flag_replay_gate'
ROOM, LOCK, TARGET, DLL = 2000.0, 100.0, 3000.0, 1100.0
COST, STOPSLIP, PAD = 0.91 + 0.25, 0.25, 1.5
os.makedirs(OD, exist_ok=True)
L = []
def say(s=''): print(s, flush=True); L.append(s)

B = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(5), names=['t', 'o', 'h', 'l', 'c'])
B = B[B.t >= 1635724800]; B['m'] = (B.t % 86400) // 60; B = B[(B.m >= 570) & (B.m <= 955)]
d0 = pd.to_datetime(B.t, unit='s'); B['d'] = (d0.dt.year * 10000 + d0.dt.month * 100 + d0.dt.day).astype(int); B = B[d0.dt.weekday < 5]
DAYS = {int(d): g[['m', 'o', 'h', 'l', 'c']].values for d, g in B.groupby('d')}; DAYS = {d: a for d, a in DAYS.items() if len(a) >= 200}
del B
ALLS = sorted(DAYS); AIDX = {d: i for i, d in enumerate(ALLS)}
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']

def full_path(a, m0, s, E):
    """favourable points from the entry to 15:55 with NO exit, and the minute of each point"""
    v = None; mm = None
    for bar in a[np.searchsorted(a[:, 0], m0):]:
        m, o, h, l, c = bar; pp = [o, l, h, c] if c >= o else [o, h, l, c]
        if v is None:
            if m > m0 + 2: return None, None
            for i in range(3):
                x, y = pp[i], pp[i + 1]
                if s * (y - x) >= 0 and min(x, y) - 1e-9 <= E <= max(x, y) + 1e-9:
                    v = [0.0] + [s * (q - E) for q in pp[i + 1:]]; mm = [m] * len(v); break
            if v is None and s * (o - E) >= 0 and m == m0: v = [0.0] + [s * (q - E) for q in pp]; mm = [m] * 5
            continue
        if m >= 955: v.append(s * (o - E)); mm.append(m); break
        v += [s * (q - E) for q in pp]; mm += [m] * 4
    if v is None or len(v) < 2: return None, None
    return np.array(v), np.array(mm, dtype=int)
def walk(P, stop, lim):
    """→ favourable points at the exit, reason, index of the exit point in P"""
    if stop >= 0: return 0.0, 'stop', 0
    a = P[1:]; hs = np.flatnonzero(a <= stop); ht = np.flatnonzero(a >= lim)
    i_s = hs[0] if hs.size else 1 << 30; i_t = ht[0] if ht.size else 1 << 30
    if i_s == i_t: return float(P[-1]), 'eod', len(P) - 1
    return (stop, 'stop', int(i_s) + 1) if i_s < i_t else (lim, 'target', int(i_t) + 1)
class FlagList:
    def __init__(self, path):
        F = pd.read_csv(path, header=None).iloc[:, :12].copy(); F.columns = COLS
        F['date'] = F.date.astype(int); F = F[F.date.isin(DAYS)].reset_index(drop=True)
        F['m0'] = F.hhmm.str.slice(0, 2).astype(int) * 60 + F.hhmm.str.slice(3, 5).astype(int); F['s'] = np.where(F.side == 'LONG', 1, -1)
        F['risk'] = (F.entry - F.stop).abs(); F['fs'] = F.s * (F.stop - F.entry); F['ft'] = F.s * (F.tgt - F.entry)
        self.F = F; self.rows = list(F.itertuples()); pm = [full_path(DAYS[r.date], r.m0, r.s, r.entry) for r in self.rows]
        self.P = [x[0] for x in pm]; self.M = [x[1] for x in pm]
        pl = [walk(p, r.fs, r.ft)[:2] if p is not None else (np.nan, 'nopath') for p, r in zip(self.P, self.rows)]
        pf = np.array([x[0] for x in pl]); pr = np.array([x[1] for x in pl]); ok = pr != 'nopath'
        self.same = float((pr[ok] == F.reason.values[ok]).mean()); self.dmean = float(abs((pf[ok] - F.pts.values[ok]).mean())); self.found = float(ok.mean())
        self.valid = self.same >= 0.95 and self.dmean <= 0.5; self.byday = {}
        for i, r in enumerate(self.rows): self.byday.setdefault(r.date, []).append(i)
    def parity(self): return f'{len(self.rows)} flags · path found {100*self.found:.1f} % · same exit {100*self.same:.1f} % · mean difference {self.dmean:.2f} pt{"" if self.valid else " — INVALID"}'

def evaluation(start, FL, mode):
    """mode: ('live',) | ('wide', k, mnq, cap) | ('reentry',) | ('second',)"""
    kind = mode[0]; k_st = mode[1] if kind == 'wide' else 1.0; q = mode[2] if kind == 'wide' else 20; cap = mode[3] if kind == 'wide' else 30.0
    usd = 2.0 * q; bal = 0.0; floor = -ROOM; i0 = AIDX[start]
    for k in range(i0, len(ALLS)):
        d = ALLS[k]; day = 0.0; n = 0; last_exit = -1
        for i in FL.byday.get(d, ()):
            if n >= 2: break
            r = FL.rows[i]; p = FL.P[i]; mins = FL.M[i]
            if r.m0 <= last_exit: continue
            fs = k_st * r.fs; legs = []                                  # legs: (path, minutes, stop, target)
            if kind == 'second':
                if p is None or r.risk > 30: continue
                hs = np.flatnonzero((p <= r.fs) & (mins <= r.m0 + 10))
                if not hs.size: continue
                j0 = int(hs[0]); hb = np.flatnonzero((p[j0 + 1:] >= 0) & (mins[j0 + 1:] <= mins[j0] + 10))
                if not hb.size: continue
                j1 = j0 + 1 + int(hb[0]); st2 = float(p[j0:j1 + 1].min()) - 0.25
                n += 1
                if -st2 > 30: continue
                legs.append((np.concatenate(([0.0], p[j1:])), np.concatenate(([mins[j1]], mins[j1:])), st2, r.ft))
            else:
                n += 1
                if k_st * r.risk > cap: continue
                if p is None:
                    day += (r.pts - COST - STOPSLIP * (r.reason == 'stop')) * usd
                    if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1, k
                    if day <= -DLL + 1e-6: break
                    continue
                legs.append((p, mins, fs, r.ft))
            halted = False
            while legs:
                P, M, st, ft = legs.pop(0)
                need = (TARGET - bal - day) / usd + PAD; liq = (-DLL - day) / usd + COST + STOPSLIP; stop = max(st, liq); isliq = liq > st
                f, why, ix = walk(P, stop, min(ft, need)); last_exit = int(M[ix])
                day += (f - COST - (STOPSLIP if why == 'stop' else 0.0)) * usd; liqd = why == 'stop' and isliq
                if bal + day >= TARGET - 1e-6: return 1, k - i0 + 1, k
                if day <= -DLL + 1e-6 or liqd: day = min(day, -DLL) if liqd else day; halted = True; break
                if kind == 'reentry' and why == 'stop' and n < 2:
                    hb = np.flatnonzero((P[ix + 1:] >= 0) & (M[ix + 1:] <= M[ix] + 10))
                    if hb.size:
                        j = ix + 1 + int(hb[0]); n += 1
                        legs.append((np.concatenate(([0.0], P[j:])), np.concatenate(([M[j]], M[j:])), st, ft))
            if halted: break
        bal += day
        if bal <= floor: return 0, k - i0 + 1, k
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None, None
STARTS = [d for d in ALLS if 20211126 <= d <= 20260930]
PER = {'MAIN': (20211126, 20251031), 'RECENT': (20251103, 20260930)}
def run(FL, mode):
    R = {s: evaluation(s, FL, mode) for s in STARTS}
    def stat(lo, hi):
        x = [R[s] for s in STARTS if lo <= s <= hi and R[s][0] is not None]; ps = [a[1] for a in x if a[0] == 1]
        return (len(ps) / max(1, len(x)), S.median(ps) if ps else float('nan'), len(x))
    o = {k: stat(*v) for k, v in PER.items()}; o['yr'] = {y: stat(y * 10000, y * 10000 + 1231)[0] for y in range(2022, 2027)}; return o

say('EVALUATION — STOPPED OUT BEFORE THE MOVE: STOP DISTANCE, SIZE, RE-ENTRY, SECOND BREAK (Tradeify Growth 50K rules; 1-minute bars)')
LV = FlagList(f'{LIVE}/flags_abkcfg_trades.csv'); say(f'live list: {LV.parity()}')
BASE = run(LV, ('live',)); a0, b0 = BASE['MAIN'], BASE['RECENT']
say(f'LIVE: MAIN {100*a0[0]:.1f} % (median {a0[1]:.0f} sessions) · RECENT {100*b0[0]:.1f} % (median {b0[1]:.0f}) — 2026-11-30: 52 % / 48 %')
if not LV.valid or abs(100 * a0[0] - 52) > 1.5 or abs(100 * b0[0] - 48) > 1.5:
    say(); say('VERDICT: INVALID — the program does not reproduce the live rule of 2026-11-30 (52 % / 48 %); nothing is judged')
    open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit

say(); say('T1 — HOW FAR DO WINNERS DIP FIRST (taken flags, stop ≤ 30 pts; measurement)')
for nm, (lo, hi) in PER.items():
    rows = [(r, p) for r, p in zip(LV.rows, LV.P) if lo <= r.date <= hi and r.risk <= 30 and p is not None and r.risk > 0]
    n = len(rows); live_t = 0; free_t = 0; cut = 0; dips = []; dipx = []
    for r, p in rows:
        lw = walk(p, r.fs, r.ft)[1] == 'target'; live_t += lw
        ht = np.flatnonzero(p >= r.ft)
        if ht.size:
            free_t += 1; mae = float(-p[:ht[0] + 1].min()); dips.append(mae); dipx.append(mae / r.risk); cut += (not lw)
    dips = np.array(dips); dipx = np.array(dipx)
    say(f'{nm}: {n} flags · reach the target with the live stop {100*live_t/n:.0f} % · with no stop {100*free_t/n:.0f} % · of the no-stop winners, removed by the live stop: {100*cut/max(1, free_t):.0f} %')
    say(f'   dip of the no-stop winners before the target: median {np.median(dips):.1f} pts ({np.median(dipx):.1f}× the live stop) · 75th pct {np.percentile(dips, 75):.1f} pts ({np.percentile(dipx, 75):.1f}×) · 90th pct {np.percentile(dips, 90):.1f} pts ({np.percentile(dipx, 90):.1f}×)')
    for k in (1.0, 1.25, 1.5, 2.0, 3.0):
        res = [walk(p, k * r.fs, r.ft) for r, p in rows]; net = np.array([f - COST - (STOPSLIP if w == 'stop' else 0.0) for f, w, _ in res]); rk = np.array([k * r.risk for r, p in rows])
        say(f'   stop {k:4.2f}×: target {100*np.mean([w == "target" for _, w, _ in res]):3.0f} % · stopped {100*np.mean([w == "stop" for _, w, _ in res]):3.0f} % · net {net.mean():+6.1f} pts a flag · {np.mean(net / rk):+.2f} R a flag')

say(); say('T2 – T4 — ACCOUNT RUNS'); say('variant                            | MAIN pass, median sessions | RECENT | vs LIVE (MAIN / RECENT) | years ≥ LIVE | rule')
WIN = []; NJ = 0
def judge(name, FL, mode):
    global NJ
    if not FL.valid: say(f'{name:<34} | INVALID list ({FL.parity()})'); return
    NJ += 1; r = run(FL, mode); a, b = r['MAIN'], r['RECENT']; da, db = 100 * (a[0] - a0[0]), 100 * (b[0] - b0[0])
    yrs = sum(r['yr'][y] >= BASE['yr'][y] - 1e-9 for y in range(2022, 2027)); ok = da >= 5 and db >= 5 and a[1] <= a0[1] + 5 and b[1] <= b0[1] + 5 and yrs >= 4
    if ok: WIN.append(name)
    say(f"{name:<34} | {100*a[0]:4.0f}% {a[1]:5.1f} | {100*b[0]:4.0f}% {b[1]:5.1f} | {da:+4.0f} / {db:+4.0f} | {yrs}/5 yrs | {'RECOMMENDED' if ok else 'no'}")
judge('T2 stop 1.5×, 20 MNQ, skip > 30', LV, ('wide', 1.5, 20, 30.0)); judge('T2 stop 1.5×, 13 MNQ, skip > 45', LV, ('wide', 1.5, 13, 45.0))
judge('T2 stop 2×, 10 MNQ, skip > 60', LV, ('wide', 2.0, 10, 60.0))
try:
    cp = f'{OD}/stopflag.json'; json.dump(json.load(open(f'{ROOT}/config/abk_flags_config.json')), open(cp, 'w')); e = dict(os.environ); e['EXIT_STOP'] = 'flag'
    with open(f'{OD}/stopflag.csv', 'w') as fo: subprocess.run([BIN, cp, f'{LIVE}/cache', '20211001', '20261127'], cwd=ROOT, env=e, stdout=fo, stderr=subprocess.DEVNULL, check=True)
    SF = FlagList(f'{OD}/stopflag.csv'); say(f'  (stop past the flag: {SF.parity()} · mean stop {SF.F.risk.mean():.1f} pts vs {LV.F.risk.mean():.1f} live)')
    judge('T2 stop past the flag, 10 MNQ, skip > 60', SF, ('wide', 1.0, 10, 60.0)); judge('T2 stop past the flag, 20 MNQ, skip > 30', SF, ('wide', 1.0, 20, 30.0))
except Exception as ex: say(f'T2 stop past the flag: replay failed: {ex}')
judge('T3 re-entry after a stop', LV, ('reentry',)); judge('T4 second break only', LV, ('second',))
say('  (T3, T4 assume the order of the high and the low inside each minute; a pass needs a tick-level check)')
say(); say(f"VERDICT: {'PASS (' + '; '.join(WIN) + ')' if WIN else 'FAIL'} — {len(WIN)} of {NJ} judged variants beat the live evaluation rule (≥ +5 points MAIN and RECENT, median sessions, 4 of 5 years)")
open(OUT, 'w').write('\n'.join(L) + '\n')
