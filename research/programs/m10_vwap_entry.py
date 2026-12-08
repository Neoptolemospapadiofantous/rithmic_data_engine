#!/usr/bin/env python3
"""m10_vwap_entry.py — research/preregistered/2026-12-07_m10_vwap_entry.md. Read-only research.
The 10:00 momentum side entered at a resting VWAP limit (until 15:00, or until 11:30) against the plain 10:00 market entry, same days,
same stop distance, flat 15:55. → out/m10_vwap_entry.txt"""
import os, numpy as np, pandas as pd
PR = os.path.dirname(os.path.abspath(__file__)); OUT = f'{PR}/out/m10_vwap_entry.txt'
LIVE = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_live'
L = []
def say(s=''): print(s, flush=True); L.append(s)
def done(v): say(); say(v); open(OUT, 'w').write('\n'.join(L) + '\n'); raise SystemExit
T = pd.read_csv(f'{LIVE}/reports/hold_m1_1000.wf_trades.csv'); T = T[T.stop_pts > 0]
X = pd.read_csv(f'{LIVE}/cache/NQ.csv', header=None, usecols=range(6), names=['t', 'o', 'h', 'l', 'c', 'v']); X = X[X.t >= 1293840000]
X['m'] = (X.t % 86400) // 60; X = X[(X.m >= 570) & (X.m <= 955)]; dd = pd.to_datetime(X.t, unit='s'); X['d'] = (dd.dt.year * 10000 + dd.dt.month * 100 + dd.dt.day).astype(int)
X = X[X.d.isin(set(T.date))]; DAYS = {int(d): g[['m', 'o', 'h', 'l', 'c', 'v']].values for d, g in X.groupby('d')}; del X
def run_from(a, i, s, entry, stop_pts, entry_bar_counts):
    """hold from bar index i (entered at `entry`) to the 15:55 open; stop = entry − s × stop_pts. → gross points, stopped"""
    st = entry - s * stop_pts
    for k in range(i, len(a)):
        m, o, h, l, c, v = a[k]
        if m >= 955: return s * (o - entry), False
        if k == i and not entry_bar_counts: continue
        if (l <= st) if s > 0 else (h >= st): return -stop_pts, True
    return s * (a[-1][4] - entry), False
rows = []
for r in T.itertuples():
    a = DAYS.get(int(r.date))
    if a is None: continue
    i10 = np.searchsorted(a[:, 0], 600)
    if i10 >= len(a) or a[i10][0] != 600 or a[-1][0] < 950: continue
    s = int(r.dir); sp = float(r.stop_pts)
    g, stp = run_from(a, i10, s, a[i10][1], sp, True); A = (g - 0.5 - 0.25 * stp) / sp; Apts = g - 0.5 - 0.25 * stp
    tp = (a[:, 2] + a[:, 3] + a[:, 4]) / 3.0; cv = np.cumsum(a[:, 5]); cpv = np.cumsum(tp * a[:, 5])
    res = {}
    for nm, last in (('B', 900), ('B2', 690)):
        out = (0.0, 0.0, False, False)
        for k in range(i10, len(a)):
            m, o, h, l, c, v = a[k]
            if m >= last: break
            if cv[k - 1] <= 0: continue
            vw = cpv[k - 1] / cv[k - 1]
            if (l <= vw) if s > 0 else (h >= vw):
                e = min(o, vw) if s > 0 else max(o, vw)
                g2, st2 = run_from(a, k, s, e, sp, True); out = ((g2 - 0.25 - 0.25 * st2) / sp, g2 - 0.25 - 0.25 * st2, True, st2); break
        res[nm] = out
    rows.append((int(r.date), A, Apts, stp, res['B'], res['B2'], float(r.net_pts)))
if len(rows) < 300: done(f'VERDICT: INVALID — only {len(rows)} of the list\'s days could be replayed; nothing is judged')
D = np.array([x[0] for x in rows]); A = np.array([x[1] for x in rows]); Ap = np.array([x[2] for x in rows])
say('THE 10:00 MOMENTUM SIDE: MARKET AT 10:00 vs A RESTING LIMIT AT VWAP — same days, side and stop distance; flat 15:55; R per signal day')
say(f"days replayed: {len(rows)} of {len(T)} ({D.min()} → {D.max()}) · A plain 10:00 entry: {A.mean():+.3f} R a day, {Ap.mean():+.2f} pts, {100*(A > 0).mean():.0f} % positive, stopped {100*np.mean([x[3] for x in rows]):.0f} % "
    f"(the list's own net, with its break-even rule: {np.mean([x[6] for x in rows]):+.2f} pts)")
PERIODS = (('2011-18', 20110101, 20181231), ('2019-24', 20190101, 20241231), ('2025-26', 20250101, 20991231)); WIN = []
for j, (nm, label) in enumerate((('B', 'B  limit at VWAP until 15:00'), ('B2', 'B2 limit at VWAP until 11:30'))):
    Rb = np.array([x[4 + j][0] for x in rows]); Pb = np.array([x[4 + j][1] for x in rows]); F = np.array([x[4 + j][2] for x in rows]); S_ = np.array([x[4 + j][3] for x in rows])
    diff = Rb - A; t = diff.mean() / diff.std(ddof=1) * np.sqrt(len(diff)); per = []
    for pn, lo, hi in PERIODS:
        k = (D >= lo) & (D <= hi); per.append((pn, Rb[k].mean(), A[k].mean(), int(k.sum())))
    ok = all(b > a for _, b, a, _ in per) and t >= 2
    if ok: WIN.append(label)
    say(); say(f"{label}: filled on {100*F.mean():.0f} % of days · {Rb.mean():+.3f} R per signal day vs A {A.mean():+.3f} (paired t {t:+.2f}) · per filled trade {Rb[F].mean():+.3f} R, {Pb[F].mean():+.2f} pts, {100*(Rb[F] > 0).mean():.0f} % positive, stopped {100*S_[F].mean():.0f} %")
    say('   ' + ' · '.join(f"{pn}: {b:+.3f} vs A {a:+.3f} R on {n} days" for pn, b, a, n in per) + f" → {'BETTER' if ok else 'not better'}")
    say(f"   the plain 10:00 trade on the days the limit FILLED: {A[F].mean():+.3f} R ({Ap[F].mean():+.2f} pts) · on the days it did NOT fill: {A[~F].mean():+.3f} R ({Ap[~F].mean():+.2f} pts) on {int((~F).sum())} days")
done(f"VERDICT: {'PASS ' + str(len(WIN)) + ' of 2 — ' + '; '.join(WIN) if WIN else 'FAIL 0 of 2 — the plain 10:00 entry stays'} (bar: above the plain entry in R per signal day in all three periods and paired t ≥ 2)")
