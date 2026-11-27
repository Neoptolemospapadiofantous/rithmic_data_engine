#!/usr/bin/env python3
"""flags_founder_hours.py — 2026-11-10 (founder: "I only trade on those times" = 09:30-11:30 + 15:00-16:00 ET, then "test all").
Pre-registered: research/preregistered/2026-11-10_flags_founder_hours.md. Research only.

The deployed arm F config already ENTERS only 09:30-11:30, so the hours change the HOLD: ALL (stop / 2x-pole target / 15:55) vs
H1130 (any flag still open at 11:30 exits at the 11:30 bar's open). Exit minutes re-derived from the 1m cache (stop first on a bar
holding both, as the replay); the walk must reproduce the CSV's exit reason on >= 95 % of trades. Cost $5/contract
(NQ 0.25 pt, ES 0.10 pt), per 1 contract per flag, unscaled points. Then the launch sim (abk_combo logic, MODE path) with the
flag leg = ALL vs H1130, and the cascade flat at 11:30 (env KX=690) as an extra row.
"""
import os, subprocess, numpy as np, pandas as pd
ROOT = '/home/theone/Desktop/rithmic_engine'; OUT = f'{ROOT}/research/programs/out'
COLS = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
MK = {'NQ': (20.0, 0.25), 'ES': (50.0, 0.10)}   # $ per point for 1 contract, cost in points ($5)
P = {'2010-19': (20100101, 20191231), '2020-26': (20200101, 20261231), '2025-26': (20250101, 20261231), '2010-26': (20100101, 20261231)}

def bars(sym):
    b = pd.read_csv(f'{ROOT}/data/edge_lab/cache/{sym}.csv', header=None, usecols=[0, 1, 2, 3, 4], names=['t', 'o', 'h', 'l', 'c'])
    dt = pd.to_datetime(b.t, unit='s'); b['date'] = dt.dt.strftime('%Y%m%d').astype(int); b['m'] = dt.dt.hour * 60 + dt.dt.minute
    b = b[(b.m >= 570) & (b.m < 960)]
    return {d: (g.m.values, g.o.values, g.h.values, g.l.values) for d, g in b.groupby('date')}

def walk(F, G):
    """per trade: re-derived exit minute + reason, the H1130 points, and P&L after 11:30 split 11:30-15:00 / 15:00-16:00."""
    out = []
    for r in F.itertuples():
        mm, o, h, l = G.get(r.date, (np.array([]),) * 4); em = int(r.hhmm[:2]) * 60 + int(r.hhmm[3:]); dr = 1 if r.side == 'LONG' else -1
        xm, why = 955, 'eod'
        for t in range(len(mm)):
            if mm[t] <= em: continue
            if mm[t] >= 955: break
            hit_s = (l[t] <= r.stop) if dr > 0 else (h[t] >= r.stop); hit_t = (h[t] >= r.tgt) if dr > 0 else (l[t] <= r.tgt)
            if hit_s or hit_t: xm, why = int(mm[t]), 'stop' if hit_s else 'target'; break
        if xm > 690:   # still open at 11:30 → flatten at the 11:30 bar's open
            k = np.searchsorted(mm, 690); p1130 = (o[k] - r.entry) * dr if k < len(mm) else r.pts
            k15 = np.searchsorted(mm, 900); p15 = (o[k15] - r.entry) * dr if k15 < len(mm) else r.pts
            h_pts = p1130; mid = (p15 - p1130) if xm > 900 else (r.pts - p1130); late = (r.pts - p15) if xm > 900 else 0.0
        else:
            h_pts = r.pts; mid = late = 0.0
        out.append((xm, why, h_pts, mid, late))
    w = pd.DataFrame(out, columns=['xm', 'xwhy', 'h_pts', 'mid', 'late'], index=F.index)
    return F.join(w)

def stats(pts, cost, pv, yrs):
    net = (pts - cost) * pv; n = len(net)
    if n < 2: return dict(n=n / max(yrs, 1e-9), pt=float('nan'), pf=float('nan'), wr=float('nan'), yr=0.0, t=float('nan'))
    g, b = net[net > 0].sum(), -net[net < 0].sum()
    return dict(n=n / yrs, pt=net.mean(), pf=g / b if b else float('inf'), wr=100 * (net > 0).mean(), yr=net.sum() / yrs, t=net.mean() / net.std(ddof=1) * np.sqrt(n))

