#!/usr/bin/env python3
"""straight_at_entry_battery.py — research/preregistered/2026-11-27_straight_at_entry_battery.md. Seven measures of how straight the session has been
up to the entry, on the flags and the 10:00 hold (NQ), confirmed on their ES twins. SMOKE=1 prints counts only."""
import os, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PO = f'{ROOT}/research/programs/out'
C = '/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled'; OUT = f'{PO}/straight_at_entry_battery.txt'; SMOKE = os.environ.get('SMOKE') == '1'
L = []
def say(s=''): print(s); L.append(s)
MEAS = ['EFF', 'VR', 'NEWX', 'PULL', 'VSIDE', 'VX', 'GAP']
def bars(sym):
    B = pd.read_csv(f'{C}/cache/{sym}.csv', header=None, usecols=range(6), names=['t', 'o', 'h', 'l', 'c', 'v'])
    B['d'] = pd.to_datetime(B.t, unit='s').dt.strftime('%Y%m%d').astype(int); B['m'] = ((B.t % 86400) // 60).astype(int)
    B = B[(B.m >= 570) & (B.m < 960)]; out = {}; prev = None; info = {}
    for d, g in B.groupby('d', sort=True):
        a = g[['m', 'o', 'h', 'l', 'c', 'v']].values
        if len(a) >= 200 and a[0, 0] == 570:
            out[int(d)] = a; rng = a[:, 2].max() - a[:, 3].min(); info[int(d)] = (abs(a[-1, 4] - a[0, 1]) / rng if rng > 0 else np.nan, prev)
        prev = a[-1, 4] if len(a) >= 200 else prev
    return out, info
def feats(a, me, s, prevc):
    k = int(np.searchsorted(a[:, 0], me)); r = dict.fromkeys(MEAS, np.nan)
    if k < 15: return r
    o, h, l, c, v = a[:k, 1], a[:k, 2], a[:k, 3], a[:k, 4], a[:k, 5]; o0 = o[0]
    path = np.abs(np.diff(np.concatenate([[o0], c]))).sum(); r['EFF'] = abs(c[-1] - o0) / path if path > 0 else np.nan
    lr = np.diff(np.log(np.concatenate([[o0], c])))
    if k >= 20:
        n5 = k // 5; r5 = lr[:n5 * 5].reshape(n5, 5).sum(1); v1 = lr[:n5 * 5].var(); r['VR'] = r5.var() / (5 * v1) if v1 > 0 and n5 >= 4 else np.nan
    n5 = k // 5
    if n5 >= 3:
        hh = h[:n5 * 5].reshape(n5, 5).max(1); ll = l[:n5 * 5].reshape(n5, 5).min(1)
        new = (hh[1:] > np.maximum.accumulate(hh)[:-1]) if s > 0 else (ll[1:] < np.minimum.accumulate(ll)[:-1]); r['NEWX'] = new.mean()
    rng = h.max() - l.min()
    if rng > 0:
        pb = (np.maximum.accumulate(h) - l).max() if s > 0 else (h - np.minimum.accumulate(l)).max(); r['PULL'] = -pb / rng
    tp = (h + l + c) / 3; cv = np.cumsum(v); vw = np.where(cv > 0, np.cumsum(tp * v) / np.maximum(cv, 1e-9), tp); sd = np.sign(c - vw)
    r['VSIDE'] = (sd == s).mean(); r['VX'] = -(np.diff(sd[sd != 0]) != 0).sum() / (k / 30.0)
    if prevc is not None:
        gap = o0 - prevc; r['GAP'] = float(np.sign(gap) == s and ((l.min() > prevc) if s > 0 else (h.max() < prevc)))
    return r
def build(T, B, info):
    rows = []
    for d, me, s in zip(T.d.values, T.me.values, T.s.values):
        a = B.get(int(d)); rows.append(feats(a, me, s, info[int(d)][1]) if a is not None else dict.fromkeys(MEAS, np.nan))
    X = pd.concat([T.reset_index(drop=True), pd.DataFrame(rows)], axis=1); X['trend'] = [info[int(d)][0] >= 0.6 if int(d) in info and np.isfinite(info[int(d)][0]) else np.nan for d in X.d]
    return X
def flags(path, cost):
    F = pd.read_csv(path, header=None).iloc[:, :12]; F.columns = ['date', 'why', 'side', 'hhmm', 'entry', 'stop', 'tgt', 'units', 'exit', 'pts', 'usd0', 'reason']
    hm = F.hhmm.str.split(':', expand=True).astype(int)
    return pd.DataFrame({'d': F.date.astype(int), 'me': hm[0] * 60 + hm[1], 's': np.where(F.side == 'LONG', 1, -1), 'R': (F.pts - cost) / (F.entry - F.stop).abs()})
def hold(path, cost):
    T = pd.read_csv(path); T = T[T.stop_pts > 0]; return pd.DataFrame({'d': T.date.astype(int), 'me': 600, 's': T.dir.astype(int), 'R': (T.gross_pts - cost) / T.stop_pts})
NQB, NQI = bars('NQ'); ESB, ESI = bars('ES')
SETS = {'FLAGS': (build(flags(f'{PO}/flags_abkcfg_trades_filled.csv', 0.25), NQB, NQI), build(flags(f'{PO}/flags_abkcfg_trades_ES.csv', 0.10), ESB, ESI)),
        'HOLD': (build(hold(f'{PO}/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv', 0.25), NQB, NQI), build(hold(f'{PO}/hold_es_edge_lab/reports/hold_es.wf_trades.csv', 0.10), ESB, ESI))}
rng = np.random.default_rng(20261127)
def pdrop(R, k, n_s=3000):
    n = int(k.sum())
    if n == 0 or n == len(R): return 1.0
    obs = abs(R[k].mean() - R[~k].mean()); tot = R.sum(); N = len(R); sims = np.empty(n_s)
    for q in range(n_s): s_ = R[rng.choice(N, n, replace=False)].sum(); sims[q] = abs(s_ / n - (tot - s_) / (N - n))
    return float((sims >= obs).mean())
def keep(X, b):
    Y = X[X[b].notna()]
    if b == 'GAP': return Y, (Y[b] > 0.5).values
    med = Y[b][Y.d <= 20191231].median(); return Y, (Y[b] >= med).values
NAMES = {'EFF': 'EFF path efficiency (benchmark)', 'VR': 'VR variance ratio', 'NEWX': 'NEWX new extremes', 'PULL': 'PULL shallow pullbacks', 'VSIDE': 'VSIDE time on VWAP side', 'VX': 'VX few VWAP crossings', 'GAP': 'GAP unfilled, on the side'}
say(__doc__.strip().splitlines()[0]); ncand = 0; nconf = 0; nread = 0; found = []
for name, (X, E) in SETS.items():
    say(); say(f'{name} — NQ {len(X)} trades · ES twin {len(E)} trades · trend days among NQ trade days {100*np.nanmean(X.trend.astype(float)):.0f}%'); rows = []
    for b in MEAS:
        Y, k = keep(X, b); Rv = Y.R.values; P1 = (Y.d <= 20191231).values; P2 = (Y.d >= 20200101).values; L2 = (Y.d >= 20241106).values
        nn = (int((k & P1).sum()), int((~k & P1).sum()), int((k & P2).sum()), int((~k & P2).sum()))
        if SMOKE: say(f'  {NAMES[b]:<32} kept/rest P1 {nn[0]}/{nn[1]} · P2 {nn[2]}/{nn[3]}'); continue
        d = lambda M: (Rv[k & M].mean() - Rv[~k & M].mean()) if (k & M).sum() and (~k & M).sum() else float('nan'); tr = Y.trend.astype(float).values
        td = lambda M: (100 * np.nanmean(tr[k & M]) if (k & M).sum() else float('nan'), 100 * np.nanmean(tr[~k & M]) if (~k & M).sum() else float('nan'))
        Ye, ke = keep(E, b); Re = Ye.R.values; e1 = (Ye.d <= 20191231).values; e2 = (Ye.d >= 20200101).values
        de = lambda M: (Re[ke & M].mean() - Re[~ke & M].mean()) if (ke & M).sum() and (~ke & M).sum() else float('nan')
        add = float('nan')
        if b != 'EFF':
            Z = X[X[b].notna() & X.EFF.notna() & (X.d >= 20200101)]; zk = keep(X, b)[1][(X[X[b].notna()].EFF.notna() & (X[X[b].notna()].d >= 20200101)).values]
            top = (Z.EFF >= X.EFF[X.d <= 20191231].median()).values
            if (zk & top).sum() >= 10 and (~zk & top).sum() >= 10: add = Z.R.values[zk & top].mean() - Z.R.values[~zk & top].mean()
        rows.append(dict(b=b, n=nn, d=(d(P1), d(P2), d(L2)), m=(Rv[k & P1].mean(), Rv[~k & P1].mean(), Rv[k & P2].mean(), Rv[~k & P2].mean()), p1=pdrop(Rv[P1], k[P1]), p2=pdrop(Rv[P2], k[P2]),
                         t=(td(P1), td(P2)), es=(de(e1), de(e2), pdrop(Re, ke)), add=add))
    if SMOKE: continue
    order = sorted(range(len(rows)), key=lambda i: rows[i]['p1']); run = 0.0
    for rank, i in enumerate(order): run = max(run, min(1.0, rows[i]['p1'] * (len(rows) - rank))); rows[i]['p1h'] = run
    for r in rows:
        nread += 1; c1 = min(r['n']) >= 30; c2 = all(np.isfinite(r['d'])) and (all(x > 0 for x in r['d']) or all(x < 0 for x in r['d'])); c3 = r['p1h'] <= 0.05; c4 = r['p2'] <= 0.10
        cand = c1 and c2 and c3 and c4; sg = np.sign(r['d'][0]); c5 = cand and np.sign(r['es'][0]) == sg and np.sign(r['es'][1]) == sg and r['es'][2] <= 0.10; ncand += cand; nconf += c5
        if cand: found.append(f'{name} {NAMES[r["b"]]}' + (' — CONFIRMED on ES' if c5 else ' — not confirmed on ES'))
        say(f'  {NAMES[r["b"]]:<32} kept/rest P1 {r["n"][0]}/{r["n"][1]} {r["m"][0]:+.2f}/{r["m"][1]:+.2f} R · P2 {r["n"][2]}/{r["n"][3]} {r["m"][2]:+.2f}/{r["m"][3]:+.2f} R · kept−rest {r["d"][0]:+.2f} / {r["d"][1]:+.2f} / L2 {r["d"][2]:+.2f} · p1 {r["p1"]:.3f} (Holm {r["p1h"]:.3f}) · p2 {r["p2"]:.3f} · {"CANDIDATE" if cand else "FAIL"} [{"n" if not c1 else ""}{"s" if not c2 else ""}{"1" if not c3 else ""}{"2" if not c4 else ""}]')
        say(f'      trend days kept / rest: P1 {r["t"][0][0]:.0f}% / {r["t"][0][1]:.0f}% · P2 {r["t"][1][0]:.0f}% / {r["t"][1][1]:.0f}% · ES twin kept−rest {r["es"][0]:+.2f} / {r["es"][1]:+.2f} R (p {r["es"][2]:.3f})' + ('' if r['b'] == 'EFF' else f' · inside the straight half 2020-26: {r["add"]:+.2f} R'))
if SMOKE: open(OUT + '.smoke', 'w').write('\n'.join(L) + '\n'); raise SystemExit
say(); say(f'VERDICT: {"PASS" if nconf else "FAIL"} — {ncand} of {nread} reads are candidates, {nconf} confirmed on ES' + (' (' + '; '.join(found) + ')' if found else ''))
open(OUT, 'w').write('\n'.join(L) + '\n')
