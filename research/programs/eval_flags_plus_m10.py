#!/usr/bin/env python3
"""eval_flags_plus_m10.py — research/preregistered/2026-11-29_eval_flags_plus_m10.md. Read-only research.
The evaluation as traded (2 NQ flags, stop ≤ 30 pts, pass exit) with the 10:00 momentum trade added, followed point by point on the
1-minute bars. lucid_eval_pass_exit.py's replay code is executed unchanged. → out/eval_flags_plus_m10.txt"""
import os, statistics as S, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); PO = f'{PR}/out'; OUT = f'{PO}/eval_flags_plus_m10.txt'
src = open(f'{PR}/lucid_eval_pass_exit.py').read().split('BYDAY = {}')[0]
ns = {'__file__': f'{PR}/lucid_eval_pass_exit.py'}; exec(compile(src, 'lucid_eval_pass_exit.py[replay code]', 'exec'), ns)
F, DAYS, ALLS, AIDX, L = ns['F'], ns['DAYS'], ns['ALLS'], ns['AIDX'], ns['L']
ROOM, LOCK, TARGET, DLL = 2000.0, 100.0, 3000.0, 1200.0
def say(s=''): print(s, flush=True); L.append(s)

def pts_of(bar): m, o, h, l, c = bar; return [o, l, h, c] if c >= o else [o, h, l, c]
def flag_series(r):
    """[(time key, favourable points)] from the entry to the exit of the plain rule, the exit reason; None when the entry is not found"""
    a = DAYS[r.date]; s, E = r.s, r.entry; out = None
    for bar in a[a[:, 0] >= r.m0]:
        m = int(bar[0]); pp = pts_of(bar)
        if out is None:
            if m > r.m0 + 2: return None
            for i in range(3):
                x, y = pp[i], pp[i + 1]
                if s * (y - x) >= 0 and min(x, y) - 1e-9 <= E <= max(x, y) + 1e-9:
                    out = [(m * 4 + i, 0.0)] + [(m * 4 + j, s * (pp[j] - E)) for j in range(i + 1, 4)]; break
            if out is None and s * (bar[1] - E) >= 0 and m == r.m0: out = [(m * 4, 0.0)] + [(m * 4 + j, s * (pp[j] - E)) for j in range(1, 4)]
            continue
        if m >= 955: out.append((m * 4, s * (bar[1] - E))); break
        out += [(m * 4 + j, s * (pp[j] - E)) for j in range(4)]
    return out
def cut(P, fs, ft):
    """stop at fs, target at ft → series ending at the exit, reason"""
    o = [P[0]]
    for (ka, a), (kb, b) in zip(P[:-1], P[1:]):
        if b < a and b <= fs: o.append((kb, fs)); return o, 'stop'
        if b > a and b >= ft: o.append((kb, ft)); return o, 'target'
        o.append((kb, b))
    return o, 'eod'
FL = []
for r in F.itertuples():
    P = flag_series(r)
    if P is None or r.risk > 30: FL.append(None if r.risk > 30 else 'nopath'); continue
    ser, why = cut(P, r.fs, r.ft); FL.append((ser, why, 40.0, 0.5 + (0.25 if why == 'stop' else 0.0)))
FDAY = {}
for i, r in enumerate(F.itertuples()):
    if r.risk <= 30: FDAY.setdefault(r.date, []).append(i)