L = [__doc__.strip().splitlines()[0], '']
VERD = {}
for sym, csv in (('NQ', 'flags_abkcfg_trades.csv'), ('ES', 'flags_abkcfg_trades_ES.csv')):
    F = pd.read_csv(f'{OUT}/{csv}', header=None).iloc[:, :12]; F.columns = COLS
    G = bars(sym); W = walk(F, G); pv, cost = MK[sym]
    rep = 100 * (W.xwhy == W.reason).mean(); outside = ((W.hhmm < '09:30') | ((W.hhmm > '11:30') & (W.hhmm < '15:00'))).sum()
    L.append(f'== {sym}: {len(W)} flags, entries {W.hhmm.min()}-{W.hhmm.max()} ({outside} outside the hours); exit walk reproduces the replay reason on {rep:.1f} %'
             + ('' if rep >= 95 else '  → VOID (< 95 %)'))
    L.append(f'   open at 11:30: {100 * (W.xm > 690).mean():.0f} % of flags; P&L earned after 11:30 = '
             f'{100 * (W.mid + W.late).sum() / (W.pts - cost).sum():+.0f} % of ALL net (11:30-15:00 {100 * W.mid.sum() / (W.pts - cost).sum():+.0f} %, '
             f'15:00-16:00 {100 * W.late.sum() / (W.pts - cost).sum():+.0f} %)')
    L.append(f'   {"period":8s} {"arm":6s} {"trades/yr":>9s} {"net$/tr":>8s} {"PF":>5s} {"win%":>5s} {"net$/yr":>8s} {"t":>5s}')
    for k, (lo, hi) in P.items():
        if sym == 'ES' and k != '2010-26': continue
        if sym == 'NQ' and k == '2010-26': continue
        x = W[(W.date >= lo) & (W.date <= hi)]; yrs = max(len({d for d in G if lo <= d <= hi}), 1) / 252
        for arm, col in (('ALL', 'pts'), ('H1130', 'h_pts')):
            z = stats(x[col].values, cost, pv, yrs); VERD[(sym, k, arm)] = z
            L.append(f'   {k:8s} {arm:6s} {z["n"]:9.1f} {z["pt"]:+8.1f} {z["pf"]:5.2f} {z["wr"]:5.1f} {z["yr"]:+8.0f} {z["t"]:5.1f}')
    if sym == 'NQ':
        H = F.copy(); m = W.xm > 690
        H.loc[m, 'pts'] = W.h_pts[m]; H.loc[m, 'exit'] = H.entry[m] + np.where(H.side[m] == 'LONG', 1, -1) * W.h_pts[m]; H.loc[m, 'reason'] = 'flat1130'
        H.loc[m, 'usd0'] = H.pts[m] * 2 * H.units[m] - 1.82 * H.units[m]
        H.to_csv(f'{OUT}/flags_abkcfg_trades_h1130.csv', header=False, index=False)
    L.append('')

ok = all(VERD[('NQ', k, 'H1130')]['pt'] >= VERD[('NQ', k, 'ALL')]['pt'] for k in ('2010-19', '2020-26', '2025-26')) \
     and VERD[('NQ', '2025-26', 'H1130')]['yr'] > 0 and VERD[('ES', '2010-26', 'H1130')]['pt'] >= VERD[('ES', '2010-26', 'ALL')]['pt']
L.append(f'PRE-REGISTERED VERDICT (flat at 11:30 at least as good): {"PASS" if ok else "FAIL"}'); L.append('')

L.append('== launch sim (abk_combo logic, MODE path, legs at today\'s ATR; W = weak-day 09:30 → 15:55, K = cascade 09:50-11:30 entry → stop/target/15:55)')
for lab, env in (('ALL flags, K to 15:55', {}), ('H1130 flags, K to 15:55', {'FLAGS_CSV': 'flags_abkcfg_trades_h1130.csv'}),
                 ('H1130 flags, K flat 11:30', {'FLAGS_CSV': 'flags_abkcfg_trades_h1130.csv', 'KX': '690'})):
    e = dict(os.environ, MODE='path', FLAGS_CSV='flags_abkcfg_trades.csv'); e.update(env)
    r = subprocess.run(['python3', f'{ROOT}/research/programs/abk_combo.py'], env=e, capture_output=True, text=True, cwd=ROOT)
    txt = open(f'{OUT}/abk_combo.txt').read().splitlines()[2:]
    L.append(f'-- {lab}'); L += ['   ' + t for t in txt if t.strip()][:12]
    if r.returncode: L.append('   ERROR ' + r.stderr[-300:])
# abk_combo.txt was overwritten by the variants: restore the deployed-config default
subprocess.run(['python3', f'{ROOT}/research/programs/abk_combo.py'], env=dict(os.environ, MODE='path', FLAGS_CSV='flags_abkcfg_trades.csv'), capture_output=True, cwd=ROOT)
open(f'{OUT}/flags_founder_hours.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