H = pd.read_csv(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv'); H = H[(H.stop_pts > 0) & H.date.isin(DAYS)].copy()
H['m0'] = (H.entry_epoch.astype(np.int64) % 86400) // 60; H['m1'] = (H.exit_epoch.astype(np.int64) % 86400) // 60
def hold_series(r, close_exit):
    a = DAYS[int(r.date)]; s = int(r.dir); seg = a[a[:, 0] >= r.m0]
    if not len(seg) or int(seg[0][0]) != r.m0: return None
    E = seg[0][1]; out = [(int(r.m0) * 4, 0.0)]
    for bar in seg:
        m = int(bar[0]); pp = pts_of(bar)
        if m >= r.m1 and not close_exit: out.append((m * 4, s * (bar[1] - E))); break
        for j in range(4):
            f = s * (pp[j] - E); out.append((m * 4 + j, f))
            if f <= -r.stop_pts: out[-1] = (m * 4 + j, -r.stop_pts); return out, 'stop'
        if m >= r.m1 or m >= 955: break
    return out, 'time'
par = {}
for ce in (False, True):
    d = [x[0][-1][1] - g for x, g in ((hold_series(r, ce), r.gross_pts) for r in H.itertuples()) if x is not None]
    par[ce] = (float(np.mean(np.abs(d))), float(np.mean(d)), len(d))
CE = min(par, key=lambda k: par[k][0])
HS = {}
for r in H.itertuples():
    x = hold_series(r, CE)
    if x is not None: HS[int(r.date)] = (x[0], x[1], float(r.stop_pts))
say(); say('EVALUATION — FLAGS WITH THE PASS EXIT, PLUS THE 10:00 MOMENTUM TRADE (2 NQ flags, stop ≤ 30 pts; the day followed point by point)')
say(f'10:00 trade replay vs its list ({par[CE][2]} trades since 2021-11, exit at the bar {"close" if CE else "open"}): mean |difference| {par[CE][0]:.2f} pts · mean difference {par[CE][1]:+.2f} pts')

def day_run(d, bal, arm):
    """→ (day $, passed, limit hit)"""
    T = []                                   # (series, usd per point, cost points at exit, entry key)
    for i in FDAY.get(d, ()):
        x = FL[i]
        if x == 'nopath':                    # no minute path: the list's closed result as one step at its entry minute
            r = F.iloc[i]; T.append(([(int(r.m0) * 4, 0.0), (int(r.m0) * 4 + 1, float(r.pts))], 40.0, 0.5 + 0.25 * (r.reason == 'stop'), 'flag')); continue
        T.append((x[0], x[2], x[3], 'flag'))
    if arm != 'B' and d in HS:
        ser, why, sp = HS[d]; risk = 300.0 if arm == 'H300' else 600.0; q = int(min(40, max(1, round(risk / (sp * 2.0)))))
        T.append((ser, 2.0 * q, 0.75, 'hold'))
    if not T: return 0.0, False, False
    T.sort(key=lambda t: t[0][0][0]); keys = sorted({k for t in T for k, _ in t[0]})
    idx = [0] * len(T); live = [True] * len(T)
    for k in keys:
        eq = 0.0
        for n, (ser, usd, cost, kind) in enumerate(T):
            if not live[n] or ser[0][0] > k: continue
            if kind == 'hold' and arm == 'HX' and ser[0][0] == k and idx[n] == 0:
                cur = sum((t[0][min(idx[j], len(t[0]) - 1)][1] - t[2]) * t[1] for j, t in enumerate(T) if j != n and live[j] and t[0][0][0] < k)
                if cur < 0: live[n] = False; continue
            while idx[n] + 1 < len(ser) and ser[idx[n] + 1][0] <= k: idx[n] += 1
            eq += (ser[idx[n]][1] - cost) * usd
        if eq <= -DLL: return -DLL, False, True
        if bal + eq >= TARGET: return eq, True, False
    return sum((t[0][-1][1] - t[2]) * t[1] for n, t in enumerate(T) if live[n]), False, False
def evaluation(start, arm):
    bal = 0.0; floor = -ROOM; i0 = AIDX[start]; lim = 0; n = 0
    for d in ALLS[i0:]:
        day, passed, hit = day_run(d, bal, arm); n += 1; lim += hit
        if passed: return 1, AIDX[d] - i0 + 1, lim / n
        bal += day
        if bal <= floor: return 0, None, lim / n
        floor = max(floor, min(bal - ROOM, LOCK))
    return None, None, 0.0
def run(starts, arm):
    r = [evaluation(s, arm) for s in starts]; done = [x for x in r if x[0] is not None]; ps = [x[1] for x in done if x[0] == 1]
    return dict(p=len(ps) / len(done), med=S.median(ps) if ps else float('nan'), lim=float(np.mean([x[2] for x in done])))
NAMES = {'B': 'B flags only', 'H600': 'H600 + 10:00 at $600 risk', 'H300': 'H300 + 10:00 at $300 risk', 'HX': 'HX + 10:00 $600, not on a red day'}
MAIN = [d for d in ALLS if 20211126 <= d <= 20251105]; RECENT = [d for d in ALLS if 20250102 <= d <= 20260930]
hh = H[H.date >= 20211126]; hn = hh.gross_pts - 0.75
say(f'the 10:00 trade alone since 2021-11: {len(hh)} trades ({len(hh)/5.0:.0f} a year) · net {hn.mean():+.1f} pts a trade · winners {100*(hn > 0).mean():.0f} % · mean stop {hh.stop_pts.mean():.0f} pts')
say(); say(f'starts: MAIN {len(MAIN)} · RECENT {len(RECENT)}'); say('arm                               | MAIN pass  median sessions  days ended by the limit | RECENT pass  median')
R = {k: (run(MAIN, k), run(RECENT, k)) for k in NAMES}
for k in NAMES:
    a, b = R[k]; say(f"{NAMES[k]:<33} | {100*a['p']:4.0f}%      {a['med']:3.0f}             {100*a['lim']:4.1f} %            | {100*b['p']:4.0f}%        {b['med']:3.0f}")
valid = abs(R['B'][0]['p'] - 0.54) <= 0.02 and abs(R['B'][1]['p'] - 0.53) <= 0.02 and abs(par[CE][1]) <= 1.0
say(); say('pass rate by start year: ' + ' · '.join(NAMES))
for y in range(2021, 2027):
    st = [d for d in ALLS if d // 10000 == y and 20211126 <= d <= 20260930]
    if st: say(f'  {y} ({len(st):3d} starts): ' + ' · '.join(f"{100*run(st, k)['p']:3.0f}%" for k in NAMES))
say()
if not valid:
    say(f"VERDICT: INVALID — parity failed (flags only {100*R['B'][0]['p']:.0f} / {100*R['B'][1]['p']:.0f} % vs 54 / 53 %, 10:00 replay mean difference {par[CE][1]:+.2f} pts); no arm is judged")
else:
    win = []
    for k in list(NAMES)[1:]:
        a, b = R[k]; a0, b0 = R['B']; c1 = a['p'] - a0['p'] >= 0.03 and b['p'] - b0['p'] >= 0.03; c2 = a['med'] <= a0['med'] + 5
        if c1 and c2: win.append(NAMES[k])
        say(f"  {NAMES[k]:<33} pass rate vs B: MAIN {100*(a['p']-a0['p']):+.0f} pts · RECENT {100*(b['p']-b0['p']):+.0f} pts {'ok' if c1 else 'NO'} · speed {'ok' if c2 else 'NO'} → {'PASS' if c1 and c2 else 'FAIL'}")
    say(); say(f"VERDICT: {'PASS (' + '; '.join(win) + ')' if win else 'FAIL'} — {len(win)} of 3 ways of adding the 10:00 trade pass the evaluation more often than flags alone")
open(OUT, 'w').write('\n'.join(L) + '\n')
